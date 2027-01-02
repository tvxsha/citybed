"""The ways of choosing a hospital that VE-5 compares.

Each is policy(emergency, hospitals, now) -> hospital_id, using only reported data.
"""
from backend.app.services.ranking import dummy_eta, rank_hospitals


def _closest(emergency, hospitals) -> str:
    return min(
        hospitals,
        key=lambda h: (dummy_eta(emergency["lat"], emergency["lng"], h["lat"], h["lng"]), h["id"]),
    )["id"]


def _capable(emergency, hospitals) -> list:
    return [h for h in hospitals if emergency["capability"] in h["capabilities"]]


def citybed(emergency, hospitals, now) -> str:
    """The top hospital from our ranking (VE-1)."""
    return rank_hospitals(emergency, hospitals, top_n=1)[0]["hospital_id"]


def nearest(emergency, hospitals, now) -> str:
    """The closest hospital, whatever it can treat.

    A transfer goes to the closest capable one, because the first hospital's
    doctors would know where to send the patient.
    """
    if emergency["transfers"]:
        return _closest(emergency, _capable(emergency, hospitals))
    return _closest(emergency, hospitals)


def nearest_free(emergency, hospitals, now) -> str:
    """The closest capable hospital that reported a free bed, else the closest capable one."""
    capable = _capable(emergency, hospitals)
    free = [h for h in capable if h["resources"].get(emergency["resource"], 0) > 0]
    return _closest(emergency, free or capable)
