"""Makes dummy bed history for the bed forecast.

Real part: how busy emergency departments are by weekday and hour (Queensland Health).
Made-up part: hospitals, bed counts, how long patients stay and how often staff report.

Run from the main folder: python -m ml.forecast.dummy_data
"""
import heapq
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

DATA_FOLDER = Path(__file__).parent / "data"
BUSYNESS_FILE = DATA_FOLDER / "qld_ed_busyness.csv"
HISTORY_FILE = DATA_FOLDER / "bed_history.csv"

INDIA = timezone(timedelta(hours=5, minutes=30))
START = datetime(2026, 9, 7, tzinfo=INDIA)  # a Monday
STEP_MINUTES = 15
STEPS_PER_DAY = 24 * 60 // STEP_MINUTES
WARM_UP_DAYS = 21  # lets the empty hospitals fill up before we start recording

# Our assumptions, not real figures. Change them here.
RESOURCES = {
    #               beds (min, max)  average stay  how full    leaves in daytime
    "general_bed": {"beds": (40, 150), "days": 4.0, "full": 0.92, "daytime": True},
    "icu_bed":     {"beds": (6, 20),   "days": 3.0, "full": 0.90, "daytime": True},
    "ventilator":  {"beds": (3, 12),   "days": 4.0, "full": 0.80, "daytime": False},
}
REPORT_EVERY_MINUTES = (30, 360)  # each hospital's average gap between reports


def load_busyness() -> np.ndarray:
    """A 7 x 24 table (Monday first). 1.0 is an average hour, 1.5 is 50% busier."""
    data = pd.read_csv(BUSYNESS_FILE, dtype={"facility_code": str})
    # Some places close at night, so they show 0 for many hours. Leave them out.
    closed_hours = data["value"].eq(0).groupby(data["facility_code"]).transform("sum")
    data = data[closed_hours < 24]
    # Compare each hospital with its own average, so big ones don't count more
    share = data["value"] / data.groupby("facility_code")["value"].transform("mean")
    table = share.groupby([data["day_of_week"], data["time_band"]]).mean().unstack()
    return table.to_numpy()


def simulate_free_beds(capacity, resource, busyness, days, rng) -> np.ndarray:
    """Free beds every 15 minutes. Patients who arrive when it is full are turned away."""
    settings = RESOURCES[resource]
    arrivals_per_step = capacity * settings["full"] / (settings["days"] * STEPS_PER_DAY)
    spread = 0.8  # most stays are short and a few are very long
    log_mean = np.log(settings["days"]) - spread**2 / 2

    leaving = []  # when each current patient leaves, in days
    free = []
    for step in range((WARM_UP_DAYS + days) * STEPS_PER_DAY):
        now = step / STEPS_PER_DAY
        while leaving and leaving[0] <= now:
            heapq.heappop(leaving)

        weekday, hour = int(now) % 7, int(now % 1 * 24)
        for _ in range(rng.poisson(arrivals_per_step * busyness[weekday, hour])):
            if len(leaving) == capacity:
                continue
            leaves_at = now + rng.lognormal(log_mean, spread)
            if settings["daytime"]:
                leaves_at = int(leaves_at) + rng.uniform(9, 19) / 24
                if leaves_at <= now:
                    leaves_at += 1
            heapq.heappush(leaving, leaves_at)

        if step >= WARM_UP_DAYS * STEPS_PER_DAY:
            free.append(capacity - len(leaving))
    return np.array(free)


def add_reports(free, average_gap, rng):
    """What the hospital last reported, and how many minutes old that report is."""
    reports = rng.random(len(free)) < STEP_MINUTES / average_gap
    reports[0] = True
    steps = np.arange(len(free))
    last_report = np.maximum.accumulate(np.where(reports, steps, 0))
    return free[last_report], (steps - last_report) * STEP_MINUTES


def make_history(hospitals=12, days=84, seed=42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    busyness = load_busyness()
    times = pd.date_range(START, periods=days * STEPS_PER_DAY, freq=f"{STEP_MINUTES}min")
    times = times.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")  # contract format

    tables = []
    for number in range(1, hospitals + 1):
        average_gap = rng.uniform(*REPORT_EVERY_MINUTES)
        for resource, settings in RESOURCES.items():
            low, high = settings["beds"]
            capacity = int(rng.integers(low, high + 1))
            free = simulate_free_beds(capacity, resource, busyness, days, rng)
            reported, age = add_reports(free, average_gap, rng)
            tables.append(pd.DataFrame({
                "time": times,
                "hospital_id": f"H{number:02d}",
                "resource": resource,
                "capacity": capacity,
                "free": free,
                "reported_free": reported,
                "minutes_since_report": age,
            }))
    return pd.concat(tables, ignore_index=True)


if __name__ == "__main__":
    history = make_history()
    history.to_csv(HISTORY_FILE, index=False)
    print(f"Saved {len(history):,} rows to {HISTORY_FILE}")
    summary = history.assign(no_bed=history["free"].eq(0), wrong_report=history["free"].ne(history["reported_free"]))
    print(summary.groupby("resource")[["capacity", "free", "no_bed", "wrong_report"]].mean().round(2))