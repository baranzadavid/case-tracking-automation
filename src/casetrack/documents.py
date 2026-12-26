"""Draft one Word document per case. A person always reviews and signs."""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_COLOR_INDEX


def draft_closure(case, folder):
    """Write a draft and return its path, or None if it already exists."""
    path = Path(folder) / f"closure_{case['case_id']}.docx"
    if path.exists():            # someone may have edited it by hand
        return None
    path.parent.mkdir(parents=True, exist_ok=True)

    doc = Document()
    doc.add_heading("Draft closure notice", level=1)
    doc.add_paragraph("Fictional document generated from synthetic data.")
    for label, value in [
        ("Case", case["case_id"]), ("Applicant", case["applicant"]),
        ("Request", case["case_type"]), ("Office", case["office"]),
        ("Notice", case["notice_ref"]),
        ("Notified on", f"{case['notified_on']:%d %B %Y}"),
    ]:
        line = doc.add_paragraph()
        line.add_run(f"{label}: ").bold = True
        line.add_run(str(value))
    doc.add_paragraph(
        f"The office requested additional documents. After {case['days_waiting']} days "
        "no response has been recorded, so the case is proposed for closure.")
    for pending in ["Resolution number", "Resolution date", "Signature"]:
        line = doc.add_paragraph()
        line.add_run(f"{pending}: ").bold = True
        line.add_run("[to be completed]").font.highlight_color = WD_COLOR_INDEX.YELLOW
    doc.save(path)
    return path
