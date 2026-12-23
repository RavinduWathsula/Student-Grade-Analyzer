"""Unit tests for GradeSphere/core/validators.py."""

import pytest

from core.validators import (
    validate_mark,
    validate_marks_collection,
    validate_not_empty,
    validate_numeric,
    validate_student_id,
    validate_student_name,
    validate_subject_name,
    validate_subjects_dict,
)


def test_validate_not_empty_and_student_id():
    assert validate_not_empty("  Hello  ") == "Hello"
    assert validate_student_id(" GS-001 ") == "GS-001"

    for bad in ("", "   ", None, 123):
        with pytest.raises(ValueError):
            validate_not_empty(bad)


def test_validate_student_name_and_subject_name():
    assert validate_student_name("  Alex Perera ") == "Alex Perera"
    assert validate_subject_name("  Mathematics ") == "Mathematics"

    for bad_name in ("", "   ", "12345", "!!!", None):
        with pytest.raises(ValueError):
            validate_student_name(bad_name)
        with pytest.raises(ValueError):
            validate_subject_name(bad_name)


def test_validate_numeric_rejects_booleans_and_non_numbers():
    assert validate_numeric(0) == 0.0
    assert validate_numeric(87.5) == 87.5

    for invalid in (True, False, "85", None, [], {}, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            validate_numeric(invalid)


def test_validate_mark_range_0_to_100():
    assert validate_mark(0) == 0.0
    assert validate_mark(40.5) == 40.5
    assert validate_mark(100) == 100.0

    for invalid in (-1, -0.01, 100.01, 150, True, False, "90", None):
        with pytest.raises(ValueError):
            validate_mark(invalid)


def test_validate_subjects_dict_and_marks_collection():
    cleaned = validate_subjects_dict({" Math ": 80, "ICT": 95.5})
    assert cleaned == {"Math": 80.0, "ICT": 95.5}
    assert validate_marks_collection([70, 80, 90]) == [70.0, 80.0, 90.0]
    assert validate_marks_collection({"Math": 70, "Science": 80}) == [70.0, 80.0]

    for empty_or_bad in ({}, [], (), None, "80", {"Math": 105}, [True, 80]):
        with pytest.raises(ValueError):
            validate_marks_collection(empty_or_bad)
