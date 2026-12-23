"""Automated pytest unit tests for GradeSphere/core/calculations.py."""

import pytest

from core.calculations import (
    calculate_average,
    calculate_grade,
    calculate_status,
    calculate_student_performance,
    calculate_total,
)


# ------------------------------------------------------------------
# 1. Total & Average Calculations
# ------------------------------------------------------------------


def test_calculate_total_marks(sample_subjects):
    assert calculate_total(sample_subjects) == 410.0
    assert calculate_total([60, 70, 80]) == 210.0
    assert calculate_total([55]) == 55.0


def test_calculate_average_marks(sample_subjects):
    assert calculate_average(sample_subjects) == 82.0
    assert calculate_average([80, 81, 81]) == 80.67
    assert calculate_average([55]) == 55.0


def test_calculate_total_and_average_reject_empty_and_invalid():
    for invalid in ([], {}, [101], [-5], [True], {"Math": "80"}):
        with pytest.raises(ValueError):
            calculate_total(invalid)
        with pytest.raises(ValueError):
            calculate_average(invalid)


# ------------------------------------------------------------------
# 2. Grade Assignment & Exact Boundaries
# ------------------------------------------------------------------


def test_calculate_each_grade_category():
    assert calculate_grade(88) == "A"
    assert calculate_grade(70) == "B"
    assert calculate_grade(60) == "C"
    assert calculate_grade(45) == "D"
    assert calculate_grade(25) == "F"


@pytest.mark.parametrize(
    "boundary_value, expected_grade",
    [
        (0.0, "F"),
        (39.99, "F"),
        (40, "D"),
        (54.99, "D"),
        (55, "C"),
        (64.99, "C"),
        (65, "B"),
        (74.99, "B"),
        (75, "A"),
        (100, "A"),
    ],
)
def test_exact_grade_boundaries(boundary_value, expected_grade):
    assert calculate_grade(boundary_value) == expected_grade


def test_calculate_grade_with_custom_scale(custom_grading_scale):
    assert calculate_grade(85, grading_scale=custom_grading_scale) == "A"
    assert calculate_grade(84.99, grading_scale=custom_grading_scale) == "B"
    assert calculate_grade(70, grading_scale=custom_grading_scale) == "B"
    assert calculate_grade(39.99, grading_scale=custom_grading_scale) == "F"


# ------------------------------------------------------------------
# 3. Pass / Fail Rules
# ------------------------------------------------------------------


def test_pass_when_all_subjects_and_average_above_40(sample_subjects):
    avg = calculate_average(sample_subjects)
    assert calculate_status(sample_subjects, avg) == "Pass"


def test_fail_when_average_below_40():
    marks = {"Mathematics": 30, "Science": 35, "English": 38}
    avg = calculate_average(marks)
    assert avg < 40
    assert calculate_status(marks, avg) == "Fail"


def test_fail_when_one_subject_below_40_even_if_average_above_40():
    marks = {"Mathematics": 95, "Science": 90, "English": 39}
    avg = calculate_average(marks)
    assert avg > 40
    assert calculate_status(marks, avg) == "Fail"


def test_pass_when_marks_are_exactly_40():
    marks = {"Mathematics": 40, "Science": 40, "English": 40}
    avg = calculate_average(marks)
    assert avg == 40.0
    assert calculate_status(marks, avg) == "Pass"


def test_zero_perfect_and_just_below_pass_boundary():
    assert calculate_student_performance({"Math": 0})["status"] == "Fail"
    assert calculate_student_performance({"Math": 100})["status"] == "Pass"
    assert calculate_student_performance({"Math": 39.99})["status"] == "Fail"


# ------------------------------------------------------------------
# 4. Combined Student Performance Summary
# ------------------------------------------------------------------


def test_calculate_student_performance_pass(sample_subjects):
    result = calculate_student_performance(sample_subjects)
    assert result["total"] == 410.0
    assert result["average"] == 82.0
    assert result["grade"] == "A"
    assert result["status"] == "Pass"


def test_calculate_student_performance_fail_on_single_low_subject():
    result = calculate_student_performance({"Mathematics": 90, "Science": 39})
    assert result["total"] == 129.0
    assert result["average"] == 64.5
    assert result["grade"] == "C"
    assert result["status"] == "Fail"
