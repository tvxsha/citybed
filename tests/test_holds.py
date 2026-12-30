from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.db import Base
from backend.app.models import Emergency, Hold, Hospital, utc_now
from backend.app.services.holds import (
    expire_holds,
    free_units,
    hold_bed,
    release_hold,
    use_hold,
)


def add_city(db, icu=1, emergencies=3):
    """Hospitals H01 and H02 with `icu` ICU beds each, and some emergencies."""
    for hid in ("H01", "H02"):
        db.add(Hospital(id=hid, name=hid, lat=12.9, lng=79.1,
                        capabilities=["cardiac"], resources={"icu_bed": icu}))
    for _ in range(emergencies):
        db.add(Emergency(lat=12.9, lng=79.1, capability="cardiac", severity=1, resource="icu_bed"))
    db.commit()


def test_last_bed_can_only_be_held_once(db):
    add_city(db)
    assert hold_bed(db, 1, "H01", "icu_bed").status == "active"
    assert hold_bed(db, 2, "H01", "icu_bed") is None
    assert free_units(db, "H01", "icu_bed") == 0


@pytest.mark.parametrize("attempt", range(10))
def test_two_ambulances_at_once_cannot_take_the_last_bed(tmp_path, attempt):
    engine = create_engine(f"sqlite:///{tmp_path / 'holds.db'}",
                           connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    make_session = sessionmaker(bind=engine)
    with make_session() as db:
        add_city(db)
    together = Barrier(2)

    def ambulance(emergency_id):
        with make_session() as db:
            together.wait()
            return hold_bed(db, emergency_id, "H01", "icu_bed") is not None

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(ambulance, (1, 2))) == [False, True]
    with make_session() as db:
        assert db.query(Hold).count() == 1
    engine.dispose()


def test_an_expired_hold_frees_the_bed(db):
    add_city(db)
    start = utc_now()
    old = hold_bed(db, 1, "H01", "icu_bed", now=start)
    later = start + timedelta(minutes=15)
    assert hold_bed(db, 2, "H01", "icu_bed", now=later) is not None
    assert expire_holds(db, now=later) == 1
    assert old.status == "expired"


def test_an_expired_hold_cannot_be_used(db):
    add_city(db)
    start = utc_now()
    hold = hold_bed(db, 1, "H01", "icu_bed", now=start)
    assert use_hold(db, hold.id, now=start + timedelta(minutes=16)) is False
    assert hold.status == "expired"


def test_release_gives_the_bed_back_only_once(db):
    add_city(db)
    hold = hold_bed(db, 1, "H01", "icu_bed")
    assert release_hold(db, hold.id) is True
    assert release_hold(db, hold.id) is False
    assert free_units(db, "H01", "icu_bed") == 1


def test_asking_twice_returns_the_same_hold(db):
    add_city(db, icu=2)
    first = hold_bed(db, 1, "H01", "icu_bed")
    assert hold_bed(db, 1, "H01", "icu_bed").id == first.id
    assert free_units(db, "H01", "icu_bed") == 1


def test_moving_to_another_hospital_releases_the_old_hold(db):
    add_city(db)
    old = hold_bed(db, 1, "H01", "icu_bed")
    assert hold_bed(db, 1, "H02", "icu_bed") is not None
    assert old.status == "released"


def test_a_full_hospital_keeps_the_old_hold(db):
    add_city(db)
    old = hold_bed(db, 1, "H01", "icu_bed")
    hold_bed(db, 2, "H02", "icu_bed")
    assert hold_bed(db, 1, "H02", "icu_bed") is None
    assert old.status == "active"


def test_unknown_hospital_is_an_error(db):
    add_city(db)
    with pytest.raises(ValueError):
        hold_bed(db, 1, "H99", "icu_bed")
