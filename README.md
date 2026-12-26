# Case Tracking and Document Automation

A Python and SQL pipeline that reviews permit cases, reports what changed since the last run, and drafts closure notices in Word.

Inspired by a real-world workflow. **All data is synthetic**, and the office, people and rules are fictional.

![Average days per step by office](docs/bottlenecks.png)

## Problem

Teams that follow hundreds of cases by hand notice new documents late and spend hours copying data into letters. This project answers three questions on each run:

1. What is new since the last run?
2. Which cases are ready for a closure notice?
3. Where do cases get stuck?

## How it works

| Step | File | What it does |
|---|---|---|
| Generate | `src/casetrack/generate.py` | Creates 400 invented cases with a fixed seed |
| Validate | `src/casetrack/validate.py` | Finds duplicates, missing values, impossible dates and mismatched references |
| Track | `src/casetrack/track.py` | Compares two runs and detects new documents |
| Draft | `src/casetrack/documents.py` | Writes one Word draft per case, with pending fields in yellow |
| Analyse | `src/casetrack/database.py`, `sql/` | Loads a small star schema and runs the SQL |

## Run it

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows. On macOS or Linux: source .venv/bin/activate
pip install -r requirements.txt
python run.py
python -m pytest
```

Results are saved in `output/`: an Excel report, Word drafts, a SQLite database and CSV files for Power BI.

## Results

For the sample run of 9 October 2026:

- 340 cases processed. The 4 with planted errors were held back.
- 19 new steps found, 4 of them with new documents.
- 15 closure notices drafted. A second run creates none, because existing drafts are never overwritten.
- Technical review takes 42.6 days in the South Office, against 26 to 28 days in the others. This delay was built into the data to check that the analysis finds it.

## Design decisions

- **Problems are reported, not fixed silently.** A case with an error waits for a person.
- **Weekly snapshots are stored.** Past backlog cannot be rebuilt from a table that only holds open cases.
- **A person signs.** The program prepares drafts and makes no legal decision.

## Limitations

- Synthetic data is cleaner than real data.
- SQL uses SQLite so that it runs without a server. In PostgreSQL, replace `julianday()` with date subtraction.
- The 30-day rules are examples.

The companion report is in the `case-operations-powerbi` repository.

## Next steps

- Run the pipeline on a schedule.
- Move the database to PostgreSQL.

Developed with AI assistance.
