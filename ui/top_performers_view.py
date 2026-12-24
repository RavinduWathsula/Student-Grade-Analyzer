"""Top Performers page: podium highlights and full ranked academic leaderboard."""

import customtkinter as ctk

from core.calculator import find_top_performers
from ui.theme import COLORS, FONTS, create_page_header, create_section_card


class TopPerformersView(ctk.CTkScrollableFrame):
    """Ranked leaderboard powered by core.calculator.find_top_performers."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["app_bg"], corner_radius=0)
        self.app = app

    def refresh(self):
        """Rebuild the Top Performers podium and ranked table."""
        for child in self.winfo_children():
            child.destroy()

        students = self.app.get_students()
        settings = self.app.get_settings()

        create_page_header(
            self,
            title="Top Performers",
            subtitle="Students ranked by overall average marks using live GradeSphere calculations.",
        )

        ranked = (
            find_top_performers(
                students,
                top_n=max(1, len(students)),
                grading_scale=settings["grading_scale"],
                pass_mark=settings["pass_mark"],
                weak_threshold=settings["weak_subject_threshold"],
            )
            if students
            else []
        )

        if not ranked:
            card, body = create_section_card(
                self,
                "No Ranked Students Yet",
                "Add students and enter subject marks to see top performers.",
            )
            card.pack(fill="x", padx=24, pady=12)
            ctk.CTkButton(
                body,
                text="Enter Marks",
                command=lambda: self.app.navigate("marks_entry"),
                fg_color=COLORS["accent_purple"],
                hover_color=COLORS["accent_purple_hover"],
                corner_radius=8,
                height=38,
            ).pack(anchor="w")
            return

        # Top 3 Podium Cards
        podium_frame = ctk.CTkFrame(self, fg_color="transparent")
        podium_frame.pack(fill="x", padx=24, pady=(0, 16))
        top_three = ranked[:3]
        for col in range(len(top_three)):
            podium_frame.grid_columnconfigure(col, weight=1, uniform="podium")

        rank_labels = ["🥇 1st Place", "🥈 2nd Place", "🥉 3rd Place"]
        rank_accents = [COLORS["accent_blue"], COLORS["accent_purple"], COLORS["accent_indigo"]]

        for col, summary in enumerate(top_three):
            card = ctk.CTkFrame(
                podium_frame,
                fg_color=COLORS["card_bg"],
                border_width=1,
                border_color=COLORS["card_border"],
                corner_radius=14,
            )
            pad_left = 0 if col == 0 else 8
            pad_right = 0 if col == len(top_three) - 1 else 8
            card.grid(row=0, column=col, sticky="nsew", padx=(pad_left, pad_right))

            ctk.CTkFrame(card, fg_color=rank_accents[col], height=5, corner_radius=4).pack(
                fill="x", padx=14, pady=(12, 10)
            )
            ctk.CTkLabel(
                card,
                text=rank_labels[col],
                font=FONTS["small_bold"],
                text_color=rank_accents[col],
            ).pack(anchor="w", padx=16)

            ctk.CTkLabel(
                card,
                text=summary["name"],
                font=FONTS["section_title"],
                text_color=COLORS["text_primary"],
            ).pack(anchor="w", padx=16, pady=(4, 2))

            ctk.CTkLabel(
                card,
                text=f"{summary['average_marks']:.2f}%",
                font=FONTS["stat_value"],
                text_color=COLORS["text_primary"],
            ).pack(anchor="w", padx=16, pady=(4, 2))

            ctk.CTkLabel(
                card,
                text=f"ID: {summary['student_id']} • Grade {summary['grade']} • {summary['status']}",
                font=FONTS["small"],
                text_color=COLORS["text_secondary"],
            ).pack(anchor="w", padx=16, pady=(0, 14))

        # Full Leaderboard Table
        board_card, board_body = create_section_card(
            self,
            "Complete Academic Leaderboard",
            "All students with recorded marks ranked from highest to lowest average",
        )
        board_card.pack(fill="x", padx=24, pady=(0, 24))

        headers = ["Rank", "ID", "Student Name", "Total", "Average", "Grade", "Status"]
        weights = [1, 1, 3, 1, 1, 1, 1]

        header_bar = ctk.CTkFrame(board_body, fg_color=COLORS["table_header"], corner_radius=8)
        header_bar.pack(fill="x", pady=(0, 6))
        for col, (label, weight) in enumerate(zip(headers, weights)):
            header_bar.grid_columnconfigure(col, weight=weight, uniform="leaderboard_columns")
            ctk.CTkLabel(
                header_bar,
                text=label,
                font=FONTS["small_bold"],
                text_color=COLORS["text_primary"],
            ).grid(row=0, column=col, sticky="w", padx=10, pady=8)

        for index, summary in enumerate(ranked):
            row_bg = COLORS["table_row_alt"] if index % 2 == 1 else "transparent"
            row = ctk.CTkFrame(board_body, fg_color=row_bg, corner_radius=8)
            row.pack(fill="x", pady=2)
            for col, weight in enumerate(weights):
                row.grid_columnconfigure(col, weight=weight, uniform="leaderboard_columns")

            values = [
                f"#{index + 1}",
                summary["student_id"],
                summary["name"],
                f"{summary['total_marks']:.1f}",
                f"{summary['average_marks']:.2f}%",
                summary["grade"],
                summary["status"],
            ]
            for col, val in enumerate(values):
                color = (
                    COLORS["accent_purple"]
                    if col == 5
                    else COLORS["success"]
                    if col == 6 and summary["passed"]
                    else COLORS["danger"]
                    if col == 6
                    else COLORS["text_primary"]
                )
                font = FONTS["body_bold"] if col in (0, 4, 5, 6) else FONTS["body"]
                ctk.CTkLabel(row, text=val, font=font, text_color=color).grid(
                    row=0, column=col, sticky="ew", padx=10, pady=8
                )
