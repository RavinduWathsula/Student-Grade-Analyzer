"""Rule-based academic analytics and dashboard metrics for GradeSphere.

Computes all class-level statistics strictly from actual student records
using basic Python functions, lists, dictionaries, loops, and conditions.
(No duplicated calculation logic inside UI files.)
"""

from config import DEFAULT_GRADING_SCALE
from core.student_manager import find_top_student


def calculate_class_average(students):
    """Calculate the overall average mark across all students (0.0 if empty)."""
    if not students:
        return 0.0

    total_avg = 0.0
    for student in students:
        total_avg += float(student.get("average", 0.0))

    return round(total_avg / len(students), 2)


def calculate_pass_percentage(students):
    """Calculate the percentage of students with status == 'Pass' (0.0 if empty)."""
    if not students:
        return 0.0

    passed = 0
    for student in students:
        if student.get("status") == "Pass":
            passed += 1

    return round((passed / len(students)) * 100, 2)


def calculate_grade_distribution(students, grading_scale=None):
    """Count how many students fall into each grade category (A, B, C, D, F)."""
    scale = DEFAULT_GRADING_SCALE if grading_scale is None else grading_scale
    distribution = {grade: 0 for grade in scale.keys()}

    for student in students:
        grade = student.get("grade")
        if grade in distribution:
            distribution[grade] += 1

    return distribution


def calculate_subject_performance(students):
    """Calculate the class average mark for every subject across all students.

    Returns:
        dict: {subject_name: average_score} sorted alphabetically.
    """
    if not students:
        return {}

    totals = {}
    counts = {}

    for student in students:
        subjects = student.get("subjects", {})
        if not isinstance(subjects, dict):
            continue
        for subject, mark in subjects.items():
            if subject not in totals:
                totals[subject] = 0.0
                counts[subject] = 0
            totals[subject] += float(mark)
            counts[subject] += 1

    averages = {}
    for subject in sorted(totals.keys()):
        averages[subject] = round(totals[subject] / counts[subject], 2)

    return averages


def get_top_students(students, limit=3):
    """Return up to `limit` students sorted by highest average, then total, then name."""
    if not students:
        return []

    ranked = sorted(
        students,
        key=lambda s: (
            -float(s.get("average", 0.0)),
            -float(s.get("total", 0.0)),
            str(s.get("student_name", "")).lower(),
        ),
    )
    return ranked[:limit]


def get_dashboard_metrics(students, grading_scale=None):
    """Compute all real-data metrics required by the GradeSphere Dashboard."""
    total_students = len(students)
    passed_count = sum(1 for s in students if s.get("status") == "Pass")
    failed_count = total_students - passed_count
    class_average = calculate_class_average(students)
    pass_percentage = calculate_pass_percentage(students)
    top_student = find_top_student(students)
    highest_average = float(top_student["average"]) if top_student else 0.0
    grade_distribution = calculate_grade_distribution(students, grading_scale=grading_scale)
    subject_performance = calculate_subject_performance(students)
    top_students = get_top_students(students, limit=3)
    recent_students = list(reversed(students[-5:])) if students else []

    return {
        "total_students": total_students,
        "passed_count": passed_count,
        "failed_count": failed_count,
        "class_average": class_average,
        "pass_percentage": pass_percentage,
        "highest_average": highest_average,
        "top_student": top_student,
        "grade_distribution": grade_distribution,
        "subject_performance": subject_performance,
        "top_students": top_students,
        "recent_students": recent_students,
    }
