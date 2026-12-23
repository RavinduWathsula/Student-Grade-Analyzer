"""Persistent local JSON storage for GradeSphere student records.

Features:
- Loads and saves student records from/to data/students.json using UTF-8.
- Automatically creates the JSON file if missing.
- Handles empty or corrupted JSON files safely (backing up corrupted files).
- Uses temporary-file + atomic os.replace() writes to prevent partial writes
  and accidental data loss.
- Contains NO grade calculation logic (strictly separated from core/).
"""

import json
import math
import os
import shutil
import tempfile
from pathlib import Path

from config import DEFAULT_SETTINGS, SETTINGS_FILE, STUDENTS_FILE


def ensure_storage_file(file_path=STUDENTS_FILE):
    """Ensure the parent directory and JSON storage file exist.

    If the file does not exist, creates it initialized with an empty JSON list [].
    """
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text("[]\n", encoding="utf-8")
    return path


def _backup_corrupted_file(path):
    """Copy a corrupted JSON file to a .corrupted.bak file before recovering."""
    backup_path = path.with_name(f"{path.name}.corrupted.bak")
    try:
        shutil.copy2(path, backup_path)
    except OSError:
        pass
    return backup_path


def _is_valid_student_dict(record):
    """Check basic structural integrity of a stored student dictionary."""
    if not isinstance(record, dict):
        return False
    student_id = record.get("student_id")
    student_name = record.get("student_name")
    subjects = record.get("subjects")
    if not isinstance(student_id, str) or not student_id.strip():
        return False
    if not isinstance(student_name, str) or not student_name.strip():
        return False
    if not isinstance(subjects, dict):
        return False
    return True


def load_students(file_path=STUDENTS_FILE):
    """Load student records from a local JSON file safely.

    - Automatically creates the JSON file (with []) if it does not exist.
    - Returns [] safely if the file is empty or contains invalid/corrupted JSON
      (backing up corrupted files so raw data is not silently lost).
    - Skips malformed entries while preserving valid student records.

    Returns:
        list[dict]: List of loaded student dictionaries.
    """
    path = ensure_storage_file(file_path)

    try:
        raw_text = path.read_text(encoding="utf-8").strip()
    except OSError:
        return []

    if not raw_text:
        return []

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        _backup_corrupted_file(path)
        return []

    if not isinstance(data, list):
        _backup_corrupted_file(path)
        return []

    valid_students = []
    seen_ids = set()
    for item in data:
        if not _is_valid_student_dict(item):
            continue
        id_key = item["student_id"].strip().lower()
        if id_key in seen_ids:
            continue
        seen_ids.add(id_key)
        valid_students.append(item)

    return valid_students


def save_students(students, file_path=STUDENTS_FILE):
    """Persist the complete list of student records safely using atomic replacement.

    Writes UTF-8 JSON to a temporary file in the same directory and atomically
    replaces the target file via os.replace() to prevent corruption on failure.

    Args:
        students (list): List of student dictionaries to save.
        file_path (Path | str): Destination JSON file path.

    Returns:
        Path: Path to the saved JSON file.

    Raises:
        ValueError: If students is not a list.
    """
    if not isinstance(students, list):
        raise ValueError("Students data must be a list of dictionaries.")

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    serialized = json.dumps(students, indent=2, ensure_ascii=False) + "\n"

    temp_fd, temp_name = tempfile.mkstemp(
        prefix=f"{path.stem}_",
        suffix=".tmp",
        dir=str(path.parent),
    )
    temp_path = Path(temp_name)
    try:
        with os.fdopen(temp_fd, "w", encoding="utf-8") as temp_file:
            temp_file.write(serialized)
            temp_file.flush()
            os.fsync(temp_file.fileno())
        os.replace(str(temp_path), str(path))
    except Exception:
        if temp_path.exists():
            try:
                temp_path.unlink()
            except OSError:
                pass
        raise

    return path


def save_new_student(student_record, file_path=STUDENTS_FILE):
    """Append a single new student record to JSON storage without losing existing records.

    Raises:
        ValueError: If the record is invalid or its student_id already exists.
    """
    if not _is_valid_student_dict(student_record):
        raise ValueError("Invalid student record structure.")

    existing = load_students(file_path=file_path)
    new_id = student_record["student_id"].strip().lower()
    for item in existing:
        if item["student_id"].strip().lower() == new_id:
            raise ValueError(
                f"Student ID '{student_record['student_id']}' already exists in storage."
            )

    existing.append(student_record)
    save_students(existing, file_path=file_path)
    return student_record


def update_stored_student(student_id, updated_record, file_path=STUDENTS_FILE):
    """Update an existing student record in JSON storage while preserving all other records.

    Raises:
        ValueError: If updated_record is invalid or student_id is not found.
    """
    if not _is_valid_student_dict(updated_record):
        raise ValueError("Invalid student record structure.")

    existing = load_students(file_path=file_path)
    target_id = str(student_id).strip().lower()

    updated = False
    for index, item in enumerate(existing):
        if item["student_id"].strip().lower() == target_id:
            existing[index] = updated_record
            updated = True
            break

    if not updated:
        raise ValueError(f"Student ID '{student_id}' not found in storage.")

    save_students(existing, file_path=file_path)
    return updated_record


def delete_stored_student(student_id, file_path=STUDENTS_FILE):
    """Delete a student record by ID from JSON storage while preserving all other records.

    Returns:
        bool: True if a record was deleted, False if not found.
    """
    existing = load_students(file_path=file_path)
    target_id = str(student_id).strip().lower()

    remaining = []
    deleted = False
    for item in existing:
        if item["student_id"].strip().lower() == target_id and not deleted:
            deleted = True
            continue
        remaining.append(item)

    if deleted:
        save_students(remaining, file_path=file_path)

    return deleted


def load_settings(file_path=SETTINGS_FILE):
    """Load saved preferences, falling back safely to the application defaults."""
    path = Path(file_path)
    try:
        values = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return _copy_default_settings()
    if not isinstance(values, dict):
        return _copy_default_settings()
    settings = _copy_default_settings()
    settings.update({key: values[key] for key in settings if key in values})
    if settings["theme"] not in ("Light", "Dark"):
        settings["theme"] = "Light"
    try:
        scale = settings["grading_scale"]
        if not isinstance(scale, dict) or set(scale) != {"A", "B", "C", "D", "F"}:
            raise ValueError
        scale = {grade: float(scale[grade]) for grade in ("A", "B", "C", "D", "F")}
        if not all(math.isfinite(mark) and 0 <= mark <= 100 for mark in scale.values()):
            raise ValueError
        if not (100 >= scale["A"] > scale["B"] > scale["C"] > scale["D"] > scale["F"] == 0):
            raise ValueError
        settings["grading_scale"] = scale
    except (TypeError, ValueError, KeyError):
        settings["grading_scale"] = dict(DEFAULT_SETTINGS["grading_scale"])
    for key in ("minimum_average", "minimum_subject_mark"):
        try:
            mark = float(settings[key])
            if not math.isfinite(mark) or not 0 <= mark <= 100:
                raise ValueError
            settings[key] = mark
        except (TypeError, ValueError):
            settings[key] = DEFAULT_SETTINGS[key]
    return settings


def _copy_default_settings():
    return {
        "theme": DEFAULT_SETTINGS["theme"],
        "grading_scale": dict(DEFAULT_SETTINGS["grading_scale"]),
        "minimum_average": DEFAULT_SETTINGS["minimum_average"],
        "minimum_subject_mark": DEFAULT_SETTINGS["minimum_subject_mark"],
    }


def save_settings(settings, file_path=SETTINGS_FILE):
    """Persist app preferences as readable UTF-8 JSON."""
    if not isinstance(settings, dict):
        raise ValueError("Settings must be provided as a dictionary.")
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path
