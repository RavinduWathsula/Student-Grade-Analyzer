"""Automated pytest unit tests for GradeSphere/core/student_manager.py."""

import pytest

from core.student_manager import (
    add_student,
    delete_student,
    find_top_student,
    generate_next_student_id,
    get_all_students,
    get_student,
    search_students,
    update_student,
)


def test_add_student(empty_students, sample_subjects):
    student = add_student(empty_students, "GS-001", "Alex Perera", sample_subjects)

    assert student["student_id"] == "GS-001"
    assert student["student_name"] == "Alex Perera"
    assert student["subjects"] == {
        "Mathematics": 82.0,
        "Science": 76.0,
        "English": 88.0,
        "ICT": 90.0,
        "History": 74.0,
    }
    assert student["total"] == 410.0
    assert student["average"] == 82.0
    assert student["grade"] == "A"
    assert student["status"] == "Pass"
    assert len(get_all_students(empty_students)) == 1


def test_duplicate_student_ids_rejected(sample_students):
    with pytest.raises(ValueError):
        add_student(sample_students, "GS-001", "Duplicate Exact", {"Math": 70})

    with pytest.raises(ValueError):
        add_student(sample_students, "gs-002", "Duplicate Lowercase", {"Math": 70})


def test_update_student(sample_students):
    updated = update_student(
        sample_students,
        "GS-001",
        student_name="Alex D. Perera",
        subjects={"Mathematics": 40, "Science": 40},
    )
    assert updated["student_name"] == "Alex D. Perera"
    assert updated["total"] == 80.0
    assert updated["average"] == 40.0
    assert updated["grade"] == "D"
    assert updated["status"] == "Pass"

    with pytest.raises(ValueError):
        update_student(sample_students, "GS-999", student_name="Nonexistent")


def test_delete_student(sample_students):
    initial_count = len(sample_students)
    assert delete_student(sample_students, "GS-003") is True
    assert len(sample_students) == initial_count - 1
    assert get_student(sample_students, "GS-003") is None
    assert delete_student(sample_students, "GS-003") is False


def test_search_students(sample_students):
    by_name = search_students(sample_students, "silva")
    assert len(by_name) == 1
    assert by_name[0]["student_id"] == "GS-002"

    by_id = search_students(sample_students, "gs-004")
    assert len(by_id) == 1
    assert by_id[0]["student_name"] == "Dineth Bandara"

    assert len(search_students(sample_students, "")) == len(sample_students)
    assert search_students(sample_students, "no-such-student") == []


def test_find_top_student(sample_students):
    top = find_top_student(sample_students)
    assert top is not None
    assert top["student_id"] == "GS-002"
    assert top["student_name"] == "Nethmi Silva"
    assert top["average"] == 94.0


def test_empty_student_lists(empty_students):
    assert get_all_students(empty_students) == []
    assert get_student(empty_students, "GS-001") is None
    assert search_students(empty_students, "Alex") == []
    assert delete_student(empty_students, "GS-001") is False
    assert find_top_student(empty_students) is None
    assert generate_next_student_id(empty_students) == "GS-001"
