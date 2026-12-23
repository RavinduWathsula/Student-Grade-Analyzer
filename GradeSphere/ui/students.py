"""GradeSphere Student Management page with multi-subject form, filters, and detail viewer."""

import customtkinter as ctk

from config import DEFAULT_SETTINGS, DEFAULT_SUBJECTS
from core.student_manager import (
    add_student,
    delete_student,
    generate_next_student_id,
    get_student,
    search_students,
    update_student,
)
from core.validators import validate_mark, validate_subject_name
from ui.components import (
    ConfirmDialog,
    DangerButton,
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


class StudentFormDialog(ctk.CTkToplevel):
    """Modal dialog to add or edit a student with multiple validated subjects."""

    def __init__(self, master, app, existing_student=None, on_saved=None):
        super().__init__(master)
        self.app = app
        self.existing_student = existing_student
        self.on_saved = on_saved
        self.is_edit = existing_student is not None

        # Working dictionary of {subject_name: float_mark}
        self.subjects_map = (
            dict(existing_student["subjects"]) if self.is_edit else {}
        )

        self.title("Edit Student" if self.is_edit else "Add New Student")
        self.geometry("600x620")
        self.minsize(560, 560)
        self.configure(fg_color=COLORS["surface"])
        self.transient(master)
        self.grab_set()

        self._build_ui()
        self.after(80, self.name_entry.focus_set)

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color=COLORS["navy"], corner_radius=0)
        header.pack(fill="x")

        ctk.CTkLabel(
            header,
            text="Edit Student Record" if self.is_edit else "Add New Student",
            font=FONTS["header_title"],
            text_color="#FFFFFF",
        ).pack(anchor="w", padx=24, pady=(16, 2))

        ctk.CTkLabel(
            header,
            text="Enter student details and add one or more subjects with marks (0–100).",
            font=FONTS["small"],
            text_color="#CBD5E1",
        ).pack(anchor="w", padx=24, pady=(0, 14))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=24, pady=18)

        # Row 1: Student ID + Full Name
        id_name_row = ctk.CTkFrame(body, fg_color="transparent")
        id_name_row.pack(fill="x", pady=(0, 14))
        id_name_row.grid_columnconfigure(1, weight=1)

        id_col = ctk.CTkFrame(id_name_row, fg_color="transparent")
        id_col.grid(row=0, column=0, sticky="w", padx=(0, 12))
        ctk.CTkLabel(
            id_col, text="Student ID *", font=FONTS["small_bold"], text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 4))

        self.id_entry = ctk.CTkEntry(
            id_col,
            width=150,
            height=38,
            corner_radius=SPACING["control_radius"],
            font=FONTS["body_bold"],
        )
        initial_id = (
            self.existing_student["student_id"]
            if self.is_edit
            else generate_next_student_id(self.app.students)
        )
        self.id_entry.insert(0, initial_id)
        if self.is_edit:
            self.id_entry.configure(state="disabled")
        self.id_entry.pack()

        name_col = ctk.CTkFrame(id_name_row, fg_color="transparent")
        name_col.grid(row=0, column=1, sticky="ew")
        ctk.CTkLabel(
            name_col, text="Full Name *", font=FONTS["small_bold"], text_color=COLORS["text_secondary"]
        ).pack(anchor="w", pady=(0, 4))

        self.name_entry = ctk.CTkEntry(
            name_col,
            placeholder_text="Enter student's full name",
            height=38,
            corner_radius=SPACING["control_radius"],
            font=FONTS["body"],
        )
        if self.is_edit:
            self.name_entry.insert(0, self.existing_student["student_name"])
        self.name_entry.pack(fill="x")

        # Row 2: Add Subject Bar
        subj_section = ctk.CTkFrame(
            body,
            fg_color=COLORS["surface_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=12,
        )
        subj_section.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            subj_section,
            text="Add Subjects & Marks",
            font=FONTS["card_title"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=14, pady=(12, 8))

        add_row = ctk.CTkFrame(subj_section, fg_color="transparent")
        add_row.pack(fill="x", padx=14, pady=(0, 14))
        add_row.grid_columnconfigure(0, weight=2)
        add_row.grid_columnconfigure(1, weight=1)

        self.subject_combo = ctk.CTkComboBox(
            add_row,
            values=DEFAULT_SUBJECTS,
            height=36,
            corner_radius=8,
            font=FONTS["body"],
        )
        self.subject_combo.set(DEFAULT_SUBJECTS[0])
        self.subject_combo.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.mark_entry = ctk.CTkEntry(
            add_row,
            placeholder_text="Mark (0–100)",
            height=36,
            corner_radius=8,
            font=FONTS["body"],
        )
        self.mark_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.mark_entry.bind("<Return>", lambda _e: self._handle_add_subject())

        PrimaryButton(
            add_row,
            text="+ Add Subject",
            width=120,
            height=36,
            command=self._handle_add_subject,
        ).grid(row=0, column=2)

        # Feedback label for validation errors
        self.error_label = ctk.CTkLabel(
            body,
            text="",
            font=FONTS["small_bold"],
            text_color=COLORS["danger"],
        )
        self.error_label.pack(anchor="w", pady=(0, 6))

        # Added Subjects List
        ctk.CTkLabel(
            body,
            text="Added Subjects",
            font=FONTS["small_bold"],
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", pady=(0, 4))

        self.subjects_list_frame = ctk.CTkScrollableFrame(
            body,
            height=175,
            fg_color=COLORS["surface_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=10,
        )
        self.subjects_list_frame.pack(fill="both", expand=True, pady=(0, 14))
        self._render_subjects_list()

        # Footer Buttons: Save Student + Cancel
        footer = ctk.CTkFrame(body, fg_color="transparent")
        footer.pack(fill="x")

        SecondaryButton(
            footer,
            text="Cancel",
            width=104,
            height=38,
            command=self.destroy,
        ).pack(side="right")

        PrimaryButton(
            footer,
            text="Save Changes" if self.is_edit else "Save Student",
            width=140,
            height=38,
            command=self._handle_save_student,
        ).pack(side="right", padx=(0, 10))

    def _handle_add_subject(self):
        raw_subject = self.subject_combo.get()
        raw_mark = self.mark_entry.get().strip()

        try:
            clean_subject = validate_subject_name(raw_subject)
        except ValueError as exc:
            self.error_label.configure(text=str(exc))
            return

        # Prevent duplicate subject names within one student (case-insensitive)
        for existing_subj in self.subjects_map.keys():
            if existing_subj.lower() == clean_subject.lower():
                self.error_label.configure(
                    text=f"Duplicate subject '{clean_subject}' is not allowed for the same student."
                )
                return

        try:
            numeric_mark = float(raw_mark)
            validated_mark = validate_mark(numeric_mark)
        except ValueError:
            self.error_label.configure(
                text="Subject mark must be a valid number between 0 and 100."
            )
            return

        self.subjects_map[clean_subject] = validated_mark
        self.mark_entry.delete(0, "end")
        self.error_label.configure(text="")
        self._render_subjects_list()

    def _handle_remove_subject(self, subject_name):
        if subject_name in self.subjects_map:
            del self.subjects_map[subject_name]
        self._render_subjects_list()

    def _render_subjects_list(self):
        for child in self.subjects_list_frame.winfo_children():
            child.destroy()

        if not self.subjects_map:
            ctk.CTkLabel(
                self.subjects_list_frame,
                text="No subjects added yet. Add at least one subject above.",
                font=FONTS["small"],
                text_color=COLORS["text_secondary"],
            ).pack(pady=24)
            return

        for subject_name, score in self.subjects_map.items():
            row = ctk.CTkFrame(
                self.subjects_list_frame,
                fg_color=COLORS["surface"],
                border_width=1,
                border_color=COLORS["border"],
                corner_radius=8,
            )
            row.pack(fill="x", padx=6, pady=3)

            ctk.CTkLabel(
                row,
                text=subject_name,
                font=FONTS["body_bold"],
                text_color=COLORS["text_primary"],
            ).pack(side="left", padx=12, pady=8)

            StatusBadge(
                row,
                text=f"{score:.1f} / 100",
                variant="success" if score >= self.app.settings["minimum_subject_mark"] else "danger",
            ).pack(side="left", padx=8, pady=6)

            ctk.CTkButton(
                row,
                text="Remove",
                width=70,
                height=26,
                corner_radius=6,
                font=FONTS["small_bold"],
                fg_color=COLORS["danger_soft"],
                text_color=COLORS["danger"],
                hover_color="#FECACA",
                command=lambda subj=subject_name: self._handle_remove_subject(subj),
            ).pack(side="right", padx=10, pady=6)

    def _handle_save_student(self):
        student_id = (
            self.existing_student["student_id"]
            if self.is_edit
            else self.id_entry.get().strip()
        )
        student_name = self.name_entry.get()

        if not self.subjects_map:
            self.error_label.configure(text="At least one subject is required before saving.")
            return

        try:
            if self.is_edit:
                saved = update_student(
                    self.app.students,
                    student_id,
                    student_name=student_name,
                    subjects=self.subjects_map,
                    grading_scale=self.app.settings["grading_scale"],
                    pass_mark=self.app.settings["minimum_average"],
                    min_subject_mark=self.app.settings["minimum_subject_mark"],
                )
            else:
                saved = add_student(
                    self.app.students,
                    student_id,
                    student_name,
                    self.subjects_map,
                    grading_scale=self.app.settings["grading_scale"],
                    pass_mark=self.app.settings["minimum_average"],
                    min_subject_mark=self.app.settings["minimum_subject_mark"],
                )
        except ValueError as exc:
            self.error_label.configure(text=str(exc))
            return

        self.app.save_students_data()
        action_word = "Updated" if self.is_edit else "Added"
        self.app.notify(
            f"{action_word} student {saved['student_name']} ({saved['student_id']}) — "
            f"Average: {saved['average']:.1f}%, Grade {saved['grade']} ({saved['status']}).",
            variant="success",
        )
        self.destroy()
        if self.on_saved:
            self.on_saved()


class StudentDetailDialog(ctk.CTkToplevel):
    """Modal window displaying complete individual student performance details."""

    def __init__(self, master, student, settings=None):
        super().__init__(master)
        self.settings = settings or DEFAULT_SETTINGS
        self.title(f"Student Details — {student['student_id']}")
        self.geometry("540x500")
        self.minsize(500, 440)
        self.configure(fg_color=COLORS["surface"])
        self.transient(master)
        self.grab_set()

        header = ctk.CTkFrame(self, fg_color=COLORS["navy"], corner_radius=0)
        header.pack(fill="x")

        ctk.CTkLabel(
            header,
            text=student["student_name"],
            font=FONTS["header_title"],
            text_color="#FFFFFF",
        ).pack(anchor="w", padx=24, pady=(16, 2))

        ctk.CTkLabel(
            header,
            text=f"Student ID: {student['student_id']}  •  {len(student['subjects'])} Subject(s)",
            font=FONTS["small"],
            text_color="#CBD5E1",
        ).pack(anchor="w", padx=24, pady=(0, 14))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=24, pady=18)

        # Summary Metrics Strip
        metrics = ctk.CTkFrame(
            body,
            fg_color=COLORS["surface_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=12,
        )
        metrics.pack(fill="x", pady=(0, 16))
        for col in range(4):
            metrics.grid_columnconfigure(col, weight=1)

        items = [
            ("Total", f"{student['total']:.1f}"),
            ("Average", f"{student['average']:.2f}%"),
            ("Grade", student["grade"]),
            ("Status", student["status"]),
        ]
        for col, (lbl, val) in enumerate(items):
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

        # Subject Breakdown
        ctk.CTkLabel(
            body,
            text="Subject Marks Breakdown",
            font=FONTS["card_title"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", pady=(0, 8))

        subj_list = ctk.CTkScrollableFrame(
            body,
            fg_color=COLORS["surface_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=10,
        )
        subj_list.pack(fill="both", expand=True, pady=(0, 14))

        for subj, mark in student["subjects"].items():
            row = ctk.CTkFrame(
                subj_list,
                fg_color=COLORS["surface"],
                border_width=1,
                border_color=COLORS["border"],
                corner_radius=8,
            )
            row.pack(fill="x", padx=6, pady=3)
            ctk.CTkLabel(
                row, text=subj, font=FONTS["body_bold"], text_color=COLORS["text_primary"]
            ).pack(side="left", padx=12, pady=8)

            StatusBadge(
                row,
                text="Pass" if mark >= self.settings["minimum_subject_mark"] else f"Below {self.settings['minimum_subject_mark']:g}",
                variant="success" if mark >= self.settings["minimum_subject_mark"] else "danger",
            ).pack(side="right", padx=10, pady=6)

            ctk.CTkLabel(
                row,
                text=f"{mark:.1f} / 100",
                font=FONTS["body_bold"],
                text_color=COLORS["text_primary"],
            ).pack(side="right", padx=8, pady=8)

        SecondaryButton(body, text="Close", width=100, height=36, command=self.destroy).pack(
            anchor="e"
        )


class StudentsPage(ctk.CTkScrollableFrame):
    """Student Management page with search, grade & status filters, aligned table, and CRUD."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["bg"], corner_radius=0)
        self.app = app
        self.search_query = ""
        self.grade_filter_var = ctk.StringVar(value="All Grades")
        self.status_filter_var = ctk.StringVar(value="All")
        self.search_field = None
        self.count_label = None
        self.table_container = None

    def on_search(self, query):
        """Called by the top header SearchField when typing."""
        self.search_query = query
        if self.table_container is not None and self.table_container.winfo_exists():
            self._render_table()

    def open_add_dialog(self):
        """Open the Add Student modal form."""
        StudentFormDialog(self, app=self.app, existing_student=None, on_saved=self.refresh)

    def refresh(self):
        """Rebuild the Students page from live application records."""
        for child in self.winfo_children():
            child.destroy()

        card = SectionCard(
            self,
            "Student Records",
            "Add, search, filter, inspect, edit, or delete students. All changes save automatically to data/students.json.",
        )
        card.pack(fill="both", expand=True, padx=SPACING["page_pad_x"], pady=SPACING["page_pad_y"])

        # Filter & Action Toolbar
        toolbar = ctk.CTkFrame(
            card.body,
            fg_color=COLORS["surface_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=10,
        )
        toolbar.pack(fill="x", pady=(0, 12))
        toolbar.grid_columnconfigure(0, weight=1)

        self.search_field = SearchField(
            toolbar,
            icon=self.app.icons["search"],
            placeholder="Search by Student ID or Name...",
            on_change=self._on_local_search,
            width=260,
        )
        if self.search_query:
            self.search_field.entry.insert(0, self.search_query)
        self.search_field.grid(row=0, column=0, sticky="ew", padx=(10, 8), pady=10)

        ctk.CTkSegmentedButton(
            toolbar,
            values=["All", "Pass", "Fail"],
            variable=self.status_filter_var,
            command=lambda _v: self._render_table(),
            font=FONTS["small_bold"],
            fg_color=COLORS["surface"],
            unselected_color=COLORS["surface"],
            unselected_hover_color=COLORS["table_header"],
            selected_color=COLORS["primary"],
            selected_hover_color=COLORS["primary_hover"],
            text_color=COLORS["text_primary"],
            height=36,
        ).grid(row=0, column=1, padx=(0, 8), pady=10)

        ctk.CTkOptionMenu(
            toolbar,
            variable=self.grade_filter_var,
            values=["All Grades", "A", "B", "C", "D", "F"],
            command=lambda _v: self._render_table(),
            width=116,
            height=36,
            corner_radius=8,
            fg_color=COLORS["surface"],
            button_color=COLORS["secondary"],
            button_hover_color=COLORS["secondary_hover"],
            text_color=COLORS["text_primary"],
            font=FONTS["small_bold"],
        ).grid(row=0, column=2, padx=(0, 8), pady=10)

        SecondaryButton(
            toolbar,
            text="Reset",
            width=74,
            height=36,
            command=self._reset_filters,
        ).grid(row=0, column=3, padx=(0, 8), pady=10)

        PrimaryButton(
            toolbar,
            text="+ Add Student",
            width=134,
            height=36,
            command=self.open_add_dialog,
        ).grid(row=0, column=4, padx=(0, 10), pady=10)

        self.count_label = ctk.CTkLabel(
            card.body,
            text="",
            font=FONTS["small_bold"],
            text_color=COLORS["text_secondary"],
        )
        self.count_label.pack(anchor="w", pady=(0, 8))

        self.table_container = ctk.CTkFrame(card.body, fg_color="transparent")
        self.table_container.pack(fill="both", expand=True)
        self._render_table()

    def _on_local_search(self, query):
        self.search_query = query
        self._render_table()

    def _reset_filters(self):
        self.search_query = ""
        if self.search_field is not None:
            self.search_field.clear()
        self.grade_filter_var.set("All Grades")
        self.status_filter_var.set("All")
        self._render_table()

    def _open_view_details(self, student_id):
        student = get_student(self.app.students, student_id)
        if student is not None:
            StudentDetailDialog(self, student, settings=self.app.settings)

    def _open_edit_dialog(self, student_id):
        student = get_student(self.app.students, student_id)
        if student is not None:
            StudentFormDialog(self, app=self.app, existing_student=student, on_saved=self.refresh)

    def _confirm_delete(self, student_id, student_name):
        ConfirmDialog(
            self,
            title="Delete Student",
            message=f"Are you sure you want to delete {student_name} ({student_id})? This action updates data/students.json.",
            confirm_text="Delete",
            on_confirm=lambda: self._perform_delete(student_id, student_name),
        )

    def _perform_delete(self, student_id, student_name):
        if delete_student(self.app.students, student_id):
            self.app.save_students_data()
            self.app.notify(
                f"Deleted student {student_name} ({student_id}).",
                variant="warning",
            )
            self.refresh()

    def _render_table(self):
        for child in self.table_container.winfo_children():
            child.destroy()

        all_students = self.app.students
        filtered = search_students(all_students, self.search_query)

        grade_f = self.grade_filter_var.get()
        status_f = self.status_filter_var.get()

        visible_students = []
        for stu in filtered:
            if grade_f != "All Grades" and stu.get("grade") != grade_f:
                continue
            if status_f != "All" and stu.get("status") != status_f:
                continue
            visible_students.append(stu)

        self.count_label.configure(
            text=f"Showing {len(visible_students)} of {len(all_students)} student(s)"
        )

        # Fixed minsize + weighted columns for straight alignment across all rows
        col_specs = [
            ("STUDENT ID", 0, 92, "w"),
            ("NAME", 2, 170, "w"),
            ("SUBJECTS", 2, 165, "w"),
            ("TOTAL", 0, 72, "center"),
            ("AVERAGE", 0, 82, "center"),
            ("GRADE", 0, 74, "center"),
            ("STATUS", 0, 82, "center"),
            ("ACTIONS", 0, 186, "e"),
        ]

        header = ctk.CTkFrame(
            self.table_container,
            fg_color=COLORS["table_header"],
            corner_radius=9,
        )
        header.pack(fill="x", pady=(0, 6))
        for col, (label, weight, minsize, anchor) in enumerate(col_specs):
            header.grid_columnconfigure(col, weight=weight, minsize=minsize)
            sticky = "w" if anchor == "w" else "e" if anchor == "e" else ""
            ctk.CTkLabel(
                header,
                text=label,
                font=FONTS["table_head"],
                text_color=COLORS["text_secondary"],
            ).grid(row=0, column=col, sticky=sticky, padx=10, pady=9)

        if not all_students:
            EmptyState(
                self.table_container,
                title="No Students Enrolled Yet",
                description="Click '+ Add Student' to create your first student record with subjects and marks.",
                icon=self.app.icons["empty"],
                action_text="+ Add Student",
                action_command=self.open_add_dialog,
            ).pack(fill="x", pady=12)
            return

        if not visible_students:
            EmptyState(
                self.table_container,
                title="No Matching Students",
                description="Try clearing your search or grade/status filters.",
                icon=self.app.icons["empty"],
                action_text="Reset Filters",
                action_command=self._reset_filters,
            ).pack(fill="x", pady=12)
            return

        for stu in visible_students:
            row = ctk.CTkFrame(
                self.table_container,
                fg_color=COLORS["surface"],
                border_width=1,
                border_color=COLORS["border"],
                corner_radius=10,
            )
            row.pack(fill="x", pady=3)
            for col, (_label, weight, minsize, _anchor) in enumerate(col_specs):
                row.grid_columnconfigure(col, weight=weight, minsize=minsize)

            sid = stu["student_id"]
            sname = stu["student_name"]
            subj_names = list(stu.get("subjects", {}).keys())
            subj_summary = (
                f"{len(subj_names)} ({', '.join(subj_names[:2])}{'...' if len(subj_names) > 2 else ''})"
                if subj_names
                else "0"
            )

            ctk.CTkLabel(
                row, text=sid, font=FONTS["body_bold"], text_color=COLORS["primary"]
            ).grid(row=0, column=0, sticky="w", padx=10, pady=10)

            ctk.CTkLabel(
                row, text=sname, font=FONTS["body_bold"], text_color=COLORS["text_primary"]
            ).grid(row=0, column=1, sticky="w", padx=10, pady=10)

            ctk.CTkLabel(
                row, text=subj_summary, font=FONTS["small"], text_color=COLORS["text_secondary"]
            ).grid(row=0, column=2, sticky="w", padx=10, pady=10)

            ctk.CTkLabel(
                row, text=f"{stu['total']:.1f}", font=FONTS["body"], text_color=COLORS["text_primary"]
            ).grid(row=0, column=3, padx=8, pady=10)

            ctk.CTkLabel(
                row, text=f"{stu['average']:.1f}%", font=FONTS["body_bold"], text_color=COLORS["text_primary"]
            ).grid(row=0, column=4, padx=8, pady=10)

            StatusBadge(
                row,
                text=stu["grade"],
                variant=GRADE_VARIANTS.get(stu["grade"], "neutral"),
            ).grid(row=0, column=5, padx=8, pady=8)

            StatusBadge(
                row,
                text=stu["status"],
                variant="success" if stu["status"] == "Pass" else "danger",
            ).grid(row=0, column=6, padx=8, pady=8)

            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.grid(row=0, column=7, sticky="e", padx=10, pady=7)

            ctk.CTkButton(
                actions,
                text="View",
                width=50,
                height=28,
                corner_radius=6,
                font=FONTS["small_bold"],
                fg_color=COLORS["secondary_soft"],
                text_color=COLORS["secondary"],
                hover_color=COLORS["table_header"],
                command=lambda s=sid: self._open_view_details(s),
            ).pack(side="left", padx=(0, 4))

            ctk.CTkButton(
                actions,
                text="Edit",
                width=48,
                height=28,
                corner_radius=6,
                font=FONTS["small_bold"],
                fg_color=COLORS["primary_soft"],
                text_color=COLORS["primary"],
                hover_color=COLORS["table_header"],
                command=lambda s=sid: self._open_edit_dialog(s),
            ).pack(side="left", padx=(0, 4))

            ctk.CTkButton(
                actions,
                text="Delete",
                width=56,
                height=28,
                corner_radius=6,
                font=FONTS["small_bold"],
                fg_color=COLORS["danger_soft"],
                text_color=COLORS["danger"],
                hover_color="#FECACA",
                command=lambda s=sid, n=sname: self._confirm_delete(s, n),
            ).pack(side="left")
