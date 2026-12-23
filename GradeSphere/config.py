"""Centralized configuration constants for GradeSphere.

Defines file paths, mark boundaries, passing criteria, and the configurable
default grading scale in one easy-to-read place.
"""

from pathlib import Path

# Application metadata
APP_NAME = "GradeSphere – Smart Student Performance Analyzer"
APP_VERSION = "1.0.0"

# Project directories and files
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
STUDENTS_FILE = DATA_DIR / "students.json"
SETTINGS_FILE = DATA_DIR / "settings.json"
REPORTS_DIR = DATA_DIR / "exports"

# Allowed mark boundaries (inclusive)
MIN_MARK = 0.0
MAX_MARK = 100.0

# Default passing rule:
# A student receives "Pass" ONLY IF:
#   1. Their overall average mark is >= 40.0, AND
#   2. Every individual subject mark is >= 40.0.
PASS_MARK = 40.0

# Configurable default grading policy.
# Because the internship brief does not specify exact letter-grade boundaries,
# GradeSphere defines and documents this clear default scale:
#   A : 75.0 – 100.0
#   B : 65.0 – 74.99
#   C : 55.0 – 64.99
#   D : 40.0 – 54.99
#   F : Below 40.0 (0.0 – 39.99)
DEFAULT_GRADING_SCALE = {
    "A": 75.0,
    "B": 65.0,
    "C": 55.0,
    "D": 40.0,
    "F": 0.0,
}

DEFAULT_SETTINGS = {
    "theme": "Light",
    "grading_scale": DEFAULT_GRADING_SCALE.copy(),
    "minimum_average": PASS_MARK,
    "minimum_subject_mark": PASS_MARK,
}

# Default subjects offered as suggestions in forms
DEFAULT_SUBJECTS = [
    "Mathematics",
    "Science",
    "English",
    "ICT",
    "History",
]
