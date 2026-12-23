"""Automated pytest unit tests for GradeSphere/core/validators.py."""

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


def test_reject_negative_marks():
    for score in (-1, -0.01, -50, -100):
        with pytest.raises(ValueError):
            validate_mark(score)


def test_reject_marks_above_100():
    for score in (100.01, 101, 150, 999):
        with pytest.raises(ValueError):
            validate_mark(score)


def test_reject_string_instead_of_numeric_marks():
    for score in ("85", "100", "abc", "", " "):
        with pytest.raises(ValueError):
            validate_mark(score)


def test_reject_boolean_marks():
    for score in (True, False):
        with pytest.raises(ValueError):
            validate_mark(score)
        with pytest.raises(ValueError):
            validate_numeric(score)


def test_reject_empty_or_invalid_subject_name():
    for name in ("", "   ", None, 123, "1234", "!!!"):
        with pytest.raises(ValueError):
            validate_subject_name(name)


def test_reject_empty_or_invalid_student_name():
    for name in ("", "   ", None, 456, "9876", "---"):
        with pytest.raises(ValueError):
            validate_student_name(name)


def test_reject_empty_subject_collections():
    for empty in ({}, [], ()):
        with pytest.raises(ValueError):
            validate_marks_collection(empty)

    with pytest.raises(ValueError):
        validate_subjects_dict({})


def test_reject_invalid_numeric_inputs():
    for invalid in (None, [], {}, float("nan"), float("inf"), float("-inf"), "42"):
        with pytest.raises(ValueError):
            validate_numeric(invalid)


def test_accept_valid_inputs():
    assert validate_not_empty("  hello ") == "hello"
    assert validate_student_id(" GS-001 ") == "GS-001"
    assert validate_student_name("  Nethmi Silva ") == "Nethmi Silva"
    assert validate_subject_name("  Mathematics ") == "Mathematics"
    assert validate_mark(0) == 0.0
    assert validate_mark(40) == 40.0
    assert validate_mark(100) == 100.0
    assert validate_subjects_dict({" Math ": 75, "ICT": 88.5}) == {"Math": 75.0, "ICT": 88.5}
