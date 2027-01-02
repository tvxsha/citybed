"""Calculate hospital trust from data freshness and recent activity."""

from math import isfinite

MINUTES_PER_DAY = 1440.0
REJECTION_PENALTY = 0.10
ALERT_PENALTY = 0.05


def trust_score(minutes_since_update, recent_rejections, recent_alerts) -> float:
    """Return a hospital trust score between 0 and 1."""

    if (
        isinstance(minutes_since_update, bool)
        or not isinstance(minutes_since_update, (int, float))
        or not isfinite(minutes_since_update)
        or minutes_since_update < 0
    ):
        raise ValueError("minutes_since_update must be a non-negative finite number")

    if (
        isinstance(recent_rejections, bool)
        or not isinstance(recent_rejections, int)
        or recent_rejections < 0
    ):
        raise ValueError("recent_rejections must be a non-negative integer")

    if (
        isinstance(recent_alerts, bool)
        or not isinstance(recent_alerts, int)
        or recent_alerts < 0
    ):
        raise ValueError("recent_alerts must be a non-negative integer")

    score = (
        1.0
        - minutes_since_update / MINUTES_PER_DAY
        - REJECTION_PENALTY * recent_rejections
        - ALERT_PENALTY * recent_alerts
    )

    return max(0.0, min(1.0, score))
