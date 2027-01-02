import pandas as pd
import pytest

from backend.app.services.ranking import dummy_eta, rank_hospitals
from sim.engine import CAPABILITIES, Config, make_city, make_emergencies, simulate

SHORT = Config(hours=12)


def nearest(emergency, hospitals, now):
    capable = [h for h in hospitals if emergency["capability"] in h["capabilities"]]
    best = min(capable, key=lambda h: dummy_eta(emergency["lat"], emergency["lng"], h["lat"], h["lng"]))
    return best["id"]


def citybed(emergency, hospitals, now):
    return rank_hospitals(emergency, hospitals)[0]["hospital_id"]


def test_city_has_every_capability_at_least_twice():
    hospitals, ambulances = make_city(Config())
    assert (len(hospitals), len(ambulances)) == (12, 10)
    for capability in CAPABILITIES:
        assert sum(capability in h["capabilities"] for h in hospitals) >= 2


def test_emergency_rate_is_about_what_was_asked():
    calls = make_emergencies(Config(hours=24 * 7))
    assert 0.85 * 6 < len(calls) / (24 * 7) < 1.15 * 6


def test_same_seed_gives_the_same_run():
    pd.testing.assert_frame_equal(simulate(nearest, SHORT).cases, simulate(nearest, SHORT).cases)


def test_policies_face_the_same_emergencies():
    columns = ["id", "minute", "capability", "severity", "resource"]
    pd.testing.assert_frame_equal(
        simulate(nearest, SHORT).cases[columns], simulate(citybed, SHORT).cases[columns]
    )


def test_every_emergency_gets_a_result():
    cases = simulate(citybed, SHORT).cases
    assert len(cases) == len(make_emergencies(SHORT))
    assert (cases["time_to_treatment_min"].dropna() > 0).all()


def test_reported_data_is_sometimes_wrong():
    history = simulate(nearest, SHORT).history
    assert (history["free"] != history["reported_free"]).any()
    assert history["minutes_since_report"].max() <= 90
    assert {"time", "hospital_id", "resource", "capacity"} <= set(history.columns)


def test_a_full_hospital_causes_a_transfer():
    busy = Config(hours=48, emergencies_per_hour=20)
    cases = simulate(nearest, busy).cases
    moved = cases[cases["transfers"] > 0]
    assert len(moved) > 0
    assert (moved["time_to_treatment_min"].dropna() > busy.transfer_penalty).all()


def test_too_few_ambulances_means_waiting():
    cases = simulate(nearest, Config(hours=12, ambulances=1)).cases
    assert cases["ambulance_wait_min"].max() > 0


def test_an_incapable_hospital_means_a_transfer():
    def wrong_first(emergency, hospitals, now):
        if not emergency["transfers"]:
            for h in hospitals:
                if emergency["capability"] not in h["capabilities"]:
                    return h["id"]
        return nearest(emergency, hospitals, now)

    cases = simulate(wrong_first, SHORT).cases
    assert (cases[cases["capability"] != "general"]["transfers"] > 0).all()


def test_picking_an_unknown_hospital_is_an_error():
    with pytest.raises(ValueError):
        simulate(lambda emergency, hospitals, now: "H99", SHORT)


def test_asking_the_er_first_avoids_transfers():
    busy = Config(hours=48, emergencies_per_hour=20)
    without = simulate(nearest, busy).cases
    checked = simulate(nearest, busy, er_check=True).cases
    assert without["er_rejections"].sum() == 0
    assert checked["er_rejections"].sum() > 0
    assert checked["transfers"].sum() < without["transfers"].sum()
