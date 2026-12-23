"""GradeSphere Marks Management page: search, select student, add/edit/remove/save marks."""

import customtkinter as ctk

from config import DEFAULT_SUBJECTS
from core.calculations import calculate_student_performance
from core.student_manager import get_student, search_students, update_student
from core.validators import validate_mark, validate_subject_name
from ui.components import (
    EmptyState,
    PrimaryButton,
    SearchField,
    SecondaryButton,
    SectionCard,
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


class MarksManagementPage(ctk.CTkScrollableFrame):
    """Dedicated Marks Management page with live preview and strict 0–100 validation."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["bg"], corner_radius=0)
        self.app = app
        self.search_query = ""
        self.selected_student_id = None
        self.working_subjects = {}
        self.has_unsaved_changes = False

        self.student_list_frame = None
        self.editor_container = None
        self.subject_combo = None
        self.mark_entry = None
        self.feedback_label = None
        self.subjects_rows_frame = None
        self.preview_bar = None

    def on_search(self, query):
        """Sync with the top header search field."""
        self.search_query = query
        if self.student_list_frame is not None and self.student_list_frame.winfo_exists():
            self._render_student_selector()

    def refresh(self):
        """Rebuild the Marks Management page from live student records."""
        for child in self.winfo_children():
            child.destroy()

        students = self.app.students
        if not students:
            self.selected_student_id = None
            self.working_subjects = {}
            EmptyState(
                self,
                title="No Students Available for Marks Management",
                description="Add at least one student first, then manage their subject marks here.",
                icon=self.app.icons["empty"],
                action_text="+ Add Student",
                action_command=self.app.open_add_student_form,
            ).pack(fill="x", padx=SPACING["page_pad_x"], pady=SPACING["page_pad_y"])
            return

        # Keep selected student if still present, otherwise select the first student
        if get_student(students, self.selected_student_id) is None:
            self._load_student_into_editor(students[0]["student_id"])
        else:
            self._load_student_into_editor(self.selected_student_id)

        # 2-column responsive workspace: Left Student Selector (1) + Right Marks Editor (2)
        split = ctk.CTkFrame(self, fg_color="transparent")
        split.pack(fill="both", expand=True, padx=SPACING["page_pad_x"], pady=SPACING["page_pad_y"])
        split.grid_columnconfigure(0, weight=1, minsize=300)
        split.grid_columnconfigure(1, weight=2, minsize=520)
        split.grid_rowconfigure(0, weight=1)

        # Left Panel: Searchable Student Selector
        left_card = SectionCard(
            split,
            "Select Student",
            "Search and click a student to manage their marks",
        )
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        search_box = SearchField(
            left_card.body,
            icon=self.app.icons["search"],
            placeholder="Filter students...",
            on_change=self._on_local_search,
            width=240,
        )
        if self.search_query:
            search_box.entry.insert(0, self.search_query)
        search_box.pack(fill="x", pady=(0, 10))

        self.student_list_frame = ctk.CTkFrame(left_card.body, fg_color="transparent")
        self.student_list_frame.pack(fill="both", expand=True)
        self._render_student_selector()

        # Right Panel: Marks Editor
        self.editor_container = ctk.CTkFrame(split, fg_color="transparent")
        self.editor_container.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self._render_editor()

    def _load_student_into_editor(self, student_id):
        student = get_student(self.app.students, student_id)
        if student is None:
            return
        self.selected_student_id = student["student_id"]
        self.working_subjects = dict(student["subjects"])
        self.has_unsaved_changes = False

    def _on_local_search(self, query):
        self.search_query = query
        self._render_student_selector()

    def _select_student(self, student_id):
        self._load_student_into_editor(student_id)
        self._render_student_selector()
        self._render_editor()

    def _render_student_selector(self):
        for child in self.student_list_frame.winfo_children():
            child.destroy()

        matched = search_students(self.app.students, self.search_query)
        if not matched:
            ctk.CTkLabel(
                self.student_list_frame,
                text="No matching students found.",
                font=FONTS["small"],
                text_color=COLORS["text_secondary"],
            ).pack(pady=16)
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
                info,
                text=stu["student_name"],
                font=FONTS["body_bold"],
                text_color=COLORS["text_primary"],
            ).pack(anchor="w")

            ctk.CTkLabel(
                info,
                text=f"{sid} • Avg {stu['average']:.1f}% • Grade {stu['grade']}",
                font=FONTS["small"],
                text_color=COLORS["text_secondary"],
            ).pack(anchor="w")

            ctk.CTkButton(
                row,
                text="Selected" if is_selected else "Select",
                width=74,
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

    def _render_editor(self):
        for child in self.editor_container.winfo_children():
            child.destroy()

        student = get_student(self.app.students, self.selected_student_id)
        if student is None:
            return

        card = SectionCard(
            self.editor_container,
            f"{student['student_name']} ({student['student_id']})",
            "Add, edit, or remove subject marks (0–100), then click 'Save Updated Marks' to persist.",
        )
        card.pack(fill="both", expand=True)

        # Live Calculated Performance Preview Strip
        self.preview_bar = ctk.CTkFrame(
            card.body,
            fg_color=COLORS["surface_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=12,
        )
        self.preview_bar.pack(fill="x", pady=(0, 14))
        self._render_live_preview()

        # Add / Update Subject Mark Bar
        add_box = ctk.CTkFrame(
            card.body,
            fg_color=COLORS["surface_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=10,
        )
        add_box.pack(fill="x", pady=(0, 10))
        add_box.grid_columnconfigure(0, weight=2)
        add_box.grid_columnconfigure(1, weight=1)

        self.subject_combo = ctk.CTkComboBox(
            add_box,
            values=DEFAULT_SUBJECTS,
            height=36,
            corner_radius=8,
            font=FONTS["body"],
        )
        self.subject_combo.set(DEFAULT_SUBJECTS[0])
        self.subject_combo.grid(row=0, column=0, sticky="ew", padx=(12, 8), pady=12)

        self.mark_entry = ctk.CTkEntry(
            add_box,
            placeholder_text="Mark (0–100)",
            height=36,
            corner_radius=8,
            font=FONTS["body"],
        )
        self.mark_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=12)
        self.mark_entry.bind("<Return>", lambda _e: self._handle_add_or_edit_subject())

        PrimaryButton(
            add_box,
            text="Add / Update",
            width=120,
            height=36,
            command=self._handle_add_or_edit_subject,
        ).grid(row=0, column=2, padx=(0, 12), pady=12)

        self.feedback_label = ctk.CTkLabel(
            card.body,
            text="",
            font=FONTS["small_bold"],
            text_color=COLORS["text_secondary"],
        )
        self.feedback_label.pack(anchor="w", pady=(0, 8))

        # Existing Subjects Table
        self.subjects_rows_frame = ctk.CTkFrame(card.body, fg_color="transparent")
        self.subjects_rows_frame.pack(fill="both", expand=True, pady=(0, 14))
        self._render_subject_rows()

        # Save / Reset Footer
        footer = ctk.CTkFrame(card.body, fg_color="transparent")
        footer.pack(fill="x")

        PrimaryButton(
            footer,
            text="Save Updated Marks",
            width=176,
            height=40,
            command=self._handle_save_marks,
        ).pack(side="right")

        SecondaryButton(
            footer,
            text="Revert Changes",
            width=132,
            height=40,
            command=self._handle_revert,
        ).pack(side="right", padx=(0, 10))

    def _render_live_preview(self):
        for child in self.preview_bar.winfo_children():
            child.destroy()

        for col in range(4):
            self.preview_bar.grid_columnconfigure(col, weight=1)

        if self.working_subjects:
            perf = calculate_student_performance(
                self.working_subjects,
                grading_scale=self.app.settings["grading_scale"],
                pass_mark=self.app.settings["minimum_average"],
                min_subject_mark=self.app.settings["minimum_subject_mark"],
            )
            values = [
                ("Total Marks", f"{perf['total']:.1f}"),
                ("Average", f"{perf['average']:.2f}%"),
                ("Grade", perf["grade"]),
                ("Status", perf["status"]),
            ]
        else:
            values = [
                ("Total Marks", "0.0"),
                ("Average", "0.00%"),
                ("Grade", "N/A"),
                ("Status", "Fail"),
            ]

        for col, (label, val) in enumerate(values):
            cell = ctk.CTkFrame(self.preview_bar, fg_color="transparent")
            cell.grid(row=0, column=col, pady=12)
            ctk.CTkLabel(cell, text=label, font=FONTS["small"], text_color=COLORS["text_secondary"]).pack()
            if label == "Status":
                StatusBadge(
                    cell, text=val, variant="success" if val == "Pass" else "danger"
                ).pack(pady=(4, 0))
            elif label == "Grade":
                StatusBadge(
                    cell, text=val, variant=GRADE_VARIANTS.get(val, "neutral")
                ).pack(pady=(4, 0))
            else:
                ctk.CTkLabel(
                    cell, text=val, font=FONTS["section_title"], text_color=COLORS["text_primary"]
                ).pack(pady=(2, 0))

    def _render_subject_rows(self):
        for child in self.subjects_rows_frame.winfo_children():
            child.destroy()

        if not self.working_subjects:
            ctk.CTkLabel(
                self.subjects_rows_frame,
                text="No subjects remaining. Add at least one subject before saving.",
                font=FONTS["small_bold"],
                text_color=COLORS["danger"],
            ).pack(pady=16)
            return

        for subject_name, score in self.working_subjects.items():
            row = ctk.CTkFrame(
                self.subjects_rows_frame,
                fg_color=COLORS["surface_alt"],
                border_width=1,
                border_color=COLORS["border"],
                corner_radius=10,
            )
            row.pack(fill="x", pady=3)
            row.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(
                row,
                text=subject_name,
                font=FONTS["body_bold"],
                text_color=COLORS["text_primary"],
                width=140,
                anchor="w",
            ).grid(row=0, column=0, sticky="w", padx=12, pady=10)

            bar = ctk.CTkProgressBar(
                row,
                height=7,
                corner_radius=4,
                fg_color=COLORS["border"],
                progress_color=COLORS["success"] if score >= self.app.settings["minimum_subject_mark"] else COLORS["danger"],
            )
            bar.set(max(0.0, min(1.0, score / 100.0)))
            bar.grid(row=0, column=1, sticky="ew", padx=10, pady=10)

            ctk.CTkLabel(
                row,
                text=f"{score:.1f} / 100",
                font=FONTS["body_bold"],
                text_color=COLORS["text_primary"],
                width=76,
            ).grid(row=0, column=2, padx=8)

            StatusBadge(
                row,
                text="Pass" if score >= self.app.settings["minimum_subject_mark"] else f"Below {self.app.settings['minimum_subject_mark']:g}",
                variant="success" if score >= self.app.settings["minimum_subject_mark"] else "danger",
            ).grid(row=0, column=3, padx=6)

            btns = ctk.CTkFrame(row, fg_color="transparent")
            btns.grid(row=0, column=4, sticky="e", padx=10, pady=6)

            ctk.CTkButton(
                btns,
                text="Edit",
                width=50,
                height=26,
                corner_radius=6,
                font=FONTS["small_bold"],
                fg_color=COLORS["primary_soft"],
                text_color=COLORS["primary"],
                hover_color=COLORS["table_header"],
                command=lambda s=subject_name, m=score: self._prefill_edit(s, m),
            ).pack(side="left", padx=(0, 5))

            ctk.CTkButton(
                btns,
                text="Remove",
                width=64,
                height=26,
                corner_radius=6,
                font=FONTS["small_bold"],
                fg_color=COLORS["danger_soft"],
                text_color=COLORS["danger"],
                hover_color="#FECACA",
                command=lambda s=subject_name: self._handle_remove_subject(s),
            ).pack(side="left")

    def _prefill_edit(self, subject_name, current_mark):
        self.subject_combo.set(subject_name)
        self.mark_entry.delete(0, "end")
        self.mark_entry.insert(0, f"{current_mark:g}")
        self.feedback_label.configure(
            text=f"Editing '{subject_name}'. Enter the new mark (0–100) and click 'Add / Update'.",
            text_color=COLORS["secondary"],
        )

    def _handle_add_or_edit_subject(self):
        raw_subject = self.subject_combo.get()
        raw_mark = self.mark_entry.get().strip()

        try:
            clean_subject = validate_subject_name(raw_subject)
        except ValueError as exc:
            self.feedback_label.configure(text=str(exc), text_color=COLORS["danger"])
            return

        try:
            numeric_mark = float(raw_mark)
            validated_mark = validate_mark(numeric_mark)
        except ValueError:
            self.feedback_label.configure(
                text="Invalid mark: please enter a number between 0 and 100.",
                text_color=COLORS["danger"],
            )
            return

        # Match existing subject case-insensitively when editing
        matched_key = None
        for existing_key in self.working_subjects.keys():
            if existing_key.lower() == clean_subject.lower():
                matched_key = existing_key
                break

        target_key = matched_key if matched_key is not None else clean_subject
        action_verb = "Updated" if matched_key is not None else "Added"
        self.working_subjects[target_key] = validated_mark
        self.has_unsaved_changes = True
        self.mark_entry.delete(0, "end")

        self._render_live_preview()
        self._render_subject_rows()
        self.feedback_label.configure(
            text=f"{action_verb} {target_key} = {validated_mark:.1f}. Click 'Save Updated Marks' to save to disk.",
            text_color=COLORS["primary"],
        )

    def _handle_remove_subject(self, subject_name):
        if subject_name in self.working_subjects:
            del self.working_subjects[subject_name]
            self.has_unsaved_changes = True
        self._render_live_preview()
        self._render_subject_rows()
        self.feedback_label.configure(
            text=f"Removed '{subject_name}'. Click 'Save Updated Marks' to persist.",
            text_color=COLORS["warning"],
        )

    def _handle_revert(self):
        self._load_student_into_editor(self.selected_student_id)
        self._render_live_preview()
        self._render_subject_rows()
        self.feedback_label.configure(
            text="Reverted unsaved changes.",
            text_color=COLORS["text_secondary"],
        )

    def _handle_save_marks(self):
        if not self.working_subjects:
            self.feedback_label.configure(
                text="Cannot save: each student must have at least one subject.",
                text_color=COLORS["danger"],
            )
            return

        try:
            updated = update_student(
                self.app.students,
                self.selected_student_id,
                subjects=self.working_subjects,
                grading_scale=self.app.settings["grading_scale"],
                pass_mark=self.app.settings["minimum_average"],
                min_subject_mark=self.app.settings["minimum_subject_mark"],
            )
        except ValueError as exc:
            self.feedback_label.configure(text=str(exc), text_color=COLORS["danger"])
            return

        self.app.save_students_data()
        self.has_unsaved_changes = False
        self._render_student_selector()
        self._render_live_preview()
        self.feedback_label.configure(
            text=f"Saved! New Total: {updated['total']:.1f} • Avg: {updated['average']:.2f}% • Grade {updated['grade']} ({updated['status']}).",
            text_color=COLORS["success"],
        )
        self.app.notify(
            f"Saved updated marks for {updated['student_name']} ({updated['student_id']}).",
            variant="success",
        )
