"""Student record and subject-mark management using lists and dictionaries.

All functions operate on a plain Python list of student dictionaries:
    [
        {
            "student_id": "GS-001",
            "name": "Alex Perera",
            "marks": {"Mathematics": 85.0, "Science": 78.0}
        },
        ...
    ]
"""

from core.calculator import validate_mark, validate_marks_dict


def _validate_students_list(students):
    """Ensure the student collection is a list."""
    if not isinstance(students, list):
        raise ValueError("Students collection must be a list of dictionaries.")


def _validate_non_empty_text(value, field_name):
    """Ensure a text field (such as ID, name, or subject) is a non-empty string."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value.strip()


def find_student_by_id(students, student_id):
    """Find and return a student dictionary by ID (case-insensitive).

    Args:
        students (list): List of student dictionaries.
        student_id (str): Student identifier to look up.

    Returns:
        dict | None: Matching student dictionary, or None if not found.
    """
    _validate_students_list(students)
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
    """Generate the next unused sequential student ID using a while loop.

    Args:
        students (list): Existing list of student dictionaries.
        prefix (str): ID prefix (default "GS-").

    Returns:
        str: Next available ID such as "GS-001", "GS-002", etc.
    """
    _validate_students_list(students)
    clean_prefix = _validate_non_empty_text(prefix, "ID prefix")

    counter = 1
    candidate_id = f"{clean_prefix}{counter:03d}"
    while find_student_by_id(students, candidate_id) is not None:
        counter += 1
        candidate_id = f"{clean_prefix}{counter:03d}"

    return candidate_id


def add_student(students, student_id, name, marks=None):
    """Create and append a new student record to the students list.

    Args:
        students (list): Existing list of student dictionaries.
        student_id (str): Unique student identifier (e.g. "GS-001").
        name (str): Student's full name.
        marks (dict | None): Optional dictionary of {subject: mark}.

    Returns:
        dict: The newly created student dictionary.

    Raises:
        ValueError: If inputs are invalid or student_id already exists.
    """
    _validate_students_list(students)
    clean_id = _validate_non_empty_text(student_id, "Student ID")
    clean_name = _validate_non_empty_text(name, "Student name")

    if find_student_by_id(students, clean_id) is not None:
        raise ValueError(f"A student with ID '{clean_id}' already exists.")

    cleaned_marks = {} if marks is None else validate_marks_dict(marks)

    new_student = {
        "student_id": clean_id,
        "name": clean_name,
        "marks": cleaned_marks,
    }
    students.append(new_student)
    return new_student


def update_student_name(students, student_id, new_name):
    """Update the name of an existing student.

    Args:
        students (list): List of student dictionaries.
        student_id (str): ID of the student to update.
        new_name (str): New non-empty student name.

    Returns:
        dict: The updated student dictionary.

    Raises:
        ValueError: If the student is not found or the new name is invalid.
    """
    student = find_student_by_id(students, student_id)
    if student is None:
        raise ValueError(f"Student with ID '{student_id}' was not found.")

    student["name"] = _validate_non_empty_text(new_name, "Student name")
    return student


def delete_student(students, student_id):
    """Remove a student record from the students list by ID.

    Args:
        students (list): List of student dictionaries.
        student_id (str): ID of the student to delete.

    Returns:
        bool: True if a student was removed, False if not found.
    """
    _validate_students_list(students)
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


def add_or_update_subject_mark(students, student_id, subject, mark):
    """Add a new subject mark or update an existing subject mark for a student.

    Args:
        students (list): List of student dictionaries.
        student_id (str): Target student ID.
        subject (str): Subject name.
        mark (int | float): Score between 0 and 100.

    Returns:
        dict: The updated student dictionary.

    Raises:
        ValueError: If student is not found, subject is empty, or mark is invalid.
    """
    student = find_student_by_id(students, student_id)
    if student is None:
        raise ValueError(f"Student with ID '{student_id}' was not found.")

    clean_subject = _validate_non_empty_text(subject, "Subject name")
    validated_mark = validate_mark(mark)

    if "marks" not in student or not isinstance(student["marks"], dict):
        student["marks"] = {}

    student["marks"][clean_subject] = validated_mark
    return student


def update_student_marks(students, student_id, marks, replace=False):
    """Update multiple subject marks for an existing student.

    Args:
        students (list): List of student dictionaries.
        student_id (str): Target student ID.
        marks (dict): Dictionary of {subject: mark} to apply.
        replace (bool): If True, replaces all existing marks. If False, merges them.

    Returns:
        dict: The updated student dictionary.

    Raises:
        ValueError: If student is not found or marks are invalid.
    """
    student = find_student_by_id(students, student_id)
    if student is None:
        raise ValueError(f"Student with ID '{student_id}' was not found.")

    cleaned_marks = validate_marks_dict(marks)

    if replace or "marks" not in student or not isinstance(student["marks"], dict):
        student["marks"] = cleaned_marks
    else:
        for subject, score in cleaned_marks.items():
            student["marks"][subject] = score

    return student


def remove_subject_mark(students, student_id, subject):
    """Remove a subject from a student's marks dictionary.

    Args:
        students (list): List of student dictionaries.
        student_id (str): Target student ID.
        subject (str): Subject name to remove.

    Returns:
        dict: The updated student dictionary.

    Raises:
        ValueError: If student or subject is not found.
    """
    student = find_student_by_id(students, student_id)
    if student is None:
        raise ValueError(f"Student with ID '{student_id}' was not found.")

    clean_subject = _validate_non_empty_text(subject, "Subject name")
    marks = student.get("marks", {})

    if clean_subject not in marks:
        raise ValueError(
            f"Subject '{clean_subject}' was not found for student '{student['student_id']}'."
        )

    del marks[clean_subject]
    return student


def list_all_subjects(students):
    """Return a sorted list of all unique subjects recorded across all students.

    Args:
        students (list): List of student dictionaries.

    Returns:
        list: Sorted list of unique subject names.
    """
    _validate_students_list(students)
    subjects = []
    for student in students:
        if isinstance(student, dict) and isinstance(student.get("marks"), dict):
            for subject in student["marks"].keys():
                if subject not in subjects:
                    subjects.append(subject)

    subjects.sort()
    return subjects


def search_students(students, query):
    """Search students by partial student ID or name (case-insensitive).

    Args:
        students (list): List of student dictionaries.
        query (str): Search text. Empty query returns all students.

    Returns:
        list: List of matching student dictionaries.
    """
    _validate_students_list(students)
    if not isinstance(query, str):
        raise ValueError("Search query must be a string.")

    clean_query = query.strip().lower()
    if clean_query == "":
        return list(students)

    matches = []
    for student in students:
        if not isinstance(student, dict):
            continue
        student_id = str(student.get("student_id", "")).lower()
        name = str(student.get("name", "")).lower()
        if clean_query in student_id or clean_query in name:
            matches.append(student)

    return matches
