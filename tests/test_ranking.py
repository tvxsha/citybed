from backend.app.services.ranking import dummy_eta, rank_hospitals

EMERGENCY = {"lat": 12.95, "lng": 79.14, "capability": "cardiac", "resource": "icu_bed"}


def hospital(hid, minutes, icu=3, trust=1.0, capabilities=("cardiac",)):
    """A made-up hospital whose ETA is `minutes` (see fake_eta)."""
    return {
        "id": hid,
        "lat": minutes,
        "lng": 0,
        "capabilities": list(capabilities),
        "resources": {"icu_bed": icu},
        "trust": trust,
    }


def fake_eta(_from_lat, _from_lng, to_lat, _to_lng):
    return to_lat


def rank(*hospitals, **options):
    return rank_hospitals(EMERGENCY, list(hospitals), eta=fake_eta, **options)


def ids(results):
    return [r["hospital_id"] for r in results]


def test_hospitals_without_the_capability_are_removed():
    results = rank(hospital("H01", 1, capabilities=("burns",)), hospital("H02", 20))
    assert ids(results) == ["H02"]


def test_nothing_capable_gives_an_empty_list():
    assert rank(hospital("H01", 1, capabilities=("burns",))) == []


def test_score_follows_the_contract():
    result = rank(hospital("H01", 14, trust=0.9), p_bed=lambda h, r: 0.72)[0]
    assert result["score"] == 29.6  # 14 + 5 + (1 - 0.72 * 0.9) * 30
    assert (result["eta_min"], result["wait_min"], result["p_bed"]) == (14, 5, 0.72)


def test_farther_hospital_with_beds_beats_a_full_nearby_one():
    results = rank(hospital("H01", 5, icu=0), hospital("H02", 9, icu=3))
    assert ids(results) == ["H02", "H01"]
    assert results[0]["reason"] == "4 min farther, but more likely to have an ICU bed"
    assert results[1]["reason"] == "Nearest capable hospital, 0% chance of an ICU bed (none reported free)"


def test_low_trust_pushes_a_hospital_down():
    results = rank(hospital("H01", 10, trust=0.2), hospital("H02", 10, trust=0.9))
    assert ids(results) == ["H02", "H01"]


def test_transfer_penalty_can_be_changed():
    pair = hospital("H01", 5, icu=0), hospital("H02", 9, icu=3)
    assert ids(rank(*pair, transfer_penalty=0)) == ["H01", "H02"]


def test_only_top_n_are_returned_and_ties_go_by_id():
    results = rank(*[hospital(f"H0{n}", 10) for n in (4, 2, 3, 1)])
    assert ids(results) == ["H01", "H02", "H03"]


def test_shorter_wait_is_mentioned():
    waits = {"H01": 20, "H02": 2}
    results = rank(hospital("H01", 5), hospital("H02", 8), wait=lambda h: waits[h["id"]])
    assert results[0]["reason"].endswith("18 min shorter wait")


def test_dummy_eta_uses_distance():
    assert dummy_eta(12.95, 79.14, 12.95, 79.14) == 0
    assert 20 < dummy_eta(12.0, 79.0, 12.1, 79.0) < 25  # about 11 km at 30 km/h
