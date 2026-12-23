"""Rule-based academic performance insights module for GradeSphere.

Computes straightforward, deterministic insights from real student records
using basic Python functions, lists, dictionaries, loops, and conditions.
(No AI or machine learning is used.)
"""

from config import PASS_MARK, WEAK_SUBJECT_THRESHOLD
from core.calculator import calculate_subject_averages, generate_class_summary


def find_highest_performing_student(student_summaries):
    """Find the student with the highest average mark among graded students.

    Args:
        student_summaries (list): List of summary dicts from generate_student_summary().

    Returns:
        dict | None: Summary dict of the highest-performing student, or None if none graded.
    """
    best_student = None
    for summary in student_summaries:
        if summary.get("subject_count", 0) == 0:
            continue
        if best_student is None:
            best_student = summary
        elif summary["average_marks"] > best_student["average_marks"]:
            best_student = summary
        elif (
            summary["average_marks"] == best_student["average_marks"]
            and summary["total_marks"] > best_student["total_marks"]
        ):
            best_student = summary
    return best_student


def find_lowest_performing_student(student_summaries):
    """Find the student with the lowest average mark among graded students.

    Args:
        student_summaries (list): List of summary dicts from generate_student_summary().

    Returns:
        dict | None: Summary dict of the lowest-performing student, or None if none graded.
    """
    lowest_student = None
    for summary in student_summaries:
        if summary.get("subject_count", 0) == 0:
            continue
        if lowest_student is None:
            lowest_student = summary
        elif summary["average_marks"] < lowest_student["average_marks"]:
            lowest_student = summary
        elif (
            summary["average_marks"] == lowest_student["average_marks"]
            and summary["total_marks"] < lowest_student["total_marks"]
        ):
            lowest_student = summary
    return lowest_student


def find_strongest_subject(subject_averages):
    """Find the subject with the highest class average.

    Args:
        subject_averages (dict): Mapping of {subject_name: average_score}.

    Returns:
        dict | None: {"subject": str, "average": float} or None if empty.
    """
    if not subject_averages:
        return None

    best_subject = None
    best_average = -1.0
    for subject, avg in subject_averages.items():
        if avg > best_average:
            best_average = avg
            best_subject = subject

    return {"subject": best_subject, "average": best_average}


def find_weakest_subject(subject_averages):
    """Find the subject with the lowest class average.

    Args:
        subject_averages (dict): Mapping of {subject_name: average_score}.

    Returns:
        dict | None: {"subject": str, "average": float} or None if empty.
    """
    if not subject_averages:
        return None

    weakest_subject = None
    weakest_average = 101.0
    for subject, avg in subject_averages.items():
        if avg < weakest_average:
            weakest_average = avg
            weakest_subject = subject

    return {"subject": weakest_subject, "average": weakest_average}


def find_students_needing_support(
    student_summaries,
    pass_mark=PASS_MARK,
    weak_threshold=WEAK_SUBJECT_THRESHOLD,
):
    """Highlight students who need academic support based on clear rules.

    A student is flagged for support if ANY of these rules apply:
      1. They have no recorded marks yet.
      2. They did not pass (average < pass_mark or any subject < pass_mark).
      3. Their overall average is below weak_threshold.
      4. They have one or more subjects scoring below weak_threshold.

    Returns:
        list: List of dicts sorted by average marks ascending (most urgent first).
    """
    support_list = []

    for summary in student_summaries:
        reasons = []

        if summary.get("subject_count", 0) == 0:
            reasons.append("No subject marks recorded yet")
        else:
            if not summary.get("passed", False):
                reasons.append(f"Failed pass rule (requires ≥ {pass_mark:.0f}% overall & per subject)")

            if summary["average_marks"] < weak_threshold:
                reasons.append(
                    f"Average ({summary['average_marks']:.1f}%) is below {weak_threshold:.0f}%"
                )

            weak_subjects = summary.get("weak_subjects", [])
            if len(weak_subjects) > 0:
                weak_names = [f"{item['subject']} ({item['mark']:.0f})" for item in weak_subjects]
                reasons.append("Weak in: " + ", ".join(weak_names))

        if len(reasons) > 0:
            support_list.append(
                {
                    "student_id": summary["student_id"],
                    "name": summary["name"],
                    "average_marks": summary["average_marks"],
                    "grade": summary["grade"],
                    "status": summary["status"],
                    "reasons": reasons,
                }
            )

    support_list.sort(key=lambda item: (item["average_marks"], item["name"].lower()))
    return support_list


def compare_student_averages(student_summaries, class_average):
    """Compare each graded student's average against the overall class average.

    Args:
        student_summaries (list): List of student summary dictionaries.
        class_average (float): Overall class average mark.

    Returns:
        list: List of comparison dicts sorted by student average descending.
    """
    comparisons = []
    for summary in student_summaries:
        if summary.get("subject_count", 0) == 0:
            continue

        avg = summary["average_marks"]
        difference = round(avg - class_average, 2)

        if difference > 0:
            standing = "Above Average"
        elif difference < 0:
            standing = "Below Average"
        else:
            standing = "At Average"

        comparisons.append(
            {
                "student_id": summary["student_id"],
                "name": summary["name"],
                "average_marks": avg,
                "class_average": class_average,
                "difference": difference,
                "standing": standing,
                "grade": summary["grade"],
                "passed": summary["passed"],
            }
        )

    comparisons.sort(key=lambda item: (-item["average_marks"], item["name"].lower()))
    return comparisons


def generate_academic_insights(
    students,
    grading_scale=None,
    pass_mark=PASS_MARK,
    weak_threshold=WEAK_SUBJECT_THRESHOLD,
):
    """Generate a complete dictionary of rule-based academic insights from student records.

    Args:
        students (list): List of student dictionaries.
        grading_scale (dict | None): Optional custom grading scale.
        pass_mark (float): Minimum required pass mark.
        weak_threshold (float): Cutoff below which subjects/averages need support.

    Returns:
        dict: Consolidated rule-based insights for display and reporting.
    """
    class_summary = generate_class_summary(
        students,
        grading_scale=grading_scale,
        pass_mark=pass_mark,
        weak_threshold=weak_threshold,
        top_n=max(1, len(students)) if isinstance(students, list) else 1,
    )
    subject_averages = calculate_subject_averages(students)
    student_summaries = class_summary["student_summaries"]

    highest_student = find_highest_performing_student(student_summaries)
    lowest_student = find_lowest_performing_student(student_summaries)
    strongest_subject = find_strongest_subject(subject_averages)
    weakest_subject = find_weakest_subject(subject_averages)
    students_needing_support = find_students_needing_support(
        student_summaries,
        pass_mark=pass_mark,
        weak_threshold=weak_threshold,
    )
    student_comparisons = compare_student_averages(
        student_summaries,
        class_summary["class_average"],
    )

    return {
        "total_students": class_summary["total_students"],
        "class_average": class_summary["class_average"],
        "passed_count": class_summary["passed_count"],
        "failed_count": class_summary["failed_count"],
        "pass_rate": class_summary["pass_rate"],
        "grade_distribution": class_summary["grade_distribution"],
        "subject_averages": subject_averages,
        "highest_student": highest_student,
        "lowest_student": lowest_student,
        "strongest_subject": strongest_subject,
        "weakest_subject": weakest_subject,
        "students_needing_support": students_needing_support,
        "student_comparisons": student_comparisons,
        "weak_subjects": class_summary["weak_subjects"],
    }
