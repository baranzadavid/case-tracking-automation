"""Data-quality rules. Nothing is fixed silently: every problem is reported."""
import pandas as pd


def validate(cases, steps, as_of):
    """Return one row per problem: case_id, rule, detail."""
    as_of = pd.Timestamp(as_of)
    found = []

    def report(rows, rule, detail):
        found.extend({"case_id": c, "rule": rule, "detail": detail} for c in rows["case_id"])

    report(cases[cases["case_id"].duplicated()], "DUPLICATE_CASE", "Case appears twice")
    report(steps[steps.duplicated(["case_id", "step_no"])], "DUPLICATE_STEP",
           "Same step number twice")
    report(steps[steps["officer"].isna()], "MISSING_OFFICER", "Step has no officer")
    report(steps[steps["entered_on"] > as_of], "FUTURE_DATE", "Step dated after the run")
    report(steps[~steps["case_id"].isin(cases["case_id"])], "ORPHAN_STEP", "Unknown case")

    opened = steps["case_id"].map(cases.drop_duplicates("case_id").set_index("case_id")["opened_on"])
    report(steps[steps["entered_on"] < opened], "STEP_BEFORE_OPENING", "Step precedes opening")

    noticed = cases[cases["notice_ref"].notna()]
    report(noticed[noticed["notice_ref"] != noticed["delivery_ref"]], "REFERENCE_MISMATCH",
           "Notice and delivery references differ")
    return pd.DataFrame(found, columns=["case_id", "rule", "detail"])


def split_valid(cases, steps, issues):
    """Hold back every case that has at least one problem."""
    bad = set(issues["case_id"])
    return cases[~cases["case_id"].isin(bad)], steps[~steps["case_id"].isin(bad)]
