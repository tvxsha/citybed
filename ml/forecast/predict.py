"""Gives the chance that a bed will be free when the ambulance arrives."""
from datetime import datetime
from functools import lru_cache

import joblib
import pandas as pd

from ml.forecast.dummy_data import RESOURCES
from ml.forecast.train import MAX_MINUTES_AHEAD, MODEL_FILE, make_features, train_and_save


@lru_cache
def load_model():
    """Loads the saved model. The first time, it trains one, which takes a few seconds."""
    if MODEL_FILE.exists():
        return joblib.load(MODEL_FILE)
    return train_and_save()


def predict_p_bed(
    resource: str,
    reported_free: int,
    minutes_since_report: float,
    at_time: datetime,
    minutes_ahead: float,
) -> float:
    """Chance from 0 to 1 that at least one bed is free `minutes_ahead` minutes after `at_time`.

    The model only learned up to 60 minutes ahead, so longer trips are treated as 60.
    """
    if resource not in RESOURCES:
        raise ValueError(f"Unknown resource: {resource}")
    if at_time.tzinfo is None:
        raise ValueError("at_time needs a time zone. Use utc_now().")
    if min(reported_free, minutes_since_report, minutes_ahead) < 0:
        raise ValueError("Beds and minutes can't be negative.")

    features = make_features(
        pd.Series([resource]),
        reported_free,
        minutes_since_report,
        pd.Series([at_time]),
        min(minutes_ahead, MAX_MINUTES_AHEAD),
    )
    return float(load_model().predict_proba(features)[0, 1])