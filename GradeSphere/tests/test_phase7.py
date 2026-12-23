"""Automated pytest tests for Phase 7 Marks Management, Analytics, and all 5 Charts."""

from unittest import mock

from core.analytics import (
    calculate_subject_performance,
    find_strongest_subject,
    find_students_needing_support,
    find_weakest_subject,
    generate_grade_observation,
    get_analytics_summary,
)
from core.student_manager import add_student
from storage import json_storage
from ui.app import GradeSphereApp
from ui.charts import (
    build_class_performance_figure,
    build_grade_distribution_figure,
    build_pass_fail_figure,
    build_subject_performance_figure,
    build_top_performers_figure,
)


def test_analytics_handles_missing_subjects_without_misleading_averages():
    students = []
    # Only student 1 took ICT; both took Mathematics
    add_student(students, "GS-001", "Alex", {"Mathematics": 80, "ICT": 90})
    add_student(students, "GS-002", "Nethmi", {"Mathematics": 60, "History": 50})

    subj_perf = calculate_subject_performance(students)
    assert subj_perf["Mathematics"] == 70.0
    assert subj_perf["ICT"] == 90.0  # Divided by 1, NOT by 2!
    assert subj_perf["History"] == 50.0

    assert find_strongest_subject(subj_perf) == {"subject": "ICT", "average": 90.0}
    assert find_weakest_subject(subj_perf) == {"subject": "History", "average": 50.0}


def test_analytics_rule_based_insights_and_empty_dataset(empty_students, sample_students):
    # Empty dataset: zero division safety
    empty_summary = get_analytics_summary(empty_students)
    assert empty_summary["total_students"] == 0
    assert empty_summary["class_average"] == 0.0
    assert empty_summary["pass_percentage"] == 0.0
    assert empty_summary["strongest_subject"] is None
    assert empty_summary["weakest_subject"] is None
    assert empty_summary["highest_student"] is None
    assert empty_summary["students_needing_support"] == []
    assert "No student records" in empty_summary["grade_observation"]

    # Real records
    summary = get_analytics_summary(sample_students)
    assert summary["highest_student"]["student_id"] == "GS-002"
    assert summary["strongest_subject"]["subject"] == "English"
    assert summary["weakest_subject"]["subject"] == "Mathematics"

    support = find_students_needing_support(sample_students)
    assert len(support) == 1
    assert support[0]["student_id"] == "GS-003"
    assert "Grade A" in generate_grade_observation(summary["grade_distribution"], summary["total_students"])


def test_all_five_matplotlib_charts_render_for_data_and_empty_in_both_themes(sample_students, empty_students):
    for dataset in (sample_students, empty_students):
        summary = get_analytics_summary(dataset)
        for dark_mode in (False, True):
            figs = [
                build_grade_distribution_figure(summary["grade_distribution"], dark_mode=dark_mode),
                build_subject_performance_figure(summary["subject_performance"], dark_mode=dark_mode),
                build_pass_fail_figure(summary["passed_count"], summary["failed_count"], dark_mode=dark_mode),
                build_top_performers_figure(summary["top_five_students"], dark_mode=dark_mode),
                build_class_performance_figure(
                    summary["class_average"], summary["subject_performance"], dark_mode=dark_mode
                ),
            ]
            assert len(figs) == 5
            for fig in figs:
                assert len(fig.axes) == 1


def test_marks_management_and_analytics_pages_end_to_end(tmp_path, sample_students, ui_app):
    students_file = tmp_path / "students.json"
    json_storage.save_students(sample_students, file_path=students_file)
    app = ui_app
    app.students = json_storage.load_students(file_path=students_file)

    with (
        mock.patch("ui.app.load_students", side_effect=lambda: json_storage.load_students(students_file)),
        mock.patch("ui.app.save_students", side_effect=lambda s: json_storage.save_students(s, students_file)),
    ):
        # Navigate to Marks Management
        app.navigate("marks")
        marks_page = app._views["marks"]

        # Search & select GS-003 (Kasun Fernando)
        marks_page._on_local_search("Kasun")
        marks_page._select_student("GS-003")
        assert marks_page.selected_student_id == "GS-003"

        # Reject invalid marks (>100 and <0)
        marks_page.subject_combo.set("ICT")
        marks_page.mark_entry.insert(0, "120")
        marks_page._handle_add_or_edit_subject()
        assert "ICT" not in marks_page.working_subjects

        marks_page.mark_entry.delete(0, "end")
        marks_page.mark_entry.insert(0, "-10")
        marks_page._handle_add_or_edit_subject()
        assert "ICT" not in marks_page.working_subjects

        # Add valid subject ICT = 80 and fix Mathematics from 35 -> 60 so Kasun passes!
        marks_page.mark_entry.delete(0, "end")
        marks_page.mark_entry.insert(0, "80")
        marks_page._handle_add_or_edit_subject()
        assert marks_page.working_subjects["ICT"] == 80.0

        marks_page._prefill_edit("Mathematics", 35.0)
        marks_page.mark_entry.delete(0, "end")
        marks_page.mark_entry.insert(0, "60")
        marks_page._handle_add_or_edit_subject()
        assert marks_page.working_subjects["Mathematics"] == 60.0

        # Remove English and save updated marks
        marks_page._handle_remove_subject("English")
        assert "English" not in marks_page.working_subjects

        marks_page._handle_save_marks()
        reloaded = json_storage.load_students(file_path=students_file)
        kasun = [s for s in reloaded if s["student_id"] == "GS-003"][0]
        assert kasun["subjects"] == {"Mathematics": 60.0, "Science": 50.0, "ICT": 80.0}
        assert kasun["total"] == 190.0
        assert kasun["average"] == 63.33
        assert kasun["grade"] == "C"
        assert kasun["status"] == "Pass"

        # Verify Analytics page renders all 5 charts cleanly in Light & Dark mode
        app.navigate("analytics")
        assert len(app._views["analytics"]._canvases) == 5
        app.theme_switch.select()
        app._toggle_theme()
        assert len(app._views["analytics"]._canvases) == 5
        app.theme_switch.deselect()
        app._toggle_theme()
