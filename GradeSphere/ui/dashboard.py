"""GradeSphere Dashboard (Overview) page connected strictly to live student records."""

import customtkinter as ctk

from core.analytics import get_dashboard_metrics
from ui.charts import (
    build_grade_distribution_figure,
    build_subject_performance_figure,
    embed_figure,
)
from ui.components import (
    EmptyState,
    PrimaryButton,
    SecondaryButton,
    SectionCard,
    StatCard,
    StatusBadge,
)
from ui.theme import COLORS, FONTS, SPACING


class DashboardPage(ctk.CTkScrollableFrame):
    """Overview page showing 4 KPIs, charts, top performers, recent records, and quick actions."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["bg"], corner_radius=0)
        self.app = app
        self._canvases = []

    def refresh(self):
        """Rebuild all Dashboard widgets from actual saved student records."""
        for child in self.winfo_children():
            child.destroy()
        self._canvases.clear()

        students = self.app.students
        minimum_average = self.app.settings["minimum_average"]
        minimum_subject = self.app.settings["minimum_subject_mark"]
        metrics = get_dashboard_metrics(students, grading_scale=self.app.settings["grading_scale"])
        dark_mode = self.app.is_dark_mode()

        # ------------------------------------------------------------------
        # 1. Quick Actions Bar
        # ------------------------------------------------------------------
        actions_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["surface"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=SPACING["card_radius"],
        )
        actions_card.pack(fill="x", padx=SPACING["page_pad_x"], pady=(SPACING["page_pad_y"], 16))
        actions_card.grid_columnconfigure(0, weight=1)

        info_box = ctk.CTkFrame(actions_card, fg_color="transparent")
        info_box.grid(row=0, column=0, sticky="w", padx=20, pady=14)

        ctk.CTkLabel(
            info_box,
            text="Quick Actions",
            font=FONTS["section_title"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")

        summary_line = (
            f"{metrics['total_students']} student(s) enrolled • "
            f"{metrics['passed_count']} passed • {metrics['failed_count']} failed"
            if metrics["total_students"] > 0
            else "No student records saved yet. Add your first student to activate live analytics."
        )
        ctk.CTkLabel(
            info_box,
            text=summary_line,
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", pady=(2, 0))

        btn_box = ctk.CTkFrame(actions_card, fg_color="transparent")
        btn_box.grid(row=0, column=1, sticky="e", padx=20, pady=14)

        PrimaryButton(
            btn_box,
            text="+ Add Student",
            width=132,
            height=36,
            command=self.app.open_add_student_form,
        ).pack(side="left", padx=(0, 8))

        SecondaryButton(
            btn_box,
            text="Manage Students",
            width=140,
            height=36,
            command=lambda: self.app.navigate("students"),
        ).pack(side="left", padx=(0, 8))

        SecondaryButton(
            btn_box,
            text="Marks Management",
            width=150,
            height=36,
            command=lambda: self.app.navigate("marks"),
        ).pack(side="left")

        # ------------------------------------------------------------------
        # 2. Four KPI Statistic Cards
        # ------------------------------------------------------------------
        kpi_row = ctk.CTkFrame(self, fg_color="transparent")
        kpi_row.pack(fill="x", padx=SPACING["page_pad_x"], pady=(0, 16))
        for col in range(4):
            kpi_row.grid_columnconfigure(col, weight=1, uniform="dash_kpi")

        top_student = metrics["top_student"]
        highest_sub = (
            f"{top_student['student_name']} (Grade {top_student['grade']})"
            if top_student
            else "No student records yet"
        )
        pass_ratio = (
            metrics["passed_count"] / metrics["total_students"]
            if metrics["total_students"] > 0
            else 0.0
        )

        kpis = [
            (
                "Total Students",
                str(metrics["total_students"]),
                f"{metrics['passed_count']} passed • {metrics['failed_count']} failed",
                "ENROLLED",
                "primary",
                COLORS["primary"],
                pass_ratio,
            ),
            (
                "Class Average",
                f"{metrics['class_average']:.1f}%",
                f"Minimum average ≥ {minimum_average:g}%",
                "AVERAGE",
                "secondary",
                COLORS["secondary"],
                min(1.0, metrics["class_average"] / 100.0),
            ),
            (
                "Pass Percentage",
                f"{metrics['pass_percentage']:.1f}%",
                f"Average ≥ {minimum_average:g} and subjects ≥ {minimum_subject:g}",
                "PASS RATE",
                "success" if metrics["pass_percentage"] >= 60 else "warning",
                COLORS["success"] if metrics["pass_percentage"] >= 60 else COLORS["warning"],
                min(1.0, metrics["pass_percentage"] / 100.0),
            ),
            (
                "Highest Student Average",
                f"{metrics['highest_average']:.1f}%",
                highest_sub,
                "TOP SCORE",
                "primary",
                COLORS["primary"],
                min(1.0, metrics["highest_average"] / 100.0),
            ),
        ]

        for col, (title, val, sub, badge, variant, accent, prog) in enumerate(kpis):
            card = StatCard(
                kpi_row,
                title=title,
                value=val,
                subtitle=sub,
                badge_text=badge,
                badge_variant=variant,
                accent_color=accent,
                progress=prog,
            )
            card.grid(
                row=0,
                column=col,
                sticky="nsew",
                padx=(0 if col == 0 else 8, 0 if col == 3 else 8),
            )

        # ------------------------------------------------------------------
        # 3. Charts Row: Grade Distribution + Subject Performance Summary
        # ------------------------------------------------------------------
        charts_row = ctk.CTkFrame(self, fg_color="transparent")
        charts_row.pack(fill="x", padx=SPACING["page_pad_x"], pady=(0, 16))
        charts_row.grid_columnconfigure(0, weight=1, uniform="dash_charts")
        charts_row.grid_columnconfigure(1, weight=1, uniform="dash_charts")

        gd_card = SectionCard(
            charts_row,
            "Grade Distribution",
            "Student count across A (75+), B (65+), C (55+), D (40+), and F (<40)",
        )
        gd_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        gd_fig = build_grade_distribution_figure(metrics["grade_distribution"], dark_mode=dark_mode)
        self._canvases.append(embed_figure(gd_card.body, gd_fig))

        subj_card = SectionCard(
            charts_row,
            "Subject Performance Summary",
            f"Average score per subject compared against subject threshold ({minimum_subject:g}%)",
        )
        subj_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        subj_fig = build_subject_performance_figure(
            metrics["subject_performance"],
            pass_mark=minimum_subject,
            dark_mode=dark_mode,
        )
        self._canvases.append(embed_figure(subj_card.body, subj_fig))

        # ------------------------------------------------------------------
        # 4. Bottom Row: Top-Performing Students + Recent Student Records
        # ------------------------------------------------------------------
        bottom_row = ctk.CTkFrame(self, fg_color="transparent")
        bottom_row.pack(fill="x", padx=SPACING["page_pad_x"], pady=(0, 24))
        bottom_row.grid_columnconfigure(0, weight=2, uniform="dash_bottom")
        bottom_row.grid_columnconfigure(1, weight=3, uniform="dash_bottom")

        # Left: Top-Performing Students
        top_card = SectionCard(
            bottom_row,
            "Top-Performing Students",
            "Highest averaging students from saved records",
        )
        top_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        if not metrics["top_students"]:
            EmptyState(
                top_card.body,
                title="No Top Performers Yet",
                description="Add students with subject marks to see top rankings.",
                icon=self.app.icons["empty"],
                action_text="+ Add Student",
                action_command=self.app.open_add_student_form,
            ).pack(fill="x")
        else:
            rank_variants = ["primary", "secondary", "neutral"]
            for idx, stu in enumerate(metrics["top_students"]):
                row = ctk.CTkFrame(
                    top_card.body,
                    fg_color=COLORS["surface_alt"],
                    border_width=1,
                    border_color=COLORS["border"],
                    corner_radius=10,
                )
                row.pack(fill="x", pady=4)

                StatusBadge(
                    row,
                    text=f"#{idx + 1}",
                    variant=rank_variants[idx % len(rank_variants)],
                ).pack(side="left", padx=(12, 10), pady=10)

                info = ctk.CTkFrame(row, fg_color="transparent")
                info.pack(side="left", fill="x", expand=True, pady=8)
                ctk.CTkLabel(
                    info,
                    text=stu["student_name"],
                    font=FONTS["body_bold"],
                    text_color=COLORS["text_primary"],
                ).pack(anchor="w")
                ctk.CTkLabel(
                    info,
                    text=f"{stu['student_id']} • Grade {stu['grade']} • {stu['status']}",
                    font=FONTS["small"],
                    text_color=COLORS["text_secondary"],
                ).pack(anchor="w")

                ctk.CTkLabel(
                    row,
                    text=f"{stu['average']:.1f}%",
                    font=FONTS["section_title"],
                    text_color=COLORS["primary"],
                ).pack(side="right", padx=14)

        # Right: Recent Student Records
        recent_card = SectionCard(
            bottom_row,
            "Recent Student Records",
            "Most recently added student entries in data/students.json",
        )
        recent_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        if not metrics["recent_students"]:
            EmptyState(
                recent_card.body,
                title="No Student Records Yet",
                description="Saved student records will appear here automatically.",
                icon=self.app.icons["empty"],
            ).pack(fill="x")
        else:
            for stu in metrics["recent_students"]:
                row = ctk.CTkFrame(
                    recent_card.body,
                    fg_color=COLORS["surface_alt"],
                    border_width=1,
                    border_color=COLORS["border"],
                    corner_radius=10,
                )
                row.pack(fill="x", pady=4)

                ctk.CTkLabel(
                    row,
                    text=stu["student_id"],
                    font=FONTS["small_bold"],
                    text_color=COLORS["primary"],
                    width=68,
                    anchor="w",
                ).pack(side="left", padx=(12, 8), pady=10)

                ctk.CTkLabel(
                    row,
                    text=stu["student_name"],
                    font=FONTS["body_bold"],
                    text_color=COLORS["text_primary"],
                ).pack(side="left", fill="x", expand=True, pady=10)

                ctk.CTkLabel(
                    row,
                    text=f"{stu['average']:.1f}%",
                    font=FONTS["body_bold"],
                    text_color=COLORS["text_primary"],
                ).pack(side="left", padx=(8, 10))

                StatusBadge(
                    row,
                    text=f"Grade {stu['grade']}",
                    variant="secondary",
                ).pack(side="left", padx=(0, 8))

                StatusBadge(
                    row,
                    text=stu["status"],
                    variant="success" if stu["status"] == "Pass" else "danger",
                ).pack(side="left", padx=(0, 12))
