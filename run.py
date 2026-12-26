"""Run the whole pipeline: python run.py"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
from casetrack import database, documents, generate, track, validate  # noqa: E402

# Friday run compared with Monday, so several days of changes show up
PREVIOUS, TODAY = pd.Timestamp("2026-10-05"), pd.Timestamp("2026-10-09")
OUT = ROOT / "output"


def main():
    OUT.mkdir(exist_ok=True)
    history = generate.generate()
    _, old_steps = generate.snapshot(*history, PREVIOUS)
    cases, steps = generate.add_errors(*generate.snapshot(*history, TODAY))

    # 1. Validate, and hold back cases with problems
    issues = validate.validate(cases, steps, TODAY)
    cases, steps = validate.split_valid(cases, steps, issues)

    # 2. Detect what changed since the previous run
    changes = track.new_steps(old_steps, steps)
    closing = track.cases_to_close(cases, steps, TODAY)

    # 3. Draft documents, never overwriting existing ones
    drafts = [documents.draft_closure(row, OUT / "drafts") for _, row in closing.iterrows()]
    created = sum(path is not None for path in drafts)

    # 4. Load the model and answer the business questions with SQL
    weeks = pd.date_range(end=TODAY, periods=26, freq="7D")
    tables = database.star_schema(cases, steps, database.weekly_snapshots(cases, steps, weeks))
    connection = database.load(tables, OUT / "cases.db")
    results = {f.stem: database.run_sql(connection, f) for f in sorted((ROOT / "sql").glob("*.sql"))}
    connection.close()

    # 5. Export for Excel and Power BI
    (OUT / "powerbi").mkdir(exist_ok=True)
    for name, table in tables.items():
        table.to_csv(OUT / "powerbi" / f"{name}.csv", index=False)
    with pd.ExcelWriter(OUT / "daily_report.xlsx") as writer:
        changes.to_excel(writer, sheet_name="new_steps", index=False)
        closing.to_excel(writer, sheet_name="to_close", index=False)
        issues.to_excel(writer, sheet_name="data_issues", index=False)
        for name, table in results.items():
            table.to_excel(writer, sheet_name=name[:31], index=False)
    plot(results)

    print(f"Cases processed: {len(cases)} | held back: {issues['case_id'].nunique()}")
    print(f"New steps: {len(changes)} | with new documents: {int(changes['new_document'].sum())}")
    print(f"Cases to close: {len(closing)} | drafts created: {created}")
    return results


def plot(results):
    pivot = results["01_bottlenecks"].pivot(index="activity", columns="office", values="avg_days")
    pivot = pivot.loc[["Intake", "Document check", "Technical review", "Quality control"]]
    ax = pivot.plot.barh(figsize=(8, 4.2), color=["#9db4c0", "#5c6b73", "#d1495b"], width=0.75)
    ax.invert_yaxis()
    ax.set(xlabel="Average days per step", ylabel="",
           title="Technical review takes longest, above all in the South Office")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(title="", frameon=False)
    plt.tight_layout()
    plt.savefig(ROOT / "docs" / "bottlenecks.png", dpi=150)
    plt.close()


if __name__ == "__main__":
    main()
