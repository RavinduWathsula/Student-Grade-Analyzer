"""Settings page: appearance mode, configurable grading scale, and sample data."""

import customtkinter as ctk

from core.calculator import validate_grading_scale, validate_mark
from core.storage import get_default_settings
from ui.theme import COLORS, FONTS, create_page_header, create_section_card


class SettingsView(ctk.CTkScrollableFrame):
    """Configure Light/Dark theme, pass mark, weak threshold, and grading scale."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["app_bg"], corner_radius=0)
        self.app = app
        self.pass_mark_var = ctk.StringVar()
        self.weak_threshold_var = ctk.StringVar()
        self.grade_vars = {}
        self.feedback_label = None

    def refresh(self):
        """Rebuild the Settings page from current application settings."""
        for child in self.winfo_children():
            child.destroy()

        settings = self.app.get_settings()
        self.pass_mark_var.set(str(settings["pass_mark"]))
        self.weak_threshold_var.set(str(settings["weak_subject_threshold"]))

        create_page_header(
            self,
            title="Application Settings",
            subtitle="Customize theme mode, pass/fail thresholds, and grading scale boundaries.",
        )

        # Appearance Card
        theme_card, theme_body = create_section_card(
            self,
            "Appearance Mode",
            "Switch between the professional Light Theme and optional Dark Mode.",
        )
        theme_card.pack(fill="x", padx=24, pady=(0, 16))

        mode_seg = ctk.CTkSegmentedButton(
            theme_body,
            values=["Light", "Dark"],
            command=self.app.set_appearance_mode,
            font=FONTS["body_bold"],
            selected_color=COLORS["accent_blue"],
            selected_hover_color=COLORS["accent_blue_hover"],
        )
        mode_seg.set(settings.get("appearance_mode", "Light"))
        mode_seg.pack(anchor="w")

        # Grading Rules Card
        rules_card, rules_body = create_section_card(
            self,
            "Grading Scale & Pass/Fail Rules",
            "Changes immediately recalculate all averages, grades, and pass/fail statuses across the app.",
        )
        rules_card.pack(fill="x", padx=24, pady=(0, 16))

        thresholds_row = ctk.CTkFrame(rules_body, fg_color="transparent")
        thresholds_row.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(
            thresholds_row,
            text="Pass Mark (0–100):",
            font=FONTS["body_bold"],
            text_color=COLORS["text_primary"],
        ).pack(side="left", padx=(0, 8))
        ctk.CTkEntry(
            thresholds_row,
            textvariable=self.pass_mark_var,
            width=90,
            height=34,
            corner_radius=8,
        ).pack(side="left", padx=(0, 24))

        ctk.CTkLabel(
            thresholds_row,
            text="Weak Subject Cutoff (0–100):",
            font=FONTS["body_bold"],
            text_color=COLORS["text_primary"],
        ).pack(side="left", padx=(0, 8))
        ctk.CTkEntry(
            thresholds_row,
            textvariable=self.weak_threshold_var,
            width=90,
            height=34,
            corner_radius=8,
        ).pack(side="left")

        scale_row = ctk.CTkFrame(rules_body, fg_color="transparent")
        scale_row.pack(fill="x", pady=(0, 14))

        self.grade_vars = {}
        grading_scale = settings["grading_scale"]
        for grade in ("A", "B", "C", "D", "F"):
            var = ctk.StringVar(value=str(grading_scale.get(grade, 0.0)))
            self.grade_vars[grade] = var
            box = ctk.CTkFrame(scale_row, fg_color="transparent")
            box.pack(side="left", padx=(0, 14))
            ctk.CTkLabel(
                box,
                text=f"Grade {grade} ≥",
                font=FONTS["small_bold"],
                text_color=COLORS["text_secondary"],
            ).pack(anchor="w")
            ctk.CTkEntry(box, textvariable=var, width=78, height=34, corner_radius=8).pack(pady=(4, 0))

        btn_row = ctk.CTkFrame(rules_body, fg_color="transparent")
        btn_row.pack(fill="x")

        ctk.CTkButton(
            btn_row,
            text="Save Rules",
            command=self._handle_save_rules,
            font=FONTS["body_bold"],
            fg_color=COLORS["accent_blue"],
            hover_color=COLORS["accent_blue_hover"],
            corner_radius=8,
            height=38,
            width=140,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_row,
            text="Reset Defaults",
            command=self._handle_reset_defaults,
            font=FONTS["body_bold"],
            fg_color=COLORS["subtle_bg"],
            text_color=COLORS["text_primary"],
            hover_color=COLORS["card_border"],
            corner_radius=8,
            height=38,
            width=140,
        ).pack(side="left")

        self.feedback_label = ctk.CTkLabel(
            rules_body,
            text="",
            font=FONTS["small_bold"],
            text_color=COLORS["success"],
        )
        self.feedback_label.pack(anchor="w", pady=(10, 0))

        # Data Management Card
        data_card, data_body = create_section_card(
            self,
            "Local Data Management",
            "Load sample academic records for demonstration or clear all stored students.",
        )
        data_card.pack(fill="x", padx=24, pady=(0, 24))

        data_btns = ctk.CTkFrame(data_body, fg_color="transparent")
        data_btns.pack(fill="x")

        ctk.CTkButton(
            data_btns,
            text="Load Sample Dataset (6 Students)",
            command=self._handle_load_sample,
            font=FONTS["body_bold"],
            fg_color=COLORS["accent_purple"],
            hover_color=COLORS["accent_purple_hover"],
            corner_radius=8,
            height=38,
        ).pack(side="left", padx=(0, 12))

        ctk.CTkButton(
            data_btns,
            text="Clear All Students",
            command=self._handle_clear_students,
            font=FONTS["body_bold"],
            fg_color=COLORS["danger"],
            hover_color="#B91C1C",
            corner_radius=8,
            height=38,
        ).pack(side="left")

    def _handle_load_sample(self):
        self.app.load_sample_dataset()
        self.feedback_label.configure(
            text="Loaded 6 sample students and saved to data/students.json.",
            text_color=COLORS["success"],
        )

    def _handle_clear_students(self):
        self.app.clear_all_students()
        self.feedback_label.configure(
            text="Cleared all student records from data/students.json.",
            text_color=COLORS["warning"],
        )

    def _handle_save_rules(self):
        try:
            pass_mark = validate_mark(float(self.pass_mark_var.get().strip()))
            weak_threshold = validate_mark(float(self.weak_threshold_var.get().strip()))
            new_scale = {}
            for grade, var in self.grade_vars.items():
                new_scale[grade] = validate_mark(float(var.get().strip()))
            validate_grading_scale(new_scale)
        except ValueError as exc:
            self.feedback_label.configure(text=f"Invalid setting: {exc}", text_color=COLORS["danger"])
            return

        updated = dict(self.app.get_settings())
        updated["pass_mark"] = pass_mark
        updated["weak_subject_threshold"] = weak_threshold
        updated["grading_scale"] = new_scale
        self.app.update_settings(updated)
        self.feedback_label.configure(
            text="Grading rules saved and applied across GradeSphere.",
            text_color=COLORS["success"],
        )

    def _handle_reset_defaults(self):
        defaults = get_default_settings()
        defaults["appearance_mode"] = self.app.get_settings().get("appearance_mode", "Light")
        self.app.update_settings(defaults)
        self.refresh()
        self.feedback_label.configure(
            text="Restored default grading scale and pass/fail rules.",
            text_color=COLORS["success"],
        )
