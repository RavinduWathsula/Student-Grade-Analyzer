"""Unit tests for local JSON data storage (core/storage.py)."""

import tempfile
import unittest
from pathlib import Path

from core.storage import (
    append_activity,
    get_sample_students,
    load_activity_log,
    load_settings,
    load_students,
    save_settings,
    save_students,
)


class TestJsonStorage(unittest.TestCase):
    """Tests for saving, loading, and safely handling missing or invalid JSON files."""

    def test_save_and_load_students_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            file_path = Path(tmp_dir) / "students.json"
            sample = get_sample_students()

            save_students(sample, file_path=file_path)
            loaded = load_students(file_path=file_path)

            self.assertEqual(len(loaded), len(sample))
            self.assertEqual(loaded[0]["student_id"], "GS-001")
            self.assertEqual(loaded[0]["marks"]["Mathematics"], 86.0)

    def test_load_students_handles_missing_and_empty_files(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            missing_path = Path(tmp_dir) / "does_not_exist.json"
            self.assertEqual(load_students(file_path=missing_path), [])

            empty_path = Path(tmp_dir) / "empty.json"
            empty_path.write_text("   ", encoding="utf-8")
            self.assertEqual(load_students(file_path=empty_path), [])

    def test_load_students_handles_corrupted_and_non_list_json_safely(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            corrupt_path = Path(tmp_dir) / "corrupt.json"
            corrupt_path.write_text("{not valid json!!!", encoding="utf-8")
            self.assertEqual(load_students(file_path=corrupt_path), [])

            obj_path = Path(tmp_dir) / "object.json"
            obj_path.write_text('{"student_id": "GS-001"}', encoding="utf-8")
            self.assertEqual(load_students(file_path=obj_path), [])

    def test_load_students_filters_malformed_entries_and_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            mixed_path = Path(tmp_dir) / "mixed.json"
            mixed_path.write_text(
                """
                [
                    {"student_id": "GS-001", "name": "Alex", "marks": {"Math": 85}},
                    {"student_id": "gs-001", "name": "Duplicate Alex", "marks": {"Math": 50}},
                    {"student_id": "", "name": "Missing ID"},
                    "not a dict",
                    {"student_id": "GS-002", "name": "Nethmi", "marks": {"Math": 999}}
                ]
                """,
                encoding="utf-8",
            )
            loaded = load_students(file_path=mixed_path)
            self.assertEqual(len(loaded), 2)
            self.assertEqual(loaded[0]["student_id"], "GS-001")
            self.assertEqual(loaded[0]["marks"], {"Math": 85.0})
            # Out-of-range marks sanitized safely to empty dict instead of crashing
            self.assertEqual(loaded[1]["student_id"], "GS-002")
            self.assertEqual(loaded[1]["marks"], {})

    def test_save_and_load_settings_and_activity_log(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            settings_path = Path(tmp_dir) / "settings.json"
            activity_path = Path(tmp_dir) / "activity.json"

            # Missing files return clean defaults
            defaults = load_settings(file_path=settings_path)
            self.assertEqual(defaults["appearance_mode"], "Light")
            self.assertEqual(load_activity_log(file_path=activity_path), [])

            # Save and reload settings
            defaults["appearance_mode"] = "Dark"
            defaults["pass_mark"] = 50.0
            save_settings(defaults, file_path=settings_path)
            reloaded = load_settings(file_path=settings_path)
            self.assertEqual(reloaded["appearance_mode"], "Dark")
            self.assertEqual(reloaded["pass_mark"], 50.0)

            # Append and load activity entries
            append_activity("Added GS-001", category="Student", file_path=activity_path)
            append_activity("Exported PDF", category="Report", file_path=activity_path)
            log = load_activity_log(file_path=activity_path)
            self.assertEqual(len(log), 2)
            self.assertEqual(log[0]["message"], "Exported PDF")


if __name__ == "__main__":
    unittest.main()
