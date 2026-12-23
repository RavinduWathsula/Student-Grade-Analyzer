"""QA integration tests: grade boundaries, while-loop IDs, UI buttons, and restart persistence."""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import config
from core import report_generator, storage
from core.calculator import (
    assign_grade,
    calculate_average_marks,
    calculate_total_marks,
    determine_pass_fail,
    generate_class_summary,
)
from core.student_manager import add_student, generate_next_student_id
from ui.app import GradeSphereApp


class TestGradeBoundariesAndEdgeCases(unittest.TestCase):
    """Explicit boundary and edge-case QA tests."""

    def test_exact_grade_boundaries(self):
        boundary_cases = [
            (0.0, "F"),
            (39.99, "F"),
            (40.0, "D"),
            (49.99, "D"),
            (50.0, "C"),
            (64.99, "C"),
            (65.0, "B"),
            (79.99, "B"),
            (80.0, "A"),
            (100.0, "A"),
        ]
        for score, expected_grade in boundary_cases:
            with self.subTest(score=score):
                self.assertEqual(assign_grade(score), expected_grade)

    def test_pass_fail_edge_cases(self):
        # Single subject exact pass boundary
        self.assertEqual(determine_pass_fail({"Math": 40.0}), "Pass")
        self.assertEqual(determine_pass_fail({"Math": 39.99}), "Fail")

        # High average but one subject at 39.99 fails
        self.assertEqual(determine_pass_fail({"Math": 100, "Science": 39.99}), "Fail")

        # All-fail class summary
        all_fail = [
            {"student_id": "GS-001", "name": "A", "marks": {"Math": 20}},
            {"student_id": "GS-002", "name": "B", "marks": {"Math": 39}},
        ]
        summary = generate_class_summary(all_fail)
        self.assertEqual(summary["passed_count"], 0)
        self.assertEqual(summary["failed_count"], 2)
        self.assertEqual(summary["pass_rate"], 0.0)

    def test_generate_next_student_id_while_loop_fills_gaps(self):
        students = []
        self.assertEqual(generate_next_student_id(students), "GS-001")
        add_student(students, "GS-001", "First")
        add_student(students, "GS-003", "Third")
        # Should pick GS-002 (gap) then GS-004
        self.assertEqual(generate_next_student_id(students), "GS-002")
        add_student(students, "GS-002", "Second")
        self.assertEqual(generate_next_student_id(students), "GS-004")

    def test_corrupted_settings_values_fall_back_safely(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_settings = Path(tmp_dir) / "settings.json"
            bad_settings.write_text(
                '{"appearance_mode": "Neon", "pass_mark": -50, "weak_subject_threshold": "bad", "grading_scale": {"A": 999}}',
                encoding="utf-8",
            )
            loaded = storage.load_settings(file_path=bad_settings)
            self.assertEqual(loaded["appearance_mode"], "Light")
            self.assertEqual(loaded["pass_mark"], config.PASS_MARK)
            self.assertEqual(loaded["weak_subject_threshold"], config.WEAK_SUBJECT_THRESHOLD)
            self.assertEqual(loaded["grading_scale"], config.DEFAULT_GRADING_SCALE)


class TestUiButtonsAndRestartPersistence(unittest.TestCase):
    """End-to-end UI button execution and persistence across app restarts."""

    def test_all_pages_buttons_invalid_marks_empty_data_and_restart_persistence(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            students_file = tmp_path / "students.json"
            settings_file = tmp_path / "settings.json"
            activity_file = tmp_path / "activity.json"
            exports_dir = tmp_path / "exports"

            # Patch default storage and export paths so real workspace data is untouched
            with (
                mock.patch.object(storage, "STUDENTS_FILE", students_file),
                mock.patch.object(storage, "SETTINGS_FILE", settings_file),
                mock.patch.object(storage, "ACTIVITY_FILE", activity_file),
                mock.patch.object(report_generator, "EXPORTS_DIR", exports_dir),
                mock.patch("ui.reports_view.EXPORTS_DIR", exports_dir),
                mock.patch("ui.app.load_students", side_effect=lambda: storage.load_students(students_file)),
                mock.patch("ui.app.save_students", side_effect=lambda s: storage.save_students(s, students_file)),
                mock.patch("ui.app.load_settings", side_effect=lambda: storage.load_settings(settings_file)),
                mock.patch("ui.app.save_settings", side_effect=lambda s: storage.save_settings(s, settings_file)),
                mock.patch("ui.app.load_activity_log", side_effect=lambda limit=20: storage.load_activity_log(activity_file, limit=limit)),
                mock.patch("ui.app.append_activity", side_effect=lambda msg, category="Info": storage.append_activity(msg, category=category, file_path=activity_file)),
            ):
                # --- Session 1: Start with empty data ---
                app1 = GradeSphereApp()
                app1.withdraw()
                try:
                    # 1. Verify all 7 pages work on completely empty data
                    for page in ("dashboard", "students", "marks_entry", "analytics", "top_performers", "reports", "settings"):
                        app1.navigate(page)

                    # 2. Students page: Add student & search/clear buttons
                    app1.navigate("students")
                    students_view = app1._views["students"]
                    students_view.id_var.set("GS-001")
                    students_view.name_var.set("QA Tester")
                    students_view._handle_add_student()
                    self.assertEqual(len(app1.get_students()), 1)

                    students_view.search_var.set("QA")
                    students_view._render_table()
                    students_view._clear_search()
                    self.assertEqual(students_view.search_var.get(), "")

                    # 3. Marks Entry page: Reject invalid marks & save valid marks
                    app1.navigate("marks_entry")
                    marks_view = app1._views["marks_entry"]
                    marks_view.subject_var.set("Mathematics")
                    marks_view.mark_var.set("150")  # Invalid (>100)
                    marks_view._handle_save_mark()
                    self.assertEqual(app1.get_students()[0]["marks"], {})

                    marks_view.mark_var.set("-5")  # Invalid (<0)
                    marks_view._handle_save_mark()
                    self.assertEqual(app1.get_students()[0]["marks"], {})

                    marks_view.mark_var.set("abc")  # Invalid (non-numeric)
                    marks_view._handle_save_mark()
                    self.assertEqual(app1.get_students()[0]["marks"], {})

                    marks_view.mark_var.set("88")  # Valid
                    marks_view._handle_save_mark()
                    self.assertEqual(app1.get_students()[0]["marks"]["Mathematics"], 88.0)

                    # 4. Reports page: Preview & export both PDFs
                    app1.navigate("reports")
                    reports_view = app1._views["reports"]
                    reports_view._preview_student_report()
                    reports_view._preview_class_report()
                    reports_view._export_student_pdf()
                    reports_view._export_class_pdf()
                    exported_pdfs = list(exports_dir.glob("*.pdf"))
                    self.assertEqual(len(exported_pdfs), 2)

                    # 5. Settings page: Save rules, toggle dark mode, reset defaults
                    app1.navigate("settings")
                    settings_view = app1._views["settings"]
                    settings_view.pass_mark_var.set("45")
                    settings_view._handle_save_rules()
                    self.assertEqual(app1.get_settings()["pass_mark"], 45.0)

                    app1.theme_switch.select()
                    app1._toggle_dark_mode()
                    self.assertTrue(app1.is_dark_mode())

                    settings_view._handle_reset_defaults()
                    self.assertEqual(app1.get_settings()["pass_mark"], config.PASS_MARK)
                finally:
                    app1.destroy()

                # --- Session 2: Restart app and verify persistence ---
                app2 = GradeSphereApp()
                app2.withdraw()
                try:
                    persisted_students = app2.get_students()
                    self.assertEqual(len(persisted_students), 1)
                    self.assertEqual(persisted_students[0]["student_id"], "GS-001")
                    self.assertEqual(persisted_students[0]["name"], "QA Tester")
                    self.assertEqual(persisted_students[0]["marks"]["Mathematics"], 88.0)
                    self.assertTrue(app2.is_dark_mode())

                    # Verify calculations match core engine after restart
                    self.assertEqual(calculate_total_marks(persisted_students[0]["marks"]), 88.0)
                    self.assertEqual(calculate_average_marks(persisted_students[0]["marks"]), 88.0)
                finally:
                    app2.destroy()


if __name__ == "__main__":
    unittest.main()
