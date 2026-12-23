"""Main CustomTkinter application window with Navy Blue sidebar and 7-page navigation."""

import customtkinter as ctk

from config import APP_NAME
from core.calculator import generate_class_summary
from core.storage import (
    append_activity,
    get_sample_students,
    load_activity_log,
    load_settings,
    load_students,
    save_settings,
    save_students,
)
from ui.analytics_view import AnalyticsView
from ui.dashboard_view import DashboardView
from ui.icons import get_sidebar_icons
from ui.marks_entry_view import MarksEntryView
from ui.reports_view import ReportsView
from ui.settings_view import SettingsView
from ui.students_view import StudentsView
from ui.theme import COLORS, FONTS
from ui.top_performers_view import TopPerformersView


NAV_ITEMS = [
    ("dashboard", "Dashboard"),
    ("students", "Students"),
    ("marks_entry", "Marks Entry"),
    ("analytics", "Analytics"),
    ("top_performers", "Top Performers"),
    ("reports", "Reports"),
    ("settings", "Settings"),
]


class GradeSphereApp(ctk.CTk):
    """Root desktop window coordinating real student data and 7 academic views."""

    def __init__(self):
        super().__init__()

        self._settings = load_settings()
        self._students = load_students()
        self._current_page = "dashboard"
        self._nav_buttons = {}
        self._views = {}
        self._icons = get_sidebar_icons(color="#E2E8F0", size=17)

        ctk.set_appearance_mode(self._settings.get("appearance_mode", "Light"))
        ctk.set_default_color_theme("blue")

        self.title(APP_NAME)
        self.geometry("1280x780")
        self.minsize(960, 640)
        self.configure(fg_color=COLORS["app_bg"])

        # Responsive 2-column layout: fixed Navy sidebar + expandable main content area
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_content_area()
        self.navigate("dashboard")

    # ------------------------------------------------------------------
    # Shared Data & Controller Methods (Connected to core/ modules)
    # ------------------------------------------------------------------

    def get_students(self):
        return self._students

    def get_settings(self):
        return self._settings

    def is_dark_mode(self):
        return self._settings.get("appearance_mode", "Light") == "Dark"

    def get_class_summary(self):
        return generate_class_summary(
            self._students,
            grading_scale=self._settings["grading_scale"],
            pass_mark=self._settings["pass_mark"],
            weak_threshold=self._settings["weak_subject_threshold"],
            top_n=3,
        )

    def get_activity_log(self, limit=10):
        return load_activity_log(limit=limit)

    def save_and_log(self, message, category="Info"):
        save_students(self._students)
        append_activity(message, category=category)

    def log_activity(self, message, category="Info"):
        append_activity(message, category=category)

    def update_settings(self, new_settings):
        self._settings = new_settings
        save_settings(self._settings)
        append_activity("Updated grading rules and settings", category="Settings")

    def set_appearance_mode(self, mode):
        clean_mode = "Dark" if str(mode).lower() == "dark" else "Light"
        self._settings["appearance_mode"] = clean_mode
        save_settings(self._settings)
        ctk.set_appearance_mode(clean_mode)
        if hasattr(self, "theme_switch"):
            if clean_mode == "Dark":
                self.theme_switch.select()
            else:
                self.theme_switch.deselect()
        # Refresh active view so embedded Matplotlib charts adopt Light/Dark colors
        self._views[self._current_page].refresh()

    def load_sample_dataset(self):
        self._students = get_sample_students()
        save_students(self._students)
        append_activity("Loaded sample dataset (6 students)", category="Student")
        self._views[self._current_page].refresh()

    def clear_all_students(self):
        self._students = []
        save_students(self._students)
        append_activity("Cleared all student records", category="Student")
        self._views[self._current_page].refresh()

    # ------------------------------------------------------------------
    # Layout Construction & Navigation
    # ------------------------------------------------------------------

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(
            self,
            width=232,
            corner_radius=0,
            fg_color=COLORS["sidebar_bg"],
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        # Brand Header
        brand_box = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand_box.pack(fill="x", padx=20, pady=(24, 18))

        ctk.CTkLabel(
            brand_box,
            text="  GradeSphere",
            image=self._icons["brand"],
            compound="left",
            font=FONTS["brand"],
            text_color="#FFFFFF",
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand_box,
            text="Smart Performance Analyzer",
            font=FONTS["small"],
            text_color="#94A3B8",
        ).pack(anchor="w", pady=(4, 0))

        ctk.CTkFrame(sidebar, height=1, fg_color="#1E293B").pack(fill="x", padx=16, pady=(0, 14))

        # Navigation Buttons (pixel-aligned crisp Pillow icons)
        for page_key, label in NAV_ITEMS:
            btn = ctk.CTkButton(
                sidebar,
                text=f"  {label}",
                image=self._icons[page_key],
                compound="left",
                anchor="w",
                height=42,
                corner_radius=10,
                font=FONTS["nav"],
                fg_color="transparent",
                hover_color=COLORS["sidebar_hover"],
                text_color=COLORS["sidebar_text"],
                command=lambda key=page_key: self.navigate(key),
            )
            btn.pack(fill="x", padx=14, pady=3)
            self._nav_buttons[page_key] = btn

        # Footer Dark Mode Toggle
        footer = ctk.CTkFrame(sidebar, fg_color="transparent")
        footer.pack(side="bottom", fill="x", padx=18, pady=20)

        ctk.CTkFrame(footer, height=1, fg_color="#1E293B").pack(fill="x", pady=(0, 14))

        self.theme_switch = ctk.CTkSwitch(
            footer,
            text="Dark Mode",
            font=FONTS["small_bold"],
            text_color="#CBD5E1",
            progress_color=COLORS["accent_purple"],
            command=self._toggle_dark_mode,
        )
        if self.is_dark_mode():
            self.theme_switch.select()
        self.theme_switch.pack(anchor="w")

    def _toggle_dark_mode(self):
        new_mode = "Dark" if self.theme_switch.get() == 1 else "Light"
        self.set_appearance_mode(new_mode)

    def _build_content_area(self):
        self.content_container = ctk.CTkFrame(self, fg_color=COLORS["app_bg"], corner_radius=0)
        self.content_container.grid(row=0, column=1, sticky="nsew")
        self.content_container.grid_rowconfigure(0, weight=1)
        self.content_container.grid_columnconfigure(0, weight=1)

        view_classes = {
            "dashboard": DashboardView,
            "students": StudentsView,
            "marks_entry": MarksEntryView,
            "analytics": AnalyticsView,
            "top_performers": TopPerformersView,
            "reports": ReportsView,
            "settings": SettingsView,
        }
        for key, view_cls in view_classes.items():
            view = view_cls(self.content_container, app=self)
            self._views[key] = view

    def navigate(self, page_key):
        """Switch to the selected page cleanly (grid_forget inactive CTkScrollableFrames)."""
        if page_key not in self._views:
            raise ValueError(f"Unknown page key: {page_key}")

        self._current_page = page_key
        for key, btn in self._nav_buttons.items():
            if key == page_key:
                btn.configure(
                    fg_color=COLORS["sidebar_active"],
                    text_color=COLORS["sidebar_text_active"],
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=COLORS["sidebar_text"],
                )

        # Hide all inactive scrollable views so only the active page is displayed
        for key, view in self._views.items():
            if key != page_key:
                view.grid_forget()

        active_view = self._views[page_key]
        active_view.grid(row=0, column=0, sticky="nsew")
        active_view.refresh()

    def open_marks_for_student(self, student_id):
        """Navigate directly to Marks Entry with a specific student pre-selected."""
        marks_view = self._views["marks_entry"]
        for student in self._students:
            if student.get("student_id") == student_id:
                marks_view.selected_student_var.set(f"{student['student_id']} — {student['name']}")
                break
        self.navigate("marks_entry")
