"""Emergency API (task VE-4): log a case, list cases and change a case's status."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db import get_db
from backend.app.models import CAPABILITIES, EMERGENCY_STATUSES, RESOURCES, Emergency
from backend.app.services.case_state import StatusError, change_status

router = APIRouter(prefix="/emergencies", tags=["emergencies"])

Status = Literal[EMERGENCY_STATUSES]


class NewEmergency(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)
    capability: Literal[CAPABILITIES]
    severity: int = Field(ge=1, le=3)
    resource: Literal[RESOURCES]
    notes: str = ""


class StatusChange(BaseModel):
    status: Status


@router.post("", status_code=201)
def log_emergency(body: NewEmergency, db: Session = Depends(get_db)):
    emergency = Emergency(**body.model_dump())
    db.add(emergency)
    db.commit()
    return emergency.to_dict()


@router.get("")
def list_emergencies(status: Status | None = None, db: Session = Depends(get_db)):
    """Newest first. Use ?status=logged to see only one status."""
    query = select(Emergency).order_by(Emergency.id.desc())
    if status:
        query = query.where(Emergency.status == status)
    return [emergency.to_dict() for emergency in db.scalars(query)]


@router.patch("/{emergency_id}/status")
def update_status(emergency_id: int, body: StatusChange, db: Session = Depends(get_db)):
    emergency = db.get(Emergency, emergency_id)
    if emergency is None:
        raise HTTPException(404, "No such emergency")
    try:
        return change_status(db, emergency, body.status).to_dict()
    except StatusError as error:
        raise HTTPException(409, str(error)) from error
