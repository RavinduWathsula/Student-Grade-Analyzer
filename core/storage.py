"""Local JSON storage helpers for students, settings, and activity logs.

Handles missing, empty, or corrupted JSON files safely without crashing
the desktop application on startup.
"""

import json
from datetime import datetime
from pathlib import Path

from config import (
    ACTIVITY_FILE,
    DEFAULT_GRADING_SCALE,
    DEFAULT_SUBJECTS,
    PASS_MARK,
    SETTINGS_FILE,
    STUDENTS_FILE,
    WEAK_SUBJECT_THRESHOLD,
)
from core.calculator import validate_grading_scale, validate_mark, validate_marks_dict


def _sanitize_student_record(record):
    """Validate and clean a single student dictionary loaded from JSON.

    Returns a clean student dict, or None if the record is malformed.
    """
    if not isinstance(record, dict):
        return None

    student_id = record.get("student_id")
    name = record.get("name")
    if not isinstance(student_id, str) or not student_id.strip():
        return None
    if not isinstance(name, str) or not name.strip():
        return None

    raw_marks = record.get("marks", {})
    try:
        cleaned_marks = validate_marks_dict(raw_marks)
    except ValueError:
        cleaned_marks = {}

    return {
        "student_id": student_id.strip(),
        "name": name.strip(),
        "marks": cleaned_marks,
    }


def load_students(file_path=STUDENTS_FILE):
    """Load the list of student dictionaries from a JSON file safely.

    If the file is missing, empty, unreadable, or contains invalid JSON,
    returns an empty list instead of crashing the application.
    """
    path = Path(file_path)
    if not path.exists():
        return []

    try:
        raw_text = path.read_text(encoding="utf-8").strip()
        if not raw_text:
            return []
        data = json.loads(raw_text)
    except (OSError, json.JSONDecodeError):
        return []

    if not isinstance(data, list):
        return []

    valid_students = []
    seen_ids = set()
    for item in data:
        cleaned = _sanitize_student_record(item)
        if cleaned is None:
            continue
        id_key = cleaned["student_id"].lower()
        if id_key in seen_ids:
            continue
        seen_ids.add(id_key)
        valid_students.append(cleaned)

    return valid_students


def save_students(students, file_path=STUDENTS_FILE):
    """Save the list of student dictionaries to a local JSON file."""
    if not isinstance(students, list):
        raise ValueError("Students must be a list of dictionaries.")

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(students, indent=2), encoding="utf-8")
    return path


def get_default_settings():
    """Return a fresh copy of the default application settings."""
    return {
        "appearance_mode": "Light",
        "pass_mark": PASS_MARK,
        "weak_subject_threshold": WEAK_SUBJECT_THRESHOLD,
        "grading_scale": dict(DEFAULT_GRADING_SCALE),
        "subjects": list(DEFAULT_SUBJECTS),
    }


def load_settings(file_path=SETTINGS_FILE):
    """Load saved application settings from JSON, falling back to defaults."""
    defaults = get_default_settings()
    path = Path(file_path)
    if not path.exists():
        return defaults

    try:
        raw_text = path.read_text(encoding="utf-8").strip()
        if not raw_text:
            return defaults
        loaded = json.loads(raw_text)
        if not isinstance(loaded, dict):
            return defaults
    except (OSError, json.JSONDecodeError):
        return defaults

    merged = dict(defaults)
    mode = loaded.get("appearance_mode")
    if isinstance(mode, str) and mode.strip().lower() in ("light", "dark"):
        merged["appearance_mode"] = "Dark" if mode.strip().lower() == "dark" else "Light"

    for key in ("pass_mark", "weak_subject_threshold"):
        if key in loaded:
            try:
                merged[key] = validate_mark(loaded[key])
            except ValueError:
                pass

    if isinstance(loaded.get("grading_scale"), dict) and len(loaded["grading_scale"]) > 0:
        try:
            validate_grading_scale(loaded["grading_scale"])
            merged["grading_scale"] = {
                str(k).strip(): float(v) for k, v in loaded["grading_scale"].items()
            }
        except ValueError:
            pass

    loaded_subjects = loaded.get("subjects", [])
    if isinstance(loaded_subjects, list):
        subject_names = list(DEFAULT_SUBJECTS)
        seen_subjects = {name.casefold() for name in subject_names}
        for subject in loaded_subjects:
            if isinstance(subject, str) and subject.strip():
                clean_subject = subject.strip()
                if clean_subject.casefold() not in seen_subjects:
                    subject_names.append(clean_subject)
                    seen_subjects.add(clean_subject.casefold())
        merged["subjects"] = subject_names

    return merged


def save_settings(settings, file_path=SETTINGS_FILE):
    """Persist application settings to JSON."""
    if not isinstance(settings, dict):
        raise ValueError("Settings must be a dictionary.")

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings, indent=2), encoding="utf-8")
    return path


def load_activity_log(file_path=ACTIVITY_FILE, limit=20):
    """Load recent student activity entries safely (most recent first)."""
    path = Path(file_path)
    if not path.exists():
        return []

    try:
        raw_text = path.read_text(encoding="utf-8").strip()
        if not raw_text:
            return []
        entries = json.loads(raw_text)
        if not isinstance(entries, list):
            return []
        return entries[:limit]
    except (OSError, json.JSONDecodeError):
        return []


def append_activity(message, category="Info", file_path=ACTIVITY_FILE, max_entries=50):
    """Record a timestamped activity item at the top of the activity log."""
    entries = load_activity_log(file_path=file_path, limit=max_entries)
    new_entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "category": str(category),
        "message": str(message),
    }
    entries.insert(0, new_entry)
    entries = entries[:max_entries]

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(entries, indent=2), encoding="utf-8")
    return new_entry


def get_sample_students():
    """Return a realistic beginner-friendly dataset for testing the dashboard."""
    return [
        {
            "student_id": "GS-001",
            "name": "Alex Perera",
            "marks": {
                "Mathematics": 86.0,
                "Science": 82.0,
                "English": 88.0,
                "ICT": 92.0,
                "History": 76.0,
            },
        },
        {
            "student_id": "GS-002",
            "name": "Nethmi Silva",
            "marks": {
                "Mathematics": 94.0,
                "Science": 91.0,
                "English": 96.0,
                "ICT": 95.0,
                "History": 89.0,
            },
        },
        {
            "student_id": "GS-003",
            "name": "Kasun Fernando",
            "marks": {
                "Mathematics": 36.0,
                "Science": 44.0,
                "English": 58.0,
                "ICT": 52.0,
                "History": 41.0,
            },
        },
        {
            "student_id": "GS-004",
            "name": "Tharushi Jayawardena",
            "marks": {
                "Mathematics": 72.0,
                "Science": 68.0,
                "English": 79.0,
                "ICT": 84.0,
                "History": 65.0,
            },
        },
        {
            "student_id": "GS-005",
            "name": "Dineth Bandara",
            "marks": {
                "Mathematics": 55.0,
                "Science": 52.0,
                "English": 61.0,
                "ICT": 64.0,
                "History": 48.0,
            },
        },
        {
            "student_id": "GS-006",
            "name": "Kavindi Wickramasinghe",
            "marks": {
                "Mathematics": 88.0,
                "Science": 85.0,
                "English": 81.0,
                "ICT": 90.0,
                "History": 84.0,
            },
        },
    ]
