"""Ranks hospitals for one emergency (task VE-1). Lower score is better.

Follows "Dispatch score" in docs/contract.md. ETA, trust, bed chance and wait
are dummy values for now; pass your own functions to replace them.
"""
from math import asin, cos, radians, sin, sqrt

TRANSFER_PENALTY = 30.0  # minutes lost if the patient has to be moved again
DUMMY_SPEED_KMH = 30.0
DUMMY_WAIT_MIN = 5.0

RESOURCE_NAMES = {
    "general_bed": "a general bed",
    "icu_bed": "an ICU bed",
    "ventilator": "a ventilator",
}


def dummy_eta(from_lat, from_lng, to_lat, to_lng) -> float:
    """Straight-line travel time. Stands in for eta_minutes (YA-3)."""
    lat1, lng1, lat2, lng2 = map(radians, (from_lat, from_lng, to_lat, to_lng))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lng2 - lng1) / 2) ** 2
    km = 2 * 6371 * asin(sqrt(a))
    return km / DUMMY_SPEED_KMH * 60


def dummy_trust(hospital) -> float:
    """The stored trust value. Stands in for trust_score (YA-4)."""
    return hospital.get("trust", 1.0)


def dummy_p_bed(hospital, resource) -> float:
    """More free units means a better chance. Stands in for predict_p_bed (TV-5)."""
    free = hospital["resources"].get(resource, 0)
    return free / (free + 1)


def dummy_wait(hospital) -> float:
    """The same wait everywhere, until the team decides how to work it out."""
    return DUMMY_WAIT_MIN


def rank_hospitals(
    emergency,
    hospitals,
    top_n=3,
    *,
    eta=dummy_eta,
    trust=dummy_trust,
    p_bed=dummy_p_bed,
    wait=dummy_wait,
    transfer_penalty=TRANSFER_PENALTY,
) -> list[dict]:
    """The best `top_n` capable hospitals as contract Recommendations.

    `emergency` and `hospitals` are dicts shaped like the contract (to_dict()).
    """
    resource = emergency["resource"]
    options = []
    for hospital in hospitals:
        if emergency["capability"] not in hospital["capabilities"]:
            continue
        eta_min = eta(emergency["lat"], emergency["lng"], hospital["lat"], hospital["lng"])
        wait_min = wait(hospital)
        chance = p_bed(hospital, resource)
        effective = chance * trust(hospital)
        options.append({
            "hospital_id": hospital["id"],
            "eta_min": eta_min,
            "wait_min": wait_min,
            "p_bed": chance,
            "score": eta_min + wait_min + (1 - effective) * transfer_penalty,
            "effective": effective,
            "free": hospital["resources"].get(resource, 0),
        })
    if not options:
        return []

    nearest = min(options, key=lambda o: (o["eta_min"], o["hospital_id"]))
    best = sorted(options, key=lambda o: (o["score"], o["hospital_id"]))[:top_n]
    return [
        {
            "hospital_id": o["hospital_id"],
            "eta_min": round(o["eta_min"], 1),
            "wait_min": round(o["wait_min"], 1),
            "p_bed": round(o["p_bed"], 2),
            "score": round(o["score"], 1),
            "reason": _reason(o, nearest, len(options), RESOURCE_NAMES[resource]),
        }
        for o in best
    ]


def _reason(option, nearest, capable_count, resource_name) -> str:
    """One plain sentence, mostly by comparing with the nearest capable hospital."""
    chance = f"{option['effective']:.0%} chance of {resource_name}"
    if capable_count == 1:
        text = f"Only hospital that can treat this case, {chance}"
    elif option is nearest:
        text = f"Nearest capable hospital, {chance}"
    else:
        extra = round(option["eta_min"] - nearest["eta_min"])
        distance = f"{extra} min farther" if extra else "About as close as the nearest"
        if option["effective"] > nearest["effective"]:
            text = f"{distance}, but more likely to have {resource_name}"
        else:
            text = f"{distance}, {chance}"
        saved = round(nearest["wait_min"] - option["wait_min"])
        if saved > 0:
            text += f", {saved} min shorter wait"
    if option["free"] == 0:
        text += " (none reported free)"
    return text
