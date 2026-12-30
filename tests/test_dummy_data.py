import pandas as pd
import pytest

from ml.forecast.dummy_data import load_busyness, make_history


@pytest.fixture(scope="module")
def history():
    return make_history(hospitals=2, days=14)


def test_busyness_is_a_full_week_and_follows_real_life():
    busyness = load_busyness()
    assert busyness.shape == (7, 24)
    assert busyness.mean() == pytest.approx(1)
    assert busyness[:, 12].mean() > 2 * busyness[:, 4].mean()  # noon is busier than 4 am


def test_has_every_15_minutes_for_every_hospital_and_resource(history):
    assert len(history) == 2 * 3 * 14 * 96
    assert not history.duplicated(["time", "hospital_id", "resource"]).any()


def test_free_beds_are_possible(history):
    assert (history["free"] >= 0).all()
    assert (history["free"] <= history["capacity"]).all()


def test_reports_match_the_truth_when_they_were_made(history):
    fresh = history[history["minutes_since_report"] == 0]
    assert (fresh["reported_free"] == fresh["free"]).all()
    assert (history["minutes_since_report"] > 0).any()


def test_times_are_utc_and_start_at_midnight_in_india(history):
    assert history["time"].iloc[0] == "2026-09-06T18:30:00Z"


def test_same_seed_gives_same_data(history):
    pd.testing.assert_frame_equal(history, make_history(hospitals=2, days=14))