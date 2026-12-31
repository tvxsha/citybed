"""Simulator: a made-up city with emergencies and out-of-date hospital data (task VE-3).

A "policy" picks the hospital:  policy(emergency, hospitals, now) -> hospital_id
It only sees what hospitals last reported. Whether a bed is really free is only
found out on arrival; if the hospital can't treat the case or has no bed, the patient
is transferred and the policy is asked again, with emergency["transfers"] set.
With er_check=True the ER is asked before driving, and a full hospital says no.

The same seed gives the same city, emergencies and background patients, so
policies can be compared fairly. Bed counts, stays and busy hours come from
ml/forecast/dummy_data.py.
"""
from dataclasses import dataclass
from datetime import timedelta, timezone

import numpy as np
import pandas as pd
import simpy

from backend.app.models import CAPABILITIES
from backend.app.services.ranking import dummy_eta
from ml.forecast.dummy_data import (
    RESOURCES,
    START,
    STEP_MINUTES,
    load_busyness,
    simulate_free_beds,
)

CENTRE = (12.92, 79.13)  # Vellore
ISO = "%Y-%m-%dT%H:%M:%SZ"
CAPABILITY_MIX = {  # our assumption: how common each kind of emergency is
    "general": 0.35, "cardiac": 0.20, "trauma": 0.20,
    "stroke": 0.12, "neonatal": 0.07, "burns": 0.06,
}
SEVERITY_MIX = {1: 0.2, 2: 0.35, 3: 0.45}
RESOURCE_BY_SEVERITY = {  # our assumption: sicker patients need scarcer things
    1: {"icu_bed": 0.7, "ventilator": 0.3},
    2: {"icu_bed": 0.3, "general_bed": 0.7},
    3: {"general_bed": 1.0},
}


@dataclass(frozen=True)
class Config:
    hours: float = 24
    hospitals: int = 12
    ambulances: int = 10
    emergencies_per_hour: float = 6  # average; busy hours get more
    report_every: tuple = (30, 90)  # minutes between a hospital's updates
    # How long our patient takes a bed away from others. After this the hospital's
    # normal turnover (already in the background numbers) has absorbed them.
    occupy_min: float = 240
    handover_min: float = 10  # unloading before the ambulance is free again
    transfer_penalty: float = 30  # extra minutes when a hospital has no bed
    city_radius_deg: float = 0.07  # about 8 km each way
    seed: int = 42


def _pick(rng, mix):
    return list(mix)[rng.choice(len(mix), p=list(mix.values()))]


def _place(rng, config):
    return tuple(float(c + rng.uniform(-1, 1) * config.city_radius_deg) for c in CENTRE)


def make_city(config: Config):
    """Returns (hospitals, ambulance starting places). Every capability is in 2+ hospitals."""
    rng = np.random.default_rng([config.seed, 1])
    hospitals = []
    for number in range(1, config.hospitals + 1):
        lat, lng = _place(rng, config)
        hospitals.append({
            "id": f"H{number:02d}",
            "name": f"Sim Hospital {number}",
            "lat": lat,
            "lng": lng,
            "capabilities": ["general"],
            "beds": {
                name: int(rng.integers(s["beds"][0], s["beds"][1] + 1))
                for name, s in RESOURCES.items()
            },
        })
    for capability in CAPABILITIES:
        if capability == "general":
            continue
        count = min(int(rng.integers(2, max(3, config.hospitals // 2 + 1))), config.hospitals)
        for index in rng.choice(config.hospitals, size=count, replace=False):
            hospitals[index]["capabilities"].append(capability)
    return hospitals, [_place(rng, config) for _ in range(config.ambulances)]


def make_emergencies(config: Config) -> list[dict]:
    """Random calls. "minute" is counted from the start of the run."""
    rng = np.random.default_rng([config.seed, 2])
    busyness = load_busyness()
    peak = busyness.max()
    calls, minute = [], 0.0
    while True:
        minute += rng.exponential(60 / (config.emergencies_per_hour * peak))
        if minute >= config.hours * 60:
            return calls
        weekday, hour = int(minute // 1440) % 7, int(minute % 1440 // 60)
        if rng.random() > busyness[weekday, hour] / peak:
            continue  # a quieter hour
        severity = _pick(rng, SEVERITY_MIX)
        resource = _pick(rng, RESOURCE_BY_SEVERITY[severity])
        lat, lng = _place(rng, config)
        calls.append({
            "id": len(calls) + 1,
            "minute": minute,
            "lat": lat,
            "lng": lng,
            "capability": _pick(rng, CAPABILITY_MIX),
            "severity": severity,
            "resource": resource,
        })


@dataclass
class Result:
    cases: pd.DataFrame  # one row per emergency
    history: pd.DataFrame  # same columns as the forecast's bed_history.csv


def simulate(policy, config: Config = Config(), *, eta=dummy_eta, er_check=False) -> Result:
    hospitals, parked = make_city(config)
    calls = make_emergencies(config)
    by_id = {h["id"]: h for h in hospitals}

    rng = np.random.default_rng([config.seed, 3])
    busyness = load_busyness()
    days = int(config.hours // 24) + 2  # room for trips that run past the end
    background = {
        (h["id"], r): simulate_free_beds(h["beds"][r], r, busyness, days, rng)
        for h in hospitals for r in RESOURCES
    }
    leaving = {key: [] for key in background}  # when our own patients leave

    env = simpy.Environment()
    crews = simpy.PriorityResource(env, capacity=config.ambulances)
    idle = list(parked)
    reported, reported_at, cases, history = {}, {}, [], []

    def clock(minute):
        return (START + timedelta(minutes=minute)).astimezone(timezone.utc)

    def free_now(hid, resource):
        step = min(int(env.now // STEP_MINUTES), len(background[hid, resource]) - 1)
        ours = sum(1 for leaves in leaving[hid, resource] if leaves > env.now)
        return max(int(background[hid, resource][step]) - ours, 0)

    def report(hid):
        reported[hid] = {r: free_now(hid, r) for r in RESOURCES}
        reported_at[hid] = env.now

    def reporting(hid, own_rng):
        yield env.timeout(own_rng.uniform(0, config.report_every[1]))
        while True:
            report(hid)
            yield env.timeout(own_rng.uniform(*config.report_every))

    def recording():
        while env.now < config.hours * 60:
            for h in hospitals:
                for r in RESOURCES:
                    history.append({
                        "time": clock(env.now).strftime(ISO),
                        "hospital_id": h["id"],
                        "resource": r,
                        "capacity": h["beds"][r],
                        "free": free_now(h["id"], r),
                        "reported_free": reported[h["id"]][r],
                        "minutes_since_report": env.now - reported_at[h["id"]],
                    })
            yield env.timeout(STEP_MINUTES)

    def views(tried):
        """Hospitals as the dispatcher sees them: only what was last reported."""
        return [
            {
                "id": h["id"],
                "name": h["name"],
                "lat": h["lat"],
                "lng": h["lng"],
                "capabilities": list(h["capabilities"]),
                "resources": dict(reported[h["id"]]),
                "updated_at": clock(reported_at[h["id"]]).strftime(ISO),
                "minutes_since_report": env.now - reported_at[h["id"]],
                "trust": 1.0,
            }
            for h in hospitals if h["id"] not in tried
        ]

    def handle(call):
        yield env.timeout(call["minute"])
        with crews.request(priority=call["severity"]) as crew:
            yield crew
            waited = env.now - call["minute"]
            here = (call["lat"], call["lng"])
            start = min(idle, key=lambda place: eta(*place, *here))
            idle.remove(start)

            emergency = {k: call[k] for k in ("id", "lat", "lng", "capability", "severity", "resource")}
            emergency["transfers"] = 0
            tried, rejected = set(), 0

            def ask():
                others = views(tried)
                if not any(call["capability"] in h["capabilities"] for h in others):
                    return None
                return policy(dict(emergency), others, clock(env.now))

            chosen = ask()
            while er_check and chosen is not None and free_now(chosen, call["resource"]) == 0:
                report(chosen)  # the ER says no, so its numbers are now up to date
                tried.add(chosen)
                rejected += 1
                chosen = ask()
            if chosen is None and rejected:  # everyone said no: ask again without the check
                tried.clear()
                chosen = ask()
            yield env.timeout(eta(*start, *here))  # drive to the patient

            first, treated_at, transfers = chosen, None, 0
            while chosen is not None:
                if chosen in tried or chosen not in by_id:
                    raise ValueError(f"Policy picked {chosen}, which it wasn't offered")
                tried.add(chosen)
                there = (by_id[chosen]["lat"], by_id[chosen]["lng"])
                yield env.timeout(eta(*here, *there))
                here = there
                capable = call["capability"] in by_id[chosen]["capabilities"]
                if capable and free_now(chosen, call["resource"]) > 0:
                    leaving[chosen, call["resource"]].append(env.now + config.occupy_min)
                    treated_at = env.now
                    break
                report(chosen)  # having turned someone away, the hospital updates
                yield env.timeout(config.transfer_penalty)
                transfers += 1
                emergency.update(lat=here[0], lng=here[1], transfers=transfers)
                chosen = ask()

            yield env.timeout(config.handover_min)
            idle.append(here)
            cases.append({
                "id": call["id"],
                "minute": call["minute"],
                "capability": call["capability"],
                "severity": call["severity"],
                "resource": call["resource"],
                "first_hospital": first,
                "hospital_id": chosen if treated_at is not None else None,
                "transfers": transfers,
                "er_rejections": rejected,
                "ambulance_wait_min": waited,
                "time_to_treatment_min": None if treated_at is None else treated_at - call["minute"],
            })

    for index, h in enumerate(hospitals):
        report(h["id"])
        env.process(reporting(h["id"], np.random.default_rng([config.seed, 4, index])))
    env.process(recording())
    handlers = [env.process(handle(call)) for call in calls]
    env.run(until=env.all_of(handlers) & env.timeout(config.hours * 60))

    columns = ["id", "minute", "capability", "severity", "resource", "first_hospital",
               "hospital_id", "transfers", "er_rejections", "ambulance_wait_min", "time_to_treatment_min"]
    table = pd.DataFrame(cases, columns=columns).sort_values("id", ignore_index=True)
    return Result(table, pd.DataFrame(history))
