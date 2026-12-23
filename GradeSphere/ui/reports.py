"""GradeSphere Academic Reports page: Individual Reports, Class Report, and ReportLab PDF export."""

from tkinter import filedialog

import customtkinter as ctk

from config import REPORTS_DIR
from core.analytics import get_analytics_summary
from core.student_manager import get_student, search_students
from reports.pdf_generator import generate_class_pdf, generate_student_pdf
from ui.components import (
    EmptyState,
    PrimaryButton,
    SearchField,
    SecondaryButton,
    SectionCard,
    StatCard,
    StatusBadge,
)
from ui.theme import COLORS, FONTS, SPACING

GRADE_VARIANTS = {
    "A": "success",
    "B": "secondary",
    "C": "primary",
    "D": "warning",
    "F": "danger",
}


class ReportsPage(ctk.CTkScrollableFrame):
    """View individual student academic reports, overall class summary, and export PDFs."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["bg"], corner_radius=0)
        self.app = app
        self.active_tab = ctk.StringVar(value="Individual Report")
        self.search_query = ""
        self.selected_student_id = None
        self.body_container = None
        self.student_list_frame = None
        self.report_card_frame = None

    def on_search(self, query):
        """Sync with the header search field when on Individual Report tab."""
        self.search_query = query
        if self.student_list_frame is not None and self.student_list_frame.winfo_exists():
            self._render_student_list()

    def refresh(self):
        """Rebuild the Reports page with live student data."""
        for child in self.winfo_children():
            child.destroy()

        # Top Tab Switcher + Quick Export Bar
        top_bar = ctk.CTkFrame(
            self,
            fg_color=COLORS["surface"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=SPACING["card_radius"],
        )
        top_bar.pack(fill="x", padx=SPACING["page_pad_x"], pady=(SPACING["page_pad_y"], 16))
        top_bar.grid_columnconfigure(0, weight=1)

        ctk.CTkSegmentedButton(
            top_bar,
            values=["Individual Report", "Overall Class Report"],
            variable=self.active_tab,
            command=lambda _v: self._render_active_tab(),
            font=FONTS["body_bold"],
            fg_color=COLORS["surface_alt"],
            unselected_color=COLORS["surface_alt"],
            unselected_hover_color=COLORS["table_header"],
            selected_color=COLORS["primary"],
            selected_hover_color=COLORS["primary_hover"],
            text_color=COLORS["text_primary"],
            height=38,
        ).grid(row=0, column=0, sticky="w", padx=18, pady=14)

        PrimaryButton(
            top_bar,
            text="Export Class PDF",
            width=150,
            height=38,
            command=self._handle_export_class_pdf,
        ).grid(row=0, column=1, sticky="e", padx=18, pady=14)

        self.body_container = ctk.CTkFrame(self, fg_color="transparent")
        self.body_container.pack(fill="both", expand=True, padx=SPACING["page_pad_x"], pady=(0, 24))
        self._render_active_tab()

    def _render_active_tab(self):
        for child in self.body_container.winfo_children():
            child.destroy()

        if self.active_tab.get() == "Individual Report":
            self._render_individual_tab()
        else:
            self._render_class_tab()

    # ------------------------------------------------------------------
    # PART A – INDIVIDUAL REPORTS
    # ------------------------------------------------------------------

    def _render_individual_tab(self):
        students = self.app.students
        if not students:
            self.selected_student_id = None
            EmptyState(
                self.body_container,
                title="No Student Records for Reports",
                description="Add students first to view and export individual academic performance reports.",
                icon=self.app.icons["empty"],
                action_text="+ Add Student",
                action_command=self.app.open_add_student_form,
            ).pack(fill="x")
            return

        if get_student(students, self.selected_student_id) is None:
            self.selected_student_id = students[0]["student_id"]

        split = ctk.CTkFrame(self.body_container, fg_color="transparent")
        split.pack(fill="both", expand=True)
        split.grid_columnconfigure(0, weight=1, minsize=290)
        split.grid_columnconfigure(1, weight=2, minsize=520)

        # Left: Searchable Student Selector
        left_card = SectionCard(
            split,
            "Select Student",
            "Search and select a student to preview or export their report",
        )
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        search_box = SearchField(
            left_card.body,
            icon=self.app.icons["search"],
            placeholder="Search student ID or name...",
            on_change=self._on_local_search,
            width=240,
        )
        if self.search_query:
            search_box.entry.insert(0, self.search_query)
        search_box.pack(fill="x", pady=(0, 10))

        self.student_list_frame = ctk.CTkFrame(left_card.body, fg_color="transparent")
        self.student_list_frame.pack(fill="both", expand=True)
        self._render_student_list()

        # Right: Formatted Academic Report Card
        self.report_card_frame = ctk.CTkFrame(split, fg_color="transparent")
        self.report_card_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self._render_student_report_card()

    def _on_local_search(self, query):
        self.search_query = query
        self._render_student_list()

    def _select_student(self, student_id):
        self.selected_student_id = student_id
        self._render_student_list()
        self._render_student_report_card()

    def _render_student_list(self):
        for child in self.student_list_frame.winfo_children():
            child.destroy()

        matched = search_students(self.app.students, self.search_query)
        if not matched:
            ctk.CTkLabel(
                self.student_list_frame,
                text="No matching students found.",
                font=FONTS["small"],
                text_color=COLORS["text_secondary"],
            ).pack(pady=14)
            return

        for stu in matched:
            sid = stu["student_id"]
            is_selected = sid == self.selected_student_id
            row = ctk.CTkFrame(
                self.student_list_frame,
                fg_color=COLORS["primary_soft"] if is_selected else COLORS["surface_alt"],
                border_width=1,
                border_color=COLORS["primary"] if is_selected else COLORS["border"],
                corner_radius=10,
            )
            row.pack(fill="x", pady=4)

            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=12, pady=8)
            ctk.CTkLabel(
                info, text=stu["student_name"], font=FONTS["body_bold"], text_color=COLORS["text_primary"]
            ).pack(anchor="w")
            ctk.CTkLabel(
                info,
                text=f"{sid} • Avg {stu['average']:.1f}% • {stu['status']}",
                font=FONTS["small"],
                text_color=COLORS["text_secondary"],
            ).pack(anchor="w")

            ctk.CTkButton(
                row,
                text="Selected" if is_selected else "View",
                width=70,
                height=28,
                corner_radius=7,
                font=FONTS["small_bold"],
                fg_color=COLORS["primary"] if is_selected else COLORS["surface"],
                text_color="#FFFFFF" if is_selected else COLORS["text_primary"],
                border_width=0 if is_selected else 1,
                border_color=COLORS["border"],
                hover_color=COLORS["primary_hover"] if is_selected else COLORS["table_header"],
                command=lambda target_id=sid: self._select_student(target_id),
            ).pack(side="right", padx=10, pady=8)

    def _render_student_report_card(self):
        for child in self.report_card_frame.winfo_children():
            child.destroy()

        student = get_student(self.app.students, self.selected_student_id)
        if student is None:
            EmptyState(
                self.report_card_frame,
                title="No Student Selected",
                description="Select a student from the list on the left to view their academic report.",
                icon=self.app.icons["empty"],
            ).pack(fill="x")
            return

        card = SectionCard(
            self.report_card_frame,
            f"Academic Report — {student['student_name']}",
            f"Student ID: {student['student_id']}  •  {len(student['subjects'])} Subject(s)",
        )
        card.pack(fill="both", expand=True)

        # Summary Metrics Strip
        metrics = ctk.CTkFrame(
            card.body,
            fg_color=COLORS["surface_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=12,
        )
        metrics.pack(fill="x", pady=(0, 14))
        for col in range(4):
            metrics.grid_columnconfigure(col, weight=1)

        summary_items = [
            ("Total Marks", f"{student['total']:.2f}"),
            ("Average Marks", f"{student['average']:.2f}%"),
            ("Grade", student["grade"]),
            ("Status", student["status"]),
        ]
        for col, (lbl, val) in enumerate(summary_items):
            cell = ctk.CTkFrame(metrics, fg_color="transparent")
            cell.grid(row=0, column=col, pady=12)
            ctk.CTkLabel(cell, text=lbl, font=FONTS["small"], text_color=COLORS["text_secondary"]).pack()
            if lbl == "Status":
                StatusBadge(
                    cell, text=val, variant="success" if val == "Pass" else "danger"
                ).pack(pady=(4, 0))
            elif lbl == "Grade":
                StatusBadge(
                    cell, text=val, variant=GRADE_VARIANTS.get(val, "neutral")
                ).pack(pady=(4, 0))
            else:
                ctk.CTkLabel(
                    cell, text=val, font=FONTS["section_title"], text_color=COLORS["text_primary"]
                ).pack(pady=(2, 0))

        # Subject-Wise Marks Table
        ctk.CTkLabel(
            card.body,
            text="Subject-Wise Marks",
            font=FONTS["card_title"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", pady=(0, 8))

        for subj, mark in student["subjects"].items():
            row = ctk.CTkFrame(
                card.body,
                fg_color=COLORS["surface_alt"],
                border_width=1,
                border_color=COLORS["border"],
                corner_radius=9,
            )
            row.pack(fill="x", pady=3)
            ctk.CTkLabel(
                row, text=subj, font=FONTS["body_bold"], text_color=COLORS["text_primary"]
            ).pack(side="left", padx=14, pady=9)

            StatusBadge(
                row,
                text="Pass" if mark >= self.app.settings["minimum_subject_mark"] else f"Below {self.app.settings['minimum_subject_mark']:g}",
                variant="success" if mark >= self.app.settings["minimum_subject_mark"] else "danger",
            ).pack(side="right", padx=12, pady=7)

            ctk.CTkLabel(
                row,
                text=f"{mark:.2f} / 100",
                font=FONTS["body_bold"],
                text_color=COLORS["text_primary"],
            ).pack(side="right", padx=10, pady=9)

        # Export Individual Student PDF Action Bar
        export_bar = ctk.CTkFrame(card.body, fg_color="transparent")
        export_bar.pack(fill="x", pady=(16, 0))

        PrimaryButton(
            export_bar,
            text="Export Student PDF",
            width=168,
            height=40,
            command=self._handle_export_student_pdf,
        ).pack(side="right")

        SecondaryButton(
            export_bar,
            text="Quick Save to Exports",
            width=164,
            height=40,
            command=lambda: self._handle_export_student_pdf(use_dialog=False),
        ).pack(side="right", padx=(0, 10))

    # ------------------------------------------------------------------
    # PART B – OVERALL CLASS REPORT
    # ------------------------------------------------------------------

    def _render_class_tab(self):
        students = self.app.students
        if not students:
            EmptyState(
                self.body_container,
                title="No Student Records for Class Report",
                description="Add student records to generate an overall class performance summary.",
                icon=self.app.icons["empty"],
                action_text="+ Add Student",
                action_command=self.app.open_add_student_form,
            ).pack(fill="x")
            return

        summary = get_analytics_summary(
            students,
            grading_scale=self.app.settings["grading_scale"],
            pass_mark=self.app.settings["minimum_average"],
            min_subject_mark=self.app.settings["minimum_subject_mark"],
        )

        # KPI Cards Row
        kpi_row = ctk.CTkFrame(self.body_container, fg_color="transparent")
        kpi_row.pack(fill="x", pady=(0, 16))
        for col in range(4):
            kpi_row.grid_columnconfigure(col, weight=1, uniform="rep_kpi")

        kpis = [
            ("Total Students", str(summary["total_students"]), f"{summary['passed_count']} passed • {summary['failed_count']} failed", COLORS["primary"]),
            ("Class Average", f"{summary['class_average']:.2f}%", "Overall mean across all students", COLORS["secondary"]),
            ("Pass Percentage", f"{summary['pass_percentage']:.1f}%", f"Pass Count: {summary['passed_count']}", COLORS["success"]),
            ("Fail Count", str(summary["failed_count"]), "Students below passing criteria", COLORS["danger"]),
        ]
        for col, (title, val, sub, accent) in enumerate(kpis):
            StatCard(kpi_row, title=title, value=val, subtitle=sub, accent_color=accent).grid(
                row=0,
                column=col,
                sticky="nsew",
                padx=(0 if col == 0 else 8, 0 if col == 3 else 8),
            )

        # Grade Distribution Card
        gd_card = SectionCard(self.body_container, "Grade Distribution", "Student count per grade (A–F)")
        gd_card.pack(fill="x", pady=(0, 16))

        gd_row = ctk.CTkFrame(gd_card.body, fg_color="transparent")
        gd_row.pack(fill="x")
        for col, (grade, count) in enumerate(summary["grade_distribution"].items()):
            gd_row.grid_columnconfigure(col, weight=1)
            box = ctk.CTkFrame(
                gd_row,
                fg_color=COLORS["surface_alt"],
                border_width=1,
                border_color=COLORS["border"],
                corner_radius=10,
            )
            box.grid(row=0, column=col, sticky="ew", padx=5)
            ctk.CTkLabel(box, text=f"Grade {grade}", font=FONTS["small_bold"], text_color=COLORS["text_secondary"]).pack(pady=(8, 2))
            ctk.CTkLabel(box, text=str(count), font=FONTS["stat_value"], text_color=COLORS["text_primary"]).pack(pady=(0, 8))

        # Two Columns: Top 5 Performers + Subject Averages
        two_col = ctk.CTkFrame(self.body_container, fg_color="transparent")
        two_col.pack(fill="x")
        two_col.grid_columnconfigure(0, weight=1, uniform="cls_two")
        two_col.grid_columnconfigure(1, weight=1, uniform="cls_two")

        top_card = SectionCard(two_col, "Top Five Performers", "Highest averaging students")
        top_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        for rank, stu in enumerate(summary["top_five_students"], start=1):
            row = ctk.CTkFrame(top_card.body, fg_color=COLORS["surface_alt"], corner_radius=8)
            row.pack(fill="x", pady=3)
            ctk.CTkLabel(
                row,
                text=f"#{rank}  {stu['student_name']} ({stu['student_id']})",
                font=FONTS["body_bold"],
                text_color=COLORS["text_primary"],
            ).pack(side="left", padx=12, pady=8)
            ctk.CTkLabel(
                row,
                text=f"{stu['average']:.2f}% ({stu['grade']})",
                font=FONTS["body_bold"],
                text_color=COLORS["primary"],
            ).pack(side="right", padx=12, pady=8)

        subj_card = SectionCard(two_col, "Subject Averages", "Average score across students per subject")
        subj_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        for subj, avg in summary["subject_performance"].items():
            row = ctk.CTkFrame(subj_card.body, fg_color=COLORS["surface_alt"], corner_radius=8)
            row.pack(fill="x", pady=3)
            ctk.CTkLabel(row, text=subj, font=FONTS["body_bold"], text_color=COLORS["text_primary"]).pack(
                side="left", padx=12, pady=8
            )
            ctk.CTkLabel(row, text=f"{avg:.2f}%", font=FONTS["body_bold"], text_color=COLORS["secondary"]).pack(
                side="right", padx=12, pady=8
            )

    # ------------------------------------------------------------------
    # PART C – PDF EXPORT HANDLERS WITH ERROR HANDLING
    # ------------------------------------------------------------------

    def _handle_export_student_pdf(self, use_dialog=True, output_path=None):
        student = get_student(self.app.students, self.selected_student_id)
        if student is None:
            self.app.notify("Cannot export: please select a student first.", variant="danger")
            return None

        target_path = output_path
        if target_path is None and use_dialog:
            try:
                REPORTS_DIR.mkdir(parents=True, exist_ok=True)
            except (PermissionError, OSError) as exc:
                self.app.notify(f"PDF export failed: cannot prepare export folder: {exc}", variant="danger")
                return None
            chosen = filedialog.asksaveasfilename(
                title="Save Student Academic Report PDF",
                initialdir=str(REPORTS_DIR),
                initialfile=f"GradeSphere_{student['student_id']}.pdf",
                defaultextension=".pdf",
                filetypes=[("PDF Documents", "*.pdf")],
            )
            if not chosen:
                return None
            target_path = chosen

        try:
            pdf_path = generate_student_pdf(
                student,
                output_path=target_path,
                pass_mark=self.app.settings["minimum_subject_mark"],
                min_average=self.app.settings["minimum_average"],
            )
        except (ValueError, PermissionError, OSError) as exc:
            self.app.notify(f"PDF export failed: {exc}", variant="danger")
            return None

        self.app.notify(f"Student PDF exported successfully: {pdf_path}", variant="success")
        return pdf_path

    def _handle_export_class_pdf(self, use_dialog=False, output_path=None):
        if not self.app.students:
            self.app.notify("Cannot export class report: no student records exist.", variant="warning")
            return None

        target_path = output_path
        if target_path is None and use_dialog:
            try:
                REPORTS_DIR.mkdir(parents=True, exist_ok=True)
            except (PermissionError, OSError) as exc:
                self.app.notify(f"Class PDF export failed: cannot prepare export folder: {exc}", variant="danger")
                return None
            chosen = filedialog.asksaveasfilename(
                title="Save Overall Class Report PDF",
                initialdir=str(REPORTS_DIR),
                initialfile="GradeSphere_Class_Report.pdf",
                defaultextension=".pdf",
                filetypes=[("PDF Documents", "*.pdf")],
            )
            if not chosen:
                return None
            target_path = chosen

        try:
            pdf_path = generate_class_pdf(
                self.app.students,
                output_path=target_path,
                pass_mark=self.app.settings["minimum_average"],
                grading_scale=self.app.settings["grading_scale"],
                min_subject_mark=self.app.settings["minimum_subject_mark"],
            )
        except (ValueError, PermissionError, OSError) as exc:
            self.app.notify(f"Class PDF export failed: {exc}", variant="danger")
            return None

        self.app.notify(f"Class PDF exported successfully: {pdf_path}", variant="success")
        return pdf_path
