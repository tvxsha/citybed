import pytest

from backend.app.services.eta import eta_minutes


def test_same_location_returns_zero():
    assert eta_minutes(12.95, 79.14, 12.95, 79.14) == 0.0


def test_eta_calculates_travel_time():
    result = eta_minutes(12.0, 79.0, 12.1, 79.0)

    assert 20 < result < 25


def test_eta_is_symmetric():
    time1 = eta_minutes(12.0, 79.0, 12.1, 79.0)
    time2 = eta_minutes(12.1, 79.0, 12.0, 79.0)

    assert time1 == pytest.approx(time2)


def test_invalid_latitude_raises_error():
    with pytest.raises(ValueError):
        eta_minutes(95, 79.0, 12.0, 79.0)


def test_invalid_longitude_raises_error():
    with pytest.raises(ValueError):
        eta_minutes(12.0, 190, 12.1, 79.0)


def test_non_numeric_coordinates_raise_error():
    with pytest.raises(ValueError):
        eta_minutes("invalid", 79.0, 12.0, 79.0)


def test_infinite_coordinates_raise_error():
    with pytest.raises(ValueError):
        eta_minutes(float("inf"), 79.0, 12.0, 79.0)