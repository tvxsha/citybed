"""Turns the Korean emergency department study into training and test notes.

Run once from the main folder: python -m ml.notes.prepare_korea
The study has no emergency type, so we work it out from the final diagnosis.
"""
import re

import pandas as pd

from ml.notes.model import DATA_FOLDER, KOREA_TEST_FILE, KOREA_TRAIN_FILE

RAW_FILE = DATA_FOLDER / "korea_raw.xlsx"

# The first match wins. Anything else is "general".
DIAGNOSIS_WORDS = {
    "burns": r"\bburn",
    "trauma": r"(?<!non)traumatic|fracture|lacerat|open wound|injur|trauma\b|contusion|abrasion|dislocat"
              r"|sprain|strain|concussion|amputat",
    "stroke": r"cerebral infarct|cerebrovasc|stroke|transient ischemi|intracerebral|intracranial h"
              r"|subarachnoid|dysarthria",
    "cardiac": r"angina|myocard|coronary|cardiac|heart|atrial|tachycardia|bradycardia|palpitation"
               r"|ischaemic chest|arrhythm|pericard",
}


def type_from_diagnosis(diagnosis: str) -> str:
    return next(
        (kind for kind, words in DIAGNOSIS_WORDS.items() if re.search(words, diagnosis.lower())), "general"
    )


def prepare(raw: pd.DataFrame) -> pd.DataFrame:
    raw = raw.rename(columns=str.strip)
    complaint, diagnosis = raw["Chief_complain"].astype(str).str.strip(), raw["Diagnosis in ED"]
    english = complaint.str.fullmatch(r"[\x20-\x7e]+")
    # We have no type for mental health cases, so leave them out
    mental_health = (complaint + " " + diagnosis.astype(str)).str.contains("suicid|self.?harm|psych", case=False)
    keep = english & diagnosis.notna() & ~mental_health
    return pd.DataFrame({
        "text": complaint[keep],
        "capability": diagnosis[keep].map(type_from_diagnosis),
        "severity": raw["KTAS_expert"][keep].clip(upper=3),  # 1, 2, and 3 to 5 become 3
        "hospital": raw["Group"][keep],
    })


if __name__ == "__main__":
    notes = prepare(pd.read_excel(RAW_FILE))
    for hospital, file in ((1, KOREA_TRAIN_FILE), (2, KOREA_TEST_FILE)):
        part = notes[notes["hospital"] == hospital].drop(columns="hospital")
        part.to_csv(file, index=False, lineterminator="\n")
        print(f"Saved {len(part)} notes to {file.name}")