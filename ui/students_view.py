"""Students Directory page: enroll, search, filter, sort, and manage student profiles."""

import customtkinter as ctk

from core.calculator import generate_student_summary
from core.report_generator import export_student_report_pdf
from core.student_manager import (
    add_student,
    delete_student,
    find_student_by_id,
    generate_next_student_id,
    search_students,
    update_student_name,
)
from ui.theme import COLORS, FONTS, create_section_card


def _get_initials(name):
    """Extract up to 2 uppercase initials from a student's name for avatar badges."""
    parts = [part for part in str(name).strip().split() if part]
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


class StudentsView(ctk.CTkScrollableFrame):
    """Creative, professional student directory connected to core student & calculator modules."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["app_bg"], corner_radius=0)
        self.app = app
        self.search_var = ctk.StringVar(value="")
        self.status_filter_var = ctk.StringVar(value="All")
        self.grade_filter_var = ctk.StringVar(value="All Grades")
        self.sort_var = ctk.StringVar(value="ID (A–Z)")
        self.id_var = ctk.StringVar(value="")
        self.name_var = ctk.StringVar(value="")
        self.feedback_label = None
        self.table_container = None
        self.count_badge = None

    def refresh(self):
        """Rebuild the Students page with live summary stats, filters, and student rows."""
        for child in self.winfo_children():
            child.destroy()

        students = self.app.get_students()
        summary = self.app.get_class_summary()

        if not self.id_var.get().strip():
            self.id_var.set(generate_next_student_id(students))

        # ------------------------------------------------------------------
        # 1. Executive Directory Header Banner
        # ------------------------------------------------------------------
        hero = ctk.CTkFrame(
            self,
            fg_color=("#0F172A", "#1E293B"),
            corner_radius=16,
            border_width=1,
            border_color=("#1E293B", "#334155"),
        )
        hero.pack(fill="x", padx=24, pady=(20, 14))
        hero.grid_columnconfigure(0, weight=1)

        hero_left = ctk.CTkFrame(hero, fg_color="transparent")
        hero_left.grid(row=0, column=0, sticky="w", padx=22, pady=16)

        ctk.CTkLabel(
            hero_left,
            text="STUDENT DIRECTORY & PROFILES",
            font=("Segoe UI", 10, "bold"),
            text_color="#A5B4FC",
        ).pack(anchor="w")

        ctk.CTkLabel(
            hero_left,
            text="Students Management",
            font=("Segoe UI", 22, "bold"),
            text_color="#FFFFFF",
        ).pack(anchor="w", pady=(2, 2))

        ctk.CTkLabel(
            hero_left,
            text=(
                f"{summary['total_students']} Enrolled  •  "
                f"{summary['passed_count']} Passing  •  "
                f"{summary['failed_count']} Failing  •  "
                f"Class Avg: {summary['class_average']:.1f}%"
            ),
            font=FONTS["body"],
            text_color="#CBD5E1",
        ).pack(anchor="w")

        hero_actions = ctk.CTkFrame(hero, fg_color="transparent")
        hero_actions.grid(row=0, column=1, sticky="e", padx=22, pady=16)

        ctk.CTkButton(
            hero_actions,
            text="Enter Marks →",
            command=lambda: self.app.navigate("marks_entry"),
            font=FONTS["small_bold"],
            fg_color="#7C3AED",
            hover_color="#6D28D9",
            corner_radius=8,
            height=36,
            width=122,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            hero_actions,
            text="View Analytics",
            command=lambda: self.app.navigate("analytics"),
            font=FONTS["small_bold"],
            fg_color="#1E293B",
            border_width=1,
            border_color="#475569",
            hover_color="#334155",
            corner_radius=8,
            height=36,
            width=116,
        ).pack(side="left")

        # ------------------------------------------------------------------
        # 2. Mini Directory Stats Strip (4 columns)
        # ------------------------------------------------------------------
        graded_count = sum(1 for s in summary["student_summaries"] if s["subject_count"] > 0)
        ungraded_count = summary["total_students"] - graded_count

        stats_row = ctk.CTkFrame(self, fg_color="transparent", height=104)
        stats_row.pack(fill="x", padx=24, pady=(0, 14))
        stats_row.pack_propagate(False)
        for col in range(4):
            stats_row.grid_columnconfigure(col, weight=1, uniform="stu_kpi")

        mini_stats = [
            ("Total Students", str(summary["total_students"]), COLORS["accent_blue"]),
            ("Passing", str(summary["passed_count"]), COLORS["success"]),
            ("Needs Support / Fail", str(summary["failed_count"]), COLORS["danger"]),
            ("Graded / Pending", f"{graded_count} / {ungraded_count}", COLORS["accent_purple"]),
        ]
        for col, (label, val, accent) in enumerate(mini_stats):
            pill = ctk.CTkFrame(
                stats_row,
                fg_color=COLORS["card_bg"],
                border_width=1,
                border_color=COLORS["card_border"],
                corner_radius=12,
                height=92,
            )
            pill.pack_propagate(False)
            pad_l = 0 if col == 0 else 7
            pad_r = 0 if col == 3 else 7
            pill.grid(row=0, column=col, sticky="nsew", padx=(pad_l, pad_r))

            ctk.CTkFrame(pill, fg_color=accent, width=5, corner_radius=4).pack(
                side="left", fill="y", padx=(10, 10), pady=8
            )
            box = ctk.CTkFrame(pill, fg_color="transparent")
            box.pack(side="left", pady=8)
            ctk.CTkLabel(box, text=label, font=FONTS["small"], text_color=COLORS["text_muted"]).pack(anchor="w")
            ctk.CTkLabel(box, text=val, font=("Segoe UI", 20, "bold"), text_color=COLORS["text_primary"]).pack(anchor="w")

        # ------------------------------------------------------------------
        # 3. Enroll New Student Card
        # ------------------------------------------------------------------
        form_card, form_body = create_section_card(
            self,
            "Enroll New Student",
            "Student ID is auto-suggested sequentially. Enter the student's full name to enroll.",
        )
        form_card.pack(fill="x", padx=24, pady=(0, 14))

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
            font=FONTS["body_bold"],
        ).grid(row=0, column=0, padx=(0, 10), sticky="w")

        name_entry = ctk.CTkEntry(
            form_row,
            textvariable=self.name_var,
            placeholder_text="Student Full Name (press Enter to enroll)",
            height=38,
            corner_radius=8,
            font=FONTS["body"],
        )
        name_entry.grid(row=0, column=1, padx=(0, 10), sticky="ew")
        name_entry.bind("<Return>", lambda _event: self._handle_add_student())

        ctk.CTkButton(
            form_row,
            text="+ Enroll Student",
            command=self._handle_add_student,
            font=FONTS["body_bold"],
            fg_color=COLORS["accent_blue"],
            hover_color=COLORS["accent_blue_hover"],
            corner_radius=8,
            height=38,
            width=148,
        ).grid(row=0, column=2, sticky="e")

        self.feedback_label = ctk.CTkLabel(
            form_body,
            text="",
            font=FONTS["small_bold"],
            text_color=COLORS["text_secondary"],
        )
        self.feedback_label.pack(anchor="w", pady=(8, 0))

        # ------------------------------------------------------------------
        # 4. Smart Search, Filter & Directory Table Card
        # ------------------------------------------------------------------
        table_card, table_body = create_section_card(
            self,
            "Enrolled Students Directory",
            "Filter by status or grade, sort by average, or jump directly to Marks Entry and PDF Reports.",
        )
        table_card.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        # Toolbar Row
        toolbar = ctk.CTkFrame(
            table_body,
            fg_color=COLORS["subtle_bg"],
            corner_radius=10,
            border_width=1,
            border_color=COLORS["card_border"],
        )
        toolbar.pack(fill="x", pady=(0, 10))
        toolbar.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            toolbar,
            placeholder_text="Search by Student ID or Name...",
            height=36,
            corner_radius=8,
            border_color=COLORS["card_border"],
            fg_color=COLORS["card_bg"],
            font=FONTS["body"],
        )
        if self.search_var.get():
            self.search_entry.insert(0, self.search_var.get())
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(10, 8), pady=10)
        self.search_entry.bind("<KeyRelease>", self._on_search_typing)

        status_seg = ctk.CTkSegmentedButton(
            toolbar,
            values=["All", "Pass", "Fail"],
            variable=self.status_filter_var,
            command=lambda _v: self._render_table(),
            font=FONTS["small_bold"],
            fg_color=COLORS["card_bg"],
            unselected_color=COLORS["card_bg"],
            unselected_hover_color=COLORS["table_header"],
            selected_color=COLORS["accent_blue"],
            selected_hover_color=COLORS["accent_blue_hover"],
            text_color=COLORS["text_primary"],
            height=36,
        )
        status_seg.grid(row=0, column=1, padx=(0, 8), pady=10)

        ctk.CTkOptionMenu(
            toolbar,
            variable=self.grade_filter_var,
            values=["All Grades", "A", "B", "C", "D", "F", "N/A"],
            command=lambda _v: self._render_table(),
            width=116,
            height=36,
            corner_radius=8,
            fg_color=COLORS["card_bg"],
            button_color=COLORS["accent_blue"],
            button_hover_color=COLORS["accent_blue_hover"],
            text_color=COLORS["text_primary"],
            font=FONTS["small_bold"],
        ).grid(row=0, column=2, padx=(0, 8), pady=10)

        ctk.CTkOptionMenu(
            toolbar,
            variable=self.sort_var,
            values=["ID (A–Z)", "Name (A–Z)", "Average (High–Low)", "Average (Low–High)"],
            command=lambda _v: self._render_table(),
            width=156,
            height=36,
            corner_radius=8,
            fg_color=COLORS["card_bg"],
            button_color=COLORS["accent_purple"],
            button_hover_color=COLORS["accent_purple_hover"],
            text_color=COLORS["text_primary"],
            font=FONTS["small_bold"],
        ).grid(row=0, column=3, padx=(0, 8), pady=10)

        ctk.CTkButton(
            toolbar,
            text="Reset",
            command=self._clear_search,
            width=72,
            height=36,
            corner_radius=8,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            text_color=COLORS["text_primary"],
            hover_color=COLORS["table_header"],
            font=FONTS["small_bold"],
        ).grid(row=0, column=4, padx=(0, 10), pady=10)

        self.count_badge = ctk.CTkLabel(
            table_body,
            text="",
            font=FONTS["small_bold"],
            text_color=COLORS["text_muted"],
        )
        self.count_badge.pack(anchor="w", pady=(0, 8))

        self.table_container = ctk.CTkFrame(table_body, fg_color="transparent")
        self.table_container.pack(fill="both", expand=True)
        self._render_table()

    # ------------------------------------------------------------------
    # Handlers
    # ------------------------------------------------------------------

    def _on_search_typing(self, _event=None):
        self.search_var.set(self.search_entry.get())
        self._render_table()

    def _clear_search(self):
        self.search_var.set("")
        if hasattr(self, "search_entry") and self.search_entry.winfo_exists():
            self.search_entry.delete(0, "end")
        self.status_filter_var.set("All")
        self.grade_filter_var.set("All Grades")
        self.sort_var.set("ID (A–Z)")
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
        self.refresh()
        self.feedback_label.configure(
            text=f"✓ Enrolled '{created['name']}' ({created['student_id']}) successfully.",
            text_color=COLORS["success"],
        )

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
        self.refresh()
        self.feedback_label.configure(
            text=f"✓ Updated {student_id} name to '{updated['name']}'.",
            text_color=COLORS["success"],
        )

    def _handle_export_pdf(self, student_id):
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
        pdf_path = export_student_report_pdf(summary, pass_mark=settings["pass_mark"])
        self.app.log_activity(
            f"Exported student PDF for {student['name']} ({student_id})",
            category="Report",
        )
        self.feedback_label.configure(
            text=f"✓ Saved PDF report card for {student['name']}: {pdf_path.name}",
            text_color=COLORS["success"],
        )

    def _handle_delete(self, student_id, name):
        removed = delete_student(self.app.get_students(), student_id)
        if removed:
            self.app.save_and_log(
                f"Deleted student {name} ({student_id})",
                category="Student",
            )
            self.refresh()
            self.feedback_label.configure(
                text=f"Removed student '{name}' ({student_id}).",
                text_color=COLORS["warning"],
            )

    def _render_table(self):
        for child in self.table_container.winfo_children():
            child.destroy()

        students = self.app.get_students()
        settings = self.app.get_settings()
        matched = search_students(students, self.search_var.get())

        # Compute summaries using core.calculator (no duplicated logic)
        summaries = []
        status_filter = self.status_filter_var.get()
        grade_filter = self.grade_filter_var.get()

        for student in matched:
            summary = generate_student_summary(
                student,
                grading_scale=settings["grading_scale"],
                pass_mark=settings["pass_mark"],
                weak_threshold=settings["weak_subject_threshold"],
            )
            if status_filter != "All" and summary["status"] != status_filter:
                continue
            if grade_filter != "All Grades" and summary["grade"] != grade_filter:
                continue
            summaries.append(summary)

        # Apply sorting
        sort_choice = self.sort_var.get()
        if sort_choice == "Name (A–Z)":
            summaries.sort(key=lambda s: s["name"].lower())
        elif sort_choice == "Average (High–Low)":
            summaries.sort(key=lambda s: (-s["average_marks"], s["name"].lower()))
        elif sort_choice == "Average (Low–High)":
            summaries.sort(key=lambda s: (s["average_marks"], s["name"].lower()))
        else:
            summaries.sort(key=lambda s: s["student_id"].lower())

        self.count_badge.configure(
            text=f"Showing {len(summaries)} of {len(students)} enrolled student(s)"
        )

        # Shared column specification (fixed minsize + weights for razor-straight alignment)
        col_specs = [
            ("STUDENT PROFILE", 50, 210, "w"),
            ("SUBJECTS", 11, 78, "center"),
            ("PERFORMANCE", 35, 148, "w"),
            ("GRADE", 9, 68, "center"),
            ("STATUS", 11, 76, "center"),
            ("QUICK ACTIONS", 34, 204, "e"),
        ]

        header_bar = ctk.CTkFrame(
            self.table_container,
            fg_color=COLORS["table_header"],
            corner_radius=10,
            height=38,
        )
        header_bar.pack(fill="x", pady=(0, 8))
        header_bar.grid_columnconfigure(0, weight=0, minsize=12)  # matches left accent stripe
        for idx, (label, weight, minsize, anchor) in enumerate(col_specs, start=1):
            header_bar.grid_columnconfigure(idx, weight=weight, minsize=minsize, uniform="student_columns")
            sticky = "w" if anchor == "w" else "e" if anchor == "e" else ""
            ctk.CTkLabel(
                header_bar,
                text=label,
                font=("Segoe UI", 10, "bold"),
                text_color=COLORS["text_secondary"],
            ).grid(row=0, column=idx, sticky=sticky, padx=10, pady=9)

        if not summaries:
            empty_box = ctk.CTkFrame(
                self.table_container,
                fg_color=COLORS["subtle_bg"],
                corner_radius=12,
                border_width=1,
                border_color=COLORS["card_border"],
            )
            empty_box.pack(fill="x", pady=12)
            ctk.CTkLabel(
                empty_box,
                text="No students match your current search or filter criteria.",
                font=FONTS["body"],
                text_color=COLORS["text_muted"],
            ).pack(pady=24)
            return

        grade_pill_styles = {
            "A": (("#DCFCE7", "#064E3B"), ("#059669", "#34D399")),
            "B": (("#DBEAFE", "#1E3A8A"), ("#2563EB", "#60A5FA")),
            "C": (("#EDE9FE", "#4C1D95"), ("#7C3AED", "#A78BFA")),
            "D": (("#FEF3C7", "#78350F"), ("#D97706", "#FBBF24")),
            "F": (("#FEE2E2", "#7F1D1D"), ("#DC2626", "#F87171")),
        }

        for index, summary in enumerate(summaries):
            row = ctk.CTkFrame(
                self.table_container,
                fg_color=COLORS["card_bg"],
                border_width=1,
                border_color=COLORS["card_border"],
                corner_radius=12,
                height=60,
            )
            row.pack(fill="x", pady=4)
            row.pack_propagate(False)
            row.grid_propagate(False)
            row.grid_rowconfigure(0, minsize=58, weight=1)
            row.grid_columnconfigure(0, weight=0, minsize=12)
            for idx, (_label, weight, minsize, _anchor) in enumerate(col_specs, start=1):
                row.grid_columnconfigure(idx, weight=weight, minsize=minsize, uniform="student_columns")

            # Col 0: Thin status accent stripe on the left edge of each card
            stripe_color = COLORS["success"] if summary["passed"] else COLORS["danger"]
            ctk.CTkFrame(row, fg_color=stripe_color, width=4, corner_radius=3).grid(
                row=0, column=0, sticky="ns", padx=(6, 2), pady=4
            )

            # Col 1: Avatar + Name & ID
            profile_cell = ctk.CTkFrame(row, fg_color="transparent")
            profile_cell.grid(row=0, column=1, sticky="ew", padx=10, pady=4)

            avatar_color = (
                COLORS["accent_blue"]
                if summary["grade"] == "A"
                else COLORS["accent_purple"]
                if summary["grade"] in ("B", "C")
                else COLORS["warning"]
                if summary["grade"] == "D"
                else COLORS["danger"]
            )
            ctk.CTkLabel(
                profile_cell,
                text=_get_initials(summary["name"]),
                font=FONTS["small_bold"],
                fg_color=avatar_color,
                text_color="#FFFFFF",
                corner_radius=19,
                width=38,
                height=38,
            ).pack(side="left", padx=(0, 12))

            name_box = ctk.CTkFrame(profile_cell, fg_color="transparent")
            name_box.pack(side="left")
            ctk.CTkLabel(
                name_box,
                text=summary["name"],
                font=FONTS["body_bold"],
                text_color=COLORS["text_primary"],
            ).pack(anchor="w")
            ctk.CTkLabel(
                name_box,
                text=f"ID: {summary['student_id']}",
                font=FONTS["small"],
                text_color=COLORS["text_muted"],
            ).pack(anchor="w")

            # Col 2: Subject count pill
            ctk.CTkLabel(
                row,
                text=f"{summary['subject_count']} subj",
                font=FONTS["small_bold"],
                fg_color=COLORS["subtle_bg"],
                text_color=COLORS["text_secondary"],
                corner_radius=8,
                width=66,
                height=26,
            ).grid(row=0, column=2, padx=8)

            # Col 3: Visual Average Progress Bar + Score
            perf_cell = ctk.CTkFrame(row, fg_color="transparent")
            perf_cell.grid(row=0, column=3, sticky="ew", padx=8)

            bar_color = (
                COLORS["success"]
                if summary["average_marks"] >= 80
                else COLORS["accent_blue"]
                if summary["passed"]
                else COLORS["danger"]
            )
            perf_top = ctk.CTkFrame(perf_cell, fg_color="transparent")
            perf_top.pack(fill="x")
            ctk.CTkLabel(
                perf_top,
                text=f"{summary['average_marks']:.1f}%",
                font=FONTS["body_bold"],
                text_color=COLORS["text_primary"],
            ).pack(side="left")
            ctk.CTkLabel(
                perf_top,
                text=f"Total {summary['total_marks']:.0f}",
                font=FONTS["small"],
                text_color=COLORS["text_muted"],
            ).pack(side="right")

            bar = ctk.CTkProgressBar(
                perf_cell,
                height=7,
                corner_radius=4,
                fg_color=COLORS["card_border"],
                progress_color=bar_color,
            )
            bar.set(max(0.0, min(1.0, summary["average_marks"] / 100.0)))
            bar.pack(fill="x", pady=(4, 0))

            # Col 4: Color-coded Grade Pill
            g_bg, g_fg = grade_pill_styles.get(
                summary["grade"],
                (COLORS["subtle_bg"], COLORS["text_secondary"]),
            )
            ctk.CTkLabel(
                row,
                text=summary["grade"],
                font=FONTS["body_bold"],
                fg_color=g_bg,
                text_color=g_fg,
                corner_radius=8,
                width=42,
                height=28,
            ).grid(row=0, column=4, padx=8)

            # Col 5: Pass/Fail Status Pill
            status_fg = COLORS["success_soft"] if summary["passed"] else COLORS["danger_soft"]
            status_text = COLORS["success"] if summary["passed"] else COLORS["danger"]
            ctk.CTkLabel(
                row,
                text=f"● {summary['status']}",
                font=FONTS["small_bold"],
                fg_color=status_fg,
                text_color=status_text,
                corner_radius=8,
                width=68,
                height=28,
            ).grid(row=0, column=5, padx=8)

            # Col 6: Crisp Right-Aligned Quick Action Buttons
            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.grid(row=0, column=6, sticky="e", padx=(4, 8), pady=4)

            sid = summary["student_id"]
            sname = summary["name"]

            ctk.CTkButton(
                actions,
                text="Marks",
                width=52,
                height=30,
                corner_radius=7,
                font=FONTS["small_bold"],
                fg_color=COLORS["accent_blue"],
                hover_color=COLORS["accent_blue_hover"],
                command=lambda s=sid: self.app.open_marks_for_student(s),
            ).pack(side="left", padx=(0, 5))

            ctk.CTkButton(
                actions,
                text="PDF",
                width=42,
                height=30,
                corner_radius=7,
                font=FONTS["small_bold"],
                fg_color=COLORS["accent_purple"],
                hover_color=COLORS["accent_purple_hover"],
                command=lambda s=sid: self._handle_export_pdf(s),
            ).pack(side="left", padx=(0, 5))

            ctk.CTkButton(
                actions,
                text="Edit",
                width=42,
                height=30,
                corner_radius=7,
                font=FONTS["small_bold"],
                fg_color=COLORS["subtle_bg"],
                border_width=1,
                border_color=COLORS["card_border"],
                text_color=COLORS["text_primary"],
                hover_color=COLORS["table_header"],
                command=lambda s=sid, n=sname: self._handle_rename(s, n),
            ).pack(side="left", padx=(0, 5))

            ctk.CTkButton(
                actions,
                text="Del",
                width=38,
                height=30,
                corner_radius=7,
                font=FONTS["small_bold"],
                fg_color=COLORS["danger_soft"],
                text_color=COLORS["danger"],
                hover_color="#FECACA",
                command=lambda s=sid, n=sname: self._handle_delete(s, n),
            ).pack(side="left")
