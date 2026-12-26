"""Compare two days and decide which cases need action."""
import re

import pandas as pd

KEY = ["case_id", "step_no"]
RESPONSE_DAYS = 30


def is_document_note(note):
    """True for any wording of 'additional document(s) received'."""
    text = re.sub(r"\s+", " ", str(note or "")).strip().lower()
    return re.search(r"\badditional documents? received\b", text) is not None


def new_steps(previous, current):
    """Steps present today that were not there in the previous run."""
    merged = current.merge(previous[KEY], on=KEY, how="left", indicator=True)
    fresh = merged[merged["_merge"] == "left_only"].drop(columns="_merge").copy()
    fresh["new_document"] = fresh["note"].map(is_document_note).astype(bool)
    return fresh.reset_index(drop=True)


def cases_to_close(cases, steps, as_of, limit=RESPONSE_DAYS):
    """Notified cases with no documents received after the response period."""
    answered = set(steps.loc[steps["note"].map(is_document_note).astype(bool), "case_id"])
    waiting = cases[cases["notified_on"].notna() & ~cases["case_id"].isin(answered)].copy()
    waiting["days_waiting"] = (pd.Timestamp(as_of) - pd.to_datetime(waiting["notified_on"])).dt.days
    return waiting[waiting["days_waiting"] > limit].reset_index(drop=True)
