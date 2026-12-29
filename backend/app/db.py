"""Database connection. SQLite stores everything in citybed.db in the main folder."""
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

ROOT = Path(__file__).resolve().parents[2]
DATABASE_URL = f"sqlite:///{(ROOT / 'citybed.db').as_posix()}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)


@event.listens_for(Engine, "connect")
def turn_on_foreign_keys(connection, _record):
    """SQLite ignores foreign keys unless we ask for them."""
    connection.execute("PRAGMA foreign_keys=ON")


class Base(DeclarativeBase):
    pass


def get_db():
    """Gives each request its own database session. Use with Depends(get_db)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()