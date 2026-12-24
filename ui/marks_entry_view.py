"""Marks Entry page: add, update, and remove subject marks with live core summary."""

import customtkinter as ctk

from config import DEFAULT_SUBJECTS
from core.calculator import generate_student_summary
from core.student_manager import (
    add_or_update_subject_mark,
    find_student_by_id,
    list_all_subjects,
    remove_subject_mark,
)
from ui.theme import COLORS, FONTS, create_page_header, create_section_card


class MarksEntryView(ctk.CTkScrollableFrame):
    """Subject marks editor connected directly to core validation and calculations."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["app_bg"], corner_radius=0)
        self.app = app
        self.selected_student_var = ctk.StringVar(value="")
        self.subject_var = ctk.StringVar(value=DEFAULT_SUBJECTS[0])
        self.mark_var = ctk.StringVar(value="")
        self.feedback_label = None
        self.summary_container = None
        self._label_to_id = {}
        self.subject_combo = None

    def refresh(self):
        """Rebuild the Marks Entry page."""
        for child in self.winfo_children():
            child.destroy()

        create_page_header(
            self,
            title="Marks Entry",
            subtitle="Record or update subject marks (0–100) with instant grade and pass/fail evaluation.",
        )

        students = self.app.get_students()
        if not students:
            card, body = create_section_card(
                self,
                "No Students Available",
                "Add at least one student before entering marks.",
            )
            card.pack(fill="x", padx=24, pady=12)
            ctk.CTkButton(
                body,
                text="Go to Students Page",
                command=lambda: self.app.navigate("students"),
                fg_color=COLORS["accent_blue"],
                hover_color=COLORS["accent_blue_hover"],
                corner_radius=8,
                height=38,
            ).pack(anchor="w")
            return

        self._label_to_id = {
            f"{s['student_id']} — {s['name']}": s["student_id"] for s in students
        }
        labels = list(self._label_to_id.keys())
        if self.selected_student_var.get() not in self._label_to_id:
            self.selected_student_var.set(labels[0])

        # Entry Form Card
        form_card, form_body = create_section_card(
            self,
            "Select Student & Enter Mark",
            "Choose a student, add a subject if needed, then enter and save its mark.",
        )
        form_card.pack(fill="x", padx=24, pady=(0, 16))

        grid = ctk.CTkFrame(form_body, fg_color="transparent")
        grid.pack(fill="x")
        grid.grid_columnconfigure(0, weight=2)
        grid.grid_columnconfigure(1, weight=2)
        grid.grid_columnconfigure(2, weight=1)
        grid.grid_columnconfigure(3, weight=0)

        ctk.CTkLabel(grid, text="Student", font=FONTS["small_bold"], text_color=COLORS["text_secondary"]).grid(
            row=0, column=0, sticky="w", pady=(0, 4)
        )
        subject_header = ctk.CTkFrame(grid, fg_color="transparent")
        subject_header.grid(row=0, column=1, sticky="ew", padx=10, pady=(0, 4))
        ctk.CTkLabel(
            subject_header,
            text="Subject",
            font=FONTS["small_bold"],
            text_color=COLORS["text_secondary"],
        ).pack(side="left")
        ctk.CTkButton(
            subject_header,
            text="+ Add Subject",
            command=self._handle_add_subject,
            font=FONTS["small_bold"],
            fg_color=COLORS["success_soft"],
            hover_color=COLORS["table_header"],
            text_color=COLORS["success"],
            corner_radius=6,
            height=26,
            width=102,
        ).pack(side="right")
        ctk.CTkLabel(grid, text="Mark (0–100)", font=FONTS["small_bold"], text_color=COLORS["text_secondary"]).grid(
            row=0, column=2, sticky="w", padx=(0, 10), pady=(0, 4)
        )

        ctk.CTkOptionMenu(
            grid,
            variable=self.selected_student_var,
            values=labels,
            command=lambda _choice: self._render_student_marks(),
            height=38,
            corner_radius=8,
            fg_color=COLORS["accent_blue"],
            button_color=COLORS["accent_blue_hover"],
        ).grid(row=1, column=0, sticky="ew")

        subject_choices = self._get_subject_choices(students)
        self.subject_combo = ctk.CTkComboBox(
            grid,
            variable=self.subject_var,
            values=subject_choices,
            height=38,
            corner_radius=8,
            font=FONTS["body"],
        )
        self.subject_combo.grid(row=1, column=1, sticky="ew", padx=10)

        ctk.CTkEntry(
            grid,
            textvariable=self.mark_var,
            placeholder_text="e.g. 85",
            height=38,
            corner_radius=8,
            font=FONTS["body"],
        ).grid(row=1, column=2, sticky="ew", padx=(0, 10))

        ctk.CTkButton(
            grid,
            text="Save Mark",
            command=self._handle_save_mark,
            font=FONTS["body_bold"],
            fg_color=COLORS["accent_purple"],
            hover_color=COLORS["accent_purple_hover"],
            corner_radius=8,
            height=38,
            width=120,
        ).grid(row=1, column=3, sticky="e")

        self.feedback_label = ctk.CTkLabel(
            form_body,
            text="",
            font=FONTS["small_bold"],
            text_color=COLORS["text_secondary"],
        )
        self.feedback_label.pack(anchor="w", pady=(8, 0))

        # Live Summary & Subject Marks Card
        summary_card, summary_body = create_section_card(
            self,
            "Selected Student Marks & Live Evaluation",
            "Automatically recalculated by core/calculator.py after every change.",
        )
        summary_card.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        self.summary_container = ctk.CTkFrame(summary_body, fg_color="transparent")
        self.summary_container.pack(fill="both", expand=True)
        self._render_student_marks()

    def _get_selected_student_id(self):
        return self._label_to_id.get(self.selected_student_var.get())

    def _get_subject_choices(self, students=None):
        students = self.app.get_students() if students is None else students
        saved_subjects = self.app.get_settings().get("subjects", [])
        return list(dict.fromkeys(DEFAULT_SUBJECTS + saved_subjects + list_all_subjects(students)))

    def _handle_add_subject(self):
        dialog = ctk.CTkInputDialog(text="Enter the new subject name:", title="Add Subject")
        subject = dialog.get_input()
        if subject is None:
            return

        subject = subject.strip()
        if not subject:
            self.feedback_label.configure(
                text="Enter a subject name before adding it.",
                text_color=COLORS["danger"],
            )
            return

        choices = self._get_subject_choices()
        if any(existing.casefold() == subject.casefold() for existing in choices):
            self.feedback_label.configure(
                text=f"{subject} is already in the subject list.",
                text_color=COLORS["warning"],
            )
            self.subject_var.set(next(existing for existing in choices if existing.casefold() == subject.casefold()))
            return

        updated_settings = dict(self.app.get_settings())
        updated_settings["subjects"] = list(updated_settings.get("subjects", [])) + [subject]
        self.app.update_settings(updated_settings)
        self.subject_combo.configure(values=self._get_subject_choices())
        self.subject_var.set(subject)
        self.feedback_label.configure(
            text=f"Added {subject}. Enter a mark and select Save Mark to record it.",
            text_color=COLORS["success"],
        )

    def _handle_save_mark(self):
        student_id = self._get_selected_student_id()
        subject = self.subject_var.get().strip()
        raw_mark = self.mark_var.get().strip()

        try:
            numeric_mark = float(raw_mark)
        except ValueError:
            self.feedback_label.configure(
                text="Please enter a valid numeric mark between 0 and 100.",
                text_color=COLORS["danger"],
            )
            return

        try:
            updated = add_or_update_subject_mark(
                self.app.get_students(),
                student_id,
                subject,
                numeric_mark,
            )
        except ValueError as exc:
            self.feedback_label.configure(text=str(exc), text_color=COLORS["danger"])
            return

        self.mark_var.set("")
        subject_choices = self._get_subject_choices()
        self.subject_combo.configure(values=subject_choices)
        self.app.save_and_log(
            f"Saved {subject.strip()} mark ({numeric_mark:.1f}) for {updated['name']} ({student_id})",
            category="Marks",
        )
        self.feedback_label.configure(
            text=f"Saved {subject.strip()} = {numeric_mark:.1f} for {updated['name']}.",
            text_color=COLORS["success"],
        )
        self._render_student_marks()

    def _handle_remove_subject(self, student_id, subject):
        try:
            updated = remove_subject_mark(self.app.get_students(), student_id, subject)
        except ValueError as exc:
            self.feedback_label.configure(text=str(exc), text_color=COLORS["danger"])
            return

        self.app.save_and_log(
            f"Removed {subject} mark for {updated['name']} ({student_id})",
            category="Marks",
        )
        self._render_student_marks()

    def _render_student_marks(self):
        for child in self.summary_container.winfo_children():
            child.destroy()

        student_id = self._get_selected_student_id()
        student = find_student_by_id(self.app.get_students(), student_id)
        if student is None:
            return

        settings = self.app.get_settings()
        summary = generate_student_summary(
            student,
            grading_scale=settings["grading_scale"],
            pass_mark=settings["pass_mark"],
            weak_threshold=settings["weak_subject_threshold"],
        )

        # Mini live metrics bar
        metrics_bar = ctk.CTkFrame(
            self.summary_container,
            fg_color=COLORS["subtle_bg"],
            corner_radius=10,
        )
        metrics_bar.pack(fill="x", pady=(0, 14))
        for col in range(4):
            metrics_bar.grid_columnconfigure(col, weight=1)

        items = [
            ("Total Marks", f"{summary['total_marks']:.1f}"),
            ("Average", f"{summary['average_marks']:.2f}%"),
            ("Grade", summary["grade"]),
            ("Status", summary["status"]),
        ]
        for col, (label, val) in enumerate(items):
            cell = ctk.CTkFrame(metrics_bar, fg_color="transparent")
            cell.grid(row=0, column=col, pady=10)
            ctk.CTkLabel(cell, text=label, font=FONTS["small"], text_color=COLORS["text_muted"]).pack()
            val_color = (
                COLORS["success"]
                if label == "Status" and summary["passed"]
                else COLORS["danger"]
                if label == "Status"
                else COLORS["text_primary"]
            )
            ctk.CTkLabel(cell, text=val, font=FONTS["section_title"], text_color=val_color).pack()

        marks = summary["marks"]
        if not marks:
            ctk.CTkLabel(
                self.summary_container,
                text="No subjects recorded yet for this student.",
                font=FONTS["body"],
                text_color=COLORS["text_muted"],
            ).pack(pady=14)
            return

        for idx, (subject, score) in enumerate(marks.items()):
            row_bg = COLORS["table_row_alt"] if idx % 2 == 1 else "transparent"
            row = ctk.CTkFrame(self.summary_container, fg_color=row_bg, corner_radius=8)
            row.pack(fill="x", pady=2)

            ctk.CTkLabel(
                row,
                text=subject,
                font=FONTS["body_bold"],
                text_color=COLORS["text_primary"],
            ).pack(side="left", padx=12, pady=8)

            score_color = COLORS["danger"] if score < settings["pass_mark"] else COLORS["text_primary"]
            ctk.CTkLabel(
                row,
                text=f"{score:.1f} / 100",
                font=FONTS["body_bold"],
                text_color=score_color,
            ).pack(side="left", padx=20, pady=8)

            ctk.CTkButton(
                row,
                text="Remove",
                width=74,
                height=28,
                corner_radius=6,
                font=FONTS["small_bold"],
                fg_color=COLORS["danger"],
                hover_color="#B91C1C",
                command=lambda sid=student_id, subj=subject: self._handle_remove_subject(sid, subj),
            ).pack(side="right", padx=10, pady=6)
