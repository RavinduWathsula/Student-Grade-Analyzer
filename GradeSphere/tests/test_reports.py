"""Automated pytest tests for Phase 8 Reports & ReportLab PDF generation."""

from unittest import mock

import pytest

from reports.pdf_generator import (
    generate_class_pdf,
    generate_student_pdf,
    validate_pdf_filename,
)


def test_generate_individual_student_pdf_creates_valid_pdf(tmp_path, sample_students):
    out_file = tmp_path / "student_gs001.pdf"
    pdf_path = generate_student_pdf(sample_students[0], output_path=out_file)

    assert pdf_path.exists()
    content = pdf_path.read_bytes()
    assert content.startswith(b"%PDF-")
    assert len(content) > 1000


def test_individual_pdf_wraps_very_long_student_and_subject_names(tmp_path, sample_students):
    student = dict(sample_students[0])
    student["student_name"] = "A very long student name " * 12 + "& Associates"
    student["subjects"] = {"Advanced " + "Integrated " * 12 + "Studies": 82}
    out_file = tmp_path / "long_names.pdf"

    pdf_path = generate_student_pdf(student, output_path=out_file)

    assert pdf_path.exists()
    assert pdf_path.read_bytes().startswith(b"%PDF-")


def test_generate_class_pdf_creates_valid_pdf(tmp_path, sample_students):
    out_file = tmp_path / "class_summary.pdf"
    pdf_path = generate_class_pdf(sample_students, output_path=out_file)

    assert pdf_path.exists()
    content = pdf_path.read_bytes()
    assert content.startswith(b"%PDF-")
    assert len(content) > 1200


def test_pdf_error_handling_no_student_invalid_filename_and_permission_error(tmp_path, sample_students):
    # Prevent export when no student is selected
    with pytest.raises(ValueError, match="No student selected"):
        generate_student_pdf(None, output_path=tmp_path / "out.pdf")

    # Reject invalid filenames
    for bad_name in ("", "   ", "bad:name.pdf", "bad*name.pdf", "bad?name.pdf"):
        with pytest.raises(ValueError):
            validate_pdf_filename(bad_name)

    # Handle permission errors clearly
    with mock.patch(
        "reports.pdf_generator.SimpleDocTemplate.build",
        side_effect=PermissionError("locked"),
    ):
        with pytest.raises(PermissionError, match="Permission denied"):
            generate_student_pdf(sample_students[0], output_path=tmp_path / "locked.pdf")


def test_reports_page_ui_individual_class_and_pdf_exports(tmp_path, sample_students, ui_app):
    app = ui_app
    app.students = list(sample_students)

    app.navigate("reports")
    reports_page = app._views["reports"]

    # Search and select student
    reports_page._on_local_search("Nethmi")
    reports_page._select_student("GS-002")
    assert reports_page.selected_student_id == "GS-002"

    # Export individual student PDF
    stu_pdf = reports_page._handle_export_student_pdf(
        use_dialog=False,
        output_path=tmp_path / "nethmi_report.pdf",
    )
    assert stu_pdf is not None and stu_pdf.exists()

    # Switch to Overall Class Report tab and export class PDF
    reports_page.active_tab.set("Overall Class Report")
    reports_page._render_active_tab()
    cls_pdf = reports_page._handle_export_class_pdf(
        use_dialog=False,
        output_path=tmp_path / "class_report.pdf",
    )
    assert cls_pdf is not None and cls_pdf.exists()

    # Prevent export when no student is selected
    reports_page.selected_student_id = None
    assert reports_page._handle_export_student_pdf(use_dialog=False) is None
