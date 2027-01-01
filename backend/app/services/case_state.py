"""Which emergency status changes are allowed (task VE-4). From docs/contract.md."""
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from backend.app.models import Emergency, Hold, utc_now
from backend.app.services.holds import release_hold

ALLOWED = {
    "logged": ("awaiting_er", "cancelled"),
    "awaiting_er": ("accepted", "logged", "cancelled"),  # logged = the ER rejected
    "accepted": ("picked_up", "cancelled"),
    "picked_up": ("arrived",),
    "arrived": ("closed",),
    "closed": (),
    "cancelled": (),
}


class StatusError(Exception):
    """The status change isn't allowed."""


def change_status(db: Session, emergency: Emergency, new_status: str) -> Emergency:
    """Moves the case to `new_status`, or raises StatusError. Commits the session.

    Also sets accepted_at / arrived_at, clears the hospital after a rejection
    and releases the bed hold on a rejection or cancellation.
    """
    old = emergency.status
    if new_status not in ALLOWED[old]:
        raise StatusError(f"Can't change status from {old} to {new_status}")

    values = {"status": new_status}
    if new_status == "accepted":
        values["accepted_at"] = utc_now()
    if new_status == "arrived":
        values["arrived_at"] = utc_now()
    if new_status == "logged":
        values["hospital_id"] = None

    # Only if nobody else changed the status since we read it
    result = db.execute(
        update(Emergency)
        .where(Emergency.id == emergency.id, Emergency.status == old)
        .values(**values)
        .execution_options(synchronize_session=False)
    )
    if result.rowcount != 1:
        db.rollback()
        raise StatusError("The case was changed by someone else. Load it again.")
    db.commit()

    if new_status in ("logged", "cancelled"):
        holds = db.scalars(
            select(Hold.id).where(Hold.emergency_id == emergency.id, Hold.status == "active")
        ).all()
        for hold_id in holds:
            release_hold(db, hold_id)
    db.refresh(emergency)
    return emergency
