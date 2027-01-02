import pytest

from backend.app.services.trust import trust_score


def test_fresh_hospital_with_no_rejections_or_alerts():
    assert trust_score(0, 0, 0) == 1.0


def test_old_data_reduces_trust():
    assert trust_score(60, 0, 0) == pytest.approx(1 - 60 / 1440)


def test_recent_rejection_reduces_trust():
    assert trust_score(0, 1, 0) == pytest.approx(0.90)


def test_recent_alert_reduces_trust():
    assert trust_score(0, 0, 2) == pytest.approx(0.90)


def test_combined_penalties_reduce_trust():
    assert trust_score(720, 1, 1) == pytest.approx(0.35)


def test_trust_never_goes_below_zero():
    assert trust_score(5000, 10, 10) == 0.0


def test_trust_never_exceeds_one():
    assert trust_score(0, 0, 0) == 1.0


@pytest.mark.parametrize("minutes", [-1, float("inf"), float("nan"), True, "60"])
def test_invalid_minutes_raise_value_error(minutes):
    with pytest.raises(ValueError):
        trust_score(minutes, 0, 0)


@pytest.mark.parametrize("rejections", [-1, 1.5, True, "2"])
def test_invalid_rejections_raise_value_error(rejections):
    with pytest.raises(ValueError):
        trust_score(0, rejections, 0)


@pytest.mark.parametrize("alerts", [-1, 1.5, True, "2"])
def test_invalid_alerts_raise_value_error(alerts):
    with pytest.raises(ValueError):
        trust_score(0, 0, alerts)
