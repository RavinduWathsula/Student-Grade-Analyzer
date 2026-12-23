# GradeSphere Architecture Overview

## Layered Structure

GradeSphere separates responsibilities into five clear folders:

1. `core/` – Pure Python business logic, calculations, JSON persistence, Matplotlib charts, and ReportLab PDF generation.
2. `ui/` – CustomTkinter desktop screens that call functions from `core/` without mixing business rules into UI code.
3. `data/` – Local JSON storage (`students.json`) and generated PDF reports (`exports/`).
4. `assets/` – Static icons and images used by the desktop application.
5. `docs/` – Architecture notes and end-user documentation.

## Planned Student Record Schema (JSON)

Each student will be stored as a simple dictionary inside a JSON list:

```json
{
  "student_id": "GS-001",
  "name": "Alex Perera",
  "marks": {
    "Mathematics": 85,
    "Science": 78,
    "English": 90,
    "ICT": 92,
    "History": 74
  },
  "total": 419,
  "average": 83.8,
  "grade": "A",
  "status": "Pass"
}
```
