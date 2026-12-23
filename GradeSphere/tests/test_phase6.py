"""Automated pytest tests for Phase 6 analytics, Dashboard, and Student Management."""

from unittest import mock

from core.analytics import (
    calculate_class_average,
    calculate_grade_distribution,
    calculate_pass_percentage,
    calculate_subject_performance,
    get_dashboard_metrics,
    get_top_students,
)
from storage import json_storage
from ui.app import GradeSphereApp
from ui.students import StudentDetailDialog, StudentFormDialog


def test_dashboard_analytics_empty_records(empty_students):
    metrics = get_dashboard_metrics(empty_students)
    assert metrics["total_students"] == 0
    assert metrics["class_average"] == 0.0
    assert metrics["pass_percentage"] == 0.0
    assert metrics["highest_average"] == 0.0
    assert metrics["top_student"] is None
    assert metrics["subject_performance"] == {}
    assert metrics["top_students"] == []
    assert metrics["recent_students"] == []


def test_dashboard_analytics_with_real_records(sample_students):
    assert calculate_class_average(sample_students) == 71.0
    assert calculate_pass_percentage(sample_students) == 75.0
    dist = calculate_grade_distribution(sample_students)
    assert dist["A"] == 2
    assert dist["C"] == 1
    assert dist["D"] == 1
    assert dist["F"] == 0

    subj_perf = calculate_subject_performance(sample_students)
    assert subj_perf["Mathematics"] == 67.25
    assert subj_perf["English"] == 77.0

    top = get_top_students(sample_students, limit=2)
    assert [s["student_id"] for s in top] == ["GS-002", "GS-001"]


def test_phase6_ui_add_edit_filter_view_delete_and_dashboard_refresh(tmp_path):
    students_file = tmp_path / "students.json"

    with (
        mock.patch("ui.app.load_students", side_effect=lambda: json_storage.load_students(students_file)),
        mock.patch("ui.app.save_students", side_effect=lambda s: json_storage.save_students(s, students_file)),
    ):
        app = GradeSphereApp()
        app.withdraw()
        try:
            # Empty state renders cleanly on both Overview and Students
            app.navigate("overview")
            app.navigate("students")
            assert len(app.students) == 0

            # 1. Add student via StudentFormDialog (including duplicate subject rejection)
            form = StudentFormDialog(app, app=app, existing_student=None)
            form.name_entry.insert(0, "Nethmi Silva")
            form.subject_combo.set("Mathematics")
            form.mark_entry.insert(0, "92")
            form._handle_add_subject()
            assert form.subjects_map == {"Mathematics": 92.0}

            # Duplicate subject rejected (case-insensitive)
            form.subject_combo.set("mathematics")
            form.mark_entry.insert(0, "80")
            form._handle_add_subject()
            assert len(form.subjects_map) == 1
            assert "Duplicate subject" in form.error_label.cget("text")

            # Invalid mark (>100) rejected
            form.subject_combo.set("Science")
            form.mark_entry.delete(0, "end")
            form.mark_entry.insert(0, "105")
            form._handle_add_subject()
            assert "Science" not in form.subjects_map

            # Valid second subject accepted and saved
            form.mark_entry.delete(0, "end")
            form.mark_entry.insert(0, "88")
            form._handle_add_subject()
            form._handle_save_student()

            assert len(app.students) == 1
            assert app.students[0]["student_name"] == "Nethmi Silva"
            assert app.students[0]["average"] == 90.0
            assert app.students[0]["grade"] == "A"
            assert app.students[0]["status"] == "Pass"

            # 2. Verify Dashboard automatically reflects saved student
            app.navigate("overview")
            metrics = get_dashboard_metrics(app.students)
            assert metrics["total_students"] == 1
            assert metrics["class_average"] == 90.0

            # 3. View individual student details modal
            detail = StudentDetailDialog(app, app.students[0])
            detail.destroy()

            # 4. Edit student via StudentFormDialog
            edit_form = StudentFormDialog(app, app=app, existing_student=app.students[0])
            edit_form.name_entry.delete(0, "end")
            edit_form.name_entry.insert(0, "Nethmi K. Silva")
            edit_form._handle_remove_subject("Science")
            edit_form.subject_combo.set("Science")
            edit_form.mark_entry.insert(0, "35")
            edit_form._handle_add_subject()
            edit_form._handle_save_student()

            assert app.students[0]["student_name"] == "Nethmi K. Silva"
            assert app.students[0]["status"] == "Fail"

            # 5. Filter by grade and status on StudentsPage
            app.navigate("students")
            students_page = app._views["students"]
            students_page.status_filter_var.set("Fail")
            students_page._render_table()
            students_page.grade_filter_var.set("C")
            students_page._render_table()
            students_page._reset_filters()

            # 6. Delete student and verify Dashboard updates back to 0
            students_page._perform_delete("GS-001", "Nethmi K. Silva")
            assert len(app.students) == 0
            app.navigate("overview")
            assert get_dashboard_metrics(app.students)["total_students"] == 0
        finally:
            app.destroy()
