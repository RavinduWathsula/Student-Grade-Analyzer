"""Unit tests for GradeSphere/core/student_manager.py."""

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


def test_add_student_and_prevent_duplicate_ids():
    students = []
    created = add_student(
        students,
        "GS-001",
        "Alex Perera",
        {"Mathematics": 80, "Science": 70},
    )

    assert created["student_id"] == "GS-001"
    assert created["student_name"] == "Alex Perera"
    assert created["total"] == 150.0
    assert created["average"] == 75.0
    assert created["grade"] == "A"
    assert created["status"] == "Pass"
    assert len(get_all_students(students)) == 1

    # Duplicate ID rejected (case-insensitive)
    with pytest.raises(ValueError):
        add_student(students, "gs-001", "Another Student", {"Math": 60})


def test_update_student_recalculates_performance():
    students = []
    add_student(students, "GS-001", "Alex Perera", {"Math": 80, "Science": 80})

    updated = update_student(
        students,
        "GS-001",
        student_name="Alex D. Perera",
        subjects={"Math": 80, "Science": 35},
    )
    assert updated["student_name"] == "Alex D. Perera"
    assert updated["total"] == 115.0
    assert updated["average"] == 57.5
    assert updated["grade"] == "C"
    assert updated["status"] == "Fail"

    with pytest.raises(ValueError):
        update_student(students, "GS-999", student_name="Ghost")


def test_get_search_delete_and_find_top_student():
    students = []
    assert find_top_student(students) is None

    add_student(students, "GS-001", "Alex Perera", {"Math": 75, "ICT": 85})
    add_student(students, "GS-002", "Nethmi Silva", {"Math": 92, "ICT": 96})
    add_student(students, "GS-003", "Kasun Fernando", {"Math": 35, "ICT": 55})

    assert get_student(students, "gs-002")["student_name"] == "Nethmi Silva"
    assert len(search_students(students, "silva")) == 1
    assert len(search_students(students, "")) == 3
    assert find_top_student(students)["student_id"] == "GS-002"

    assert delete_student(students, "GS-002") is True
    assert delete_student(students, "GS-002") is False
    assert find_top_student(students)["student_id"] == "GS-001"
    assert generate_next_student_id(students) == "GS-002"
