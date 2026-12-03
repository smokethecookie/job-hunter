from pathlib import Path
import pytest

import server


def test_generate_pdf_report(data_dir):
    path = server.generate_pdf_report(
        filename="test_report.pdf",
        company="Acme",
        role="Junior Engineer",
        company_research="Acme builds tools.",
        fit_analysis="Strong Python match.",
        contact_suggestions="Engineering manager.",
        outreach_draft="Hi,\nI'm interested in the role.",
        job_url="https://acme.example/jobs/1",
    )
    pdf = Path(path)
    assert pdf.exists()
    assert pdf.read_bytes().startswith(b"%PDF")


def test_pdf_handles_markup_characters(data_dir):
    path = server.generate_pdf_report(
        filename="markup.pdf",
        company="R&D <Labs>",
        role="Engineer",
        company_research="## About\n- They do R&D with <3 people\n**Bold** claim",
        fit_analysis="Score: 7/10 & rising",
        contact_suggestions="* Ask the <team> lead",
        outreach_draft="Hi & hello <there>",
    )
    assert Path(path).read_bytes().startswith(b"%PDF")


def test_markdown_bold_becomes_tags():
    assert server.to_paragraph_markup("**R&D** team") == "<b>R&amp;D</b> team"


def test_slugify_strips_paths_and_symbols():
    assert server.slugify("../../etc/passwd") == "etc-passwd"
    assert server.slugify("/Acme Inc.") == "acme-inc"
    assert server.slugify("!!!") == "untitled"


def test_report_filename_cannot_escape_reports_dir(data_dir):
    with pytest.raises(ValueError):
        server.generate_pdf_report("../escape.pdf", "A", "B", "", "", "", "")


def test_generate_report_with_hostile_company_name(data_dir):
    msg = server.generate_report(
        company="/tmp/evil", role="Dev/Ops", company_research="x",
        fit_analysis="x", contact_suggestions="x", outreach_draft="x",
    )
    assert "Report Generated" in msg
    pdfs = list((data_dir / "reports").glob("*.pdf"))
    assert len(pdfs) == 1 and pdfs[0].name.startswith("tmp-evil-dev-ops-")


def test_slugify_transliterates_nordic_letters():
    assert server.slugify("Göteborg Energi") == "goteborg-energi"
    assert server.slugify("Åhléns") == "ahlens"
