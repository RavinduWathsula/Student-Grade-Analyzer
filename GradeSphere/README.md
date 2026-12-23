# GradeSphere – Smart Student Performance Analyzer

A beginner-friendly Python 3 desktop application for managing student marks, calculating totals, averages, grades, and pass/fail status, visualizing academic analytics, and exporting PDF performance reports.

## Project Architecture

- `core/` – Business logic (`calculations.py`, `student_manager.py`, `analytics.py`, `validators.py`)
- `ui/` – CustomTkinter desktop interface (`app.py`, `sidebar.py`, `dashboard.py`, `students.py`, `marks.py`, `analytics.py`, `top_performers.py`, `reports.py`, `settings.py`)
- `storage/` – Local JSON persistence (`json_storage.py`)
- `reports/` – ReportLab PDF generation (`pdf_generator.py`)
- `data/` – Local student records (`students.json`)
- `assets/` – Icons and logo resources (`icons/`, `logo/`)
- `tests/` – Automated `pytest` test suite

## Setup Instructions (Windows PowerShell)

1. Navigate to the project folder:
   ```powershell
   cd GradeSphere
   ```
2. Activate the virtual environment:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Run the automated test suite:
   ```powershell
   python -m pytest -q
   ```
5. Launch the desktop application:
   ```powershell
   python main.py
   ```
