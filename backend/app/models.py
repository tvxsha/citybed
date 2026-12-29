"""Database tables. Names and values come from docs/contract.md."""
from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, Enum, ForeignKey
from sqlalchemy.ext.mutable import MutableDict, MutableList
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import TypeDecorator

from backend.app.db import Base

CAPABILITIES = ("cardiac", "stroke", "trauma", "neonatal", "burns", "general")
SEVERITIES = (1, 2, 3)
RESOURCES = ("general_bed", "icu_bed", "ventilator")
ROLES = ("dispatcher", "hospital", "ambulance", "health_dept")

EMERGENCY_STATUSES = (
    "logged", "awaiting_er", "accepted", "picked_up", "arrived", "closed", "cancelled",
)
AMBULANCE_STATUSES = ("idle", "busy")
HOLD_STATUSES = ("active", "used", "released", "expired")
ALERT_STATUSES = ("pending", "accepted", "rejected")
TRANSFER_STATUSES = ("requested", "accepted", "rejected", "completed")


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def choice(values):
    """A text column that only accepts the given values."""
    return Enum(*values, native_enum=False, validate_strings=True)


class UTCDateTime(TypeDecorator):
    """SQLite forgets time zones, so save as UTC and add UTC back when reading."""

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("Time needs a time zone. Use utc_now().")
        return value.astimezone(timezone.utc).replace(tzinfo=None)

    def process_result_value(self, value, dialect):
        return None if value is None else value.replace(tzinfo=timezone.utc)


class ToDict:
    def to_dict(self) -> dict:
        """The row as JSON-ready data. Return this from your API."""
        row = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            if isinstance(value, datetime):
                value = value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            row[column.name] = value
        return row


class Hospital(ToDict, Base):
    __tablename__ = "hospitals"

    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str]
    lat: Mapped[float]
    lng: Mapped[float]
    capabilities: Mapped[list] = mapped_column(MutableList.as_mutable(JSON))
    resources: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSON))
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utc_now)
    trust: Mapped[float] = mapped_column(default=1.0)


class Ambulance(ToDict, Base):
    __tablename__ = "ambulances"

    id: Mapped[str] = mapped_column(primary_key=True)
    lat: Mapped[float]
    lng: Mapped[float]
    status: Mapped[str] = mapped_column(choice(AMBULANCE_STATUSES), default="idle")


class Emergency(ToDict, Base):
    __tablename__ = "emergencies"

    id: Mapped[int] = mapped_column(primary_key=True)
    lat: Mapped[float]
    lng: Mapped[float]
    capability: Mapped[str] = mapped_column(choice(CAPABILITIES))
    severity: Mapped[int]
    resource: Mapped[str] = mapped_column(choice(RESOURCES))
    notes: Mapped[str] = mapped_column(default="")
    status: Mapped[str] = mapped_column(choice(EMERGENCY_STATUSES), default="logged")
    hospital_id: Mapped[str | None] = mapped_column(ForeignKey("hospitals.id"))
    ambulance_id: Mapped[str | None] = mapped_column(ForeignKey("ambulances.id"))
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utc_now)
    accepted_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    arrived_at: Mapped[datetime | None] = mapped_column(UTCDateTime)


class Hold(ToDict, Base):
    __tablename__ = "holds"

    id: Mapped[int] = mapped_column(primary_key=True)
    emergency_id: Mapped[int] = mapped_column(ForeignKey("emergencies.id"))
    hospital_id: Mapped[str] = mapped_column(ForeignKey("hospitals.id"))
    resource: Mapped[str] = mapped_column(choice(RESOURCES))
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime)
    status: Mapped[str] = mapped_column(choice(HOLD_STATUSES), default="active")


class Alert(ToDict, Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(primary_key=True)
    emergency_id: Mapped[int] = mapped_column(ForeignKey("emergencies.id"))
    hospital_id: Mapped[str] = mapped_column(ForeignKey("hospitals.id"))
    eta_min: Mapped[float]
    status: Mapped[str] = mapped_column(choice(ALERT_STATUSES), default="pending")
    reject_reason: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utc_now)
    replied_at: Mapped[datetime | None] = mapped_column(UTCDateTime)


class Transfer(ToDict, Base):
    __tablename__ = "transfers"

    id: Mapped[int] = mapped_column(primary_key=True)
    from_hospital_id: Mapped[str] = mapped_column(ForeignKey("hospitals.id"))
    to_hospital_id: Mapped[str] = mapped_column(ForeignKey("hospitals.id"))
    capability: Mapped[str] = mapped_column(choice(CAPABILITIES))
    resource: Mapped[str] = mapped_column(choice(RESOURCES))
    status: Mapped[str] = mapped_column(choice(TRANSFER_STATUSES), default="requested")


class Override(ToDict, Base):
    __tablename__ = "overrides"

    id: Mapped[int] = mapped_column(primary_key=True)
    emergency_id: Mapped[int] = mapped_column(ForeignKey("emergencies.id"))
    suggested_hospital_id: Mapped[str] = mapped_column(ForeignKey("hospitals.id"))
    chosen_hospital_id: Mapped[str] = mapped_column(ForeignKey("hospitals.id"))
    reason: Mapped[str]