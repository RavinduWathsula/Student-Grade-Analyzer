# GradeSphere – Smart Student Performance Analyzer

**GradeSphere** is a beginner-friendly Python 3 desktop application built for the Week 1 Company Internship project. It demonstrates core Python programming fundamentals—variables, data types, conditionals, `for` and `while` loops, reusable functions, lists, and dictionaries—inside a clean, modular desktop analytics application.

---

## Key Features

- **Student & Subject Management:** Add, search, rename, and delete students; record, update, or remove subject marks validated strictly between `0` and `100`.
- **Core Calculation Engine:** Computes total marks, average marks, configurable letter grades (`A`, `B`, `C`, `D`, `F`), and consistent pass/fail status (`average >= 40` **and** every subject `>= 40`).
- **Rule-Based Academic Insights:** Identifies the highest and lowest performers, strongest and weakest subjects, class averages, grade distribution, student-vs-class average comparisons, and students needing academic support (pure rule-based logic—no AI/ML).
- **Interactive Desktop Dashboard (CustomTkinter + Matplotlib):**
  - Professional Light Theme (default) with Navy Blue sidebar, Blue/Purple accents, rounded statistic cards, and optional Dark Mode.
  - 7 dedicated pages: **Dashboard**, **Students**, **Marks Entry**, **Analytics**, **Top Performers**, **Reports**, and **Settings**.
- **Local JSON Persistence:** Automatically loads saved student records, settings, and recent activity on startup, saves on every change, and handles missing or corrupted JSON files safely.
- **Professional PDF Reports (ReportLab):** Live text preview and one-click PDF export for both Individual Student Academic Reports and Overall Class Performance Reports.

---

## Grading & Pass/Fail Policy

Because the Week 1 internship specification does not mandate fixed letter-grade cutoffs, GradeSphere documents and applies the following **configurable default grading policy** (customizable in `config.py` or the **Settings** page):

| Grade | Average Range |
| :---: | :--- |
| **A** | `75.0 – 100.0` |
| **B** | `65.0 – 74.99` |
| **C** | `55.0 – 64.99` |
| **D** | `40.0 – 54.99` |
| **F** | Below `40.0` (`0.0 – 39.99`) |

**Default Passing Rule:** A student **Passes** only if their overall average is **at least `40`** *and* **every individual subject mark is at least `40`**.

---

## Technology Stack

- **Python 3** (standard library: `json`, `math`, `pathlib`, `datetime`, `unittest`)
- **CustomTkinter** – Desktop GUI framework
- **Matplotlib** – Embedded performance charts
- **ReportLab** – Professional PDF report generation
- **pytest** – Automated test runner

---

## Project Architecture

```text
Task 01/
├── main.py                       # Application entry point
├── config.py                     # App constants, file paths, pass mark & grading scale
├── requirements.txt              # External Python dependencies
├── core/                         # Core business logic (UI-independent)
│   ├── calculator.py             # Marks validation, totals, averages, grades, pass/fail
│   ├── student_manager.py        # Student & subject CRUD, search, while-loop ID generator
│   ├── insights.py               # Rule-based academic performance insights
│   ├── storage.py                # Safe JSON load/save for students, settings & activity
│   ├── chart_generator.py        # Theme-aware Matplotlib figures
│   └── report_generator.py       # ReportLab individual & class PDF reports
├── ui/                           # CustomTkinter desktop interface
│   ├── theme.py                  # Shared Light/Dark colors, fonts, cards & chart helper
│   ├── app.py                    # Main window, Navy sidebar & 7-page navigation
│   ├── dashboard_view.py         # KPI cards, charts & recent student activity
│   ├── students_view.py          # Student directory (add, search, edit, delete)
│   ├── marks_entry_view.py       # Subject marks entry with live evaluation
│   ├── analytics_view.py         # Rule-based insights, charts & support alerts
│   ├── top_performers_view.py    # Top 3 podium & full ranked leaderboard
│   ├── reports_view.py           # Live report preview & ReportLab PDF export
│   └── settings_view.py          # Light/Dark mode, grading scale & sample data
├── data/                         # Local JSON storage & exported PDF reports
│   ├── students.json
│   └── exports/
├── assets/                       # Icons & image placeholders
├── docs/                         # Architecture notes & user guide
└── tests/                        # Automated unit & QA integration tests
    ├── test_calculator.py
    ├── test_student_manager.py
    ├── test_insights.py
    ├── test_storage.py
    ├── test_reports.py
    └── test_qa_integration.py
```

---

## Installation & Setup

1. Ensure **Python 3.10+** is installed.
2. Open a terminal in the project folder and install the required packages:
   ```powershell
   python -m pip install -r requirements.txt
   ```

---

## Usage

Launch the desktop application:

```powershell
python main.py
```

- **Dashboard:** View live class KPIs, grade distribution, subject performance, and recent activity.
- **Students:** Add students (next ID is auto-suggested), search by ID or name, rename, or delete records.
- **Marks Entry:** Choose a student, enter subject marks (`0–100`), and see instant total, average, grade, and pass/fail updates.
- **Analytics:** Explore rule-based insights, student-vs-class average comparisons, and students needing academic support.
- **Top Performers:** View the top 3 podium and full ranked class leaderboard.
- **Reports:** Preview and export Individual Student PDF Report Cards or Overall Class Performance PDF Reports to `data/exports/`.
- **Settings:** Switch between Light and Dark Mode, customize the pass mark and `A`–`F` grading boundaries, or load/clear sample data.

---

## Testing

Run the complete automated test suite using `pytest` (or `unittest`):

```powershell
python -m pytest -v --import-mode=importlib tests
```
