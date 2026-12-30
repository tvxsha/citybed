"""Bed holds that expire (task VE-2).

free units = the hospital's reported count - holds that are still running

hold_bed locks the hospital's row before counting, so two ambulances can't
take the same last bed. The functions that change data commit the session.
"""
from datetime import datetime, timedelta

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from backend.app.models import RESOURCES, Hold, Hospital, utc_now

HOLD_MINUTES = 15  # our assumption


def free_units(db: Session, hospital_id: str, resource: str, now: datetime | None = None) -> int:
    """Units that can still be held. Never below 0."""
    if resource not in RESOURCES:
        raise ValueError(f"Unknown resource: {resource}")
    hospital = db.get(Hospital, hospital_id, populate_existing=True)
    if hospital is None:
        raise ValueError(f"Unknown hospital: {hospital_id}")
    held = db.scalar(
        select(func.count(Hold.id)).where(
            Hold.hospital_id == hospital_id,
            Hold.resource == resource,
            Hold.status == "active",
            Hold.expires_at > (now or utc_now()),
        )
    )
    return max(hospital.resources.get(resource, 0) - held, 0)


def hold_bed(
    db: Session,
    emergency_id: int,
    hospital_id: str,
    resource: str,
    minutes: float = HOLD_MINUTES,
    now: datetime | None = None,
) -> Hold | None:
    """Holds one unit for an emergency, or returns None if none is free.

    An emergency has at most one running hold: asking again for the same bed
    returns it, and holding somewhere else releases the old one.
    """
    try:
        # A write that changes nothing. It makes other holds wait until we commit.
        db.execute(update(Hospital).where(Hospital.id == hospital_id).values(trust=Hospital.trust))
        now = now or utc_now()
        running = db.scalars(
            select(Hold).where(
                Hold.emergency_id == emergency_id,
                Hold.status == "active",
                Hold.expires_at > now,
            )
        ).all()
        for hold in running:
            if (hold.hospital_id, hold.resource) == (hospital_id, resource):
                db.commit()
                return hold
        if free_units(db, hospital_id, resource, now) == 0:
            db.rollback()
            return None
        for hold in running:
            hold.status = "released"
        new = Hold(
            emergency_id=emergency_id,
            hospital_id=hospital_id,
            resource=resource,
            expires_at=now + timedelta(minutes=minutes),
        )
        db.add(new)
        db.commit()
        return new
    except Exception:
        db.rollback()
        raise


def release_hold(db: Session, hold_id: int) -> bool:
    """Gives the unit back, for a rejection or a cancelled case."""
    return _finish(db, hold_id, "released", utc_now())


def use_hold(db: Session, hold_id: int, now: datetime | None = None) -> bool:
    """The patient took the unit. False if the hold already ended.

    The hospital's count is not changed here: the hospital reports its own beds.
    """
    return _finish(db, hold_id, "used", now or utc_now())


def expire_holds(db: Session, now: datetime | None = None) -> int:
    """Marks old holds as expired and returns how many."""
    result = db.execute(
        update(Hold)
        .where(Hold.status == "active", Hold.expires_at <= (now or utc_now()))
        .values(status="expired")
        .execution_options(synchronize_session=False)
    )
    db.commit()
    return result.rowcount


def _finish(db: Session, hold_id: int, status: str, now: datetime) -> bool:
    expire_holds(db, now)
    result = db.execute(
        update(Hold)
        .where(Hold.id == hold_id, Hold.status == "active")
        .values(status=status)
        .execution_options(synchronize_session=False)
    )
    db.commit()
    return result.rowcount == 1
