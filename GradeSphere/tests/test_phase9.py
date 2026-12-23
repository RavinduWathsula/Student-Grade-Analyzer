"""Settings persistence and basic application shell checks for Phase 9."""

import customtkinter as ctk
from unittest import mock

from config import DEFAULT_SETTINGS
from core.calculations import calculate_student_performance
from storage.json_storage import load_settings, save_settings
from ui.app import PAGE_METADATA


def test_settings_round_trip_and_invalid_values_fall_back(tmp_path):
    path = tmp_path / "settings.json"
    values = {
        "theme": "Dark",
        "grading_scale": {"A": 90, "B": 80, "C": 70, "D": 50, "F": 0},
        "minimum_average": 50,
        "minimum_subject_mark": 35,
    }
    save_settings(values, path)
    assert load_settings(path) == values

    path.write_text('{"theme":"invalid","grading_scale":{"A":1}}', encoding="utf-8")
    loaded = load_settings(path)
    assert loaded["theme"] == "Light"
    assert loaded["grading_scale"] == DEFAULT_SETTINGS["grading_scale"]
    assert loaded["minimum_average"] == DEFAULT_SETTINGS["minimum_average"]


def test_configured_boundaries_and_independent_pass_thresholds():
    result = calculate_student_performance(
        {"Math": 42, "Science": 58},
        grading_scale={"A": 90, "B": 80, "C": 70, "D": 50, "F": 0},
        pass_mark=45,
        min_subject_mark=40,
    )
    assert result["grade"] == "D"
    assert result["status"] == "Pass"


def test_theme_resize_and_page_navigation(ui_app):
    app = ui_app
    original_mode = ctk.get_appearance_mode()
    try:
        for mode in ("Light", "Dark"):
            ctk.set_appearance_mode(mode)
            assert ctk.get_appearance_mode().lower() == mode.lower()

        app.deiconify()
        app.geometry("1200x760")
        app.update_idletasks()
        assert app.winfo_width() >= 1100
        assert app.winfo_height() >= 700

        for page in PAGE_METADATA:
            app.navigate(page)
            app.update_idletasks()
            assert app.current_page == page
            assert app.header_title.cget("text") == PAGE_METADATA[page][0]
            assert app._views[page].winfo_ismapped()
    finally:
        ctk.set_appearance_mode(original_mode)
        app.withdraw()


def test_top_performers_page_uses_current_student_records(ui_app, sample_students):
    app = ui_app
    app.students = list(sample_students)
    app.navigate("top_performers")

    labels = []
    pending = list(app._views["top_performers"].winfo_children())
    while pending:
        widget = pending.pop()
        if isinstance(widget, ctk.CTkLabel):
            labels.append(widget.cget("text"))
        pending.extend(widget.winfo_children())

    assert any("Nethmi Silva  (GS-002)" in label for label in labels)
    assert any(label == "#1" for label in labels)


def test_settings_ui_rejects_gaps_and_saves_valid_thresholds(ui_app):
    app = ui_app
    app.navigate("settings")
    page = app._views["settings"]

    page.grade_entries["A"].delete(0, "end")
    page.grade_entries["A"].insert(0, "60")
    with mock.patch.object(app, "save_academic_settings") as save_policy:
        page._save_policy()
        save_policy.assert_not_called()
        assert "descending" in page.policy_error.cget("text")

        page.grade_entries["A"].delete(0, "end")
        page.grade_entries["A"].insert(0, "95")
        page.grade_entries["B"].delete(0, "end")
        page.grade_entries["B"].insert(0, "80")
        page.grade_entries["C"].delete(0, "end")
        page.grade_entries["C"].insert(0, "70")
        page.grade_entries["D"].delete(0, "end")
        page.grade_entries["D"].insert(0, "50")
        page.average_entry.delete(0, "end")
        page.average_entry.insert(0, "60")
        page.subject_entry.delete(0, "end")
        page.subject_entry.insert(0, "35")
        page._save_policy()

        saved = save_policy.call_args.args[0]
        assert saved["grading_scale"] == {"A": 95, "B": 80, "C": 70, "D": 50, "F": 0.0}
        assert saved["minimum_average"] == 60
        assert saved["minimum_subject_mark"] == 35


def test_settings_backup_and_confirmed_restore_use_records(ui_app, sample_students, tmp_path):
    app = ui_app
    app.students = list(sample_students)
    app.navigate("settings")
    page = app._views["settings"]
    backup_path = tmp_path / "students_backup.json"

    with mock.patch("ui.settings.filedialog.asksaveasfilename", return_value=str(backup_path)):
        page._create_backup()
    assert backup_path.exists()

    persisted = []
    app.students = []
    with (
        mock.patch("ui.settings.filedialog.askopenfilename", return_value=str(backup_path)),
        mock.patch("ui.settings.messagebox.askyesno", return_value=True),
        mock.patch("ui.settings.save_students", side_effect=lambda records: persisted.extend(records)),
    ):
        page._restore_backup()

    assert len(app.students) == 4
    assert len(persisted) == 4
    assert app.students[1]["student_id"] == "GS-002"
