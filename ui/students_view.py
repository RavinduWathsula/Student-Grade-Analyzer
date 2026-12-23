"""Students management page: add, search, edit name, and delete student records."""

import customtkinter as ctk

from core.calculator import generate_student_summary
from core.student_manager import (
    add_student,
    delete_student,
    generate_next_student_id,
    search_students,
    update_student_name,
)
from ui.theme import COLORS, FONTS, create_page_header, create_section_card


class StudentsView(ctk.CTkScrollableFrame):
    """Manage student directory connected to core.student_manager and core.calculator."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["app_bg"], corner_radius=0)
        self.app = app
        self.search_var = ctk.StringVar(value="")
        self.id_var = ctk.StringVar(value="")
        self.name_var = ctk.StringVar(value="")
        self.feedback_label = None
        self.table_container = None

    def refresh(self):
        """Rebuild the Students page with live student data."""
        for child in self.winfo_children():
            child.destroy()

        if not self.id_var.get().strip():
            self.id_var.set(generate_next_student_id(self.app.get_students()))

        create_page_header(
            self,
            title="Students Directory",
            subtitle="Add new students, search records, and review individual status.",
            action_text="Enter Marks →",
            action_command=lambda: self.app.navigate("marks_entry"),
        )

        # Add Student Form Card
        form_card, form_body = create_section_card(
            self,
            "Add New Student",
            "Register a student with a unique ID (e.g. GS-007) and full name.",
        )
        form_card.pack(fill="x", padx=24, pady=(0, 16))

        form_row = ctk.CTkFrame(form_body, fg_color="transparent")
        form_row.pack(fill="x")
        form_row.grid_columnconfigure(1, weight=1)

        ctk.CTkEntry(
            form_row,
            textvariable=self.id_var,
            placeholder_text="Student ID (e.g. GS-007)",
            width=180,
            height=38,
            corner_radius=8,
            font=FONTS["body"],
        ).grid(row=0, column=0, padx=(0, 10), sticky="w")

        ctk.CTkEntry(
            form_row,
            textvariable=self.name_var,
            placeholder_text="Student Full Name",
            height=38,
            corner_radius=8,
            font=FONTS["body"],
        ).grid(row=0, column=1, padx=(0, 10), sticky="ew")

        ctk.CTkButton(
            form_row,
            text="+ Add Student",
            command=self._handle_add_student,
            font=FONTS["body_bold"],
            fg_color=COLORS["accent_blue"],
            hover_color=COLORS["accent_blue_hover"],
            corner_radius=8,
            height=38,
            width=140,
        ).grid(row=0, column=2, sticky="e")

        self.feedback_label = ctk.CTkLabel(
            form_body,
            text="",
            font=FONTS["small_bold"],
            text_color=COLORS["text_secondary"],
        )
        self.feedback_label.pack(anchor="w", pady=(8, 0))

        # Directory Table Card
        table_card, table_body = create_section_card(
            self,
            "Enrolled Students",
            "Live grades and pass/fail status calculated by GradeSphere core engine.",
        )
        table_card.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        search_row = ctk.CTkFrame(table_body, fg_color="transparent")
        search_row.pack(fill="x", pady=(0, 12))
        search_row.grid_columnconfigure(0, weight=1)

        search_entry = ctk.CTkEntry(
            search_row,
            textvariable=self.search_var,
            placeholder_text="Search by Student ID or Name...",
            height=36,
            corner_radius=8,
            font=FONTS["body"],
        )
        search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        search_entry.bind("<KeyRelease>", lambda _event: self._render_table())

        ctk.CTkButton(
            search_row,
            text="Clear",
            command=self._clear_search,
            width=80,
            height=36,
            corner_radius=8,
            fg_color=COLORS["subtle_bg"],
            text_color=COLORS["text_primary"],
            hover_color=COLORS["card_border"],
        ).grid(row=0, column=1)

        self.table_container = ctk.CTkFrame(table_body, fg_color="transparent")
        self.table_container.pack(fill="both", expand=True)
        self._render_table()

    def _clear_search(self):
        self.search_var.set("")
        self._render_table()

    def _handle_add_student(self):
        students = self.app.get_students()
        student_id = self.id_var.get()
        name = self.name_var.get()
        try:
            created = add_student(students, student_id, name)
        except ValueError as exc:
            self.feedback_label.configure(text=str(exc), text_color=COLORS["danger"])
            return

        self.id_var.set(generate_next_student_id(students))
        self.name_var.set("")
        self.app.save_and_log(
            f"Added student {created['name']} ({created['student_id']})",
            category="Student",
        )
        self.feedback_label.configure(
            text=f"Student '{created['name']}' added successfully.",
            text_color=COLORS["success"],
        )
        self._render_table()

    def _handle_rename(self, student_id, current_name):
        dialog = ctk.CTkInputDialog(
            text=f"Enter new name for {student_id} (current: {current_name}):",
            title="Edit Student Name",
        )
        new_name = dialog.get_input()
        if new_name is None:
            return
        try:
            updated = update_student_name(self.app.get_students(), student_id, new_name)
        except ValueError as exc:
            self.feedback_label.configure(text=str(exc), text_color=COLORS["danger"])
            return

        self.app.save_and_log(
            f"Renamed {student_id} to {updated['name']}",
            category="Student",
        )
        self._render_table()

    def _handle_delete(self, student_id, name):
        removed = delete_student(self.app.get_students(), student_id)
        if removed:
            self.app.save_and_log(
                f"Deleted student {name} ({student_id})",
                category="Student",
            )
            self._render_table()

    def _render_table(self):
        for child in self.table_container.winfo_children():
            child.destroy()

        students = self.app.get_students()
        settings = self.app.get_settings()
        filtered = search_students(students, self.search_var.get())

        # Column headers
        headers = ["ID", "Student Name", "Subjects", "Average", "Grade", "Status", "Actions"]
        weights = [1, 3, 1, 1, 1, 1, 2]

        header_bar = ctk.CTkFrame(
            self.table_container,
            fg_color=COLORS["table_header"],
            corner_radius=8,
        )
        header_bar.pack(fill="x", pady=(0, 6))
        for col, (label, weight) in enumerate(zip(headers, weights)):
            header_bar.grid_columnconfigure(col, weight=weight)
            ctk.CTkLabel(
                header_bar,
                text=label,
                font=FONTS["small_bold"],
                text_color=COLORS["text_primary"],
            ).grid(row=0, column=col, sticky="w", padx=10, pady=8)

        if not filtered:
            ctk.CTkLabel(
                self.table_container,
                text="No matching students found.",
                font=FONTS["body"],
                text_color=COLORS["text_muted"],
            ).pack(pady=18)
            return

        for index, student in enumerate(filtered):
            summary = generate_student_summary(
                student,
                grading_scale=settings["grading_scale"],
                pass_mark=settings["pass_mark"],
                weak_threshold=settings["weak_subject_threshold"],
            )
            row_bg = COLORS["table_row_alt"] if index % 2 == 1 else "transparent"
            row = ctk.CTkFrame(self.table_container, fg_color=row_bg, corner_radius=8)
            row.pack(fill="x", pady=2)
            for col, weight in enumerate(weights):
                row.grid_columnconfigure(col, weight=weight)

            ctk.CTkLabel(row, text=summary["student_id"], font=FONTS["body_bold"], text_color=COLORS["text_primary"]).grid(
                row=0, column=0, sticky="w", padx=10, pady=8
            )
            ctk.CTkLabel(row, text=summary["name"], font=FONTS["body"], text_color=COLORS["text_primary"]).grid(
                row=0, column=1, sticky="w", padx=10, pady=8
            )
            ctk.CTkLabel(row, text=str(summary["subject_count"]), font=FONTS["body"], text_color=COLORS["text_secondary"]).grid(
                row=0, column=2, sticky="w", padx=10, pady=8
            )
            ctk.CTkLabel(row, text=f"{summary['average_marks']:.1f}%", font=FONTS["body_bold"], text_color=COLORS["text_primary"]).grid(
                row=0, column=3, sticky="w", padx=10, pady=8
            )
            ctk.CTkLabel(row, text=summary["grade"], font=FONTS["body_bold"], text_color=COLORS["accent_purple"]).grid(
                row=0, column=4, sticky="w", padx=10, pady=8
            )

            status_fg = COLORS["success_soft"] if summary["passed"] else COLORS["danger_soft"]
            status_text = COLORS["success"] if summary["passed"] else COLORS["danger"]
            ctk.CTkLabel(
                row,
                text=summary["status"],
                font=FONTS["small_bold"],
                fg_color=status_fg,
                text_color=status_text,
                corner_radius=6,
                width=58,
                height=24,
            ).grid(row=0, column=5, sticky="w", padx=10, pady=6)

            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.grid(row=0, column=6, sticky="w", padx=6, pady=6)

            ctk.CTkButton(
                actions,
                text="Edit",
                width=54,
                height=28,
                corner_radius=6,
                font=FONTS["small_bold"],
                fg_color=COLORS["accent_purple"],
                hover_color=COLORS["accent_purple_hover"],
                command=lambda sid=summary["student_id"], nm=summary["name"]: self._handle_rename(sid, nm),
            ).pack(side="left", padx=(0, 6))

            ctk.CTkButton(
                actions,
                text="Delete",
                width=60,
                height=28,
                corner_radius=6,
                font=FONTS["small_bold"],
                fg_color=COLORS["danger"],
                hover_color="#B91C1C",
                command=lambda sid=summary["student_id"], nm=summary["name"]: self._handle_delete(sid, nm),
            ).pack(side="left")
