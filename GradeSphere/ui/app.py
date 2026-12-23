"""Main GradeSphere application shell with fixed sidebar, top header, and page host."""

import customtkinter as ctk

from config import APP_NAME
from core.calculations import calculate_student_performance
from storage.json_storage import load_settings, load_students, save_settings, save_students
from ui.analytics import AnalyticsPage
from ui.components import NotificationBanner, SearchField
from ui.dashboard import DashboardPage
from ui.icons import load_icon_set
from ui.marks import MarksManagementPage
from ui.reports import ReportsPage
from ui.sidebar import Sidebar
from ui.students import StudentsPage
from ui.top_performers import TopPerformersPage
from ui.settings import SettingsPage
from ui.theme import COLORS, FONTS, SPACING, WINDOW_CONFIG

PAGE_METADATA = {
    "overview": (
        "Overview",
        "Real-time academic summary across enrolled students and subjects.",
        True,
    ),
    "students": (
        "Students",
        "Enroll, search, edit, and manage student profiles.",
        True,
    ),
    "marks": (
        "Marks Management",
        "Record and update subject marks (0–100) with live evaluation.",
        True,
    ),
    "analytics": (
        "Analytics",
        "Rule-based academic performance insights and Matplotlib charts.",
        False,
    ),
    "top_performers": (
        "Top Performers",
        "Academic leaderboard ranked by student average marks.",
        False,
    ),
    "reports": (
        "Reports",
        "Generate individual student and overall class PDF reports.",
        False,
    ),
    "settings": (
        "Settings",
        "Configure appearance mode, pass mark, and grading boundaries.",
        False,
    ),
}


class GradeSphereApp(ctk.CTk):
    """Main desktop shell coordinating navigation, header, theme, and live student data."""

    def __init__(self):
        super().__init__()

        self.settings = load_settings()
        ctk.set_appearance_mode(self.settings["theme"])
        ctk.set_default_color_theme("blue")

        self.title(APP_NAME)
        self._configure_window_geometry()
        self.configure(fg_color=COLORS["bg"])

        self.icons = load_icon_set()
        self.students = load_students()
        for student in self.students:
            student.update(calculate_student_performance(
                student["subjects"],
                grading_scale=self.settings["grading_scale"],
                pass_mark=self.settings["minimum_average"],
                min_subject_mark=self.settings["minimum_subject_mark"],
            ))
        self.current_page = "overview"
        self._views = {}

        # 2-column layout: Fixed Left Sidebar (col 0) + Expandable Right Workspace (col 1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(self, icons=self.icons, on_navigate=self.navigate)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        # Right workspace: Top Header + Notification Bar + Scrollable Content Host
        self.workspace = ctk.CTkFrame(self, fg_color=COLORS["bg"], corner_radius=0)
        self.workspace.grid(row=0, column=1, sticky="nsew")
        self.workspace.grid_columnconfigure(0, weight=1)
        self.workspace.grid_rowconfigure(2, weight=1)

        self._build_top_header()

        self.notification = NotificationBanner(self.workspace)

        self.content_host = ctk.CTkFrame(self.workspace, fg_color=COLORS["bg"], corner_radius=0)
        self.content_host.grid(row=2, column=0, sticky="nsew")
        self.content_host.grid_columnconfigure(0, weight=1)
        self.content_host.grid_rowconfigure(0, weight=1)

        self._build_shell_views()
        self.navigate("overview")

    def _configure_window_geometry(self):
        """Set initial 1440x900 size (clamped to screen size if smaller) and 1100x700 minsize."""
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        width = min(WINDOW_CONFIG["initial_width"], max(WINDOW_CONFIG["min_width"], screen_w - 60))
        height = min(WINDOW_CONFIG["initial_height"], max(WINDOW_CONFIG["min_height"], screen_h - 80))
        pos_x = max(0, (screen_w - width) // 2)
        pos_y = max(0, (screen_h - height) // 2)
        self.geometry(f"{width}x{height}+{pos_x}+{pos_y}")
        self.minsize(WINDOW_CONFIG["min_width"], WINDOW_CONFIG["min_height"])

    def _build_top_header(self):
        """Build the top header bar with page title, search, theme switch, and Administrator profile."""
        header = ctk.CTkFrame(
            self.workspace,
            height=SPACING["header_height"],
            fg_color=COLORS["surface"],
            corner_radius=0,
            border_width=1,
            border_color=COLORS["border"],
        )
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(0, weight=1)

        # Left: Current page title & short description
        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.grid(row=0, column=0, sticky="w", padx=SPACING["page_pad_x"], pady=12)

        self.header_title = ctk.CTkLabel(
            title_box,
            text="Overview",
            font=FONTS["header_title"],
            text_color=COLORS["text_primary"],
        )
        self.header_title.pack(anchor="w")

        self.header_subtitle = ctk.CTkLabel(
            title_box,
            text="",
            font=FONTS["header_sub"],
            text_color=COLORS["text_secondary"],
        )
        self.header_subtitle.pack(anchor="w")

        # Right controls: Search + Theme Switch + Administrator Profile
        right_box = ctk.CTkFrame(header, fg_color="transparent")
        right_box.grid(row=0, column=1, sticky="e", padx=SPACING["page_pad_x"], pady=14)

        self.header_search = SearchField(
            right_box,
            icon=self.icons["search"],
            placeholder="Search students...",
            on_change=self._handle_header_search,
            width=240,
        )
        self.header_search.pack(side="left", padx=(0, 16))

        self.theme_switch = ctk.CTkSwitch(
            right_box,
            text="Dark",
            font=FONTS["small_bold"],
            text_color=COLORS["text_secondary"],
            progress_color=COLORS["primary"],
            width=70,
            command=self._toggle_theme,
        )
        if self.settings["theme"] == "Dark":
            self.theme_switch.select()
        self.theme_switch.pack(side="left", padx=(0, 16))

        # User profile chip labelled Administrator
        profile = ctk.CTkFrame(
            right_box,
            fg_color=COLORS["surface_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=10,
        )
        profile.pack(side="left")

        ctk.CTkLabel(
            profile,
            text="AD",
            font=FONTS["small_bold"],
            fg_color=COLORS["primary"],
            text_color="#FFFFFF",
            corner_radius=14,
            width=28,
            height=28,
        ).pack(side="left", padx=(8, 8), pady=5)

        ctk.CTkLabel(
            profile,
            text="Administrator",
            font=FONTS["small_bold"],
            text_color=COLORS["text_primary"],
        ).pack(side="left", padx=(0, 12), pady=5)

    def is_dark_mode(self):
        return ctk.get_appearance_mode().lower() == "dark"

    def save_students_data(self):
        """Persist student records to data/students.json atomically."""
        save_students(self.students)

    def save_academic_settings(self, settings):
        """Apply a validated policy, recalculate current records, and persist it."""
        recalculated = []
        for student in self.students:
            result = calculate_student_performance(
                student["subjects"],
                grading_scale=settings["grading_scale"],
                pass_mark=settings["minimum_average"],
                min_subject_mark=settings["minimum_subject_mark"],
            )
            recalculated.append({**student, **result})
        previous_settings = self.settings
        save_settings(settings)
        try:
            save_students(recalculated)
        except OSError:
            try:
                save_settings(previous_settings)
            except OSError:
                pass
            raise
        self.settings = settings
        self.students = recalculated
        for key, view in self._views.items():
            if key != "settings" and hasattr(view, "refresh"):
                view.refresh()

    def notify(self, message, variant="info"):
        """Show a dismissible notification banner below the top header."""
        self.notification.show(message, variant=variant)

    def open_add_student_form(self):
        """Navigate to Students page and open the Add Student form dialog."""
        self.navigate("students")
        self._views["students"].open_add_dialog()

    def _toggle_theme(self):
        mode = "Dark" if self.theme_switch.get() == 1 else "Light"
        ctk.set_appearance_mode(mode)
        self.settings["theme"] = mode
        try:
            save_settings(self.settings)
        except OSError as exc:
            self.notify(f"Theme changed for this session but could not be saved: {exc}", variant="warning")
        active = self._views.get(self.current_page)
        if active is not None and hasattr(active, "refresh"):
            active.refresh()

    def _handle_header_search(self, query):
        """Forward header search text to the active view if it supports search."""
        active_view = self._views.get(self.current_page)
        if active_view is not None and hasattr(active_view, "on_search"):
            active_view.on_search(query)

    def _build_shell_views(self):
        """Mount Overview, Students, Marks Management, Analytics, and Reports pages."""
        self._views["overview"] = DashboardPage(self.content_host, app=self)
        self._views["students"] = StudentsPage(self.content_host, app=self)
        self._views["marks"] = MarksManagementPage(self.content_host, app=self)
        self._views["analytics"] = AnalyticsPage(self.content_host, app=self)
        self._views["reports"] = ReportsPage(self.content_host, app=self)
        self._views["top_performers"] = TopPerformersPage(self.content_host, app=self)
        self._views["settings"] = SettingsPage(self.content_host, app=self)

        missing_views = set(PAGE_METADATA) - set(self._views)
        if missing_views:
            missing_pages = ", ".join(sorted(missing_views))
            raise RuntimeError(f"Pages have no registered view: {missing_pages}")

    def navigate(self, page_key):
        """Switch active page cleanly using grid_forget() + grid()."""
        if page_key not in self._views:
            raise ValueError(f"Unknown page: {page_key}")

        self.current_page = page_key
        title, description, show_search = PAGE_METADATA[page_key]
        self.header_title.configure(text=title)
        self.header_subtitle.configure(text=description)

        if show_search:
            if not self.header_search.winfo_ismapped():
                self.header_search.pack(side="left", padx=(0, 16), before=self.theme_switch)
        else:
            self.header_search.pack_forget()

        self.sidebar.set_active(page_key)

        for key, view in self._views.items():
            if key != page_key:
                view.grid_forget()

        active = self._views[page_key]
        active.grid(row=0, column=0, sticky="nsew")
        if hasattr(active, "refresh"):
            active.refresh()
