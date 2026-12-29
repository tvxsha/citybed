"""CityBed API. Run from the main folder: uvicorn backend.app.main:app --reload"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app import models  # noqa: F401  (registers the tables)
from backend.app.db import Base, SessionLocal, engine
from backend.app.routers import (
    alerts,
    ambulances,
    auth,
    dashboard,
    dispatch,
    emergencies,
    hospitals,
    notes,
    prepositioning,
    transfers,
)
from backend.app.seed import load_seed


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        load_seed(db)
    yield


app = FastAPI(title="CityBed", lifespan=lifespan)

# Lets the React app (Vite) call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

for area in (
    auth, ambulances, notes,  # Tvisha
    emergencies, dispatch, prepositioning,  # Vedant
    hospitals, alerts, transfers, dashboard,  # Yaswitha
):
    app.include_router(area.router)


@app.get("/health")
def health():
    return {"status": "ok"}