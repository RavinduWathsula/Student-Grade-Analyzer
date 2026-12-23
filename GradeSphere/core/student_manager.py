"""Student record management using a list of dictionaries.

Each student record has the structure:
    {
        "student_id": "GS-001",
        "student_name": "Alex Perera",
        "subjects": {"Mathematics": 85.0, "Science": 78.0},
        "total": 163.0,
        "average": 81.5,
        "grade": "A",
        "status": "Pass"
    }
"""

from config import PASS_MARK
from core.calculations import calculate_student_performance
from core.validators import (
    validate_not_empty,
    validate_student_id,
    validate_student_name,
)


def _ensure_students_list(students):
    """Ensure the student collection is a Python list."""
    if not isinstance(students, list):
        raise ValueError("Students must be stored in a list of dictionaries.")


def get_student(students, student_id):
    """Find and return a student dictionary by unique ID (case-insensitive).

    Returns:
        dict | None: The matching student record, or None if not found.
    """
    _ensure_students_list(students)
    if not isinstance(student_id, str) or not student_id.strip():
        return None

    target_id = student_id.strip().lower()
    for student in students:
        if isinstance(student, dict):
            current_id = str(student.get("student_id", "")).strip().lower()
            if current_id == target_id:
                return student

    return None


def generate_next_student_id(students, prefix="GS-"):
    """Generate the next unused sequential student ID using a while loop."""
    _ensure_students_list(students)
    clean_prefix = validate_not_empty(prefix, field_name="ID prefix")

    number = 1
    candidate = f"{clean_prefix}{number:03d}"
    while get_student(students, candidate) is not None:
        number += 1
        candidate = f"{clean_prefix}{number:03d}"

    return candidate


def add_student(
    students,
    student_id,
    student_name,
    subjects,
    grading_scale=None,
    pass_mark=PASS_MARK,
    min_subject_mark=None,
):
    """Validate inputs, compute performance, and append a new student record.

    Raises:
        ValueError: If inputs are invalid or student_id already exists.
    """
    _ensure_students_list(students)
    clean_id = validate_student_id(student_id)
    clean_name = validate_student_name(student_name)

    if get_student(students, clean_id) is not None:
        raise ValueError(f"Duplicate student ID: '{clean_id}' already exists.")

    performance = calculate_student_performance(
        subjects,
        grading_scale=grading_scale,
        pass_mark=pass_mark,
        min_subject_mark=min_subject_mark,
    )

    student_record = {
        "student_id": clean_id,
        "student_name": clean_name,
        "subjects": performance["subjects"],
        "total": performance["total"],
        "average": performance["average"],
        "grade": performance["grade"],
        "status": performance["status"],
    }
    students.append(student_record)
    return student_record


def update_student(
    students,
    student_id,
    student_name=None,
    subjects=None,
    grading_scale=None,
    pass_mark=PASS_MARK,
    min_subject_mark=None,
):
    """Update an existing student's name and/or subjects and recalculate performance.

    Raises:
        ValueError: If student_id is not found or new values are invalid.
    """
    student = get_student(students, student_id)
    if student is None:
        raise ValueError(f"Student with ID '{student_id}' was not found.")

    if student_name is not None:
        student["student_name"] = validate_student_name(student_name)

    subjects_to_evaluate = student["subjects"] if subjects is None else subjects
    performance = calculate_student_performance(
        subjects_to_evaluate,
        grading_scale=grading_scale,
        pass_mark=pass_mark,
        min_subject_mark=min_subject_mark,
    )

    student["subjects"] = performance["subjects"]
    student["total"] = performance["total"]
    student["average"] = performance["average"]
    student["grade"] = performance["grade"]
    student["status"] = performance["status"]
    return student


def delete_student(students, student_id):
    """Delete a student record by ID.

    Returns:
        bool: True if a student was removed, False if no matching ID was found.
    """
    _ensure_students_list(students)
    if not isinstance(student_id, str) or not student_id.strip():
        return False

    target_id = student_id.strip().lower()
    for index, student in enumerate(students):
        if isinstance(student, dict):
            current_id = str(student.get("student_id", "")).strip().lower()
            if current_id == target_id:
                students.pop(index)
                return True

    return False


def get_all_students(students):
    """Return a list containing all student records."""
    _ensure_students_list(students)
    return list(students)


def search_students(students, query):
    """Search students by partial student_id or student_name (case-insensitive).

    Args:
        students (list): List of student dictionaries.
        query (str): Search keyword. An empty string returns all students.

    Returns:
        list: List of matching student dictionaries.
    """
    _ensure_students_list(students)
    if not isinstance(query, str):
        raise ValueError("Search query must be a string.")

    clean_query = query.strip().lower()
    if clean_query == "":
        return list(students)

    matches = []
    for student in students:
        if not isinstance(student, dict):
            continue
        sid = str(student.get("student_id", "")).lower()
        name = str(student.get("student_name", "")).lower()
        if clean_query in sid or clean_query in name:
            matches.append(student)

    return matches


def find_top_student(students):
    """Find and return the highest-performing student by average mark.

    Uses a simple loop and conditional comparisons. Returns None if students is empty.
    """
    _ensure_students_list(students)
    if len(students) == 0:
        return None

    top_student = students[0]
    for student in students[1:]:
        if student["average"] > top_student["average"]:
            top_student = student
        elif (
            student["average"] == top_student["average"]
            and student["total"] > top_student["total"]
        ):
            top_student = student

    return top_student
