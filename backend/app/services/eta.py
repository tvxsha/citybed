"""Estimate travel time between two geographic coordinates."""

from math import asin, cos, isfinite, radians, sin, sqrt

EARTH_RADIUS_KM = 6371.0
AVERAGE_SPEED_KMH = 30.0


def eta_minutes(from_lat, from_lng, to_lat, to_lng) -> float:
    """Calculate straight-line travel time in minutes using Haversine distance."""

    coordinates = (from_lat, from_lng, to_lat, to_lng)

    if not all(
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and isfinite(value)
        for value in coordinates
    ):
        raise ValueError("Coordinates must be finite numbers")

    if not (-90 <= from_lat <= 90 and -90 <= to_lat <= 90):
        raise ValueError("Latitude must be between -90 and 90")

    if not (-180 <= from_lng <= 180 and -180 <= to_lng <= 180):
        raise ValueError("Longitude must be between -180 and 180")

    lat1, lng1, lat2, lng2 = map(radians, coordinates)

    a = (
        sin((lat2 - lat1) / 2) ** 2
        + cos(lat1) * cos(lat2) * sin((lng2 - lng1) / 2) ** 2
    )

    a = max(0.0, min(1.0, a))

    distance_km = 2 * EARTH_RADIUS_KM * asin(sqrt(a))

    return distance_km / AVERAGE_SPEED_KMH * 60