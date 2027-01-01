"""Notes reader: suggests the emergency type and severity from a dispatcher's notes.

It only suggests. The dispatcher always confirms.
See the results: python -m ml.notes.model   (from the main folder)
"""
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, make_pipeline
from sklearn.preprocessing import FunctionTransformer

DATA_FOLDER = Path(__file__).parent / "data"
# Training notes. TV-10 adds notes.csv
MADE_UP_FILE = DATA_FOLDER / "sample.csv"
KOREA_TRAIN_FILE = DATA_FOLDER / "korea_train.csv"
# Test notes. Never train on these
KOREA_TEST_FILE = DATA_FOLDER / "korea_test.csv"  # a different hospital
MIMIC_FILE = DATA_FOLDER / "mimic_test.csv"
OUR_TEST_FILE = DATA_FOLDER / "our_test.csv"

# Word beginnings. A space at the end means the whole word, so "acid " does not match "acident".
TYPE_WORDS = {
    "neonatal": ("newborn", "new born", "day old", "days old", "week old", "premature", "nicu"),
    "burns": ("burn", "fire ", "acid ", "scald", "blister", "hot oil", "hot water", "hot tea"),
    "stroke": ("stroke", "cva", "slurred", "droop", "numb", "one side", "facial", "paraly"),
    "cardiac": ("chest", "heart", "cardiac", "palpitation", "pulse", "stent", "cpr"),
    "trauma": ("accident", "fell ", "fall", "hit ", "crash", "mvc ", "fracture", "injur", "cut ",
               "bleeding from", "assault", "stab"),
}
SEVERITY_WORDS = {
    1: ("unconscious", "unresponsive", "not responding", "not breathing", "no pulse", "cannot breathe",
        "cant breathe", "arrest", "collapsed", "heavy bleeding", "turning blue"),
    3: ("mild", "small", "minor", "slight", "walking fine", "check up", "feeding well", "ok now"),
}

# Missing a critical case is worse than a false alarm, so this much chance is enough
CRITICAL_CHANCE = 0.3

# "no chest pain" must not count as chest pain. "no pulse" stays, since that is critical.
RULED_OUT = re.compile(
    r"\b(?:no|denies|without) (?:chest pain|head injury|burns?|fracture|numbness|weakness|slurred speech)\b",
    re.IGNORECASE,
)


def remove_ruled_out(text: str) -> str:
    return RULED_OUT.sub(" ", text)


def _words(text: str) -> list[str]:
    return re.sub(r"[^a-z0-9]+", " ", text.lower().replace("'", "")).split()


def _has(text, words) -> bool:
    plain = " ".join(_words(text))
    return any(f" {word}" in f" {plain} " for word in words)


def keyword_guess(text: str) -> tuple[str, int]:
    """The simple baseline: the first type and severity with a matching word."""
    kind = next((name for name, words in TYPE_WORDS.items() if _has(text, words)), "general")
    severity = next((level for level, words in SEVERITY_WORDS.items() if _has(text, words)), 2)
    return kind, severity


def _keyword_columns(texts) -> np.ndarray:
    """1 or 0 for each keyword group, so the model can use the keywords too."""
    groups = [*TYPE_WORDS.values(), *SEVERITY_WORDS.values()]
    return np.array([[float(_has(text, words)) for words in groups] for text in texts])


def _classifier():
    return make_pipeline(
        FeatureUnion(
            [
                ("words", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
                # Parts of words, so spelling mistakes still match
                ("parts", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)),
                ("keywords", FunctionTransformer(_keyword_columns)),
            ],
            # Chosen with cross-validation on the made-up training notes
            transformer_weights={"words": 3, "parts": 3, "keywords": 1.5},
        ),
        LogisticRegression(class_weight="balanced", max_iter=2000),
    )


class NotesReader:
    def __init__(self, notes: pd.DataFrame):
        texts = notes["text"].map(remove_ruled_out)
        self.type_model = _classifier().fit(texts, notes["capability"])
        self.severity_model = _classifier().fit(texts, notes["severity"])
        self.known_words = {word for text in texts for word in _words(text)}

    def read(self, text: str) -> dict:
        text = remove_ruled_out(text)
        types = self.type_model.predict_proba([text])[0]
        severities = self.severity_model.predict_proba([text])[0]  # for levels 1, 2, 3
        severity = 1 if severities[0] >= CRITICAL_CHANCE else int(severities.argmax()) + 1
        return {
            "capability": str(self.type_model.classes_[types.argmax()]),
            "severity": severity,
            # Only as sure as its weaker answer, and less sure about words it has never seen
            "confidence": round(float(min(types.max(), severities[severity - 1]) * self._share_known(text)), 2),
        }

    def _share_known(self, text: str) -> float:
        words = _words(text)
        return sum(word in self.known_words for word in words) / len(words) if words else 0.0


def training_notes() -> pd.DataFrame:
    """Real notes, plus made-up ones for what they lack, such as newborn cases."""
    return pd.concat([pd.read_csv(KOREA_TRAIN_FILE), pd.read_csv(MADE_UP_FILE)], ignore_index=True)


@lru_cache
def load_reader() -> NotesReader:
    """Trains once when first needed. It takes about a second, so there is no model file."""
    return NotesReader(training_notes())


def read_notes(text: str) -> dict:
    """Suggests capability, severity and confidence (0 to 1)."""
    if not text.strip():
        raise ValueError("The notes are empty.")
    return load_reader().read(text)


def _fair(guesses, answers) -> float:
    """Average of the share correct in each group, so rare groups count as much as common ones."""
    return (guesses == answers).groupby(answers).mean().mean()


def scores(notes: pd.DataFrame, guesses) -> dict:
    kinds, severities = (pd.Series(column, index=notes.index) for column in zip(*guesses))
    critical = notes["severity"] == 1
    return {
        "type correct": (kinds == notes["capability"]).mean(),
        "type, fair average": _fair(kinds, notes["capability"]),
        "severity correct": (severities == notes["severity"]).mean(),
        "severity, fair average": _fair(severities, notes["severity"]),
        "critical cases caught": (severities[critical] == 1).mean(),
        "false critical alarms": (severities[~critical] == 1).mean(),
    }


def compare(test: pd.DataFrame) -> pd.DataFrame:
    """Keywords, a model trained only on made-up notes, and our final model."""
    def guesses(reader):
        return [(answer["capability"], answer["severity"]) for answer in map(reader.read, test["text"])]

    return pd.DataFrame({
        "keywords": scores(test, [keyword_guess(text) for text in test["text"]]),
        "made-up only": scores(test, guesses(NotesReader(pd.read_csv(MADE_UP_FILE)))),
        "real + made-up": scores(test, guesses(load_reader())),
    })


if __name__ == "__main__":
    print(f"Trained on {len(training_notes())} notes. All numbers are shares.")
    for name, file in (
        ("real notes from another Korean hospital", KOREA_TEST_FILE),
        ("real notes from a US hospital (MIMIC)", MIMIC_FILE),
        ("made-up test notes", OUR_TEST_FILE),
    ):
        test_notes = pd.read_csv(file)
        print(f"\n{len(test_notes)} {name}:")
        print(compare(test_notes).round(2).to_string())