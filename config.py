"""Application-wide configuration constants for GradeSphere.

Keeps paths, grading rules, pass/fail thresholds, and defaults in one place.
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
ACTIVITY_FILE = DATA_DIR / "activity.json"
EXPORTS_DIR = DATA_DIR / "exports"

# Mark validation boundaries (inclusive)
MIN_MARK = 0.0
MAX_MARK = 100.0

# Pass/Fail rule:
# A student passes ONLY IF:
#   1. They have at least one subject mark, AND
#   2. Their overall average mark is >= PASS_MARK (40.0), AND
#   3. Every individual subject mark is >= PASS_MARK (40.0).
PASS_MARK = 40.0

# Subjects scoring strictly below this threshold are flagged as weak subjects.
WEAK_SUBJECT_THRESHOLD = 50.0

# Default subjects for new student records
DEFAULT_SUBJECTS = [
    "Mathematics",
    "Science",
    "English",
    "ICT",
    "History",
]

# Configurable default grading scale (minimum average required for each grade).
# Because the internship brief does not specify exact grade boundaries,
# GradeSphere defines and documents this clear default policy (customizable in Settings):
#   A : 75.0 to 100.0
#   B : 65.0 to 74.99
#   C : 55.0 to 64.99
#   D : 40.0 to 54.99
#   F : Below 40.0 (0.0 to 39.99)
DEFAULT_GRADING_SCALE = {
    "A": 75.0,
    "B": 65.0,
    "C": 55.0,
    "D": 40.0,
    "F": 0.0,
}
