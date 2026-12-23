"""Reports page: preview individual/class academic reports and export ReportLab PDFs."""

import customtkinter as ctk

from config import EXPORTS_DIR
from core.calculator import generate_student_summary
from core.report_generator import (
    export_class_report_pdf,
    export_student_report_pdf,
    format_class_report_text,
    format_student_report_text,
)
from core.student_manager import find_student_by_id
from ui.theme import COLORS, FONTS, create_page_header, create_section_card


class ReportsView(ctk.CTkScrollableFrame):
    """Academic report preview and ReportLab PDF export page."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["app_bg"], corner_radius=0)
        self.app = app
        self.selected_student_var = ctk.StringVar(value="")
        self._label_to_id = {}
        self.status_label = None
        self.preview_box = None
        self.exports_container = None

    def refresh(self):
        """Rebuild the Reports page with live previews and PDF export controls."""
        for child in self.winfo_children():
            child.destroy()

        students = self.app.get_students()
        summary = self.app.get_class_summary()

        create_page_header(
            self,
            title="Academic Reports & PDF Export",
            subtitle="Preview individual student or overall class reports and export formatted ReportLab PDFs.",
        )

        # Two side-by-side export control cards
        controls_row = ctk.CTkFrame(self, fg_color="transparent")
        controls_row.pack(fill="x", padx=24, pady=(0, 14))
        controls_row.grid_columnconfigure(0, weight=1, uniform="rep")
        controls_row.grid_columnconfigure(1, weight=1, uniform="rep")

        # 1. Overall Class Performance Report Card
        class_card, class_body = create_section_card(
            controls_row,
            "Overall Class Performance Report",
            f"{summary['total_students']} student(s) • Class Avg: {summary['class_average']:.1f}% • Pass Rate: {summary['pass_rate']:.1f}%",
        )
        class_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        class_btns = ctk.CTkFrame(class_body, fg_color="transparent")
        class_btns.pack(fill="x")

        ctk.CTkButton(
            class_btns,
            text="Preview Class Report",
            command=self._preview_class_report,
            font=FONTS["body_bold"],
            fg_color=COLORS["subtle_bg"],
            text_color=COLORS["text_primary"],
            hover_color=COLORS["card_border"],
            corner_radius=8,
            height=38,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            class_btns,
            text="Export Class PDF",
            command=self._export_class_pdf,
            font=FONTS["body_bold"],
            fg_color=COLORS["accent_blue"],
            hover_color=COLORS["accent_blue_hover"],
            corner_radius=8,
            height=38,
        ).pack(side="left")

        # 2. Individual Student Academic Report Card
        student_card, student_body = create_section_card(
            controls_row,
            "Individual Student Academic Report",
            "Includes student ID, name, subjects, marks, total, average, grade, and pass/fail status.",
        )
        student_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        if not students:
            ctk.CTkLabel(
                student_body,
                text="Add students first to preview or export individual report cards.",
                font=FONTS["body"],
                text_color=COLORS["text_muted"],
            ).pack(anchor="w")
        else:
            self._label_to_id = {
                f"{s['student_id']} — {s['name']}": s["student_id"] for s in students
            }
            labels = list(self._label_to_id.keys())
            if self.selected_student_var.get() not in self._label_to_id:
                self.selected_student_var.set(labels[0])

            ctk.CTkOptionMenu(
                student_body,
                variable=self.selected_student_var,
                values=labels,
                command=lambda _choice: self._preview_student_report(),
                height=36,
                corner_radius=8,
                fg_color=COLORS["accent_purple"],
                button_color=COLORS["accent_purple_hover"],
            ).pack(fill="x", pady=(0, 10))

            stu_btns = ctk.CTkFrame(student_body, fg_color="transparent")
            stu_btns.pack(fill="x")

            ctk.CTkButton(
                stu_btns,
                text="Preview Student Report",
                command=self._preview_student_report,
                font=FONTS["body_bold"],
                fg_color=COLORS["subtle_bg"],
                text_color=COLORS["text_primary"],
                hover_color=COLORS["card_border"],
                corner_radius=8,
                height=38,
            ).pack(side="left", padx=(0, 10))

            ctk.CTkButton(
                stu_btns,
                text="Export Student PDF",
                command=self._export_student_pdf,
                font=FONTS["body_bold"],
                fg_color=COLORS["accent_purple"],
                hover_color=COLORS["accent_purple_hover"],
                corner_radius=8,
                height=38,
            ).pack(side="left")

        self.status_label = ctk.CTkLabel(
            self,
            text="",
            font=FONTS["small_bold"],
            text_color=COLORS["success"],
        )
        self.status_label.pack(anchor="w", padx=28, pady=(0, 10))

        # Live Report Preview Card
        preview_card, preview_body = create_section_card(
            self,
            "Report Preview",
            "Live text preview of the report data that will be exported to PDF",
        )
        preview_card.pack(fill="x", padx=24, pady=(0, 16))

        self.preview_box = ctk.CTkTextbox(
            preview_body,
            height=210,
            font=("Consolas", 12),
            fg_color=COLORS["subtle_bg"],
            text_color=COLORS["text_primary"],
            corner_radius=8,
        )
        self.preview_box.pack(fill="x")

        if students:
            self._preview_student_report()
        else:
            self._preview_class_report()

        # Saved Exports Card
        exports_card, exports_body = create_section_card(
            self,
            "Saved PDF Exports",
            f"Generated PDF files saved locally in {EXPORTS_DIR}",
        )
        exports_card.pack(fill="x", padx=24, pady=(0, 24))

        self.exports_container = ctk.CTkFrame(exports_body, fg_color="transparent")
        self.exports_container.pack(fill="x")
        self._render_exports_list()

    def _set_preview_text(self, text):
        self.preview_box.configure(state="normal")
        self.preview_box.delete("1.0", "end")
        self.preview_box.insert("1.0", text)
        self.preview_box.configure(state="disabled")

    def _get_selected_student_summary(self):
        student_id = self._label_to_id.get(self.selected_student_var.get())
        student = find_student_by_id(self.app.get_students(), student_id)
        if student is None:
            return None
        settings = self.app.get_settings()
        return generate_student_summary(
            student,
            grading_scale=settings["grading_scale"],
            pass_mark=settings["pass_mark"],
            weak_threshold=settings["weak_subject_threshold"],
        )

    def _preview_student_report(self):
        student_summary = self._get_selected_student_summary()
        if student_summary is None:
            self._set_preview_text("No student selected.")
            return
        self._set_preview_text(format_student_report_text(student_summary))

    def _preview_class_report(self):
        summary = self.app.get_class_summary()
        self._set_preview_text(format_class_report_text(summary))

    def _export_class_pdf(self):
        summary = self.app.get_class_summary()
        pass_mark = self.app.get_settings()["pass_mark"]
        pdf_path = export_class_report_pdf(summary, pass_mark=pass_mark)
        self.app.log_activity(f"Exported class PDF report: {pdf_path.name}", category="Report")
        self.status_label.configure(
            text=f"Saved class PDF report: {pdf_path}",
            text_color=COLORS["success"],
        )
        self._render_exports_list()

    def _export_student_pdf(self):
        student_summary = self._get_selected_student_summary()
        if student_summary is None:
            return
        pass_mark = self.app.get_settings()["pass_mark"]
        pdf_path = export_student_report_pdf(student_summary, pass_mark=pass_mark)
        self.app.log_activity(
            f"Exported student PDF for {student_summary['name']} ({student_summary['student_id']})",
            category="Report",
        )
        self.status_label.configure(
            text=f"Saved student PDF report: {pdf_path}",
            text_color=COLORS["success"],
        )
        self._render_exports_list()

    def _render_exports_list(self):
        for child in self.exports_container.winfo_children():
            child.destroy()

        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        pdf_files = sorted(
            EXPORTS_DIR.glob("*.pdf"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )[:10]

        if not pdf_files:
            ctk.CTkLabel(
                self.exports_container,
                text="No PDF reports exported yet.",
                font=FONTS["body"],
                text_color=COLORS["text_muted"],
            ).pack(anchor="w", pady=6)
            return

        for idx, pdf_file in enumerate(pdf_files):
            row_bg = COLORS["table_row_alt"] if idx % 2 == 1 else "transparent"
            row = ctk.CTkFrame(self.exports_container, fg_color=row_bg, corner_radius=8)
            row.pack(fill="x", pady=2)
            size_kb = max(1, round(pdf_file.stat().st_size / 1024))
            ctk.CTkLabel(
                row,
                text=f"📄  {pdf_file.name}",
                font=FONTS["body"],
                text_color=COLORS["text_primary"],
            ).pack(side="left", padx=12, pady=7)
            ctk.CTkLabel(
                row,
                text=f"{size_kb} KB",
                font=FONTS["small"],
                text_color=COLORS["text_muted"],
            ).pack(side="right", padx=12, pady=7)
