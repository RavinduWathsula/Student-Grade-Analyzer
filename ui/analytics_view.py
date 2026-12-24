"""Analytics page: rule-based academic insights, Matplotlib charts, and support alerts."""

import customtkinter as ctk

from core.chart_generator import (
    create_grade_distribution_figure,
    create_pass_fail_figure,
    create_student_average_comparison_figure,
    create_subject_performance_figure,
)
from core.insights import generate_academic_insights
from ui.theme import (
    COLORS,
    FONTS,
    create_page_header,
    create_section_card,
    create_stat_card,
    embed_matplotlib_figure,
)


class AnalyticsView(ctk.CTkScrollableFrame):
    """Rule-based academic performance insights powered by core.insights."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["app_bg"], corner_radius=0)
        self.app = app
        self._canvases = []

    def refresh(self):
        """Rebuild all insight cards, Matplotlib charts, and tables from real records."""
        for child in self.winfo_children():
            child.destroy()
        self._canvases.clear()

        students = self.app.get_students()
        settings = self.app.get_settings()
        dark_mode = self.app.is_dark_mode()

        insights = generate_academic_insights(
            students,
            grading_scale=settings["grading_scale"],
            pass_mark=settings["pass_mark"],
            weak_threshold=settings["weak_subject_threshold"],
        )

        create_page_header(
            self,
            title="Academic Performance Insights",
            subtitle=(
                f"Rule-based analytics across {insights['total_students']} student(s) "
                f"• Class Average: {insights['class_average']:.1f}% • Pass Rate: {insights['pass_rate']:.1f}%"
            ),
        )

        # ------------------------------------------------------------------
        # 1. Key Rule-Based Insight Highlight Cards (4 columns)
        # ------------------------------------------------------------------
        highlights_frame = ctk.CTkFrame(self, fg_color="transparent")
        highlights_frame.pack(fill="x", padx=24, pady=(0, 16))
        for col in range(4):
            highlights_frame.grid_columnconfigure(col, weight=1, uniform="ins_kpi")

        highest_stu = insights["highest_student"]
        lowest_stu = insights["lowest_student"]
        strongest_subj = insights["strongest_subject"]
        weakest_subj = insights["weakest_subject"]

        highlight_cards = [
            (
                "▲",
                "Highest Performer",
                f"{highest_stu['average_marks']:.1f}%" if highest_stu else "N/A",
                f"{highest_stu['name']} (Grade {highest_stu['grade']})"
                if highest_stu
                else "No graded students",
                COLORS["accent_blue"],
            ),
            (
                "▼",
                "Lowest Performer",
                f"{lowest_stu['average_marks']:.1f}%" if lowest_stu else "N/A",
                f"{lowest_stu['name']} (Grade {lowest_stu['grade']})"
                if lowest_stu
                else "No graded students",
                COLORS["danger"],
            ),
            (
                "★",
                "Strongest Subject",
                f"{strongest_subj['average']:.1f}%" if strongest_subj else "N/A",
                strongest_subj["subject"] if strongest_subj else "No subjects recorded",
                COLORS["success"],
            ),
            (
                "!",
                "Weakest Subject",
                f"{weakest_subj['average']:.1f}%" if weakest_subj else "N/A",
                weakest_subj["subject"] if weakest_subj else "No subjects recorded",
                COLORS["warning"],
            ),
        ]

        for col, (icon, title, value, sub, accent) in enumerate(highlight_cards):
            card = create_stat_card(highlights_frame, icon, title, value, sub, accent)
            pad_left = 0 if col == 0 else 8
            pad_right = 0 if col == 3 else 8
            card.grid(row=0, column=col, sticky="nsew", padx=(pad_left, pad_right))

        # ------------------------------------------------------------------
        # 2. Student Average Comparison Chart (Full Width)
        # ------------------------------------------------------------------
        comp_card, comp_body = create_section_card(
            self,
            "Student Average Comparison",
            f"Each student's average compared against the class average ({insights['class_average']:.1f}%)",
        )
        comp_card.pack(fill="x", padx=24, pady=(0, 16))
        comp_fig = create_student_average_comparison_figure(
            insights["student_comparisons"],
            insights["class_average"],
            dark_mode=dark_mode,
        )
        self._canvases.append(embed_matplotlib_figure(comp_body, comp_fig))

        # ------------------------------------------------------------------
        # 3. Grade Distribution & Pass/Fail Charts (2 columns)
        # ------------------------------------------------------------------
        charts_row = ctk.CTkFrame(self, fg_color="transparent")
        charts_row.pack(fill="x", padx=24, pady=(0, 16))
        charts_row.grid_columnconfigure(0, weight=1, uniform="ana_charts")
        charts_row.grid_columnconfigure(1, weight=1, uniform="ana_charts")

        gd_card, gd_body = create_section_card(
            charts_row,
            "Grade Distribution",
            "Student count per configured grade category",
        )
        gd_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        gd_fig = create_grade_distribution_figure(
            insights["grade_distribution"],
            dark_mode=dark_mode,
        )
        self._canvases.append(embed_matplotlib_figure(gd_body, gd_fig))

        pf_card, pf_body = create_section_card(
            charts_row,
            "Pass vs Fail Ratio",
            f"Rule: Average ≥ {settings['pass_mark']:.0f}% and every subject ≥ {settings['pass_mark']:.0f}%",
        )
        pf_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        pf_fig = create_pass_fail_figure(
            insights["passed_count"],
            insights["failed_count"],
            dark_mode=dark_mode,
        )
        self._canvases.append(embed_matplotlib_figure(pf_body, pf_fig))

        # ------------------------------------------------------------------
        # 4. Subject-Wise Class Averages Chart
        # ------------------------------------------------------------------
        subj_card, subj_body = create_section_card(
            self,
            "Subject-Wise Class Averages",
            "Identify strongest and weakest subjects across the class",
        )
        subj_card.pack(fill="x", padx=24, pady=(0, 16))
        subj_fig = create_subject_performance_figure(
            insights["subject_averages"],
            pass_mark=settings["pass_mark"],
            dark_mode=dark_mode,
            figsize=(8.5, 3.0),
        )
        self._canvases.append(embed_matplotlib_figure(subj_body, subj_fig))

        # ------------------------------------------------------------------
        # 5. Students Needing Academic Support
        # ------------------------------------------------------------------
        support_card, support_body = create_section_card(
            self,
            "Students Needing Academic Support",
            f"Flagged by rules: failed pass criteria, average < {settings['weak_subject_threshold']:.0f}%, or weak subject(s)",
        )
        support_card.pack(fill="x", padx=24, pady=(0, 16))

        support_list = insights["students_needing_support"]
        if not support_list:
            ctk.CTkLabel(
                support_body,
                text="All enrolled students are currently meeting academic expectations.",
                font=FONTS["body"],
                text_color=COLORS["success"],
            ).pack(anchor="w", pady=8)
        else:
            for idx, item in enumerate(support_list):
                row_bg = COLORS["table_row_alt"] if idx % 2 == 1 else "transparent"
                row = ctk.CTkFrame(support_body, fg_color=row_bg, corner_radius=8)
                row.pack(fill="x", pady=3)
                row.grid_columnconfigure(2, weight=1)

                ctk.CTkLabel(
                    row,
                    text=f"{item['name']} ({item['student_id']})",
                    font=FONTS["body_bold"],
                    text_color=COLORS["text_primary"],
                    width=190,
                    anchor="w",
                ).grid(row=0, column=0, sticky="w", padx=10, pady=8)

                ctk.CTkLabel(
                    row,
                    text=f"Avg: {item['average_marks']:.1f}% • {item['grade']} • {item['status']}",
                    font=FONTS["small_bold"],
                    fg_color=COLORS["danger_soft"],
                    text_color=COLORS["danger"],
                    corner_radius=6,
                    padx=8,
                    pady=3,
                ).grid(row=0, column=1, sticky="w", padx=(0, 12), pady=6)

                ctk.CTkLabel(
                    row,
                    text=" | ".join(item["reasons"]),
                    font=FONTS["small"],
                    text_color=COLORS["text_secondary"],
                    anchor="w",
                    justify="left",
                ).grid(row=0, column=2, sticky="ew", padx=(0, 10), pady=8)

        # ------------------------------------------------------------------
        # 6. Student Average Comparison Table
        # ------------------------------------------------------------------
        table_card, table_body = create_section_card(
            self,
            "Student vs. Class Average Breakdown",
            "Exact variance for each student relative to the class average",
        )
        table_card.pack(fill="x", padx=24, pady=(0, 24))

        comparisons = insights["student_comparisons"]
        if not comparisons:
            ctk.CTkLabel(
                table_body,
                text="No graded students available to compare.",
                font=FONTS["body"],
                text_color=COLORS["text_muted"],
            ).pack(anchor="w", pady=8)
        else:
            headers = ["ID", "Student Name", "Student Avg", "Class Avg", "Difference", "Standing"]
            weights = [1, 3, 1, 1, 1, 2]

            header_bar = ctk.CTkFrame(table_body, fg_color=COLORS["table_header"], corner_radius=8)
            header_bar.pack(fill="x", pady=(0, 6))
            for col, (label, weight) in enumerate(zip(headers, weights)):
                header_bar.grid_columnconfigure(col, weight=weight, uniform="comparison_columns")
                ctk.CTkLabel(
                    header_bar,
                    text=label,
                    font=FONTS["small_bold"],
                    text_color=COLORS["text_primary"],
                ).grid(row=0, column=col, sticky="w", padx=10, pady=8)

            for idx, comp in enumerate(comparisons):
                row_bg = COLORS["table_row_alt"] if idx % 2 == 1 else "transparent"
                row = ctk.CTkFrame(table_body, fg_color=row_bg, corner_radius=8)
                row.pack(fill="x", pady=2)
                for col, weight in enumerate(weights):
                    row.grid_columnconfigure(col, weight=weight, uniform="comparison_columns")

                diff = comp["difference"]
                diff_str = f"+{diff:.2f}%" if diff > 0 else f"{diff:.2f}%"
                diff_color = (
                    COLORS["success"]
                    if diff > 0
                    else COLORS["danger"]
                    if diff < 0
                    else COLORS["text_secondary"]
                )

                vals = [
                    (comp["student_id"], COLORS["text_primary"], FONTS["body_bold"]),
                    (comp["name"], COLORS["text_primary"], FONTS["body"]),
                    (f"{comp['average_marks']:.2f}%", COLORS["text_primary"], FONTS["body_bold"]),
                    (f"{comp['class_average']:.2f}%", COLORS["text_secondary"], FONTS["body"]),
                    (diff_str, diff_color, FONTS["body_bold"]),
                    (comp["standing"], diff_color, FONTS["small_bold"]),
                ]
                for col, (text, color, font) in enumerate(vals):
                    ctk.CTkLabel(row, text=text, font=font, text_color=color).grid(
                        row=0, column=col, sticky="ew", padx=10, pady=7
                    )
