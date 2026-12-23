"""Marks calculation, grade assignment, and pass/fail determination.

Uses basic Python variables, strings, integers, floats, Booleans,
if/else conditions, loops, functions, lists, and dictionaries.
"""

import math

from config import (
    DEFAULT_GRADING_SCALE,
    MAX_MARK,
    MIN_MARK,
    PASS_MARK,
    WEAK_SUBJECT_THRESHOLD,
)


def validate_mark(mark):
    """Validate that a single mark is a number between MIN_MARK (0) and MAX_MARK (100).

    Args:
        mark: Numeric score (int or float). Booleans are rejected.

    Returns:
        float: The validated mark as a float.

    Raises:
        ValueError: If the mark is not a valid number or is outside 0..100.
    """
    if isinstance(mark, bool) or not isinstance(mark, (int, float)):
        raise ValueError(f"Mark must be a number between {MIN_MARK} and {MAX_MARK}, got {mark!r}.")

    numeric_mark = float(mark)
    if math.isnan(numeric_mark) or math.isinf(numeric_mark):
        raise ValueError("Mark must be a finite number.")

    if numeric_mark < MIN_MARK or numeric_mark > MAX_MARK:
        raise ValueError(f"Mark must be between {MIN_MARK} and {MAX_MARK}, got {numeric_mark}.")

    return numeric_mark


def validate_marks_dict(marks):
    """Validate a dictionary mapping subject names (str) to marks (0..100).

    Args:
        marks (dict): Dictionary like {"Mathematics": 85, "Science": 78}.

    Returns:
        dict: Cleaned dictionary with stripped subject names and float marks.

    Raises:
        ValueError: If marks is not a dictionary or contains invalid subjects/scores.
    """
    if not isinstance(marks, dict):
        raise ValueError("Marks must be provided as a dictionary of {subject: mark}.")

    cleaned_marks = {}
    for subject, score in marks.items():
        if not isinstance(subject, str) or not subject.strip():
            raise ValueError(f"Subject name must be a non-empty string, got {subject!r}.")

        clean_subject = subject.strip()
        cleaned_marks[clean_subject] = validate_mark(score)

    return cleaned_marks


def validate_grading_scale(grading_scale):
    """Validate a configurable grading scale dictionary and sort it highest-first.

    Args:
        grading_scale (dict): Mapping of grade label to minimum score threshold,
            e.g. {"A": 80, "B": 65, "C": 50, "D": 40, "F": 0}.

    Returns:
        list: Sorted list of (grade_label, min_threshold) tuples, descending by threshold.

    Raises:
        ValueError: If the grading scale is empty or contains invalid labels/thresholds.
    """
    if not isinstance(grading_scale, dict) or len(grading_scale) == 0:
        raise ValueError("Grading scale must be a non-empty dictionary.")

    validated_pairs = []
    for grade_label, min_score in grading_scale.items():
        if not isinstance(grade_label, str) or not grade_label.strip():
            raise ValueError(f"Grade label must be a non-empty string, got {grade_label!r}.")

        validated_threshold = validate_mark(min_score)
        validated_pairs.append((grade_label.strip(), validated_threshold))

    # Sort from highest minimum score to lowest so if/else checks match properly
    validated_pairs.sort(key=lambda item: item[1], reverse=True)
    return validated_pairs


def calculate_total_marks(marks):
    """Calculate the sum of all subject marks for a student.

    Args:
        marks (dict): Dictionary of {subject: mark}.

    Returns:
        float: Total marks rounded to 2 decimal places (0.0 if marks is empty).
    """
    cleaned_marks = validate_marks_dict(marks)
    if len(cleaned_marks) == 0:
        return 0.0

    total = 0.0
    for score in cleaned_marks.values():
        total += score

    return round(total, 2)


def calculate_average_marks(marks):
    """Calculate the average mark across all subjects for a student.

    Args:
        marks (dict): Dictionary of {subject: mark}.

    Returns:
        float: Average mark rounded to 2 decimal places (0.0 if marks is empty).
    """
    cleaned_marks = validate_marks_dict(marks)
    subject_count = len(cleaned_marks)
    if subject_count == 0:
        return 0.0

    total = calculate_total_marks(cleaned_marks)
    average = total / subject_count
    return round(average, 2)


def assign_grade(average, grading_scale=None):
    """Assign a letter grade based on a student's average mark.

    Default scale boundaries (configurable in config.py / Settings):
        A : 75.0 - 100.0
        B : 65.0 - 74.99
        C : 55.0 - 64.99
        D : 40.0 - 54.99
        F :  0.0 - 39.99 (Below 40)

    Args:
        average (int | float): Average score between 0 and 100.
        grading_scale (dict | None): Optional custom {grade: min_score} scale.

    Returns:
        str: Assigned grade category (e.g. "A", "B", "C", "D", "F").
    """
    validated_average = validate_mark(average)
    scale_to_use = DEFAULT_GRADING_SCALE if grading_scale is None else grading_scale
    sorted_scale = validate_grading_scale(scale_to_use)

    for grade_label, min_score in sorted_scale:
        if validated_average >= min_score:
            return grade_label

    # Fallback to the lowest grade category if scale does not start at 0
    return sorted_scale[-1][0]


def is_passing(marks, pass_mark=PASS_MARK):
    """Determine whether a student passes as a Boolean value.

    Pass/Fail Rule:
        A student passes (True) ONLY IF:
        1. They have at least one recorded subject mark, AND
        2. Their overall average mark is >= pass_mark (default 40.0), AND
        3. Every individual subject mark is >= pass_mark (default 40.0).

    Args:
        marks (dict): Dictionary of {subject: mark}.
        pass_mark (int | float): Minimum required score to pass (0..100).

    Returns:
        bool: True if the student passes, False otherwise.
    """
    cleaned_marks = validate_marks_dict(marks)
    threshold = validate_mark(pass_mark)

    if len(cleaned_marks) == 0:
        return False

    average = calculate_average_marks(cleaned_marks)
    if average < threshold:
        return False

    for score in cleaned_marks.values():
        if score < threshold:
            return False

    return True


def determine_pass_fail(marks, pass_mark=PASS_MARK):
    """Return 'Pass' or 'Fail' using the consistent pass/fail rule.

    Args:
        marks (dict): Dictionary of {subject: mark}.
        pass_mark (int | float): Minimum required score to pass (0..100).

    Returns:
        str: "Pass" if is_passing() is True, otherwise "Fail".
    """
    if is_passing(marks, pass_mark=pass_mark):
        return "Pass"
    return "Fail"


def find_weak_subjects(marks, threshold=WEAK_SUBJECT_THRESHOLD):
    """Find subjects where a student scored strictly below the given threshold.

    Args:
        marks (dict): Dictionary of {subject: mark}.
        threshold (int | float): Cutoff score below which a subject is weak (default 50.0).

    Returns:
        list: List of dicts [{"subject": str, "mark": float}] sorted lowest mark first.
    """
    cleaned_marks = validate_marks_dict(marks)
    cutoff = validate_mark(threshold)

    weak_list = []
    for subject, score in cleaned_marks.items():
        if score < cutoff:
            weak_list.append({"subject": subject, "mark": score})

    weak_list.sort(key=lambda item: (item["mark"], item["subject"]))
    return weak_list


def calculate_subject_averages(students):
    """Calculate the class average mark for every recorded subject.

    Args:
        students (list): List of student dictionaries.

    Returns:
        dict: Dictionary mapping subject name (str) to rounded class average (float),
            sorted alphabetically by subject name.
    """
    if not isinstance(students, list):
        raise ValueError("Students must be provided as a list of dictionaries.")

    if len(students) == 0:
        return {}

    subject_totals = {}
    subject_counts = {}

    for student in students:
        if not isinstance(student, dict):
            raise ValueError("Each student record must be a dictionary.")
        cleaned_marks = validate_marks_dict(student.get("marks", {}))

        for subject, score in cleaned_marks.items():
            if subject not in subject_totals:
                subject_totals[subject] = 0.0
                subject_counts[subject] = 0
            subject_totals[subject] += score
            subject_counts[subject] += 1

    averages = {}
    for subject in sorted(subject_totals.keys()):
        averages[subject] = round(subject_totals[subject] / subject_counts[subject], 2)

    return averages


def find_class_weak_subjects(students, threshold=WEAK_SUBJECT_THRESHOLD):
    """Find subjects across all students whose class average is below the threshold.

    Args:
        students (list): List of student dictionaries.
        threshold (int | float): Cutoff average below which a subject is weak.

    Returns:
        list: List of dicts [{"subject": str, "average": float, "student_count": int}]
            sorted from lowest class average to highest.
    """
    if not isinstance(students, list):
        raise ValueError("Students must be provided as a list of dictionaries.")

    cutoff = validate_mark(threshold)
    if len(students) == 0:
        return []

    subject_totals = {}
    subject_counts = {}

    for student in students:
        if not isinstance(student, dict):
            raise ValueError("Each student record must be a dictionary.")
        cleaned_marks = validate_marks_dict(student.get("marks", {}))

        for subject, score in cleaned_marks.items():
            if subject not in subject_totals:
                subject_totals[subject] = 0.0
                subject_counts[subject] = 0
            subject_totals[subject] += score
            subject_counts[subject] += 1

    weak_subjects = []
    for subject, total_score in subject_totals.items():
        count = subject_counts[subject]
        subject_avg = round(total_score / count, 2)
        if subject_avg < cutoff:
            weak_subjects.append(
                {
                    "subject": subject,
                    "average": subject_avg,
                    "student_count": count,
                }
            )

    weak_subjects.sort(key=lambda item: (item["average"], item["subject"]))
    return weak_subjects


def generate_student_summary(
    student,
    grading_scale=None,
    pass_mark=PASS_MARK,
    weak_threshold=WEAK_SUBJECT_THRESHOLD,
):
    """Generate a complete performance summary dictionary for a single student.

    Args:
        student (dict): Student record containing 'student_id', 'name', and 'marks'.
        grading_scale (dict | None): Optional custom grading scale.
        pass_mark (int | float): Minimum score required to pass.
        weak_threshold (int | float): Threshold below which subjects are flagged weak.

    Returns:
        dict: Structured performance summary for the student.

    Raises:
        ValueError: If student is not a valid dictionary.
    """
    if not isinstance(student, dict):
        raise ValueError("Student record must be a dictionary.")

    student_id = str(student.get("student_id", "")).strip()
    name = str(student.get("name", "")).strip()
    cleaned_marks = validate_marks_dict(student.get("marks", {}))

    subject_count = len(cleaned_marks)
    total_marks = calculate_total_marks(cleaned_marks)
    average_marks = calculate_average_marks(cleaned_marks)
    passed = is_passing(cleaned_marks, pass_mark=pass_mark)
    status = "Pass" if passed else "Fail"
    weak_subjects = find_weak_subjects(cleaned_marks, threshold=weak_threshold)

    if subject_count == 0:
        grade = "N/A"
        highest_subject = None
        lowest_subject = None
    else:
        grade = assign_grade(average_marks, grading_scale=grading_scale)

        best_subject_name = None
        best_score = -1.0
        worst_subject_name = None
        worst_score = 101.0

        for subject, score in cleaned_marks.items():
            if score > best_score:
                best_score = score
                best_subject_name = subject
            if score < worst_score:
                worst_score = score
                worst_subject_name = subject

        highest_subject = {"subject": best_subject_name, "mark": best_score}
        lowest_subject = {"subject": worst_subject_name, "mark": worst_score}

    return {
        "student_id": student_id,
        "name": name,
        "subject_count": subject_count,
        "marks": cleaned_marks,
        "total_marks": total_marks,
        "average_marks": average_marks,
        "grade": grade,
        "passed": passed,
        "status": status,
        "highest_subject": highest_subject,
        "lowest_subject": lowest_subject,
        "weak_subjects": weak_subjects,
    }


def find_top_performers(
    students,
    top_n=3,
    grading_scale=None,
    pass_mark=PASS_MARK,
    weak_threshold=WEAK_SUBJECT_THRESHOLD,
):
    """Find the top-performing students ranked by average marks (highest first).

    Students with no recorded marks are excluded from top performers.

    Args:
        students (list): List of student dictionaries.
        top_n (int): Maximum number of top performers to return (must be >= 1).
        grading_scale (dict | None): Optional custom grading scale.
        pass_mark (int | float): Minimum score required to pass.
        weak_threshold (int | float): Weak subject cutoff score.

    Returns:
        list: List of student summary dictionaries, highest average first.
    """
    if not isinstance(students, list):
        raise ValueError("Students must be provided as a list of dictionaries.")

    if isinstance(top_n, bool) or not isinstance(top_n, int) or top_n < 1:
        raise ValueError("top_n must be a positive integer (>= 1).")

    if len(students) == 0:
        return []

    evaluated = []
    for student in students:
        summary = generate_student_summary(
            student,
            grading_scale=grading_scale,
            pass_mark=pass_mark,
            weak_threshold=weak_threshold,
        )
        if summary["subject_count"] > 0:
            evaluated.append(summary)

    # Sort by average descending, then total descending, then name ascending
    evaluated.sort(
        key=lambda item: (-item["average_marks"], -item["total_marks"], item["name"].lower())
    )
    return evaluated[:top_n]


def generate_class_summary(
    students,
    grading_scale=None,
    pass_mark=PASS_MARK,
    weak_threshold=WEAK_SUBJECT_THRESHOLD,
    top_n=3,
):
    """Generate a full performance overview for a list of students.

    Args:
        students (list): List of student dictionaries.
        grading_scale (dict | None): Optional custom grading scale.
        pass_mark (int | float): Minimum score required to pass.
        weak_threshold (int | float): Weak subject cutoff score.
        top_n (int): Number of top performers to include.

    Returns:
        dict: Class-level statistics, grade distribution, top performers,
            weak subjects, and individual student summaries.
    """
    if not isinstance(students, list):
        raise ValueError("Students must be provided as a list of dictionaries.")

    scale_to_use = DEFAULT_GRADING_SCALE if grading_scale is None else grading_scale
    sorted_scale = validate_grading_scale(scale_to_use)

    grade_distribution = {}
    for grade_label, _ in sorted_scale:
        grade_distribution[grade_label] = 0

    if len(students) == 0:
        return {
            "total_students": 0,
            "passed_count": 0,
            "failed_count": 0,
            "pass_rate": 0.0,
            "class_average": 0.0,
            "grade_distribution": grade_distribution,
            "top_performers": [],
            "weak_subjects": [],
            "student_summaries": [],
        }

    student_summaries = []
    passed_count = 0
    failed_count = 0
    total_average_sum = 0.0
    graded_student_count = 0

    for student in students:
        summary = generate_student_summary(
            student,
            grading_scale=scale_to_use,
            pass_mark=pass_mark,
            weak_threshold=weak_threshold,
        )
        student_summaries.append(summary)

        if summary["passed"]:
            passed_count += 1
        else:
            failed_count += 1

        if summary["subject_count"] > 0:
            total_average_sum += summary["average_marks"]
            graded_student_count += 1
            grade_key = summary["grade"]
            if grade_key in grade_distribution:
                grade_distribution[grade_key] += 1

    total_students = len(students)
    pass_rate = round((passed_count / total_students) * 100, 2)
    class_average = (
        round(total_average_sum / graded_student_count, 2)
        if graded_student_count > 0
        else 0.0
    )

    top_performers = find_top_performers(
        students,
        top_n=top_n,
        grading_scale=scale_to_use,
        pass_mark=pass_mark,
        weak_threshold=weak_threshold,
    )
    weak_subjects = find_class_weak_subjects(students, threshold=weak_threshold)

    return {
        "total_students": total_students,
        "passed_count": passed_count,
        "failed_count": failed_count,
        "pass_rate": pass_rate,
        "class_average": class_average,
        "grade_distribution": grade_distribution,
        "top_performers": top_performers,
        "weak_subjects": weak_subjects,
        "student_summaries": student_summaries,
    }
