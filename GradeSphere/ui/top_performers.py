"""Live leaderboard ordered by student average and total marks."""

import customtkinter as ctk

from core.analytics import get_top_students
from ui.components import EmptyState, SectionCard, StatusBadge
from ui.theme import COLORS, FONTS, SPACING


class TopPerformersPage(ctk.CTkScrollableFrame):
    """Show the highest-performing students using current saved records."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["bg"], corner_radius=0)
        self.app = app
        self.refresh()

    def refresh(self):
        for child in self.winfo_children():
            child.destroy()

        ctk.CTkLabel(
            self,
            text="Top Performers",
            font=FONTS["header_title"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=SPACING["page_pad_x"], pady=(SPACING["page_pad_y"], 4))
        ctk.CTkLabel(
            self,
            text="Students ranked by average mark, then total marks.",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", padx=SPACING["page_pad_x"], pady=(0, 16))

        card = SectionCard(self, "Leaderboard", f"{len(self.app.students)} student record(s)")
        card.pack(fill="x", padx=SPACING["page_pad_x"], pady=(0, 24))
        if not self.app.students:
            EmptyState(
                card.body,
                title="No Student Records Yet",
                description="Add students with marks to build the class leaderboard.",
                icon=self.app.icons["empty"],
                action_text="+ Add Student",
                action_command=self.app.open_add_student_form,
            ).pack(fill="x")
            return

        header = ctk.CTkFrame(card.body, fg_color=COLORS["table_header"], corner_radius=8)
        header.pack(fill="x", pady=(0, 6))
        for col, (label, weight) in enumerate((("RANK", 1), ("STUDENT", 4), ("TOTAL", 2), ("AVERAGE", 2), ("GRADE", 2), ("RESULT", 2))):
            header.grid_columnconfigure(col, weight=weight)
            ctk.CTkLabel(
                header, text=label, font=FONTS["table_head"],
                text_color=COLORS["text_secondary"], anchor="w",
            ).grid(row=0, column=col, sticky="ew", padx=10, pady=10)

        for rank, student in enumerate(get_top_students(self.app.students, limit=len(self.app.students)), start=1):
            row = ctk.CTkFrame(
                card.body, fg_color=COLORS["surface_alt"],
                border_width=1, border_color=COLORS["border"], corner_radius=8,
            )
            row.pack(fill="x", pady=3)
            for col, (value, weight) in enumerate((
                (f"#{rank}", 1),
                (f"{student['student_name']}  ({student['student_id']})", 4),
                (f"{student['total']:.2f}", 2),
                (f"{student['average']:.2f}%", 2),
            )):
                row.grid_columnconfigure(col, weight=weight)
                ctk.CTkLabel(
                    row, text=value, font=FONTS["body_bold"],
                    text_color=COLORS["text_primary"], anchor="w",
                ).grid(row=0, column=col, sticky="ew", padx=10, pady=9)
            StatusBadge(row, text=f"Grade {student['grade']}", variant="primary").grid(
                row=0, column=4, padx=10, pady=5, sticky="w"
            )
            StatusBadge(
                row, text=student["status"],
                variant="success" if student["status"] == "Pass" else "danger",
            ).grid(row=0, column=5, padx=10, pady=5, sticky="w")
