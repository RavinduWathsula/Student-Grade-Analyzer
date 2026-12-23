"""Professional PDF performance report generation using ReportLab.

Generates:
1. Individual Student Academic Report (PDF)
2. Overall Class Performance Report (PDF)

Both reports include student name & ID, subject names, individual marks,
total marks, average, grade, and pass/fail status.
"""

from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from config import APP_NAME, EXPORTS_DIR, PASS_MARK

# Consistent GradeSphere brand palette for PDF documents
NAVY = colors.HexColor("#0F172A")
BLUE = colors.HexColor("#1E3A8A")
ACCENT_BLUE = colors.HexColor("#2563EB")
SOFT_INDIGO = colors.HexColor("#EEF2FF")
LIGHT_ROW = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
MUTED = colors.HexColor("#475569")
SUCCESS_TEXT = colors.HexColor("#059669")
SUCCESS_BG = colors.HexColor("#DCFCE7")
DANGER_TEXT = colors.HexColor("#DC2626")
DANGER_BG = colors.HexColor("#FEE2E2")


def _build_styles():
    """Return consistent academic ReportLab paragraph styles."""
    styles = getSampleStyleSheet()
    banner_title = ParagraphStyle(
        "GSBannerTitle",
        parent=styles["Heading1"],
        fontSize=16,
        leading=20,
        textColor=colors.white,
        spaceAfter=2,
    )
    banner_sub = ParagraphStyle(
        "GSBannerSub",
        parent=styles["Normal"],
        fontSize=9.5,
        textColor=colors.HexColor("#CBD5E1"),
    )
    section_style = ParagraphStyle(
        "GSSection",
        parent=styles["Heading2"],
        fontSize=12.5,
        textColor=BLUE,
        spaceBefore=12,
        spaceAfter=6,
    )
    normal_style = ParagraphStyle(
        "GSNormal",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13,
        textColor=NAVY,
    )
    small_cell = ParagraphStyle(
        "GSSmallCell",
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
        spaceBefore=14,
    )
    return banner_title, banner_sub, section_style, normal_style, small_cell, footer_style


def _create_header_banner(report_subtitle, banner_title, banner_sub):
    """Create a navy header banner table for consistent PDF branding."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    banner = Table(
        [
            [Paragraph(APP_NAME, banner_title)],
            [Paragraph(f"{report_subtitle} &bull; Generated {timestamp}", banner_sub)],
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


def format_student_report_text(student_summary):
    """Format a plain-text preview of an individual student academic report."""
    lines = [
        f"Student ID   : {student_summary.get('student_id', '-')}",
        f"Student Name : {student_summary.get('name', '-')}",
        f"Total Marks  : {student_summary.get('total_marks', 0.0):.2f}",
        f"Average Mark : {student_summary.get('average_marks', 0.0):.2f}%",
        f"Grade        : {student_summary.get('grade', 'N/A')}",
        f"Status       : {student_summary.get('status', 'Fail')}",
        "",
        "Subject Marks:",
    ]
    marks = student_summary.get("marks", {})
    if marks:
        for subject, score in marks.items():
            lines.append(f"  - {subject}: {score:.2f} / 100")
    else:
        lines.append("  (No subject marks recorded)")
    return "\n".join(lines)


def format_class_report_text(class_summary):
    """Format a plain-text preview of the overall class performance report."""
    lines = [
        f"Total Students : {class_summary.get('total_students', 0)}",
        f"Class Average  : {class_summary.get('class_average', 0.0):.2f}%",
        f"Passed / Failed: {class_summary.get('passed_count', 0)} / {class_summary.get('failed_count', 0)}",
        f"Pass Rate      : {class_summary.get('pass_rate', 0.0):.1f}%",
        "",
        "Student Results:",
    ]
    summaries = class_summary.get("student_summaries", [])
    if summaries:
        for item in summaries:
            subj_str = ", ".join(f"{subj}: {score:.0f}" for subj, score in item.get("marks", {}).items())
            if not subj_str:
                subj_str = "No marks"
            lines.append(
                f"  {item['student_id']} | {item['name']} | Total: {item['total_marks']:.1f} | "
                f"Avg: {item['average_marks']:.2f}% | Grade: {item['grade']} | {item['status']}"
            )
            lines.append(f"      Subjects: {subj_str}")
    else:
        lines.append("  (No student records available)")
    return "\n".join(lines)


def export_student_report_pdf(student_summary, output_path=None, pass_mark=PASS_MARK):
    """Generate a professionally formatted PDF report card for one student.

    Includes:
      - Student name and ID
      - Subject names and individual marks
      - Total marks, average, grade, and pass/fail status

    Returns:
        Path: Path to the created PDF file.
    """
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    if output_path is None:
        safe_id = str(student_summary.get("student_id", "student")).replace(" ", "_")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_path = EXPORTS_DIR / f"student_report_{safe_id}_{timestamp}.pdf"
    else:
        pdf_path = Path(output_path)
        pdf_path.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=1.6 * cm,
        bottomMargin=1.6 * cm,
    )
    banner_title, banner_sub, section_style, normal_style, _, footer_style = _build_styles()
    elements = []

    elements.append(
        _create_header_banner("Individual Student Academic Report", banner_title, banner_sub)
    )
    elements.append(Spacer(1, 14))

    passed = bool(student_summary.get("passed", False))
    status_bg = SUCCESS_BG if passed else DANGER_BG
    status_fg = SUCCESS_TEXT if passed else DANGER_TEXT

    # Student metadata summary table
    meta_rows = [
        [
            "Student ID",
            student_summary.get("student_id", "-"),
            "Student Name",
            student_summary.get("name", "-"),
        ],
        [
            "Total Marks",
            f"{student_summary.get('total_marks', 0.0):.2f}",
            "Average Mark",
            f"{student_summary.get('average_marks', 0.0):.2f}%",
        ],
        [
            "Final Grade",
            student_summary.get("grade", "N/A"),
            "Pass / Fail Status",
            student_summary.get("status", "Fail"),
        ],
    ]
    meta_table = Table(meta_rows, colWidths=[3.4 * cm, 5.3 * cm, 3.4 * cm, 5.3 * cm])
    meta_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), SOFT_INDIGO),
                ("BACKGROUND", (2, 0), (2, -1), SOFT_INDIGO),
                ("BACKGROUND", (3, 2), (3, 2), status_bg),
                ("TEXTCOLOR", (0, 0), (-1, -1), NAVY),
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
    elements.append(meta_table)
    elements.append(Spacer(1, 14))

    # Subject marks table
    elements.append(Paragraph("Subject Marks Breakdown", section_style))
    marks = student_summary.get("marks", {})
    if marks:
        subject_rows = [["#", "Subject Name", "Individual Mark", "Subject Status"]]
        for index, (subject, score) in enumerate(marks.items(), start=1):
            subj_status = "Pass" if score >= pass_mark else "Below Pass"
            subject_rows.append([str(index), subject, f"{score:.2f} / 100", subj_status])

        subject_rows.append(
            [
                "",
                "Total / Average",
                f"{student_summary.get('total_marks', 0.0):.2f}  (Avg: {student_summary.get('average_marks', 0.0):.2f}%)",
                f"Grade {student_summary.get('grade', 'N/A')} ({student_summary.get('status', 'Fail')})",
            ]
        )

        marks_table = Table(
            subject_rows,
            colWidths=[1.2 * cm, 7.2 * cm, 5.0 * cm, 4.0 * cm],
        )
        marks_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), BLUE),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, LIGHT_ROW]),
                    ("BACKGROUND", (0, -1), (-1, -1), SOFT_INDIGO),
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

    # Academic remarks & weak subjects
    elements.append(Spacer(1, 12))
    elements.append(Paragraph("Academic Summary & Support Notes", section_style))
    highest = student_summary.get("highest_subject")
    lowest = student_summary.get("lowest_subject")
    if highest and lowest:
        elements.append(
            Paragraph(
                f"<b>Strongest Subject:</b> {highest['subject']} ({highest['mark']:.1f}%) &nbsp;&bull;&nbsp; "
                f"<b>Lowest Subject:</b> {lowest['subject']} ({lowest['mark']:.1f}%)",
                normal_style,
            )
        )

    weak_subjects = student_summary.get("weak_subjects", [])
    if weak_subjects:
        weak_text = ", ".join(f"{item['subject']} ({item['mark']:.1f}%)" for item in weak_subjects)
        elements.append(Paragraph(f"<b>Areas Needing Support:</b> {weak_text}", normal_style))
    else:
        elements.append(
            Paragraph("<b>Areas Needing Support:</b> None. Student meets all subject targets.", normal_style)
        )

    elements.append(
        Paragraph(
            f"Pass Rule: Overall average ≥ {pass_mark:.0f}% and every individual subject mark ≥ {pass_mark:.0f}%.",
            footer_style,
        )
    )

    doc.build(elements)
    return pdf_path


def export_class_report_pdf(class_summary, output_path=None, pass_mark=PASS_MARK):
    """Generate a professionally formatted overall class performance PDF report.

    Includes class KPIs, grade distribution, and each student's ID, name,
    subject names & individual marks, total, average, grade, and pass/fail status.

    Returns:
        Path: Path to the created PDF file.
    """
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_path = EXPORTS_DIR / f"class_performance_report_{timestamp}.pdf"
    else:
        pdf_path = Path(output_path)
        pdf_path.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=1.6 * cm,
        bottomMargin=1.6 * cm,
    )
    banner_title, banner_sub, section_style, normal_style, small_cell, footer_style = _build_styles()
    elements = []

    elements.append(
        _create_header_banner("Overall Class Performance Report", banner_title, banner_sub)
    )
    elements.append(Spacer(1, 14))

    # KPI Overview Table
    kpi_rows = [
        ["Total Students", "Class Average", "Passed", "Failed", "Pass Rate"],
        [
            str(class_summary.get("total_students", 0)),
            f"{class_summary.get('class_average', 0.0):.2f}%",
            str(class_summary.get("passed_count", 0)),
            str(class_summary.get("failed_count", 0)),
            f"{class_summary.get('pass_rate', 0.0):.1f}%",
        ],
    ]
    kpi_table = Table(kpi_rows, colWidths=[3.48 * cm] * 5)
    kpi_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), BLUE),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
                ("BACKGROUND", (0, 1), (-1, 1), SOFT_INDIGO),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    elements.append(kpi_table)
    elements.append(Spacer(1, 10))

    # Grade Distribution Row
    grade_dist = class_summary.get("grade_distribution", {})
    if grade_dist:
        dist_text = " &nbsp;&bull;&nbsp; ".join(
            f"<b>Grade {grade}:</b> {count}" for grade, count in grade_dist.items()
        )
        elements.append(Paragraph(f"<b>Grade Distribution:</b> {dist_text}", normal_style))

    # Complete Student Results Table (with Subject Names & Individual Marks)
    elements.append(Paragraph("Student Academic Results & Subject Marks", section_style))
    student_summaries = class_summary.get("student_summaries", [])
    if student_summaries:
        rows = [["ID", "Student Name", "Subjects & Marks", "Total", "Avg", "Grade", "Status"]]
        for summary in student_summaries:
            marks = summary.get("marks", {})
            if marks:
                marks_text = ", ".join(f"{subj}: {score:.0f}" for subj, score in marks.items())
            else:
                marks_text = "No marks recorded"
            rows.append(
                [
                    summary["student_id"],
                    Paragraph(summary["name"], small_cell),
                    Paragraph(marks_text, small_cell),
                    f"{summary['total_marks']:.1f}",
                    f"{summary['average_marks']:.1f}%",
                    summary["grade"],
                    summary["status"],
                ]
            )

        results_table = Table(
            rows,
            colWidths=[1.8 * cm, 3.2 * cm, 6.2 * cm, 1.6 * cm, 1.6 * cm, 1.4 * cm, 1.6 * cm],
            repeatRows=1,
        )
        results_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_ROW]),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ALIGN", (3, 0), (-1, -1), "CENTER"),
                    ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        elements.append(results_table)
    else:
        elements.append(Paragraph("No student records available.", normal_style))

    elements.append(
        Paragraph(
            f"Pass Rule: Overall average ≥ {pass_mark:.0f}% and every individual subject mark ≥ {pass_mark:.0f}%.",
            footer_style,
        )
    )

    doc.build(elements)
    return pdf_path
