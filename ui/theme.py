"""Shared design tokens and reusable card/chart widgets for GradeSphere UI.

Design system:
- Professional Light Theme (default) with optional Dark Mode
- Navy Blue sidebar (#0F172A)
- Blue (#2563EB) and Purple (#7C3AED) academic accents
- Rounded white statistic and content cards
- Clean Segoe UI typography and consistent spacing
"""

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Dual-mode (Light, Dark) color tuples supported natively by CustomTkinter
COLORS = {
    "app_bg": ("#F4F6FB", "#0B1120"),
    "card_bg": ("#FFFFFF", "#1E293B"),
    "card_border": ("#E2E8F0", "#334155"),
    "subtle_bg": ("#F8FAFC", "#0F172A"),
    "sidebar_bg": ("#0F172A", "#090E1A"),
    "sidebar_hover": ("#1E293B", "#1E293B"),
    "sidebar_active": ("#2563EB", "#4F46E5"),
    "sidebar_text": ("#CBD5E1", "#CBD5E1"),
    "sidebar_text_active": ("#FFFFFF", "#FFFFFF"),
    "text_primary": ("#0F172A", "#F8FAFC"),
    "text_secondary": ("#475569", "#94A3B8"),
    "text_muted": ("#64748B", "#64748B"),
    "accent_blue": ("#2563EB", "#3B82F6"),
    "accent_blue_hover": ("#1D4ED8", "#2563EB"),
    "accent_purple": ("#7C3AED", "#8B5CF6"),
    "accent_purple_hover": ("#6D28D9", "#7C3AED"),
    "accent_indigo": ("#4F46E5", "#6366F1"),
    "success": ("#059669", "#10B981"),
    "success_soft": ("#DCFCE7", "#064E3B"),
    "danger": ("#DC2626", "#F87171"),
    "danger_soft": ("#FEE2E2", "#7F1D1D"),
    "warning": ("#D97706", "#F59E0B"),
    "warning_soft": ("#FEF3C7", "#78350F"),
    "table_header": ("#EEF2FF", "#1E293B"),
    "table_row_alt": ("#F8FAFC", "#162033"),
}

FONTS = {
    "brand": ("Segoe UI", 20, "bold"),
    "page_title": ("Segoe UI", 24, "bold"),
    "page_subtitle": ("Segoe UI", 13),
    "section_title": ("Segoe UI", 15, "bold"),
    "card_label": ("Segoe UI", 12, "bold"),
    "stat_value": ("Segoe UI", 26, "bold"),
    "body": ("Segoe UI", 13),
    "body_bold": ("Segoe UI", 13, "bold"),
    "small": ("Segoe UI", 11),
    "small_bold": ("Segoe UI", 11, "bold"),
    "nav": ("Segoe UI", 13, "bold"),
}


def create_page_header(parent, title, subtitle, action_text=None, action_command=None):
    """Render a consistent top header bar for any page."""
    header = ctk.CTkFrame(parent, fg_color="transparent")
    header.pack(fill="x", padx=24, pady=(20, 14))
    header.grid_columnconfigure(0, weight=1)

    text_box = ctk.CTkFrame(header, fg_color="transparent")
    text_box.grid(row=0, column=0, sticky="w")

    ctk.CTkLabel(
        text_box,
        text=title,
        font=FONTS["page_title"],
        text_color=COLORS["text_primary"],
    ).pack(anchor="w")

    ctk.CTkLabel(
        text_box,
        text=subtitle,
        font=FONTS["page_subtitle"],
        text_color=COLORS["text_secondary"],
    ).pack(anchor="w", pady=(2, 0))

    if action_text and action_command:
        ctk.CTkButton(
            header,
            text=action_text,
            command=action_command,
            font=FONTS["body_bold"],
            fg_color=COLORS["accent_blue"],
            hover_color=COLORS["accent_blue_hover"],
            corner_radius=10,
            height=38,
            width=150,
        ).grid(row=0, column=1, sticky="e")

    return header


def create_stat_card(parent, icon_text, title, value, subtitle, accent_color):
    """Create a rounded KPI statistic card with an accent indicator bar."""
    card = ctk.CTkFrame(
        parent,
        fg_color=COLORS["card_bg"],
        border_width=1,
        border_color=COLORS["card_border"],
        corner_radius=14,
    )

    # Top colored accent strip
    strip = ctk.CTkFrame(card, fg_color=accent_color, height=4, corner_radius=4)
    strip.pack(fill="x", padx=14, pady=(12, 8))

    top_row = ctk.CTkFrame(card, fg_color="transparent")
    top_row.pack(fill="x", padx=16)

    ctk.CTkLabel(
        top_row,
        text=title,
        font=FONTS["card_label"],
        text_color=COLORS["text_secondary"],
    ).pack(side="left")

    badge = ctk.CTkLabel(
        top_row,
        text=icon_text,
        font=("Segoe UI", 14, "bold"),
        text_color=accent_color,
    )
    badge.pack(side="right")

    ctk.CTkLabel(
        card,
        text=value,
        font=FONTS["stat_value"],
        text_color=COLORS["text_primary"],
    ).pack(anchor="w", padx=16, pady=(6, 2))

    ctk.CTkLabel(
        card,
        text=subtitle,
        font=FONTS["small"],
        text_color=COLORS["text_muted"],
    ).pack(anchor="w", padx=16, pady=(0, 14))

    return card


def create_section_card(parent, title, subtitle=None):
    """Create a rounded white/dark content container with a header."""
    card = ctk.CTkFrame(
        parent,
        fg_color=COLORS["card_bg"],
        border_width=1,
        border_color=COLORS["card_border"],
        corner_radius=14,
    )

    header = ctk.CTkFrame(card, fg_color="transparent")
    header.pack(fill="x", padx=18, pady=(16, 8))

    ctk.CTkLabel(
        header,
        text=title,
        font=FONTS["section_title"],
        text_color=COLORS["text_primary"],
    ).pack(anchor="w")

    if subtitle:
        ctk.CTkLabel(
            header,
            text=subtitle,
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", pady=(2, 0))

    body = ctk.CTkFrame(card, fg_color="transparent")
    body.pack(fill="both", expand=True, padx=16, pady=(4, 16))
    return card, body


def embed_matplotlib_figure(parent, figure):
    """Embed a Matplotlib Figure cleanly inside a CustomTkinter container."""
    canvas = FigureCanvasTkAgg(figure, master=parent)
    canvas.draw()
    widget = canvas.get_tk_widget()
    widget.pack(fill="both", expand=True)
    return canvas
