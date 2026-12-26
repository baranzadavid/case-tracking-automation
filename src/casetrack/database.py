"""Load a small star schema into SQLite and run the SQL files."""
import sqlite3

import pandas as pd


def star_schema(cases, steps, snapshots):
    """Return the tables shared by SQL and Power BI."""
    dates = pd.date_range(cases["opened_on"].min(), steps["entered_on"].max())
    return {
        "dim_case": cases[["case_id", "case_type", "office", "opened_on"]],
        "dim_date": pd.DataFrame({"date": dates, "year": dates.year, "month_no": dates.month,
                                  "month": dates.strftime("%Y-%m")}),
        "fact_step": steps[["case_id", "step_no", "activity", "officer", "entered_on"]],
        "fact_snapshot": snapshots,
    }


def weekly_snapshots(cases, steps, dates):
    """One row per open case per week.

    Without these stored cuts, past backlog cannot be rebuilt from open cases alone.
    """
    rows = []
    for date in dates:
        seen = steps[steps["entered_on"] <= date].sort_values(["case_id", "step_no"])
        last = seen.groupby("case_id").tail(1)
        last = last[last["activity"] != "Decision"].copy()
        last["snapshot_date"] = date
        last["days_in_activity"] = (date - last["entered_on"]).dt.days
        rows.append(last[["snapshot_date", "case_id", "activity", "officer", "days_in_activity"]])
    return pd.concat(rows, ignore_index=True)


def load(tables, path=":memory:"):
    connection = sqlite3.connect(path)
    for name, table in tables.items():
        table = table.copy()
        for column in table.select_dtypes("datetime"):
            table[column] = table[column].dt.strftime("%Y-%m-%d")
        table.to_sql(name, connection, index=False, if_exists="replace")
    return connection


def run_sql(connection, path):
    return pd.read_sql_query(path.read_text(encoding="utf-8"), connection)
