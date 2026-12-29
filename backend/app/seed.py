"""Fills an empty database with the made-up city from data/seed/ (task YA-1)."""
import json
from datetime import datetime
from pathlib import Path

from sqlalchemy.orm import Session

from backend.app.db import ROOT
from backend.app.models import Ambulance, Hospital

SEED_FOLDER = ROOT / "data" / "seed"


def load_seed(db: Session, folder: Path = SEED_FOLDER) -> None:
    """Skips a table that already has rows, or whose file does not exist yet."""
    for model, filename in ((Hospital, "hospitals.json"), (Ambulance, "ambulances.json")):
        path = folder / filename
        if not path.exists() or db.query(model).first():
            continue
        for row in json.loads(path.read_text(encoding="utf-8")):
            if "updated_at" in row:
                row["updated_at"] = datetime.fromisoformat(row["updated_at"].replace("Z", "+00:00"))
            db.add(model(**row))
    db.commit()