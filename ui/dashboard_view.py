"""Executive Academic Dashboard page with KPIs, quick actions, 4 creative charts, and live insights."""

from datetime import datetime

import customtkinter as ctk

from core.calculator import assign_grade
from core.chart_generator import (
    create_grade_distribution_figure,
    create_pass_fail_figure,
    create_student_average_comparison_figure,
    create_subject_performance_figure,
)
from core.insights import generate_academic_insights
from core.report_generator import export_class_report_pdf
from ui.theme import (
    COLORS,
    FONTS,
    create_section_card,
    embed_matplotlib_figure,
)


class DashboardView(ctk.CTkScrollableFrame):
    """Professional executive academic dashboard connected to core calculations and insights."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["app_bg"], corner_radius=0)
        self.app = app
        self._canvases = []
        self._toast_label = None

    def refresh(self):
        """Rebuild the Dashboard from real application data."""
        for child in self.winfo_children():
            child.destroy()
        self._canvases.clear()

        students = self.app.get_students()
        settings = self.app.get_settings()
        summary = self.app.get_class_summary()
        insights = generate_academic_insights(
            students,
            grading_scale=settings["grading_scale"],
            pass_mark=settings["pass_mark"],
            weak_threshold=settings["weak_subject_threshold"],
        )
        activity_log = self.app.get_activity_log(limit=6)
        dark_mode = self.app.is_dark_mode()

        # ------------------------------------------------------------------
        # 1. Executive Hero Banner with Live Status Chip & Quick Actions
        # ------------------------------------------------------------------
        hero = ctk.CTkFrame(
            self,
            fg_color=("#0F172A", "#1E293B"),
            corner_radius=16,
            border_width=1,
            border_color=("#1E293B", "#334155"),
        )
        hero.pack(fill="x", padx=24, pady=(20, 14))
        hero.grid_columnconfigure(1, weight=1)

        # Left vertical blue-purple accent bar inside hero
        ctk.CTkFrame(hero, fg_color="#6366F1", width=6, corner_radius=4).grid(
            row=0, column=0, sticky="ns", padx=(14, 0), pady=16
        )

        hero_left = ctk.CTkFrame(hero, fg_color="transparent")
        hero_left.grid(row=0, column=1, sticky="w", padx=18, pady=18)

        top_meta = ctk.CTkFrame(hero_left, fg_color="transparent")
        top_meta.pack(anchor="w")

        ctk.CTkLabel(
            top_meta,
            text="● LIVE ANALYTICS",
            font=("Segoe UI", 9, "bold"),
            fg_color="#1E3A8A",
            text_color="#93C5FD",
            corner_radius=6,
            padx=8,
            pady=2,
        ).pack(side="left", padx=(0, 10))

        today_str = datetime.now().strftime("%A, %d %B %Y")
        ctk.CTkLabel(
            top_meta,
            text=today_str.upper(),
            font=("Segoe UI", 10, "bold"),
            text_color="#94A3B8",
        ).pack(side="left")

        ctk.CTkLabel(
            hero_left,
            text="GradeSphere Executive Dashboard",
            font=("Segoe UI", 23, "bold"),
            text_color="#FFFFFF",
        ).pack(anchor="w", pady=(6, 2))

        status_line = (
            f"Monitoring {summary['total_students']} student(s) across "
            f"{len(insights['subject_averages'])} subject(s)  •  "
            f"Class Average: {summary['class_average']:.1f}%  •  "
            f"Pass Rate: {summary['pass_rate']:.1f}%"
            if summary["total_students"] > 0
            else "No student records yet. Add a student or load the sample dataset to view live charts."
        )
        ctk.CTkLabel(
            hero_left,
            text=status_line,
            font=FONTS["body"],
            text_color="#CBD5E1",
        ).pack(anchor="w")

        # Quick Action Buttons inside Hero Banner
        actions_bar = ctk.CTkFrame(hero, fg_color="transparent")
        actions_bar.grid(row=0, column=2, sticky="e", padx=20, pady=18)

        if students:
            ctk.CTkButton(
                actions_bar,
                text="+ Add Student",
                command=lambda: self.app.navigate("students"),
                font=FONTS["small_bold"],
                fg_color="#2563EB",
                hover_color="#1D4ED8",
                corner_radius=8,
                height=36,
                width=116,
            ).pack(side="left", padx=(0, 8))

            ctk.CTkButton(
                actions_bar,
                text="Enter Marks",
                command=lambda: self.app.navigate("marks_entry"),
                font=FONTS["small_bold"],
                fg_color="#7C3AED",
                hover_color="#6D28D9",
                corner_radius=8,
                height=36,
                width=104,
            ).pack(side="left", padx=(0, 8))

            ctk.CTkButton(
                actions_bar,
                text="Export Class PDF",
                command=self._quick_export_class_pdf,
                font=FONTS["small_bold"],
                fg_color="#1E293B",
                border_width=1,
                border_color="#475569",
                hover_color="#334155",
                corner_radius=8,
                height=36,
                width=126,
            ).pack(side="left")
        else:
            ctk.CTkButton(
                actions_bar,
                text="Load Sample Dataset",
                command=self.app.load_sample_dataset,
                font=FONTS["body_bold"],
                fg_color="#7C3AED",
                hover_color="#6D28D9",
                corner_radius=8,
                height=38,
                width=168,
            ).pack(side="left", padx=(0, 8))

            ctk.CTkButton(
                actions_bar,
                text="+ Add Student",
                command=lambda: self.app.navigate("students"),
                font=FONTS["body_bold"],
                fg_color="#2563EB",
                hover_color="#1D4ED8",
                corner_radius=8,
                height=38,
                width=128,
            ).pack(side="left")

        # Inline toast notification area
        self._toast_label = ctk.CTkLabel(
            self,
            text="",
            font=FONTS["small_bold"],
            text_color=COLORS["success"],
            height=0,
        )
        self._toast_label.pack(anchor="w", padx=28)

        # ------------------------------------------------------------------
        # 2. Upgraded KPI Statistic Cards with Progress Bars (4 columns)
        # ------------------------------------------------------------------
        kpi_frame = ctk.CTkFrame(self, fg_color="transparent")
        kpi_frame.pack(fill="x", padx=24, pady=(6, 14))
        for col in range(4):
            kpi_frame.grid_columnconfigure(col, weight=1, uniform="dash_kpi")

        top_performers = summary["top_performers"]
        if top_performers:
            highest_avg_val = top_performers[0]["average_marks"]
            highest_avg_text = f"{highest_avg_val:.1f}%"
            highest_sub = f"{top_performers[0]['name']} (Grade {top_performers[0]['grade']})"
        else:
            highest_avg_val = 0.0
            highest_avg_text = "0.0%"
            highest_sub = "No graded students yet"

        class_grade = (
            assign_grade(summary["class_average"], grading_scale=settings["grading_scale"])
            if summary["class_average"] > 0
            else "N/A"
        )
        pass_ratio = (
            summary["passed_count"] / summary["total_students"]
            if summary["total_students"] > 0
            else 0.0
        )

        kpi_specs = [
            (
                "Total Students",
                str(summary["total_students"]),
                f"{summary['passed_count']} passed  •  {summary['failed_count']} failed",
                pass_ratio,
                COLORS["accent_blue"],
                "ENROLLED",
            ),
            (
                "Class Average",
                f"{summary['class_average']:.1f}%",
                f"Overall Grade: {class_grade}  •  Pass ≥ {settings['pass_mark']:.0f}%",
                min(1.0, summary["class_average"] / 100.0),
                COLORS["accent_purple"],
                f"GRADE {class_grade}",
            ),
            (
                "Pass Percentage",
                f"{summary['pass_rate']:.1f}%",
                "Avg & every subject ≥ pass mark",
                min(1.0, summary["pass_rate"] / 100.0),
                COLORS["success"] if summary["pass_rate"] >= 60 else COLORS["warning"],
                "SUCCESS RATE",
            ),
            (
                "Highest Average",
                highest_avg_text,
                highest_sub,
                min(1.0, highest_avg_val / 100.0),
                COLORS["accent_indigo"],
                "TOP SCORE",
            ),
        ]

        for col, (title, value, subtitle, progress, accent, pill_text) in enumerate(kpi_specs):
            card = self._build_kpi_card(
                kpi_frame, title, value, subtitle, progress, accent, pill_text
            )
            pad_left = 0 if col == 0 else 7
            pad_right = 0 if col == 3 else 7
            card.grid(row=0, column=col, sticky="nsew", padx=(pad_left, pad_right))

        # ------------------------------------------------------------------
        # 3. Rule-Based Quick Insights Strip (3 columns)
        # ------------------------------------------------------------------
        strip_frame = ctk.CTkFrame(self, fg_color="transparent", height=88)
        strip_frame.pack(fill="x", padx=24, pady=(0, 14))
        strip_frame.pack_propagate(False)
        for col in range(3):
            strip_frame.grid_columnconfigure(col, weight=1, uniform="strip")

        strongest = insights["strongest_subject"]
        weakest = insights["weakest_subject"]
        support_count = len(insights["students_needing_support"])

        self._build_insight_pill(
            strip_frame,
            col=0,
            title="Strongest Subject",
            main_text=f"{strongest['subject']} ({strongest['average']:.1f}%)"
            if strongest
            else "No subjects yet",
            accent=COLORS["success"],
            soft_bg=COLORS["success_soft"],
            pad=(0, 7),
        )
        self._build_insight_pill(
            strip_frame,
            col=1,
            title="Weakest Subject",
            main_text=f"{weakest['subject']} ({weakest['average']:.1f}%)"
            if weakest
            else "No subjects yet",
            accent=COLORS["warning"],
            soft_bg=COLORS["warning_soft"],
            pad=(7, 7),
        )
        self._build_insight_pill(
            strip_frame,
            col=2,
            title="Academic Support Alert",
            main_text=f"{support_count} student(s) flagged"
            if support_count > 0
            else "All students on track",
            accent=COLORS["danger"] if support_count > 0 else COLORS["success"],
            soft_bg=COLORS["danger_soft"] if support_count > 0 else COLORS["success_soft"],
            pad=(7, 0),
            action_text="Inspect →",
            action_cmd=lambda: self.app.navigate("analytics"),
        )

        # ------------------------------------------------------------------
        # 4. Creative Charts Row 1: Subject Progress Bars (60%) + Pass Rate Donut (40%)
        # ------------------------------------------------------------------
        charts_row1 = ctk.CTkFrame(self, fg_color="transparent")
        charts_row1.pack(fill="x", padx=24, pady=(0, 14))
        charts_row1.grid_columnconfigure(0, weight=3, uniform="row1_charts")
        charts_row1.grid_columnconfigure(1, weight=2, uniform="row1_charts")

        subject_card, subject_body = create_section_card(
            charts_row1,
            "Subject Performance Mastery",
            f"Horizontal average tracks vs. pass mark ({settings['pass_mark']:.0f}%) and subject mean",
        )
        subject_card.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        subject_fig = create_subject_performance_figure(
            insights["subject_averages"],
            pass_mark=settings["pass_mark"],
            dark_mode=dark_mode,
            figsize=(5.8, 3.1),
        )
        self._canvases.append(embed_matplotlib_figure(subject_body, subject_fig))

        donut_card, donut_body = create_section_card(
            charts_row1,
            "Class Pass Ratio",
            "Students meeting all pass criteria",
        )
        donut_card.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        donut_fig = create_pass_fail_figure(
            summary["passed_count"],
            summary["failed_count"],
            dark_mode=dark_mode,
            figsize=(4.0, 3.1),
        )
        self._canvases.append(embed_matplotlib_figure(donut_body, donut_fig))

        # ------------------------------------------------------------------
        # 5. Creative Charts Row 2: Jewel-Tone Grade Distribution + Student Lollipop
        # ------------------------------------------------------------------
        charts_row2 = ctk.CTkFrame(self, fg_color="transparent")
        charts_row2.pack(fill="x", padx=24, pady=(0, 14))
        charts_row2.grid_columnconfigure(0, weight=1, uniform="row2_charts")
        charts_row2.grid_columnconfigure(1, weight=1, uniform="row2_charts")

        grade_card, grade_body = create_section_card(
            charts_row2,
            "Grade Distribution Breakdown",
            "Student counts and class share across grades A–F",
        )
        grade_card.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        grade_fig = create_grade_distribution_figure(
            summary["grade_distribution"],
            dark_mode=dark_mode,
            figsize=(5.2, 3.1),
        )
        self._canvases.append(embed_matplotlib_figure(grade_body, grade_fig))

        lollipop_card, lollipop_body = create_section_card(
            charts_row2,
            "Student Average Comparison",
            f"Lollipop comparison vs. class average ({summary['class_average']:.1f}%)",
        )
        lollipop_card.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        lollipop_fig = create_student_average_comparison_figure(
            insights["student_comparisons"],
            summary["class_average"],
            dark_mode=dark_mode,
            figsize=(5.2, 3.1),
        )
        self._canvases.append(embed_matplotlib_figure(lollipop_body, lollipop_fig))

        # ------------------------------------------------------------------
        # 6. Bottom Executive Row: Top Performers Spotlight + Recent Activity
        # ------------------------------------------------------------------
        bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        bottom_frame.pack(fill="x", padx=24, pady=(0, 24))
        bottom_frame.grid_columnconfigure(0, weight=2, uniform="bottom")
        bottom_frame.grid_columnconfigure(1, weight=3, uniform="bottom")

        # Left: Top 3 Performers Spotlight
        top_card, top_body = create_section_card(
            bottom_frame,
            "Top Performers Spotlight",
            "Highest averaging students in the class",
        )
        top_card.grid(row=0, column=0, sticky="nsew", padx=(0, 7))

        if not top_performers:
            ctk.CTkLabel(
                top_body,
                text="No graded students yet.",
                font=FONTS["body"],
                text_color=COLORS["text_muted"],
            ).pack(anchor="w", pady=10)
        else:
            rank_colors = [COLORS["accent_blue"], COLORS["accent_purple"], COLORS["accent_indigo"]]
            for idx, stu in enumerate(top_performers[:3]):
                row = ctk.CTkFrame(
                    top_body,
                    fg_color=COLORS["subtle_bg"],
                    corner_radius=10,
                )
                row.pack(fill="x", pady=4)

                ctk.CTkLabel(
                    row,
                    text=f"#{idx + 1}",
                    font=FONTS["small_bold"],
                    fg_color=rank_colors[idx % len(rank_colors)],
                    text_color="#FFFFFF",
                    corner_radius=6,
                    width=32,
                    height=26,
                ).pack(side="left", padx=(10, 10), pady=8)

                info = ctk.CTkFrame(row, fg_color="transparent")
                info.pack(side="left", fill="x", expand=True, pady=6)
                ctk.CTkLabel(
                    info,
                    text=stu["name"],
                    font=FONTS["body_bold"],
                    text_color=COLORS["text_primary"],
                ).pack(anchor="w")
                ctk.CTkLabel(
                    info,
                    text=f"{stu['student_id']} • Grade {stu['grade']} • {stu['status']}",
                    font=FONTS["small"],
                    text_color=COLORS["text_muted"],
                ).pack(anchor="w")

                ctk.CTkLabel(
                    row,
                    text=f"{stu['average_marks']:.1f}%",
                    font=FONTS["section_title"],
                    text_color=rank_colors[idx % len(rank_colors)],
                ).pack(side="right", padx=12)

            ctk.CTkButton(
                top_body,
                text="View Full Leaderboard →",
                command=lambda: self.app.navigate("top_performers"),
                font=FONTS["small_bold"],
                fg_color="transparent",
                text_color=COLORS["accent_blue"],
                hover_color=COLORS["subtle_bg"],
                anchor="w",
                height=28,
            ).pack(anchor="w", pady=(8, 0))

        # Right: Recent Student Activity Feed
        activity_card, activity_body = create_section_card(
            bottom_frame,
            "Recent Student Activity",
            "Live audit trail of student records, marks, and PDF exports",
        )
        activity_card.grid(row=0, column=1, sticky="nsew", padx=(7, 0))

        if not activity_log:
            ctk.CTkLabel(
                activity_body,
                text="No activity recorded yet. Add a student or enter marks to see updates here.",
                font=FONTS["body"],
                text_color=COLORS["text_muted"],
            ).pack(anchor="w", pady=10)
        else:
            for index, entry in enumerate(activity_log):
                row_bg = COLORS["table_row_alt"] if index % 2 == 1 else "transparent"
                row = ctk.CTkFrame(activity_body, fg_color=row_bg, corner_radius=8)
                row.pack(fill="x", pady=2)

                category = entry.get("category", "Info")
                badge_color = (
                    COLORS["accent_purple"]
                    if category == "Marks"
                    else COLORS["success"]
                    if category == "Report"
                    else COLORS["warning"]
                    if category == "Settings"
                    else COLORS["accent_blue"]
                )
                ctk.CTkLabel(
                    row,
                    text=category,
                    font=FONTS["small_bold"],
                    text_color="#FFFFFF",
                    fg_color=badge_color,
                    corner_radius=6,
                    width=68,
                    height=22,
                ).pack(side="left", padx=(8, 10), pady=7)

                ctk.CTkLabel(
                    row,
                    text=entry.get("message", ""),
                    font=FONTS["small"],
                    text_color=COLORS["text_primary"],
                ).pack(side="left", pady=7)

                ctk.CTkLabel(
                    row,
                    text=entry.get("timestamp", ""),
                    font=("Segoe UI", 10),
                    text_color=COLORS["text_muted"],
                ).pack(side="right", padx=10, pady=7)

    # ------------------------------------------------------------------
    # Dashboard Component Helpers
    # ------------------------------------------------------------------

    def _build_kpi_card(self, parent, title, value, subtitle, progress, accent, pill_text):
        """Build a rich KPI card with top accent line, pill badge, bold value, and progress bar."""
        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=14,
        )

        # Subtle top color indicator bar
        ctk.CTkFrame(card, fg_color=accent, height=4, corner_radius=4).pack(
            fill="x", padx=14, pady=(10, 6)
        )

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=16, pady=(2, 4))

        ctk.CTkLabel(
            top,
            text=title,
            font=FONTS["card_label"],
            text_color=COLORS["text_secondary"],
        ).pack(side="left")

        ctk.CTkLabel(
            top,
            text=pill_text,
            font=("Segoe UI", 9, "bold"),
            fg_color=COLORS["subtle_bg"],
            text_color=accent,
            corner_radius=6,
            padx=6,
            pady=2,
        ).pack(side="right")

        ctk.CTkLabel(
            card,
            text=value,
            font=("Segoe UI", 28, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=16, pady=(2, 6))

        bar = ctk.CTkProgressBar(
            card,
            height=6,
            corner_radius=4,
            fg_color=COLORS["card_border"],
            progress_color=accent,
        )
        bar.set(max(0.0, min(1.0, float(progress))))
        bar.pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkLabel(
            card,
            text=subtitle,
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", padx=16, pady=(0, 14))

        return card

    def _build_insight_pill(
        self,
        parent,
        col,
        title,
        main_text,
        accent,
        soft_bg,
        pad,
        action_text=None,
        action_cmd=None,
    ):
        """Build a compact horizontal rule-based insight card."""
        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=12,
            height=78,
        )
        card.pack_propagate(False)
        card.grid(row=0, column=col, sticky="nsew", padx=pad)

        ctk.CTkFrame(card, fg_color=accent, width=5, corner_radius=4).pack(
            side="left", fill="y", padx=(10, 12), pady=10
        )

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(side="left", fill="both", expand=True, pady=10)

        ctk.CTkLabel(
            content,
            text=title,
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            content,
            text=main_text,
            font=FONTS["body_bold"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", pady=(1, 0))

        if action_text and action_cmd:
            ctk.CTkButton(
                card,
                text=action_text,
                command=action_cmd,
                font=FONTS["small_bold"],
                fg_color=soft_bg,
                text_color=accent,
                hover_color=COLORS["card_border"],
                corner_radius=8,
                width=82,
                height=30,
            ).pack(side="right", padx=12)

    def _quick_export_class_pdf(self):
        """Export the class PDF report directly from the Dashboard quick action bar."""
        summary = self.app.get_class_summary()
        pass_mark = self.app.get_settings()["pass_mark"]
        pdf_path = export_class_report_pdf(summary, pass_mark=pass_mark)
        self.app.log_activity(f"Exported class PDF from Dashboard: {pdf_path.name}", category="Report")
        self._toast_label.configure(
            text=f"✓ Class PDF report saved to: {pdf_path}",
            height=22,
        )
