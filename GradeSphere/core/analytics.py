"""Rule-based academic analytics and insights engine for GradeSphere.

All calculations and observations are deterministic, rule-based analytics
computed strictly from actual student records (no AI or machine learning).
Safely handles missing subjects, empty datasets, and prevents division by zero.
"""

from config import DEFAULT_GRADING_SCALE, PASS_MARK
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
    """Calculate the average mark for each subject across students who have that subject.

    Handles missing subjects gracefully: each subject's average is divided ONLY
    by the number of students who actually took that subject.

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
        if counts[subject] > 0:
            averages[subject] = round(totals[subject] / counts[subject], 2)

    return averages


def get_top_students(students, limit=5):
    """Return up to `limit` students sorted by highest average, then total, then name."""
    if not students or limit < 1:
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


def find_strongest_subject(subject_performance):
    """Find the subject with the highest class average, or None if empty."""
    if not subject_performance:
        return None

    best_subject = None
    best_avg = -1.0
    for subject, avg in subject_performance.items():
        if avg > best_avg:
            best_avg = avg
            best_subject = subject

    return {"subject": best_subject, "average": best_avg}


def find_weakest_subject(subject_performance):
    """Find the subject with the lowest class average, or None if empty."""
    if not subject_performance:
        return None

    weakest_subject = None
    weakest_avg = 101.0
    for subject, avg in subject_performance.items():
        if avg < weakest_avg:
            weakest_avg = avg
            weakest_subject = subject

    return {"subject": weakest_subject, "average": weakest_avg}


def find_students_needing_support(
    students, pass_mark=PASS_MARK, support_threshold=55.0, min_subject_mark=None
):
    """Identify students needing academic support using clear deterministic rules.

    A student is flagged if ANY rule applies:
      1. Their status is 'Fail' under the configured overall and subject rules.
      2. Their overall average is strictly below support_threshold (default 55%).
      3. Any individual subject mark is strictly below pass_mark (40%).

    Returns:
        list[dict]: Flagged student summaries sorted by average ascending.
    """
    subject_threshold = pass_mark if min_subject_mark is None else min_subject_mark
    if not students:
        return []

    flagged = []
    for student in students:
        reasons = []
        avg = float(student.get("average", 0.0))
        status = student.get("status", "Fail")
        subjects = student.get("subjects", {})

        if status != "Pass":
            reasons.append(
                f"Failed pass rule (average ≥ {pass_mark:.0f}%, each subject ≥ {subject_threshold:.0f}%)"
            )

        if avg < support_threshold:
            reasons.append(f"Average ({avg:.1f}%) is below {support_threshold:.0f}%")

        low_subjects = [
            f"{subj} ({float(mark):.0f})"
            for subj, mark in subjects.items()
            if float(mark) < subject_threshold
        ]
        if low_subjects:
            reasons.append("Below subject threshold in: " + ", ".join(low_subjects))

        if reasons:
            flagged.append(
                {
                    "student_id": student.get("student_id", ""),
                    "student_name": student.get("student_name", ""),
                    "average": avg,
                    "grade": student.get("grade", "F"),
                    "status": status,
                    "reasons": reasons,
                }
            )

    flagged.sort(key=lambda item: (item["average"], item["student_name"].lower()))
    return flagged


def generate_grade_observation(grade_distribution, total_students):
    """Generate a clear rule-based sentence summarizing the grade distribution."""
    if total_students == 0 or not grade_distribution:
        return "No student records available yet to evaluate grade distribution."

    top_grade = None
    top_count = -1
    for grade, count in grade_distribution.items():
        if count > top_count:
            top_count = count
            top_grade = grade

    if top_count <= 0:
        return "No graded students recorded yet."

    pct = round((top_count / total_students) * 100, 1)
    high_achievers = grade_distribution.get("A", 0) + grade_distribution.get("B", 0)
    high_pct = round((high_achievers / total_students) * 100, 1)

    return (
        f"Most common category is Grade {top_grade} ({top_count} of {total_students} students, {pct:.1f}%). "
        f"{high_achievers} student(s) ({high_pct:.1f}%) earned Grade A or B."
    )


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


def get_analytics_summary(
    students, grading_scale=None, pass_mark=PASS_MARK, min_subject_mark=None
):
    """Compute all data for the 5 Analytics charts and 6 rule-based insights."""
    base = get_dashboard_metrics(students, grading_scale=grading_scale)
    subject_perf = base["subject_performance"]

    return {
        "total_students": base["total_students"],
        "passed_count": base["passed_count"],
        "failed_count": base["failed_count"],
        "class_average": base["class_average"],
        "pass_percentage": base["pass_percentage"],
        "grade_distribution": base["grade_distribution"],
        "subject_performance": subject_perf,
        "top_five_students": get_top_students(students, limit=5),
        "highest_student": base["top_student"],
        "strongest_subject": find_strongest_subject(subject_perf),
        "weakest_subject": find_weakest_subject(subject_perf),
        "students_needing_support": find_students_needing_support(
            students, pass_mark=pass_mark, min_subject_mark=min_subject_mark
        ),
        "grade_observation": generate_grade_observation(
            base["grade_distribution"], base["total_students"]
        ),
    }
