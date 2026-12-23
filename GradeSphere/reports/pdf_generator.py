"""Professional ReportLab PDF generator for GradeSphere academic reports.

Generates:
1. Individual Student Academic Performance Report (PDF)
2. Overall Class Performance Summary Report (PDF)

Includes strict input/filename validation and clean PermissionError/OSError handling.
"""

import re
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from config import PASS_MARK, REPORTS_DIR
from core.analytics import get_analytics_summary

# GradeSphere PDF Palette (matching UI Design System)
NAVY = colors.HexColor("#17233B")
PRIMARY = colors.HexColor("#5145CD")
SECONDARY = colors.HexColor("#3478F6")
SOFT_BG = colors.HexColor("#F5F7FC")
SOFT_VIOLET = colors.HexColor("#EEF0FF")
BORDER = colors.HexColor("#CBD5E1")
MUTED = colors.HexColor("#718096")
SUCCESS = colors.HexColor("#16A36A")
SUCCESS_BG = colors.HexColor("#E6F7F0")
DANGER = colors.HexColor("#DC4C4C")
DANGER_BG = colors.HexColor("#FDECEC")

INVALID_FILENAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def validate_pdf_filename(filename):
    """Validate that a PDF filename is non-empty and free of illegal characters.

    Raises:
        ValueError: If filename is empty or contains invalid characters.
    """
    if not isinstance(filename, str) or not filename.strip():
        raise ValueError("Filename cannot be empty.")

    clean_name = filename.strip()
    if INVALID_FILENAME_CHARS.search(clean_name):
        raise ValueError(f"Invalid filename '{clean_name}': contains illegal characters.")

    if not clean_name.lower().endswith(".pdf"):
        clean_name += ".pdf"

    return clean_name


def _resolve_output_path(output_path, default_filename):
    """Validate and resolve the destination PDF Path, creating parent directories."""
    if output_path is None:
        safe_name = validate_pdf_filename(default_filename)
        try:
            REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        except PermissionError as exc:
            raise PermissionError(
                f"Permission denied creating report directory '{REPORTS_DIR}'."
            ) from exc
        except OSError as exc:
            raise OSError(
                f"Cannot prepare report directory '{REPORTS_DIR}': {exc}"
            ) from exc
        return REPORTS_DIR / safe_name

    path = Path(output_path)
    safe_name = validate_pdf_filename(path.name)
    path = path.with_name(safe_name)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except PermissionError as exc:
        raise PermissionError(
            f"Permission denied creating directory '{path.parent}'."
        ) from exc
    except OSError as exc:
        raise OSError(f"Cannot prepare output directory '{path.parent}': {exc}") from exc

    return path


def _build_styles():
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "GSBrandHeading",
        parent=styles["Heading1"],
        fontSize=18,
        leading=22,
        textColor=colors.white,
        spaceAfter=2,
    )
    subtitle_style = ParagraphStyle(
        "GSSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#CBD5E1"),
    )
    section_style = ParagraphStyle(
        "GSSectionHeading",
        parent=styles["Heading2"],
        fontSize=12.5,
        textColor=PRIMARY,
        spaceBefore=12,
        spaceAfter=6,
    )
    normal_style = ParagraphStyle(
        "GSBody",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13,
        textColor=NAVY,
    )
    cell_style = ParagraphStyle(
        "GSCell",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=11,
        textColor=NAVY,
    )
    footer_style = ParagraphStyle(
        "GSFooter",
        parent=styles["Normal"],
        fontSize=8,
        textColor=MUTED,
        spaceBefore=16,
    )
    return title_style, subtitle_style, section_style, normal_style, cell_style, footer_style


def _create_header_banner(subtitle, title_style, subtitle_style):
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    banner = Table(
        [
            [Paragraph("GradeSphere", title_style)],
            [Paragraph(f"{subtitle} &nbsp;&bull;&nbsp; Generated {generated_at}", subtitle_style)],
        ],
        colWidths=[17.4 * cm],
    )
    banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), NAVY),
                ("TOPPADDING", (0, 0), (-1, 0), 12),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
                ("TOPPADDING", (0, 1), (-1, 1), 2),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 12),
                ("LEFTPADDING", (0, 0), (-1, -1), 14),
                ("RIGHTPADDING", (0, 0), (-1, -1), 14),
            ]
        )
    )
    return banner


def _safe_build_pdf(doc, elements, pdf_path):
    """Build the PDF document with clear PermissionError and OSError messages."""
    try:
        doc.build(elements)
    except PermissionError as exc:
        raise PermissionError(
            f"Permission denied writing '{pdf_path}'. Close the file if it is open in another app."
        ) from exc
    except OSError as exc:
        raise OSError(f"Failed to write PDF file '{pdf_path}': {exc}") from exc


def generate_student_pdf(student, output_path=None, pass_mark=PASS_MARK, min_average=None):
    """Generate a professionally formatted PDF Academic Performance Report for one student.

    Args:
        student (dict): Student record dictionary with student_id, student_name,
            subjects, total, average, grade, status.
        output_path (str | Path | None): Optional custom destination path.
        pass_mark (float): Passing threshold for subject status labels.

    Returns:
        Path: Path to the generated PDF file.

    Raises:
        ValueError: If no student is selected or filename is invalid.
        PermissionError / OSError: If the destination file cannot be written.
    """
    if not isinstance(student, dict) or not student.get("student_id"):
        raise ValueError("No student selected for PDF export.")

    safe_id = re.sub(r"[^A-Za-z0-9_-]", "_", str(student["student_id"]))
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_path = _resolve_output_path(output_path, f"GradeSphere_Report_{safe_id}_{timestamp}.pdf")

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=1.6 * cm,
        bottomMargin=1.6 * cm,
    )
    title_style, subtitle_style, section_style, normal_style, cell_style, footer_style = _build_styles()
    elements = []

    elements.append(
        _create_header_banner("Academic Performance Report", title_style, subtitle_style)
    )
    elements.append(Spacer(1, 14))

    passed = student.get("status") == "Pass"
    status_bg = SUCCESS_BG if passed else DANGER_BG
    status_fg = SUCCESS if passed else DANGER

    # Student details & summary metrics table
    details_rows = [
        [
            "Student ID", Paragraph(escape(str(student["student_id"])), cell_style),
            "Student Name", Paragraph(escape(str(student["student_name"])), cell_style),
        ],
        ["Total Marks", f"{float(student['total']):.2f}", "Average Marks", f"{float(student['average']):.2f}%"],
        ["Final Grade", f"Grade {student['grade']}", "Pass / Fail Result", student["status"]],
    ]
    details_table = Table(details_rows, colWidths=[3.4 * cm, 5.3 * cm, 3.6 * cm, 5.1 * cm])
    details_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), SOFT_VIOLET),
                ("BACKGROUND", (2, 0), (2, -1), SOFT_VIOLET),
                ("BACKGROUND", (1, 2), (1, 2), SOFT_BG),
                ("BACKGROUND", (3, 2), (3, 2), status_bg),
                ("TEXTCOLOR", (0, 0), (-1, -1), NAVY),
                ("TEXTCOLOR", (1, 2), (1, 2), PRIMARY),
                ("TEXTCOLOR", (3, 2), (3, 2), status_fg),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                ("FONTNAME", (1, 2), (1, 2), "Helvetica-Bold"),
                ("FONTNAME", (3, 2), (3, 2), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    elements.append(details_table)
    elements.append(Spacer(1, 14))

    # Subject marks table
    elements.append(Paragraph("Subject-Wise Marks Breakdown", section_style))
    subjects = student.get("subjects", {})
    if subjects:
        rows = [["#", "Subject Name", "Marks (Out of 100)", "Subject Status"]]
        for idx, (subject_name, score) in enumerate(subjects.items(), start=1):
            mark_val = float(score)
            subj_status = "Pass" if mark_val >= pass_mark else f"Below {pass_mark:.0f}"
            rows.append(
                [str(idx), Paragraph(escape(str(subject_name)), cell_style), f"{mark_val:.2f}", subj_status]
            )

        rows.append(
            [
                "",
                "Summary",
                f"Total: {float(student['total']):.2f}  |  Avg: {float(student['average']):.2f}%",
                f"Grade {student['grade']} ({student['status']})",
            ]
        )

        marks_table = Table(rows, colWidths=[1.2 * cm, 7.2 * cm, 5.2 * cm, 3.8 * cm])
        marks_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, SOFT_BG]),
                    ("BACKGROUND", (0, -1), (-1, -1), SOFT_VIOLET),
                    ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                    ("ALIGN", (0, 0), (0, -1), "CENTER"),
                    ("ALIGN", (2, 0), (-1, -1), "CENTER"),
                    ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                    ("PADDING", (0, 0), (-1, -1), 7),
                ]
            )
        )
        elements.append(marks_table)
    else:
        elements.append(Paragraph("No subject marks recorded for this student.", normal_style))

    elements.append(
        Paragraph(
            f"GradeSphere – Smart Student Performance Analyzer &bull; "
            f"Passing Rule: Overall average ≥ {float(pass_mark if min_average is None else min_average):.0f}% and every subject ≥ {pass_mark:.0f}%.",
            footer_style,
        )
    )

    _safe_build_pdf(doc, elements, pdf_path)
    return pdf_path


def generate_class_pdf(
    students, output_path=None, pass_mark=PASS_MARK, grading_scale=None,
    min_subject_mark=None,
):
    """Generate a professionally formatted Overall Class Performance Summary PDF.

    Includes total students, class average, pass/fail counts, pass percentage,
    grade distribution, top five performers, and subject averages.
    """
    if not isinstance(students, list):
        raise ValueError("Students must be provided as a list.")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_path = _resolve_output_path(output_path, f"GradeSphere_Class_Report_{timestamp}.pdf")

    summary = get_analytics_summary(
        students, grading_scale=grading_scale, pass_mark=pass_mark,
        min_subject_mark=min_subject_mark,
    )

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=1.6 * cm,
        bottomMargin=1.6 * cm,
    )
    title_style, subtitle_style, section_style, normal_style, cell_style, footer_style = _build_styles()
    elements = []

    elements.append(
        _create_header_banner("Overall Class Performance Report", title_style, subtitle_style)
    )
    elements.append(Spacer(1, 14))

    # Class KPI Summary Table
    kpi_rows = [
        ["Total Students", "Class Average", "Pass Count", "Fail Count", "Pass Percentage"],
        [
            str(summary["total_students"]),
            f"{summary['class_average']:.2f}%",
            str(summary["passed_count"]),
            str(summary["failed_count"]),
            f"{summary['pass_percentage']:.1f}%",
        ],
    ]
    kpi_table = Table(kpi_rows, colWidths=[3.48 * cm] * 5)
    kpi_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                ("BACKGROUND", (0, 1), (-1, 1), SOFT_VIOLET),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    elements.append(kpi_table)
    elements.append(Spacer(1, 10))

    # Grade Distribution Table
    elements.append(Paragraph("Grade Distribution", section_style))
    grade_dist = summary["grade_distribution"]
    gd_rows = [
        [f"Grade {g}" for g in grade_dist.keys()],
        [str(c) for c in grade_dist.values()],
    ]
    gd_table = Table(gd_rows, colWidths=[17.4 * cm / max(1, len(grade_dist))] * len(grade_dist))
    gd_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                ("BACKGROUND", (0, 1), (-1, 1), SOFT_BG),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    elements.append(gd_table)

    # Top Five Performers
    elements.append(Paragraph("Top Five Performers", section_style))
    top_five = summary["top_five_students"]
    if top_five:
        top_rows = [["Rank", "Student ID", "Student Name", "Total", "Average", "Grade", "Status"]]
        for rank, stu in enumerate(top_five, start=1):
            top_rows.append(
                [
                    f"#{rank}",
                    Paragraph(escape(str(stu["student_id"])), cell_style),
                    Paragraph(escape(str(stu["student_name"])), cell_style),
                    f"{float(stu['total']):.1f}",
                    f"{float(stu['average']):.2f}%",
                    stu["grade"],
                    stu["status"],
                ]
            )
        top_table = Table(
            top_rows,
            colWidths=[1.4 * cm, 2.2 * cm, 5.4 * cm, 2.0 * cm, 2.4 * cm, 1.8 * cm, 2.2 * cm],
        )
        top_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), SECONDARY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SOFT_BG]),
                    ("ALIGN", (0, 0), (1, -1), "CENTER"),
                    ("ALIGN", (3, 0), (-1, -1), "CENTER"),
                    ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        elements.append(top_table)
    else:
        elements.append(Paragraph("No student records available yet.", normal_style))

    # Subject Averages
    elements.append(Paragraph("Subject Averages", section_style))
    subj_perf = summary["subject_performance"]
    if subj_perf:
        subj_rows = [["Subject Name", "Class Average (%)"]]
        for subject_name, avg in subj_perf.items():
            subj_rows.append([Paragraph(escape(str(subject_name)), cell_style), f"{avg:.2f}%"])
        subj_table = Table(subj_rows, colWidths=[11.4 * cm, 6.0 * cm])
        subj_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SOFT_BG]),
                    ("ALIGN", (1, 0), (1, -1), "CENTER"),
                    ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        elements.append(subj_table)
    else:
        elements.append(Paragraph("No subject marks recorded yet.", normal_style))

    elements.append(
        Paragraph(
            f"GradeSphere – Smart Student Performance Analyzer &bull; "
            f"Generated {datetime.now().strftime('%Y-%m-%d %H:%M')} &bull; Rule-based academic summary.",
            footer_style,
        )
    )

    _safe_build_pdf(doc, elements, pdf_path)
    return pdf_path
