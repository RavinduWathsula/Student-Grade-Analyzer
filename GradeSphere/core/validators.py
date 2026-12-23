"""Input validation helpers for GradeSphere.

Validates student IDs, student names, subject names, numeric values,
and marks (0 to 100), while explicitly rejecting Booleans and empty inputs.
"""

import math

from config import MAX_MARK, MIN_MARK


def validate_not_empty(value, field_name="Input"):
    """Validate that a text input is a non-empty string.

    Args:
        value: Input value to check.
        field_name (str): Friendly label for error messages.

    Returns:
        str: Trimmed non-empty string.

    Raises:
        ValueError: If value is None, not a string, or blank.
    """
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} cannot be empty.")
    return value.strip()


def validate_student_id(student_id):
    """Validate a student ID (must be a non-empty string)."""
    return validate_not_empty(student_id, field_name="Student ID")


def validate_student_name(student_name):
    """Validate a student's name.

    Ensures the name is a non-empty string containing at least one letter.
    """
    clean_name = validate_not_empty(student_name, field_name="Student name")

    has_letter = False
    for char in clean_name:
        if char.isalpha():
            has_letter = True
            break

    if not has_letter:
        raise ValueError("Student name must contain at least one letter.")

    return clean_name


def validate_subject_name(subject_name):
    """Validate a subject name (must be a non-empty string with at least one letter)."""
    clean_subject = validate_not_empty(subject_name, field_name="Subject name")

    has_letter = False
    for char in clean_subject:
        if char.isalpha():
            has_letter = True
            break

    if not has_letter:
        raise ValueError("Subject name must contain at least one letter.")

    return clean_subject


def validate_numeric(value, field_name="Value"):
    """Validate that a value is a finite int or float (rejects Booleans).

    In Python, bool is a subclass of int (isinstance(True, int) is True),
    so we explicitly reject bool first.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field_name} must be a numeric value (int or float), got {value!r}.")

    numeric_value = float(value)
    if math.isnan(numeric_value) or math.isinf(numeric_value):
        raise ValueError(f"{field_name} must be a finite number.")

    return numeric_value


def validate_mark(mark):
    """Validate that a single mark is numeric and between 0 and 100 (inclusive).

    Args:
        mark: Numeric mark (int or float). Booleans and strings are rejected.

    Returns:
        float: Validated mark between MIN_MARK (0.0) and MAX_MARK (100.0).

    Raises:
        ValueError: If mark is non-numeric, Boolean, or outside 0..100.
    """
    numeric_mark = validate_numeric(mark, field_name="Mark")
    if numeric_mark < MIN_MARK or numeric_mark > MAX_MARK:
        raise ValueError(
            f"Mark must be between {MIN_MARK:.0f} and {MAX_MARK:.0f}, got {numeric_mark}."
        )
    return numeric_mark


def validate_subjects_dict(subjects):
    """Validate a non-empty dictionary of {subject_name: mark}.

    Args:
        subjects (dict): Mapping of subject names to marks (0..100).

    Returns:
        dict: Cleaned dictionary with validated subject names and float marks.

    Raises:
        ValueError: If subjects is not a dict, is empty, or has invalid entries.
    """
    if not isinstance(subjects, dict) or len(subjects) == 0:
        raise ValueError("Subjects must be a non-empty dictionary of {subject: mark}.")

    cleaned_subjects = {}
    for subject_name, mark in subjects.items():
        clean_subject = validate_subject_name(subject_name)
        validated_mark = validate_mark(mark)
        cleaned_subjects[clean_subject] = validated_mark

    return cleaned_subjects


def validate_marks_collection(marks):
    """Validate a non-empty list of marks or dictionary of {subject: mark}.

    Returns:
        list[float]: List of validated marks (each between 0 and 100).

    Raises:
        ValueError: If marks is empty, wrong type, or contains invalid marks.
    """
    if isinstance(marks, dict):
        cleaned_dict = validate_subjects_dict(marks)
        return list(cleaned_dict.values())

    if isinstance(marks, (list, tuple)):
        if len(marks) == 0:
            raise ValueError("Marks collection cannot be empty.")
        validated_list = []
        for score in marks:
            validated_list.append(validate_mark(score))
        return validated_list

    raise ValueError("Marks must be provided as a non-empty list or dictionary.")
