import pytest
from sqlalchemy import update

from backend.app.models import EMERGENCY_STATUSES, Emergency, Hospital
from backend.app.services.case_state import ALLOWED, StatusError, change_status
from backend.app.services.holds import hold_bed

CASE = {"lat": 12.95, "lng": 79.14, "capability": "cardiac", "severity": 1, "resource": "icu_bed"}


def log(client, **changes):
    return client.post("/emergencies", json={**CASE, **changes})


def move(client, case_id, *statuses):
    for status in statuses:
        response = client.patch(f"/emergencies/{case_id}/status", json={"status": status})
    return response


def add_hospital(db):
    db.add(Hospital(id="H01", name="H01", lat=12.9, lng=79.1,
                    capabilities=["cardiac"], resources={"icu_bed": 1}))
    db.commit()


def test_a_new_case_is_logged(client):
    response = log(client, notes="chest pain")
    assert response.status_code == 201
    assert response.json()["status"] == "logged"
    assert response.json()["notes"] == "chest pain"


@pytest.mark.parametrize("bad", [
    {"capability": "dentist"}, {"resource": "sofa"}, {"severity": 4}, {"lat": 100},
])
def test_bad_values_are_refused(client, bad):
    assert log(client, **bad).status_code == 422


def test_listing_is_newest_first_and_can_filter(client):
    log(client)
    log(client)
    move(client, 1, "cancelled")
    assert [c["id"] for c in client.get("/emergencies").json()] == [2, 1]
    assert [c["id"] for c in client.get("/emergencies?status=logged").json()] == [2]


def test_normal_path_records_the_times(client):
    log(client)
    case = move(client, 1, "awaiting_er", "accepted", "picked_up", "arrived", "closed").json()
    assert case["status"] == "closed"
    assert case["accepted_at"] and case["arrived_at"]


@pytest.mark.parametrize("old", EMERGENCY_STATUSES)
@pytest.mark.parametrize("new", EMERGENCY_STATUSES)
def test_only_contract_changes_are_allowed(db, old, new):
    case = Emergency(**CASE, status=old)
    db.add(case)
    db.commit()
    if new in ALLOWED[old]:
        assert change_status(db, case, new).status == new
    else:
        with pytest.raises(StatusError):
            change_status(db, case, new)


def test_refused_change_and_unknown_case(client):
    log(client)
    assert move(client, 1, "arrived").status_code == 409
    assert move(client, 99, "cancelled").status_code == 404


@pytest.mark.parametrize("end", ["logged", "cancelled"])
def test_rejection_and_cancel_release_the_bed(client, db, end):
    add_hospital(db)
    log(client)
    move(client, 1, "awaiting_er")
    db.get(Emergency, 1).hospital_id = "H01"
    db.commit()
    hold = hold_bed(db, 1, "H01", "icu_bed")
    case = move(client, 1, end).json()
    db.refresh(hold)
    assert hold.status == "released"
    if end == "logged":
        assert case["hospital_id"] is None


def test_a_stale_copy_cannot_overwrite_a_newer_status(db):
    case = Emergency(**CASE)
    db.add(case)
    db.commit()
    assert case.status == "logged"
    db.execute(update(Emergency).values(status="cancelled")
               .execution_options(synchronize_session=False))
    with pytest.raises(StatusError):
        change_status(db, case, "awaiting_er")
