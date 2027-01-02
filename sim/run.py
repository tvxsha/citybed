"""Runs every policy on the same emergencies and saves the results (task VE-5).

Run from the main folder: python -m sim.run
Options: python -m sim.run --runs 20 --hours 168 --rate 6
"""
import argparse
from pathlib import Path

import pandas as pd

from sim.engine import Config, simulate
from sim.policies import citybed, nearest, nearest_free

RESULTS = Path(__file__).parent / "results"
POLICIES = {  # name: (policy, ask the ER before driving)
    "CityBed with ER check": (citybed, True),
    "CityBed ranking only": (citybed, False),
    "Nearest hospital": (nearest, False),
    "Nearest capable with free bed": (nearest_free, False),
}


def run_all(runs: int, hours: float, rate: float) -> pd.DataFrame:
    """Every case of every policy. Run number n uses seed n, the same for all policies."""
    tables = []
    for seed in range(1, runs + 1):
        config = Config(hours=hours, emergencies_per_hour=rate, seed=seed)
        for name, (policy, er_check) in POLICIES.items():
            cases = simulate(policy, config, er_check=er_check).cases
            tables.append(cases.assign(run=seed, policy=name))
    return pd.concat(tables, ignore_index=True)


def summarise(cases: pd.DataFrame) -> pd.DataFrame:
    """One row per policy. Times are minutes from the call to reaching a free bed.

    Patients who never got a bed have no time, so they are counted separately, and
    "same patients" averages only the cases that every policy managed to treat.
    """
    times = cases.pivot_table(
        index=["run", "id"], columns="policy", values="time_to_treatment_min", dropna=False
    ).dropna()
    rows = {}
    for name in cases["policy"].unique():
        group = cases[cases["policy"] == name]
        time = group["time_to_treatment_min"]
        rows[name] = {
            "cases": len(group),
            "untreated": int(time.isna().sum()),
            "untreated %": 100 * time.isna().mean(),
            "mean min": time.mean(),
            "90th percentile min": time.quantile(0.9),
            "critical mean min": time[group["severity"] == 1].mean(),
            "same patients mean min": times[name].mean(),
            "transferred %": 100 * (group["transfers"] > 0).mean(),
        }
    return pd.DataFrame.from_dict(rows, orient="index")


def main():
    parser = argparse.ArgumentParser(description="Compare the dispatch policies")
    parser.add_argument("--runs", type=int, default=10)
    parser.add_argument("--hours", type=float, default=168)
    parser.add_argument("--rate", type=float, default=6, help="emergencies per hour")
    options = parser.parse_args()

    cases = run_all(options.runs, options.hours, options.rate)
    summary = summarise(cases)
    RESULTS.mkdir(exist_ok=True)
    cases.to_csv(RESULTS / "cases.csv", index=False)
    summary.to_csv(RESULTS / "summary.csv", index_label="policy")
    print(summary.round(1).T.to_string())
    print(f"\nSaved to {RESULTS}")


if __name__ == "__main__":
    main()
