"""Fixed Dark Navy sidebar component with GradeSphere brand crest and active highlighting."""

import customtkinter as ctk

from ui.theme import COLORS, FONTS, SPACING

NAV_ITEMS = [
    ("overview", "Overview"),
    ("students", "Students"),
    ("marks", "Marks Management"),
    ("analytics", "Analytics"),
    ("top_performers", "Top Performers"),
    ("reports", "Reports"),
    ("settings", "Settings"),
]


class Sidebar(ctk.CTkFrame):
    """Fixed left navigation sidebar with crisp vector icons and active state highlighting."""

    def __init__(self, master, icons, on_navigate):
        super().__init__(
            master,
            width=SPACING["sidebar_width"],
            corner_radius=0,
            fg_color=COLORS["sidebar_bg"],
        )
        self.grid_propagate(False)
        self._icons = icons
        self._on_navigate = on_navigate
        self._buttons = {}

        # Brand Header (Logo + Title + Subtitle)
        brand = ctk.CTkFrame(self, fg_color="transparent")
        brand.pack(fill="x", padx=20, pady=(24, 18))

        ctk.CTkLabel(brand, text="", image=icons["logo"]).pack(side="left", padx=(0, 12))

        brand_text = ctk.CTkFrame(brand, fg_color="transparent")
        brand_text.pack(side="left", fill="x")

        ctk.CTkLabel(
            brand_text,
            text="GradeSphere",
            font=FONTS["brand"],
            text_color="#FFFFFF",
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand_text,
            text="Smart Student Performance Analyzer",
            font=("Segoe UI", 9),
            text_color="#94A3B8",
        ).pack(anchor="w")

        ctk.CTkFrame(self, height=1, fg_color=COLORS["sidebar_divider"]).pack(
            fill="x", padx=18, pady=(0, 14)
        )

        # Navigation Section Label
        ctk.CTkLabel(
            self,
            text="ACADEMIC WORKSPACE",
            font=("Segoe UI", 9, "bold"),
            text_color="#64748B",
        ).pack(anchor="w", padx=22, pady=(0, 8))

        # Navigation Items
        for key, label in NAV_ITEMS:
            btn = ctk.CTkButton(
                self,
                text=f"   {label}",
                image=icons[f"nav_{key}"],
                compound="left",
                anchor="w",
                height=42,
                corner_radius=10,
                font=FONTS["nav"],
                fg_color="transparent",
                hover_color=COLORS["sidebar_hover"],
                text_color=COLORS["sidebar_text"],
                command=lambda page=key: self._on_navigate(page),
            )
            btn.pack(fill="x", padx=14, pady=3)
            self._buttons[key] = btn

        # Footer Version Label
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(side="bottom", fill="x", padx=20, pady=18)

        ctk.CTkFrame(footer, height=1, fg_color=COLORS["sidebar_divider"]).pack(
            fill="x", pady=(0, 12)
        )
        ctk.CTkLabel(
            footer,
            text="GradeSphere v1.0 • Local JSON",
            font=("Segoe UI", 10),
            text_color="#64748B",
        ).pack(anchor="w")

    def set_active(self, active_key):
        """Highlight the active navigation item and reset all others."""
        for key, btn in self._buttons.items():
            if key == active_key:
                btn.configure(
                    fg_color=COLORS["sidebar_active"],
                    text_color=COLORS["sidebar_text_active"],
                    image=self._icons[f"nav_{key}_active"],
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=COLORS["sidebar_text"],
                    image=self._icons[f"nav_{key}"],
                )
