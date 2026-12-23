"""Unit tests for ReportLab PDF report generation (core/report_generator.py)."""

import tempfile
import unittest
from pathlib import Path

from core.calculator import generate_class_summary, generate_student_summary
from core.report_generator import (
    export_class_report_pdf,
    export_student_report_pdf,
    format_class_report_text,
    format_student_report_text,
)
from core.storage import get_sample_students


class TestPdfReportGenerator(unittest.TestCase):
    """Tests for individual student and overall class PDF report generation."""

    def setUp(self):
        self.students = get_sample_students()

    def test_export_individual_student_report_pdf(self):
        summary = generate_student_summary(self.students[0])
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_path = Path(tmp_dir) / "student_gs001.pdf"
            created = export_student_report_pdf(summary, output_path=out_path)

            self.assertTrue(created.exists())
            raw_bytes = created.read_bytes()
            self.assertTrue(raw_bytes.startswith(b"%PDF-"))
            self.assertGreater(len(raw_bytes), 1000)

        preview = format_student_report_text(summary)
        self.assertIn("GS-001", preview)
        self.assertIn("Alex Perera", preview)
        self.assertIn("Mathematics", preview)
        self.assertIn("Grade", preview)
        self.assertIn("Pass", preview)

    def test_export_overall_class_report_pdf(self):
        class_summary = generate_class_summary(self.students)
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_path = Path(tmp_dir) / "class_summary.pdf"
            created = export_class_report_pdf(class_summary, output_path=out_path)

            self.assertTrue(created.exists())
            raw_bytes = created.read_bytes()
            self.assertTrue(raw_bytes.startswith(b"%PDF-"))
            self.assertGreater(len(raw_bytes), 1200)

        preview = format_class_report_text(class_summary)
        self.assertIn("GS-001", preview)
        self.assertIn("Nethmi Silva", preview)
        self.assertIn("Mathematics", preview)
        self.assertIn("Pass Rate", preview)

    def test_export_reports_with_empty_records(self):
        empty_student = generate_student_summary(
            {"student_id": "GS-999", "name": "Empty Marks", "marks": {}}
        )
        empty_class = generate_class_summary([])

        with tempfile.TemporaryDirectory() as tmp_dir:
            stu_pdf = export_student_report_pdf(
                empty_student, output_path=Path(tmp_dir) / "empty_student.pdf"
            )
            cls_pdf = export_class_report_pdf(
                empty_class, output_path=Path(tmp_dir) / "empty_class.pdf"
            )

            self.assertTrue(stu_pdf.exists() and stu_pdf.read_bytes().startswith(b"%PDF-"))
            self.assertTrue(cls_pdf.exists() and cls_pdf.read_bytes().startswith(b"%PDF-"))


if __name__ == "__main__":
    unittest.main()
