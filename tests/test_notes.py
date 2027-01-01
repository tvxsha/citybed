import pandas as pd
import pytest

from backend.app.models import CAPABILITIES, SEVERITIES
from ml.notes.model import (
    KOREA_TEST_FILE,
    KOREA_TRAIN_FILE,
    MADE_UP_FILE,
    MIMIC_FILE,
    OUR_TEST_FILE,
    compare,
    keyword_guess,
    read_notes,
    training_notes,
)
from ml.notes.prepare_korea import type_from_diagnosis


@pytest.mark.parametrize("file", [KOREA_TRAIN_FILE, KOREA_TEST_FILE, MADE_UP_FILE, MIMIC_FILE, OUR_TEST_FILE])
def test_labels_match_the_contract(file):
    notes = pd.read_csv(file)
    assert set(notes["capability"]) <= set(CAPABILITIES)
    assert set(notes["severity"]) <= set(SEVERITIES)
    assert not notes.isna().any().any()


def test_training_covers_every_type_and_severity():
    assert training_notes().groupby(["capability", "severity"]).ngroups == 18


def test_our_test_notes_are_not_in_training():
    assert not set(training_notes()["text"].str.lower()) & set(pd.read_csv(OUR_TEST_FILE)["text"].str.lower())


@pytest.mark.parametrize("diagnosis, kind", [
    ("Burn of hand", "burns"),
    ("Traumatic subdural hemorrhage", "trauma"),
    ("Intracranial haemorrhage (nontraumatic), unspecified", "stroke"),
    ("Unstable angina", "cardiac"),
    ("Acute gastritis", "general"),
])
def test_type_comes_from_the_diagnosis(diagnosis, kind):
    assert type_from_diagnosis(diagnosis) == kind


def test_answer_has_the_contract_fields():
    answer = read_notes("bike accident, leg broken, awake")
    assert set(answer) == {"capability", "severity", "confidence"}
    assert 0 <= answer["confidence"] <= 1


@pytest.mark.parametrize("text, kind", [
    ("crushing chest pain and sweating", "cardiac"),
    ("face drooping, slurred speech", "stroke"),
    ("bike accident, leg broken", "trauma"),
    ("newborn not feeding", "neonatal"),
    ("hot oil burn on arm", "burns"),
    ("abdominal pain and vomiting", "general"),
])
def test_clear_notes_get_the_right_type(text, kind):
    assert read_notes(text)["capability"] == kind


def test_no_pulse_is_critical():
    assert read_notes("man on floor, no pulse")["severity"] == 1


def test_unknown_words_give_low_confidence():
    assert read_notes("hello")["confidence"] < 0.3


def test_short_keywords_need_the_whole_word():
    assert keyword_guess("car acident")[0] != "burns"  # starts with "acid"


def test_ruled_out_symptoms_are_ignored():
    assert read_notes("no chest pain, fever and cough") == read_notes("fever and cough")


def test_empty_notes_are_refused():
    with pytest.raises(ValueError):
        read_notes("   ")


def test_beats_keywords_and_made_up_training_at_another_real_hospital():
    result = compare(pd.read_csv(KOREA_TEST_FILE))
    for score in ("type correct", "severity correct", "severity, fair average", "critical cases caught"):
        ours = result.loc[score, "real + made-up"]
        assert ours > result.loc[score, "keywords"]
        assert ours > result.loc[score, "made-up only"]