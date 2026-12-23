"""Automated pytest tests for GradeSphere/storage/json_storage.py."""

import pytest

from core.student_manager import add_student, delete_student, update_student
from storage.json_storage import (
    delete_stored_student,
    load_students,
    save_new_student,
    save_students,
    update_stored_student,
)


def test_missing_file_is_created_automatically(tmp_path):
    file_path = tmp_path / "nested" / "students.json"
    assert not file_path.exists()

    loaded = load_students(file_path=file_path)
    assert loaded == []
    assert file_path.exists()


def test_empty_json_file_handled_safely(tmp_path):
    file_path = tmp_path / "students.json"
    file_path.write_text("   \n  ", encoding="utf-8")

    assert load_students(file_path=file_path) == []


def test_corrupted_and_non_list_json_handled_safely_with_backup(tmp_path):
    corrupt_file = tmp_path / "students.json"
    corrupt_file.write_text("{broken json!!!", encoding="utf-8")

    assert load_students(file_path=corrupt_file) == []
    backup_file = tmp_path / "students.json.corrupted.bak"
    assert backup_file.exists()
    assert backup_file.read_text(encoding="utf-8") == "{broken json!!!"

    non_list_file = tmp_path / "object.json"
    non_list_file.write_text('{"student_id": "GS-001"}', encoding="utf-8")
    assert load_students(file_path=non_list_file) == []


def test_save_and_load_roundtrip_with_utf8_and_atomic_cleanup(tmp_path, sample_students):
    file_path = tmp_path / "students.json"
    # Include a UTF-8 accented name to verify UTF-8 persistence
    add_student(sample_students, "GS-005", "José Núñez", {"Mathematics": 88, "ICT": 91})

    save_students(sample_students, file_path=file_path)

    # Ensure no leftover .tmp files exist after atomic replacement
    assert list(tmp_path.glob("*.tmp")) == []

    reloaded = load_students(file_path=file_path)
    assert len(reloaded) == 5
    assert reloaded[-1]["student_name"] == "José Núñez"
    assert reloaded[-1]["grade"] == "A"


def test_save_new_update_and_delete_stored_student_preserve_other_records(tmp_path):
    file_path = tmp_path / "students.json"
    students = []

    rec1 = add_student(students, "GS-001", "Alex Perera", {"Math": 80, "Science": 75})
    rec2 = add_student(students, "GS-002", "Nethmi Silva", {"Math": 92, "Science": 95})

    save_new_student(rec1, file_path=file_path)
    save_new_student(rec2, file_path=file_path)

    # Duplicate ID rejected without losing existing records
    with pytest.raises(ValueError):
        save_new_student(rec1, file_path=file_path)
    assert len(load_students(file_path=file_path)) == 2

    # Update GS-001 via core student_manager and persist
    updated_rec1 = update_student(
        students,
        "GS-001",
        student_name="Alex D. Perera",
        subjects={"Math": 85, "Science": 85},
    )
    update_stored_student("GS-001", updated_rec1, file_path=file_path)

    after_update = load_students(file_path=file_path)
    assert len(after_update) == 2
    assert after_update[0]["student_name"] == "Alex D. Perera"
    assert after_update[0]["average"] == 85.0
    assert after_update[1]["student_id"] == "GS-002"

    # Delete GS-001 and verify GS-002 remains intact
    assert delete_stored_student("GS-001", file_path=file_path) is True
    assert delete_stored_student("GS-001", file_path=file_path) is False

    after_delete = load_students(file_path=file_path)
    assert len(after_delete) == 1
    assert after_delete[0]["student_id"] == "GS-002"


def test_full_restart_persistence_with_student_manager(tmp_path):
    file_path = tmp_path / "students.json"

    # Session 1: Add student and save
    session1_students = load_students(file_path=file_path)
    add_student(session1_students, "GS-010", "Kavindi Silva", {"ICT": 90, "English": 84})
    save_students(session1_students, file_path=file_path)

    # Session 2: Simulate restart by loading fresh from disk
    session2_students = load_students(file_path=file_path)
    assert len(session2_students) == 1
    assert session2_students[0]["student_id"] == "GS-010"
    assert session2_students[0]["average"] == 87.0

    # Delete in Session 2 and persist
    assert delete_student(session2_students, "GS-010") is True
    save_students(session2_students, file_path=file_path)

    # Session 3: Verify deletion persisted
    assert load_students(file_path=file_path) == []
