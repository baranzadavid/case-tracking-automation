import pandas as pd

from casetrack import documents, generate, track, validate

TODAY = pd.Timestamp("2026-11-30")
HISTORY = generate.generate(n_cases=120)


def test_same_seed_gives_same_data():
    pd.testing.assert_frame_equal(HISTORY[1], generate.generate(n_cases=120)[1])


def test_clean_data_has_no_issues():
    assert validate.validate(*generate.snapshot(*HISTORY, TODAY), TODAY).empty


def test_every_planted_error_is_found():
    data = generate.add_errors(*generate.snapshot(*HISTORY, TODAY))
    rules = set(validate.validate(*data, TODAY)["rule"])
    assert {"MISSING_OFFICER", "FUTURE_DATE", "DUPLICATE_STEP", "REFERENCE_MISMATCH"} == rules


def test_document_note_variants():
    assert track.is_document_note("ADDITIONAL  DOCUMENT received")
    assert not track.is_document_note("Additional area received")
    assert not track.is_document_note(None)


def test_new_steps_only_returns_new_ones():
    before = pd.DataFrame({"case_id": ["A"], "step_no": [1], "note": [""]})
    after = pd.DataFrame({"case_id": ["A", "A"], "step_no": [1, 2],
                          "note": ["", "Additional documents received"]})
    result = track.new_steps(before, after)
    assert result["step_no"].tolist() == [2] and result["new_document"].all()


def test_response_limit_is_exclusive():
    cases = pd.DataFrame({"case_id": ["A", "B"],
                          "notified_on": [TODAY - pd.Timedelta(days=30),
                                          TODAY - pd.Timedelta(days=31)]})
    steps = pd.DataFrame({"case_id": ["A", "B"], "note": ["", ""]})
    assert track.cases_to_close(cases, steps, TODAY)["case_id"].tolist() == ["B"]


def test_existing_draft_is_never_overwritten(tmp_path):
    cases, steps = generate.snapshot(*HISTORY, TODAY)
    case = track.cases_to_close(cases, steps, TODAY).iloc[0]
    path = documents.draft_closure(case, tmp_path)
    path.write_text("edited by hand")
    assert documents.draft_closure(case, tmp_path) is None
    assert path.read_text() == "edited by hand"
