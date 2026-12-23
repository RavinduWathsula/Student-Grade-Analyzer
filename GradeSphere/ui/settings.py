"""Application preferences, grading policy, and local data management."""

import json
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from config import APP_NAME, APP_VERSION, DEFAULT_SETTINGS, STUDENTS_FILE
from core.calculations import calculate_student_performance
from core.validators import validate_mark, validate_subjects_dict
from storage.json_storage import save_students
from ui.components import PrimaryButton, SecondaryButton, SectionCard
from ui.theme import COLORS, FONTS, SPACING


class SettingsPage(ctk.CTkScrollableFrame):
    """Settings page for appearance, academic rules, backups, and app details."""

    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS["bg"], corner_radius=0)
        self.app = app
        self.refresh()

    def refresh(self):
        for child in self.winfo_children():
            child.destroy()
        pad_x = SPACING["page_pad_x"]
        ctk.CTkLabel(
            self, text="Settings", font=FONTS["header_title"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=pad_x, pady=(SPACING["page_pad_y"], 4))
        ctk.CTkLabel(
            self, text="Manage appearance, grading rules, and local student data.",
            font=FONTS["body"], text_color=COLORS["text_secondary"],
        ).pack(anchor="w", padx=pad_x, pady=(0, 16))

        appearance = SectionCard(self, "Application Theme", "Choose the interface appearance")
        appearance.pack(fill="x", padx=pad_x, pady=(0, 12))
        self.theme_var = ctk.StringVar(value=self.app.settings["theme"])
        ctk.CTkSegmentedButton(
            appearance.body, values=["Light", "Dark"], variable=self.theme_var,
            command=self._save_theme,
        ).pack(anchor="w", pady=8)

        policy = SectionCard(self, "Grading Configuration", "Each boundary is the minimum mark for that grade")
        policy.pack(fill="x", padx=pad_x, pady=(0, 12))
        self.grade_entries = {}
        scale = self.app.settings["grading_scale"]
        for grade in ("A", "B", "C", "D"):
            row = ctk.CTkFrame(policy.body, fg_color="transparent")
            row.pack(fill="x", pady=4)
            ctk.CTkLabel(row, text=f"Grade {grade} minimum", width=180, anchor="w", font=FONTS["body"], text_color=COLORS["text_primary"]).pack(side="left")
            entry = ctk.CTkEntry(row, width=120, placeholder_text="0–100")
            entry.insert(0, str(scale.get(grade, DEFAULT_SETTINGS["grading_scale"][grade])))
            entry.pack(side="left")
            ctk.CTkLabel(row, text="marks", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(side="left", padx=8)
            self.grade_entries[grade] = entry
        ctk.CTkLabel(policy.body, text="Grade F starts at 0. Higher grades use descending minimum boundaries, so every mark maps to exactly one grade.", wraplength=820, justify="left", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(8, 10))

        pass_frame = ctk.CTkFrame(policy.body, fg_color="transparent")
        pass_frame.pack(fill="x", pady=4)
        self.average_entry = self._number_setting(pass_frame, "Minimum average", self.app.settings["minimum_average"])
        subject_frame = ctk.CTkFrame(policy.body, fg_color="transparent")
        subject_frame.pack(fill="x", pady=4)
        self.subject_entry = self._number_setting(subject_frame, "Minimum subject mark", self.app.settings["minimum_subject_mark"])
        ctk.CTkLabel(policy.body, text="A student passes only when their average meets the first threshold and every subject meets the second threshold.", wraplength=820, justify="left", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(8, 10))
        self.policy_error = ctk.CTkLabel(policy.body, text="", font=FONTS["small_bold"], text_color=COLORS["danger"])
        self.policy_error.pack(anchor="w", pady=(0, 6))
        PrimaryButton(policy.body, text="Save Academic Rules", command=self._save_policy, width=190).pack(anchor="w", pady=(0, 8))

        data_card = SectionCard(self, "Data Management", "Student records are stored locally as JSON")
        data_card.pack(fill="x", padx=pad_x, pady=(0, 12))
        ctk.CTkLabel(data_card.body, text=f"Storage location: {STUDENTS_FILE}", wraplength=850, justify="left", font=FONTS["small"], text_color=COLORS["text_primary"]).pack(anchor="w", pady=(4, 12))
        data_actions = ctk.CTkFrame(data_card.body, fg_color="transparent")
        data_actions.pack(anchor="w", pady=(0, 8))
        SecondaryButton(data_actions, text="Create Backup", command=self._create_backup, width=150).pack(side="left", padx=(0, 8))
        SecondaryButton(data_actions, text="Restore Backup", command=self._restore_backup, width=150).pack(side="left")

        about = SectionCard(self, "About", "")
        about.pack(fill="x", padx=pad_x, pady=(0, 24))
        for line in (
            f"{APP_NAME} · Version {APP_VERSION}",
            "Built with Python, CustomTkinter, Matplotlib, and ReportLab.",
            "A local desktop tool for managing student marks and reviewing academic performance.",
        ):
            ctk.CTkLabel(about.body, text=line, wraplength=850, justify="left", font=FONTS["body"], text_color=COLORS["text_primary"]).pack(anchor="w", pady=3)

    def _number_setting(self, parent, label, value):
        ctk.CTkLabel(parent, text=label, width=180, anchor="w", font=FONTS["body"], text_color=COLORS["text_primary"]).pack(side="left")
        entry = ctk.CTkEntry(parent, width=120, placeholder_text="0–100")
        entry.insert(0, str(value))
        entry.pack(side="left")
        ctk.CTkLabel(parent, text="marks", font=FONTS["small"], text_color=COLORS["text_secondary"]).pack(side="left", padx=8)
        return entry

    def _save_theme(self, mode):
        settings = dict(self.app.settings)
        settings["theme"] = mode
        try:
            from storage.json_storage import save_settings
            save_settings(settings)
        except OSError as exc:
            self.app.notify(f"Could not save theme preference: {exc}", variant="danger")
            return
        self.app.settings = settings
        ctk.set_appearance_mode(mode)
        self.app.theme_switch.select() if mode == "Dark" else self.app.theme_switch.deselect()
        self.app.notify(f"{mode} mode enabled.", variant="success")
        self.refresh()

    def _save_policy(self):
        try:
            scale = {grade: validate_mark(float(self.grade_entries[grade].get().strip())) for grade in ("A", "B", "C", "D")}
            scale["F"] = 0.0
            if not (100 >= scale["A"] > scale["B"] > scale["C"] > scale["D"] > scale["F"]):
                raise ValueError("Enter descending boundaries: A > B > C > D > F (0). Each must be between 0 and 100.")
            minimum_average = validate_mark(float(self.average_entry.get().strip()))
            minimum_subject = validate_mark(float(self.subject_entry.get().strip()))
            settings = dict(self.app.settings)
            settings.update({"grading_scale": scale, "minimum_average": minimum_average, "minimum_subject_mark": minimum_subject})
            self.app.save_academic_settings(settings)
        except ValueError as exc:
            self.policy_error.configure(text=str(exc) or "Enter valid numbers between 0 and 100.")
            return
        except OSError as exc:
            self.policy_error.configure(text=f"Could not save settings: {exc}")
            return
        self.policy_error.configure(text="")
        self.app.notify("Academic rules saved and current records recalculated.", variant="success")
        self.refresh()

    def _create_backup(self):
        target = filedialog.asksaveasfilename(
            title="Create Student Data Backup", defaultextension=".json",
            initialfile="gradesphere_students_backup.json",
            filetypes=[("JSON files", "*.json")],
        )
        if not target:
            return
        try:
            save_students(self.app.students, target)
        except (OSError, ValueError) as exc:
            self.app.notify(f"Backup failed: {exc}", variant="danger")
            return
        self.app.notify(f"Backup created: {target}", variant="success")

    def _restore_backup(self):
        source = filedialog.askopenfilename(
            title="Select Student Data Backup", filetypes=[("JSON files", "*.json")]
        )
        if not source:
            return
        if not messagebox.askyesno("Restore Backup", "Restore this backup? Current student records will be replaced.", parent=self):
            return
        try:
            raw = json.loads(Path(source).read_text(encoding="utf-8"))
            if not isinstance(raw, list):
                raise ValueError("Backup must contain a JSON list of student records.")
            restored = []
            seen = set()
            for record in raw:
                if not isinstance(record, dict) or not all(isinstance(record.get(k), str) and record[k].strip() for k in ("student_id", "student_name")):
                    raise ValueError("Backup has a record with a missing student ID or name.")
                key = record["student_id"].strip().lower()
                if key in seen:
                    raise ValueError(f"Backup contains duplicate student ID: {record['student_id']}.")
                seen.add(key)
                subjects = validate_subjects_dict(record.get("subjects"))
                metrics = calculate_student_performance(
                    subjects, grading_scale=self.app.settings["grading_scale"],
                    pass_mark=self.app.settings["minimum_average"],
                    min_subject_mark=self.app.settings["minimum_subject_mark"],
                )
                restored.append({"student_id": record["student_id"].strip(), "student_name": record["student_name"].strip(), **metrics})
        except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
            self.app.notify(f"Restore failed: invalid backup. {exc}", variant="danger")
            return
        try:
            save_students(restored)
        except OSError as exc:
            self.app.notify(f"Restore failed: could not save student data. {exc}", variant="danger")
            return
        self.app.students = restored
        self.app.notify(f"Restored {len(restored)} student record(s) from backup.", variant="success")
        for view in self.app._views.values():
            if hasattr(view, "refresh"):
                view.refresh()
