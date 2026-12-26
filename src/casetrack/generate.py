"""Create synthetic permit cases for a fictional office.

Every name, number and date is invented. A fixed seed makes each run identical.
"""
import numpy as np
import pandas as pd

CASE_TYPES = ["Boundary update", "New construction", "Change of use", "Parcel merge"]
OFFICES = ["North Office", "Central Office", "South Office"]
OFFICERS = {
    "North Office": ["Officer N1", "Officer N2", "Officer N3"],
    "Central Office": ["Officer C1", "Officer C2", "Officer C3", "Officer C4"],
    "South Office": ["Officer S1", "Officer S2"],
}
# Activity -> typical (median) duration in days
ACTIVITIES = {"Intake": 2, "Document check": 9, "Technical review": 24,
              "Quality control": 7, "Decision": 0}
NOTES = ["", "Reviewed", "Forwarded to next activity"]
DOCUMENT_NOTES = ["Additional documents received", "ADDITIONAL DOCUMENT RECEIVED",
                  "Additional  documents  received by mail"]


def generate(n_cases=400, seed=42, start="2026-01-05", end="2026-11-30"):
    """Return (cases, steps) with the full history of every case."""
    rng = np.random.default_rng(seed)
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    span = (end - start).days
    cases, steps = [], []

    for i in range(n_cases):
        case_id = f"CASE-2026-{i + 1:04d}"
        opened = start + pd.Timedelta(days=int(rng.integers(0, span + 1)))
        office = str(rng.choice(OFFICES, p=[0.35, 0.40, 0.25]))
        waiting = rng.random() < 0.15          # applicant was asked for documents
        ref = f"NTC-{i + 1:05d}" if waiting else None
        cases.append({
            "case_id": case_id, "opened_on": opened,
            "case_type": str(rng.choice(CASE_TYPES)), "office": office,
            "applicant": f"Applicant {i + 1:04d}",
            "notice_ref": ref, "delivery_ref": ref, "notified_on": pd.NaT,
        })

        # The South Office is slower on purpose, so the analysis has something to find.
        slow = 1.6 if office == "South Office" else 1.0
        day, number = opened, 0
        for activity, median in ACTIVITIES.items():
            number += 1
            steps.append({"case_id": case_id, "step_no": number, "activity": activity,
                          "officer": str(rng.choice(OFFICERS[office])),
                          "entered_on": day, "note": str(rng.choice(NOTES))})
            if activity == "Document check" and waiting:
                cases[-1]["notified_on"] = day + pd.Timedelta(days=3)
                if rng.random() < 0.5:         # half of the applicants answer
                    day += pd.Timedelta(days=int(rng.integers(5, 28)))
                    number += 1
                    steps.append({"case_id": case_id, "step_no": number,
                                  "activity": activity,
                                  "officer": str(rng.choice(OFFICERS[office])),
                                  "entered_on": day,
                                  "note": str(rng.choice(DOCUMENT_NOTES))})
                else:
                    break                      # no answer: the case stops here
            if median:
                days = rng.lognormal(np.log(median * slow), 0.5)
                day += pd.Timedelta(days=max(1, round(days)))

    return pd.DataFrame(cases), pd.DataFrame(steps)


def snapshot(cases, steps, as_of):
    """What the system would have shown on a given day."""
    as_of = pd.Timestamp(as_of)
    seen = cases[cases["opened_on"] <= as_of].copy()
    seen.loc[seen["notified_on"] > as_of, ["notified_on", "notice_ref", "delivery_ref"]] = None
    return seen.reset_index(drop=True), steps[steps["entered_on"] <= as_of].reset_index(drop=True)


def add_errors(cases, steps):
    """Plant known errors to prove that validation catches them."""
    cases, steps = cases.copy(), steps.copy()
    steps.loc[5, "officer"] = None
    steps.loc[20, "entered_on"] = pd.Timestamp("2030-01-01")
    steps = pd.concat([steps, steps.iloc[[40]]], ignore_index=True)
    noticed = cases.index[cases["notice_ref"].notna()]
    cases.loc[noticed[0], "delivery_ref"] = "NTC-99999"
    return cases, steps
