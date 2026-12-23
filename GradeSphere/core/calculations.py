"""Core marks calculation, grade assignment, and pass/fail determination.

Uses beginner-friendly Python variables, lists, dictionaries, loops,
functions, and clear conditional statements.
"""

from config import DEFAULT_GRADING_SCALE, PASS_MARK
from core.validators import (
    validate_mark,
    validate_marks_collection,
    validate_not_empty,
    validate_subjects_dict,
)


def calculate_total(marks):
    """Calculate the total sum of all subject marks.

    Args:
        marks (list | dict): Non-empty list of marks or {subject: mark} dictionary.

    Returns:
        float: Sum of marks rounded to 2 decimal places.

    Raises:
        ValueError: If marks is empty or contains invalid values.
    """
    validated_marks = validate_marks_collection(marks)

    total = 0.0
    for score in validated_marks:
        total += score

    return round(total, 2)


def calculate_average(marks):
    """Calculate the average mark across any positive number of subjects.

    Args:
        marks (list | dict): Non-empty list of marks or {subject: mark} dictionary.

    Returns:
        float: Average mark rounded to 2 decimal places.

    Raises:
        ValueError: If marks is empty or contains invalid values.
    """
    validated_marks = validate_marks_collection(marks)
    total = calculate_total(validated_marks)
    subject_count = len(validated_marks)

    average = total / subject_count
    return round(average, 2)


def calculate_grade(average, grading_scale=None):
    """Determine the letter grade for a given average mark.

    Uses the configurable grading policy from config.py:
        A : 75.0 – 100.0
        B : 65.0 – 74.99
        C : 55.0 – 64.99
        D : 40.0 – 54.99
        F : Below 40.0

    Args:
        average (int | float): Student's average score (0 to 100).
        grading_scale (dict | None): Optional custom {grade: min_score} scale.

    Returns:
        str: Assigned grade category ("A", "B", "C", "D", or "F").
    """
    valid_average = validate_mark(average)

    if grading_scale is None:
        scale = DEFAULT_GRADING_SCALE
        if valid_average >= scale["A"]:
            return "A"
        elif valid_average >= scale["B"]:
            return "B"
        elif valid_average >= scale["C"]:
            return "C"
        elif valid_average >= scale["D"]:
            return "D"
        else:
            return "F"

    # Support custom grading scales provided as a {grade: min_score} dictionary
    if not isinstance(grading_scale, dict) or len(grading_scale) == 0:
        raise ValueError("Grading scale must be a non-empty dictionary.")

    scale_pairs = []
    for label, min_score in grading_scale.items():
        clean_label = validate_not_empty(label, field_name="Grade label")
        valid_threshold = validate_mark(min_score)
        scale_pairs.append((clean_label, valid_threshold))

    scale_pairs.sort(key=lambda item: item[1], reverse=True)
    for label, min_score in scale_pairs:
        if valid_average >= min_score:
            return label

    return scale_pairs[-1][0]


def calculate_status(marks, average, pass_mark=PASS_MARK, min_subject_mark=None):
    """Determine whether a student receives 'Pass' or 'Fail'.

    The overall average must meet ``pass_mark``. Every subject must meet
    ``min_subject_mark`` (or ``pass_mark`` when no separate threshold is set).

    Args:
        marks (list | dict): Non-empty list of marks or {subject: mark} dictionary.
        average (int | float): Student's average score (0 to 100).
        pass_mark (int | float): Minimum required passing mark (default 40.0).

    Returns:
        str: "Pass" or "Fail".
    """
    validated_marks = validate_marks_collection(marks)
    valid_average = validate_mark(average)
    valid_average_mark = validate_mark(pass_mark)
    valid_subject_mark = validate_mark(
        pass_mark if min_subject_mark is None else min_subject_mark
    )

    if valid_average < valid_average_mark:
        return "Fail"

    for score in validated_marks:
        if score < valid_subject_mark:
            return "Fail"

    return "Pass"


def calculate_student_performance(
    subjects, grading_scale=None, pass_mark=PASS_MARK, min_subject_mark=None
):
    """Compute complete performance metrics from a student's subjects dictionary.

    Args:
        subjects (dict): Non-empty dictionary of {subject_name: mark}.
        grading_scale (dict | None): Optional custom grading scale.
        pass_mark (int | float): Minimum passing mark (default 40.0).

    Returns:
        dict: Dictionary containing validated subjects, total, average, grade, and status.
    """
    cleaned_subjects = validate_subjects_dict(subjects)
    total = calculate_total(cleaned_subjects)
    average = calculate_average(cleaned_subjects)
    grade = calculate_grade(average, grading_scale=grading_scale)
    status = calculate_status(
        cleaned_subjects, average, pass_mark=pass_mark,
        min_subject_mark=min_subject_mark,
    )

    return {
        "subjects": cleaned_subjects,
        "total": total,
        "average": average,
        "grade": grade,
        "status": status,
    }
