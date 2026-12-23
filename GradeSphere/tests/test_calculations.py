"""Unit tests for GradeSphere/core/calculations.py."""

import pytest

from core.calculations import (
    calculate_average,
    calculate_grade,
    calculate_status,
    calculate_student_performance,
    calculate_total,
)


def test_calculate_total_and_average():
    assert calculate_total([80, 90, 70]) == 240.0
    assert calculate_average([80, 90, 70]) == 80.0

    marks_dict = {"Mathematics": 80, "Science": 81, "English": 81}
    assert calculate_total(marks_dict) == 242.0
    assert calculate_average(marks_dict) == 80.67

    # Single subject supported
    assert calculate_total([55]) == 55.0
    assert calculate_average([55]) == 55.0


def test_calculate_total_and_average_reject_empty_and_invalid():
    for bad in ([], {}, [101], [-5], [True]):
        with pytest.raises(ValueError):
            calculate_total(bad)
        with pytest.raises(ValueError):
            calculate_average(bad)


@pytest.mark.parametrize(
    "average, expected_grade",
    [
        (100.0, "A"),
        (75.0, "A"),
        (74.99, "B"),
        (65.0, "B"),
        (64.99, "C"),
        (55.0, "C"),
        (54.99, "D"),
        (40.0, "D"),
        (39.99, "F"),
        (0.0, "F"),
    ],
)
def test_calculate_grade_default_policy_boundaries(average, expected_grade):
    assert calculate_grade(average) == expected_grade


def test_calculate_grade_custom_scale():
    custom = {"A": 85, "B": 70, "C": 50, "D": 40, "F": 0}
    assert calculate_grade(85, grading_scale=custom) == "A"
    assert calculate_grade(78, grading_scale=custom) == "B"
    assert calculate_grade(35, grading_scale=custom) == "F"


def test_calculate_status_pass_and_fail_rules():
    assert calculate_status([40, 40, 40], 40.0) == "Pass"
    assert calculate_status({"Math": 90, "Science": 85}, 87.5) == "Pass"

    # High average but one subject < 40 must Fail
    assert calculate_status({"Math": 95, "Science": 39.99}, 67.5) == "Fail"

    # Average < 40 must Fail
    assert calculate_status([35, 38, 39], 37.33) == "Fail"


def test_calculate_student_performance():
    result = calculate_student_performance({"Mathematics": 80, "Science": 70, "ICT": 90})
    assert result["total"] == 240.0
    assert result["average"] == 80.0
    assert result["grade"] == "A"
    assert result["status"] == "Pass"
