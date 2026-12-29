import json

import pytest
from sqlalchemy.exc import IntegrityError, StatementError

from backend.app.models import Alert, Ambulance, Emergency, Hospital
from backend.app.seed import load_seed

HOSPITAL = {
    "id": "H01",
    "name": "Demo Hospital 1",
    "lat": 12.92,
    "lng": 79.13,
    "capabilities": ["cardiac", "general"],
    "resources": {"general_bed": 20, "icu_bed": 3, "ventilator": 2},
    "updated_at": "2026-12-24T07:30:00Z",
    "trust": 0.9,
}


def make_emergency(**changes):
    values = {"lat": 12.95, "lng": 79.14, "capability": "cardiac", "severity": 1, "resource": "icu_bed"}
    return Emergency(**{**values, **changes})


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_seed_matches_contract_and_loads_once(db, tmp_path):
    (tmp_path / "hospitals.json").write_text(json.dumps([HOSPITAL]))
    (tmp_path / "ambulances.json").write_text(json.dumps([{"id": "A01", "lat": 12.9, "lng": 79.1}]))
    load_seed(db, tmp_path)
    load_seed(db, tmp_path)
    assert [h.to_dict() for h in db.query(Hospital)] == [HOSPITAL]
    assert db.query(Ambulance).one().status == "idle"


def test_seed_without_files_does_nothing(db, tmp_path):
    load_seed(db, tmp_path)
    assert db.query(Hospital).count() == 0


def test_new_emergency_defaults(db):
    db.add(make_emergency())
    db.commit()
    row = db.query(Emergency).one().to_dict()
    assert row["status"] == "logged"
    assert row["hospital_id"] is None
    assert row["created_at"].endswith("Z")


def test_changing_one_bed_count_is_saved(db, tmp_path):
    (tmp_path / "hospitals.json").write_text(json.dumps([HOSPITAL]))
    load_seed(db, tmp_path)
    hospital = db.get(Hospital, "H01")
    hospital.resources["icu_bed"] = 1
    db.commit()
    db.expire_all()
    assert db.get(Hospital, "H01").resources["icu_bed"] == 1


def test_unknown_capability_is_rejected(db):
    db.add(make_emergency(capability="dentist"))
    with pytest.raises(StatementError):
        db.commit()


def test_alert_needs_a_real_hospital(db):
    emergency = make_emergency()
    db.add(emergency)
    db.commit()
    db.add(Alert(emergency_id=emergency.id, hospital_id="H99", eta_min=5))
    with pytest.raises(IntegrityError):
        db.commit()