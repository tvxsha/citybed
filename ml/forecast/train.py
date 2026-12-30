"""Trains the bed forecast: the chance that at least one bed is free soon.

Run from the main folder: python -m ml.forecast.train
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

from ml.forecast.dummy_data import INDIA, STEP_MINUTES, make_history

MODEL_FILE = Path(__file__).parent / "data" / "bed_forecast.joblib"
MAX_MINUTES_AHEAD = 60
FEATURES = [
    "is_general", "is_icu", "reported_free", "minutes_since_report",
    "minutes_ahead", "hour", "weekday",
]


def make_features(resource, reported_free, minutes_since_report, time, minutes_ahead) -> pd.DataFrame:
    """The model's inputs. Training and predicting both use this, so they always match.

    There is no hospital ID, so the model also works for hospitals it has never seen.
    """
    local_time = pd.to_datetime(time, utc=True).dt.tz_convert(INDIA)
    return pd.DataFrame({
        "is_general": resource.eq("general_bed").astype(int),
        "is_icu": resource.eq("icu_bed").astype(int),
        "reported_free": reported_free,
        "minutes_since_report": minutes_since_report,
        "minutes_ahead": minutes_ahead,
        "hour": local_time.dt.hour + local_time.dt.minute / 60,
        "weekday": local_time.dt.day_of_week,
    })[FEATURES]


def make_rows(history: pd.DataFrame):
    """Pairs what we know now with whether a bed was really free 0 to 60 minutes later."""
    beds = history.groupby(["hospital_id", "resource"])["free"]
    features, answers = [], []
    for steps in range(MAX_MINUTES_AHEAD // STEP_MINUTES + 1):
        later = beds.shift(-steps)
        now = history[later.notna()]
        features.append(make_features(
            now["resource"], now["reported_free"], now["minutes_since_report"],
            now["time"], steps * STEP_MINUTES,
        ))
        answers.append(later.dropna().gt(0).astype(int))
    return pd.concat(features, ignore_index=True), pd.concat(answers, ignore_index=True)


def fit(history: pd.DataFrame, max_rows=300_000) -> HistGradientBoostingClassifier:
    features, answers = make_rows(history)
    if len(features) > max_rows:
        features = features.sample(max_rows, random_state=0)
        answers = answers[features.index]
    # More reported free beds must never lower the chance
    rules = [1 if name == "reported_free" else 0 for name in FEATURES]
    model = HistGradientBoostingClassifier(
        max_iter=150, learning_rate=0.08, min_samples_leaf=500, monotonic_cst=rules, random_state=0
    )
    return model.fit(features, answers)


def brier(chance, answers) -> float:
    """Average squared error of a chance. 0 is perfect, lower is better."""
    return float(np.mean((np.asarray(chance) - np.asarray(answers)) ** 2))


def evaluate(model, train_history, test_history) -> pd.DataFrame:
    """Compares the model with two simple guesses, 15 to 60 minutes ahead."""
    train_features, train_answers = make_rows(train_history)
    usual = train_answers.groupby(train_features["reported_free"] > 0).mean()

    features, answers = make_rows(test_history)
    ahead = features["minutes_ahead"] > 0
    features, answers = features[ahead], answers[ahead]
    said_free = features["reported_free"] > 0
    guesses = {
        "last report stays the same": said_free.astype(float),
        "usual rate for that report": said_free.map(usual),
        "our model": model.predict_proba(features)[:, 1],
    }

    old = features["minutes_since_report"] > 120
    groups = {
        "all": np.ones(len(features), dtype=bool),
        "general_bed": features["is_general"] == 1,
        "icu_bed": features["is_icu"] == 1,
        "ventilator": (features["is_general"] == 0) & (features["is_icu"] == 0),
        "report over 2h old": old,
    }
    return pd.DataFrame({
        name: {group: brier(np.asarray(guess)[rows], answers[rows]) for group, rows in groups.items()}
        for name, guess in guesses.items()
    })


def train_and_save() -> HistGradientBoostingClassifier:
    model = fit(make_history())
    joblib.dump(model, MODEL_FILE)
    return model


if __name__ == "__main__":
    print("Training...")
    trained = train_and_save()
    print(f"Saved to {MODEL_FILE}")
    print("\nError on 12 new hospitals the model has never seen (lower is better):")
    print(evaluate(trained, make_history(), make_history(seed=7)).round(3).to_string())