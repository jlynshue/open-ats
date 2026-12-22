"""Regression tests for plain-text resume section headings."""

from pathlib import Path

import pytest

from open_ats.parsers._heuristic import text_to_markdown


@pytest.mark.parametrize(
    "heading",
    [
        "Professional Summary",
        "Technical Skills",
        "Education",
        "Projects",
        "Work Experience",
        "Certifications",
    ],
)
def test_plain_title_case_section_heading(heading: str) -> None:
    text = f"Jane Doe\n{heading}\nSample content."
    result = text_to_markdown(text)

    assert f"## {heading}" in result.splitlines()


@pytest.mark.parametrize(
    "line",
    [
        "Strong Technical Skills",
        "Developed Software Projects",
        "Demonstrated Leadership And Team Collaboration Skills.",
        "Explore More Projects: github.com/example",
        "Experience With Java And Python",
    ],
)
def test_body_text_is_not_promoted_to_heading(line: str) -> None:
    text = f"Jane Doe\nSUMMARY\n{line}"
    result = text_to_markdown(text)

    assert line in result.splitlines()
    assert f"## {line}" not in result.splitlines()


@pytest.mark.parametrize(
    ("heading", "expected"),
    [
        ("TECHNICAL SKILLS", "Technical Skills"),
        ("Technical Skills:", "Technical Skills"),
        ("EDUCATION", "Education"),
        ("Projects:", "Projects"),
    ],
)
def test_existing_heading_formats(heading: str, expected: str) -> None:
    text = f"Jane Doe\n{heading}\nSample content."
    result = text_to_markdown(text)

    assert f"## {expected}" in result.splitlines()


@pytest.mark.parametrize("extension", ["txt", "pdf"])
def test_plain_headings_in_resume_file(tmp_path: Path, extension: str) -> None:
    from fpdf import FPDF

    from open_ats.parsers import parse_resume

    text = (
        "Jane Doe\n"
        "jane@example.com\n"
        "Professional Summary\n"
        "Software engineering student.\n"
        "Technical Skills\n"
        "- Python\n"
        "- SQL\n"
        "Education\n"
        "Example University\n"
    )

    path = tmp_path / f"resume.{extension}"

    if extension == "txt":
        path.write_text(text, encoding="utf-8")
    else:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", size=12)
        pdf.multi_cell(0, 8, text)
        pdf.output(str(path))

    resume = parse_resume(path)

    assert resume.summary
    assert "Python" in resume.skills
    assert "SQL" in resume.skills
