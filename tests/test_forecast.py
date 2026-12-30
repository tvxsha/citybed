from datetime import datetime, timezone

import pytest

from ml.forecast import predict
from ml.forecast.dummy_data import make_history
from ml.forecast.train import evaluate, fit

NOON = datetime(2026, 12, 30, 6, 30, tzinfo=timezone.utc)  # 12:00 in India


@pytest.fixture(scope="module")
def train_history():
    return make_history(hospitals=6, days=42)


@pytest.fixture(scope="module")
def model(train_history):
    return fit(train_history, max_rows=100_000)


@pytest.fixture
def chance(model, monkeypatch):
    """predict_p_bed with the small test model instead of the saved one."""
    monkeypatch.setattr(predict, "load_model", lambda: model)

    def ask(**changes):
        values = {
            "resource": "icu_bed", "reported_free": 2, "minutes_since_report": 10,
            "at_time": NOON, "minutes_ahead": 20,
        }
        return predict.predict_p_bed(**{**values, **changes})

    return ask


def test_beats_both_simple_guesses_on_new_hospitals(model, train_history):
    errors = evaluate(model, train_history, make_history(hospitals=6, days=28, seed=7)).loc["all"]
    assert errors["our model"] < errors["last report stays the same"]
    assert errors["our model"] < errors["usual rate for that report"]


def test_answer_is_a_chance(chance):
    assert 0 <= chance() <= 1


def test_more_free_beds_never_lowers_the_chance(chance):
    chances = [chance(reported_free=beds) for beds in range(8)]
    assert chances == sorted(chances)


def test_old_reports_are_trusted_less(chance):
    # "1 free" is less certain after 5 hours, and so is "0 free"
    assert chance(reported_free=1, minutes_since_report=300) < chance(reported_free=1, minutes_since_report=0)
    assert chance(reported_free=0, minutes_since_report=300) > chance(reported_free=0, minutes_since_report=0)


def test_long_trips_count_as_60_minutes(chance):
    assert chance(minutes_ahead=90) == chance(minutes_ahead=60)


@pytest.mark.parametrize("bad", [
    {"resource": "sofa"},
    {"reported_free": -1},
    {"at_time": datetime(2026, 12, 30, 12, 0)},
])
def test_bad_input_is_rejected(chance, bad):
    with pytest.raises(ValueError):
        chance(**bad)