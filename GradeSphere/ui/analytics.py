"""GradeSphere Academic Analytics page with 5 Matplotlib charts and rule-based insights.

Note: All observations on this page are deterministic, rule-based calculations
derived strictly from actual saved student records (not AI or machine learning).
"""

import customtkinter as ctk

from core.analytics import get_analytics_summary
from ui.charts import (
    build_class_performance_figure,
    build_grade_distribution_figure,
    build_pass_fail_figure,
    build_subject_performance_figure,
    build_top_performers_figure,
    embed_figure,
)
from ui.components import EmptyState, SectionCard, StatCard, StatusBadge
from ui.theme import COLORS, FONTS, SPACING


class AnalyticsPage(ctk.CTkScrollableFrame):
    """Academic Analytics view rendering 5 Matplotlib charts and 6 rule-based insights."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["bg"], corner_radius=0)
        self.app = app
        self._canvases = []

    def refresh(self):
        """Rebuild all charts and rule-based observations from actual student records."""
        for child in self.winfo_children():
            child.destroy()
        self._canvases.clear()

        students = self.app.students
        min_average = self.app.settings["minimum_average"]
        min_subject = self.app.settings["minimum_subject_mark"]
        data = get_analytics_summary(
            students,
            grading_scale=self.app.settings["grading_scale"],
            pass_mark=min_average,
            min_subject_mark=min_subject,
        )
        dark_mode = self.app.is_dark_mode()

        # ------------------------------------------------------------------
        # 1. Rule-Based Insights Banner (Transparent: Not AI/ML)
        # ------------------------------------------------------------------
        banner = ctk.CTkFrame(
            self,
            fg_color=COLORS["primary_soft"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=12,
        )
        banner.pack(fill="x", padx=SPACING["page_pad_x"], pady=(SPACING["page_pad_y"], 14))

        ctk.CTkLabel(
            banner,
            text="Rule-Based Academic Insights",
            font=FONTS["card_title"],
            text_color=COLORS["primary"],
        ).pack(anchor="w", padx=18, pady=(12, 2))

        ctk.CTkLabel(
            banner,
            text=(
                "All statistics and observations below are calculated using transparent Python rules "
                "from your actual saved student records (not artificial intelligence or machine learning). "
                f"Grade observation: {data['grade_observation']}"
            ),
            font=FONTS["small"],
            text_color=COLORS["text_primary"],
            wraplength=980,
            justify="left",
        ).pack(anchor="w", padx=18, pady=(0, 12))

        # ------------------------------------------------------------------
        # 2. Rule-Based Key Insight Cards (4 Columns)
        # ------------------------------------------------------------------
        insights_row = ctk.CTkFrame(self, fg_color="transparent")
        insights_row.pack(fill="x", padx=SPACING["page_pad_x"], pady=(0, 16))
        for col in range(4):
            insights_row.grid_columnconfigure(col, weight=1, uniform="ana_ins")

        strongest = data["strongest_subject"]
        weakest = data["weakest_subject"]
        highest_stu = data["highest_student"]

        cards = [
            (
                "Strongest Subject",
                f"{strongest['average']:.1f}%" if strongest else "N/A",
                strongest["subject"] if strongest else "No subjects recorded",
                "TOP SUBJECT",
                "success",
                COLORS["success"],
            ),
            (
                "Weakest Subject",
                f"{weakest['average']:.1f}%" if weakest else "N/A",
                weakest["subject"] if weakest else "No subjects recorded",
                "NEEDS FOCUS",
                "warning",
                COLORS["warning"],
            ),
            (
                "Highest Performer",
                f"{highest_stu['average']:.1f}%" if highest_stu else "N/A",
                f"{highest_stu['student_name']} ({highest_stu['student_id']})"
                if highest_stu
                else "No student records",
                f"GRADE {highest_stu['grade']}" if highest_stu else "NONE",
                "primary",
                COLORS["primary"],
            ),
            (
                "Overall Pass Rate",
                f"{data['pass_percentage']:.1f}%",
                f"{data['passed_count']} passed • {data['failed_count']} failed",
                "PASS RATIO",
                "success" if data["pass_percentage"] >= 60 else "danger",
                COLORS["success"] if data["pass_percentage"] >= 60 else COLORS["danger"],
            ),
        ]

        for col, (title, val, sub, badge, variant, accent) in enumerate(cards):
            card = StatCard(
                insights_row,
                title=title,
                value=val,
                subtitle=sub,
                badge_text=badge,
                badge_variant=variant,
                accent_color=accent,
            )
            card.grid(
                row=0,
                column=col,
                sticky="nsew",
                padx=(0 if col == 0 else 8, 0 if col == 3 else 8),
            )

        # ------------------------------------------------------------------
        # 3. Chart Row 1: Chart 1 (Grade Distribution) + Chart 3 (Pass vs Fail)
        # ------------------------------------------------------------------
        row1 = ctk.CTkFrame(self, fg_color="transparent")
        row1.pack(fill="x", padx=SPACING["page_pad_x"], pady=(0, 16))
        row1.grid_columnconfigure(0, weight=3, uniform="ana_r1")
        row1.grid_columnconfigure(1, weight=2, uniform="ana_r1")

        c1_card = SectionCard(
            row1,
            "Chart 1 — Grade Distribution",
            "Student counts across A (75+), B (65+), C (55+), D (40+), and F (<40)",
        )
        c1_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self._canvases.append(
            embed_figure(
                c1_card.body,
                build_grade_distribution_figure(data["grade_distribution"], dark_mode=dark_mode),
            )
        )

        c3_card = SectionCard(
            row1,
            "Chart 3 — Pass vs Fail",
            f"Count and percentage passing (average ≥ {min_average:g}%, subjects ≥ {min_subject:g}%)",
        )
        c3_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self._canvases.append(
            embed_figure(
                c3_card.body,
                build_pass_fail_figure(
                    data["passed_count"], data["failed_count"], dark_mode=dark_mode
                ),
            )
        )

        # ------------------------------------------------------------------
        # 4. Chart Row 2: Chart 2 (Subject Performance) + Chart 4 (Top 5 Performers)
        # ------------------------------------------------------------------
        row2 = ctk.CTkFrame(self, fg_color="transparent")
        row2.pack(fill="x", padx=SPACING["page_pad_x"], pady=(0, 16))
        row2.grid_columnconfigure(0, weight=1, uniform="ana_r2")
        row2.grid_columnconfigure(1, weight=1, uniform="ana_r2")

        c2_card = SectionCard(
            row2,
            "Chart 2 — Subject Performance",
            "Average marks for each subject across students who took that subject",
        )
        c2_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self._canvases.append(
            embed_figure(
                c2_card.body,
                build_subject_performance_figure(
                    data["subject_performance"], pass_mark=min_subject, dark_mode=dark_mode
                ),
            )
        )

        c4_card = SectionCard(
            row2,
            "Chart 4 — Top 5 Performers",
            "Top five students ranked by average marks",
        )
        c4_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self._canvases.append(
            embed_figure(
                c4_card.body,
                build_top_performers_figure(data["top_five_students"], dark_mode=dark_mode),
            )
        )

        # ------------------------------------------------------------------
        # 5. Chart Row 3 (Full Width): Chart 5 — Class Performance Comparison
        # ------------------------------------------------------------------
        c5_card = SectionCard(
            self,
            "Chart 5 — Class Performance & Subject Comparison",
            f"Overall Class Average ({data['class_average']:.1f}%) compared directly with each subject's average",
        )
        c5_card.pack(fill="x", padx=SPACING["page_pad_x"], pady=(0, 16))
        self._canvases.append(
            embed_figure(
                c5_card.body,
                build_class_performance_figure(
                    data["class_average"],
                    data["subject_performance"],
                    pass_mark=min_subject,
                    dark_mode=dark_mode,
                ),
            )
        )

        # ------------------------------------------------------------------
        # 6. Students Who Need Academic Support (Rule-Based List)
        # ------------------------------------------------------------------
        support_card = SectionCard(
            self,
            "Students Who Need Academic Support",
            "Flagged by deterministic rules: Fail status, average below 55%, or any subject below 40%",
        )
        support_card.pack(fill="x", padx=SPACING["page_pad_x"], pady=(0, 24))

        support_list = data["students_needing_support"]
        if not students:
            EmptyState(
                support_card.body,
                title="No Student Records Yet",
                description="Add student records to evaluate academic support needs.",
                icon=self.app.icons["empty"],
                action_text="+ Add Student",
                action_command=self.app.open_add_student_form,
            ).pack(fill="x")
        elif not support_list:
            ctk.CTkLabel(
                support_card.body,
                text="All enrolled students are currently meeting academic support thresholds.",
                font=FONTS["body_bold"],
                text_color=COLORS["success"],
            ).pack(anchor="w", pady=10)
        else:
            for item in support_list:
                row = ctk.CTkFrame(
                    support_card.body,
                    fg_color=COLORS["surface_alt"],
                    border_width=1,
                    border_color=COLORS["border"],
                    corner_radius=10,
                )
                row.pack(fill="x", pady=4)
                row.grid_columnconfigure(2, weight=1)

                ctk.CTkLabel(
                    row,
                    text=f"{item['student_name']} ({item['student_id']})",
                    font=FONTS["body_bold"],
                    text_color=COLORS["text_primary"],
                    width=210,
                    anchor="w",
                ).grid(row=0, column=0, sticky="w", padx=12, pady=10)

                StatusBadge(
                    row,
                    text=f"Avg {item['average']:.1f}% • Grade {item['grade']} • {item['status']}",
                    variant="danger" if item["status"] != "Pass" else "warning",
                ).grid(row=0, column=1, sticky="w", padx=(0, 12), pady=8)

                ctk.CTkLabel(
                    row,
                    text="  |  ".join(item["reasons"]),
                    font=FONTS["small"],
                    text_color=COLORS["text_secondary"],
                    anchor="w",
                    justify="left",
                ).grid(row=0, column=2, sticky="ew", padx=(0, 12), pady=10)
