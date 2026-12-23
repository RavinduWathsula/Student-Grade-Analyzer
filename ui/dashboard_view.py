"""Dashboard page showing real KPIs, Matplotlib charts, and recent activity."""

import customtkinter as ctk

from core.calculator import calculate_subject_averages
from core.chart_generator import (
    create_grade_distribution_figure,
    create_subject_performance_figure,
)
from ui.theme import (
    COLORS,
    FONTS,
    create_page_header,
    create_section_card,
    create_stat_card,
    embed_matplotlib_figure,
)


class DashboardView(ctk.CTkScrollableFrame):
    """Main academic analytics dashboard connected to live core calculations."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["app_bg"], corner_radius=0)
        self.app = app
        self._canvases = []

    def refresh(self):
        """Rebuild dashboard widgets from real application data."""
        for child in self.winfo_children():
            child.destroy()
        self._canvases.clear()

        students = self.app.get_students()
        settings = self.app.get_settings()
        summary = self.app.get_class_summary()
        subject_averages = calculate_subject_averages(students)
        activity_log = self.app.get_activity_log(limit=8)
        dark_mode = self.app.is_dark_mode()

        # Header
        action_text = "+ Add Student" if students else "Load Sample Data"
        action_cmd = (
            (lambda: self.app.navigate("students"))
            if students
            else self.app.load_sample_dataset
        )
        create_page_header(
            self,
            title="Academic Dashboard",
            subtitle="Live overview of student performance, grade distribution, and subject trends.",
            action_text=action_text,
            action_command=action_cmd,
        )

        # KPI Cards Row (4 responsive columns)
        kpi_frame = ctk.CTkFrame(self, fg_color="transparent")
        kpi_frame.pack(fill="x", padx=24, pady=(0, 16))
        for col in range(4):
            kpi_frame.grid_columnconfigure(col, weight=1, uniform="kpi")

        top_performers = summary["top_performers"]
        if top_performers:
            highest_avg_text = f"{top_performers[0]['average_marks']:.1f}%"
            highest_sub = f"Top: {top_performers[0]['name']}"
        else:
            highest_avg_text = "0.0%"
            highest_sub = "No graded students yet"

        cards_data = [
            (
                "👥",
                "Total Students",
                str(summary["total_students"]),
                f"{summary['passed_count']} passed • {summary['failed_count']} failed",
                COLORS["accent_blue"],
            ),
            (
                "📊",
                "Class Average",
                f"{summary['class_average']:.1f}%",
                f"Pass mark: {settings['pass_mark']:.0f}%",
                COLORS["accent_purple"],
            ),
            (
                "✓",
                "Pass Percentage",
                f"{summary['pass_rate']:.1f}%",
                "Avg & all subjects ≥ pass mark",
                COLORS["success"],
            ),
            (
                "★",
                "Highest Average",
                highest_avg_text,
                highest_sub,
                COLORS["accent_indigo"],
            ),
        ]

        for col, (icon, title, value, sub, accent) in enumerate(cards_data):
            card = create_stat_card(kpi_frame, icon, title, value, sub, accent)
            pad_left = 0 if col == 0 else 8
            pad_right = 0 if col == 3 else 8
            card.grid(row=0, column=col, sticky="nsew", padx=(pad_left, pad_right))

        # Charts Row (2 responsive columns)
        charts_frame = ctk.CTkFrame(self, fg_color="transparent")
        charts_frame.pack(fill="x", padx=24, pady=(0, 16))
        charts_frame.grid_columnconfigure(0, weight=1, uniform="charts")
        charts_frame.grid_columnconfigure(1, weight=1, uniform="charts")

        grade_card, grade_body = create_section_card(
            charts_frame,
            "Grade Distribution",
            "Student count across configured grading categories",
        )
        grade_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        grade_fig = create_grade_distribution_figure(
            summary["grade_distribution"],
            dark_mode=dark_mode,
        )
        self._canvases.append(embed_matplotlib_figure(grade_body, grade_fig))

        subject_card, subject_body = create_section_card(
            charts_frame,
            "Subject Performance",
            "Class average per subject compared to pass mark",
        )
        subject_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        subject_fig = create_subject_performance_figure(
            subject_averages,
            pass_mark=settings["pass_mark"],
            dark_mode=dark_mode,
        )
        self._canvases.append(embed_matplotlib_figure(subject_body, subject_fig))

        # Recent Student Activity Card
        activity_card, activity_body = create_section_card(
            self,
            "Recent Student Activity",
            "Latest additions, mark updates, and exported reports",
        )
        activity_card.pack(fill="x", padx=24, pady=(0, 24))

        if not activity_log:
            ctk.CTkLabel(
                activity_body,
                text="No activity recorded yet. Add a student or load sample data to begin.",
                font=FONTS["body"],
                text_color=COLORS["text_muted"],
            ).pack(anchor="w", pady=8)
        else:
            for index, entry in enumerate(activity_log):
                row_bg = COLORS["table_row_alt"] if index % 2 == 1 else "transparent"
                row = ctk.CTkFrame(activity_body, fg_color=row_bg, corner_radius=8)
                row.pack(fill="x", pady=2)

                badge_color = (
                    COLORS["accent_purple"]
                    if entry.get("category") == "Marks"
                    else COLORS["success"]
                    if entry.get("category") == "Report"
                    else COLORS["accent_blue"]
                )
                ctk.CTkLabel(
                    row,
                    text=entry.get("category", "Info"),
                    font=FONTS["small_bold"],
                    text_color="#FFFFFF",
                    fg_color=badge_color,
                    corner_radius=6,
                    width=72,
                    height=22,
                ).pack(side="left", padx=(10, 12), pady=7)

                ctk.CTkLabel(
                    row,
                    text=entry.get("message", ""),
                    font=FONTS["body"],
                    text_color=COLORS["text_primary"],
                ).pack(side="left", pady=7)

                ctk.CTkLabel(
                    row,
                    text=entry.get("timestamp", ""),
                    font=FONTS["small"],
                    text_color=COLORS["text_muted"],
                ).pack(side="right", padx=12, pady=7)
