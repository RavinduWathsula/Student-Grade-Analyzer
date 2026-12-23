"""Shared pytest fixtures for the GradeSphere unit test suite."""

import pytest

from core.student_manager import add_student


@pytest.fixture
def sample_subjects():
    """Return a valid dictionary of 5 subject marks."""
    return {
        "Mathematics": 82,
        "Science": 76,
        "English": 88,
        "ICT": 90,
        "History": 74,
    }


@pytest.fixture
def empty_students():
    """Return an empty student records list."""
    return []


@pytest.fixture
def sample_students():
    """Return a populated list of 4 student records spanning Pass and Fail cases."""
    students = []
    add_student(
        students,
        "GS-001",
        "Alex Perera",
        {"Mathematics": 80, "Science": 75, "English": 85},
    )
    add_student(
        students,
        "GS-002",
        "Nethmi Silva",
        {"Mathematics": 94, "Science": 92, "English": 96},
    )
    add_student(
        students,
        "GS-003",
        "Kasun Fernando",
        {"Mathematics": 35, "Science": 50, "English": 65},
    )
    add_student(
        students,
        "GS-004",
        "Dineth Bandara",
        {"Mathematics": 60, "Science": 58, "English": 62},
    )
    return students


@pytest.fixture
def custom_grading_scale():
    """Return a custom configurable grading scale for testing."""
    return {
        "A": 85.0,
        "B": 70.0,
        "C": 55.0,
        "D": 40.0,
        "F": 0.0,
    }
