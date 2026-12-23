"""Reusable GradeSphere UI components built on CustomTkinter.

Provides consistent, beginner-friendly building blocks:
- Buttons (PrimaryButton, SecondaryButton, DangerButton)
- StatusBadge
- StatCard
- SectionCard
- SearchField
- LabeledEntry (Input form field)
- DataTable (fixed-minsize aligned table)
- EmptyState
- NotificationBanner
- ConfirmDialog
"""

import customtkinter as ctk

from ui.theme import COLORS, FONTS, SPACING


# ------------------------------------------------------------------
# 1. Buttons
# ------------------------------------------------------------------


class PrimaryButton(ctk.CTkButton):
    """Primary violet action button."""

    def __init__(self, master, text, command=None, width=136, height=38, **kwargs):
        super().__init__(
            master,
            text=text,
            command=command,
            width=width,
            height=height,
            corner_radius=SPACING["control_radius"],
            font=FONTS["body_bold"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color="#FFFFFF",
            **kwargs,
        )


class SecondaryButton(ctk.CTkButton):
    """Secondary outlined/soft button."""

    def __init__(self, master, text, command=None, width=124, height=38, **kwargs):
        super().__init__(
            master,
            text=text,
            command=command,
            width=width,
            height=height,
            corner_radius=SPACING["control_radius"],
            font=FONTS["body_bold"],
            fg_color=COLORS["surface_alt"],
            hover_color=COLORS["table_header"],
            border_width=1,
            border_color=COLORS["border"],
            text_color=COLORS["text_primary"],
            **kwargs,
        )


class DangerButton(ctk.CTkButton):
    """Destructive action button."""

    def __init__(self, master, text, command=None, width=116, height=38, **kwargs):
        super().__init__(
            master,
            text=text,
            command=command,
            width=width,
            height=height,
            corner_radius=SPACING["control_radius"],
            font=FONTS["body_bold"],
            fg_color=COLORS["danger"],
            hover_color="#B93838",
            text_color="#FFFFFF",
            **kwargs,
        )


# ------------------------------------------------------------------
# 2. Status Badges
# ------------------------------------------------------------------


class StatusBadge(ctk.CTkLabel):
    """Semantic pill badge (success, warning, danger, primary, secondary, neutral)."""

    VARIANTS = {
        "success": (COLORS["success_soft"], COLORS["success"]),
        "warning": (COLORS["warning_soft"], COLORS["warning"]),
        "danger": (COLORS["danger_soft"], COLORS["danger"]),
        "primary": (COLORS["primary_soft"], COLORS["primary"]),
        "secondary": (COLORS["secondary_soft"], COLORS["secondary"]),
        "neutral": (COLORS["surface_alt"], COLORS["text_secondary"]),
    }

    def __init__(self, master, text, variant="neutral", **kwargs):
        bg, fg = self.VARIANTS.get(variant, self.VARIANTS["neutral"])
        super().__init__(
            master,
            text=text,
            font=FONTS["small_bold"],
            fg_color=bg,
            text_color=fg,
            corner_radius=8,
            padx=10,
            pady=3,
            **kwargs,
        )


# ------------------------------------------------------------------
# 3. Cards (Statistic Card & Content Section Card)
# ------------------------------------------------------------------


class StatCard(ctk.CTkFrame):
    """Rounded KPI statistic card with accent bar, badge, value, and optional progress bar."""

    def __init__(
        self,
        master,
        title,
        value,
        subtitle="",
        badge_text=None,
        badge_variant="primary",
        accent_color=None,
        progress=None,
    ):
        super().__init__(
            master,
            fg_color=COLORS["surface"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=SPACING["card_radius"],
        )
        accent = accent_color or COLORS["primary"]

        ctk.CTkFrame(self, fg_color=accent, height=4, corner_radius=4).pack(
            fill="x", padx=16, pady=(12, 8)
        )

        top_row = ctk.CTkFrame(self, fg_color="transparent")
        top_row.pack(fill="x", padx=16)

        ctk.CTkLabel(
            top_row,
            text=title,
            font=FONTS["card_title"],
            text_color=COLORS["text_secondary"],
        ).pack(side="left")

        if badge_text:
            StatusBadge(top_row, text=badge_text, variant=badge_variant).pack(side="right")

        ctk.CTkLabel(
            self,
            text=str(value),
            font=FONTS["stat_value"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=16, pady=(8, 4))

        if progress is not None:
            bar = ctk.CTkProgressBar(
                self,
                height=6,
                corner_radius=4,
                fg_color=COLORS["border"],
                progress_color=accent,
            )
            bar.set(max(0.0, min(1.0, float(progress))))
            bar.pack(fill="x", padx=16, pady=(2, 6))

        if subtitle:
            ctk.CTkLabel(
                self,
                text=subtitle,
                font=FONTS["small"],
                text_color=COLORS["text_secondary"],
            ).pack(anchor="w", padx=16, pady=(0, 14))


class SectionCard(ctk.CTkFrame):
    """Reusable rounded surface container with title, subtitle, and inner body frame."""

    def __init__(self, master, title, subtitle=None):
        super().__init__(
            master,
            fg_color=COLORS["surface"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=SPACING["card_radius"],
        )

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(18, 8))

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

        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=20, pady=(6, 18))


# ------------------------------------------------------------------
# 4. Search Field & Input Form Field
# ------------------------------------------------------------------


class SearchField(ctk.CTkFrame):
    """Clean search input with embedded vector search icon and live callback."""

    def __init__(self, master, icon=None, placeholder="Search...", on_change=None, width=260):
        super().__init__(
            master,
            fg_color=COLORS["surface_alt"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=SPACING["control_radius"],
            height=38,
        )
        self.pack_propagate(False)
        self.configure(width=width)
        self._on_change = on_change

        if icon is not None:
            ctk.CTkLabel(self, text="", image=icon, width=22).pack(side="left", padx=(10, 4))

        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            border_width=0,
            fg_color="transparent",
            text_color=COLORS["text_primary"],
            font=FONTS["body"],
        )
        self.entry.pack(side="left", fill="both", expand=True, padx=(2, 8))
        if on_change:
            self.entry.bind("<KeyRelease>", lambda _e: on_change(self.get()))

    def get(self):
        return self.entry.get()

    def clear(self):
        self.entry.delete(0, "end")
        if self._on_change:
            self._on_change("")


class LabeledEntry(ctk.CTkFrame):
    """Reusable vertical label + entry form input with optional validation hint."""

    def __init__(self, master, label, placeholder="", width=220):
        super().__init__(master, fg_color="transparent")
        ctk.CTkLabel(
            self,
            text=label,
            font=FONTS["small_bold"],
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", pady=(0, 4))

        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            width=width,
            height=38,
            corner_radius=SPACING["control_radius"],
            fg_color=COLORS["surface_alt"],
            border_color=COLORS["border"],
            text_color=COLORS["text_primary"],
            font=FONTS["body"],
        )
        self.entry.pack(fill="x")

    def get(self):
        return self.entry.get()

    def set(self, value):
        self.entry.delete(0, "end")
        self.entry.insert(0, str(value))


# ------------------------------------------------------------------
# 5. Aligned Data Table
# ------------------------------------------------------------------


class DataTable(ctk.CTkFrame):
    """Reusable aligned table using shared column weights and minimum widths."""

    def __init__(self, master, columns):
        """
        Args:
            columns (list[tuple]): List of (header_text, weight, minsize, anchor).
        """
        super().__init__(master, fg_color="transparent")
        self.columns = columns

        header = ctk.CTkFrame(self, fg_color=COLORS["table_header"], corner_radius=9)
        header.pack(fill="x", pady=(0, 6))
        for idx, (label, weight, minsize, anchor) in enumerate(columns):
            header.grid_columnconfigure(idx, weight=weight, minsize=minsize)
            sticky = "w" if anchor == "w" else "e" if anchor == "e" else ""
            ctk.CTkLabel(
                header,
                text=label.upper(),
                font=FONTS["table_head"],
                text_color=COLORS["text_secondary"],
            ).grid(row=0, column=idx, sticky=sticky, padx=12, pady=9)

        self.rows_container = ctk.CTkFrame(self, fg_color="transparent")
        self.rows_container.pack(fill="both", expand=True)

    def set_rows(self, rows_data, empty_message="No records to display."):
        for child in self.rows_container.winfo_children():
            child.destroy()

        if not rows_data:
            ctk.CTkLabel(
                self.rows_container,
                text=empty_message,
                font=FONTS["body"],
                text_color=COLORS["text_secondary"],
            ).pack(pady=18)
            return

        for row_idx, values in enumerate(rows_data):
            bg = COLORS["surface_alt"] if row_idx % 2 == 1 else COLORS["surface"]
            row_frame = ctk.CTkFrame(
                self.rows_container,
                fg_color=bg,
                border_width=1,
                border_color=COLORS["border"],
                corner_radius=9,
            )
            row_frame.pack(fill="x", pady=3)

            for col_idx, (_label, weight, minsize, anchor) in enumerate(self.columns):
                row_frame.grid_columnconfigure(col_idx, weight=weight, minsize=minsize)
                sticky = "w" if anchor == "w" else "e" if anchor == "e" else ""
                val = values[col_idx] if col_idx < len(values) else ""
                ctk.CTkLabel(
                    row_frame,
                    text=str(val),
                    font=FONTS["body"],
                    text_color=COLORS["text_primary"],
                ).grid(row=0, column=col_idx, sticky=sticky, padx=12, pady=9)


# ------------------------------------------------------------------
# 6. Empty State, Notification Banner & Dialog Window
# ------------------------------------------------------------------


class EmptyState(ctk.CTkFrame):
    """Clean empty-state panel with icon, message, and optional call-to-action button."""

    def __init__(self, master, title, description, icon=None, action_text=None, action_command=None):
        super().__init__(
            master,
            fg_color=COLORS["surface"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=SPACING["card_radius"],
        )

        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(expand=True, pady=40, padx=24)

        if icon is not None:
            ctk.CTkLabel(inner, text="", image=icon).pack(pady=(0, 10))

        ctk.CTkLabel(
            inner,
            text=title,
            font=FONTS["section_title"],
            text_color=COLORS["text_primary"],
        ).pack()

        ctk.CTkLabel(
            inner,
            text=description,
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
            wraplength=460,
            justify="center",
        ).pack(pady=(6, 16))

        if action_text and action_command:
            PrimaryButton(inner, text=action_text, command=action_command).pack()


class NotificationBanner(ctk.CTkFrame):
    """Inline dismissible notification banner (info, success, warning, danger)."""

    STYLES = {
        "info": (COLORS["secondary_soft"], COLORS["secondary"]),
        "success": (COLORS["success_soft"], COLORS["success"]),
        "warning": (COLORS["warning_soft"], COLORS["warning"]),
        "danger": (COLORS["danger_soft"], COLORS["danger"]),
    }

    def __init__(self, master, message="", variant="info"):
        bg, fg = self.STYLES.get(variant, self.STYLES["info"])
        super().__init__(master, fg_color=bg, corner_radius=10)
        self._label = ctk.CTkLabel(
            self,
            text=message,
            font=FONTS["small_bold"],
            text_color=fg,
        )
        self._label.pack(side="left", padx=14, pady=9)

        ctk.CTkButton(
            self,
            text="Dismiss",
            width=64,
            height=24,
            corner_radius=6,
            font=FONTS["small_bold"],
            fg_color="transparent",
            text_color=fg,
            hover_color=COLORS["border"],
            command=self.hide,
        ).pack(side="right", padx=10, pady=6)

    def show(self, message, variant="info", row=1):
        bg, fg = self.STYLES.get(variant, self.STYLES["info"])
        self.configure(fg_color=bg)
        self._label.configure(text=message, text_color=fg)
        self.grid(row=row, column=0, sticky="ew", padx=SPACING["page_pad_x"], pady=(12, 0))

    def hide(self):
        self.grid_forget()


class ConfirmDialog(ctk.CTkToplevel):
    """Reusable modal confirmation dialog styled with GradeSphere tokens."""

    def __init__(self, master, title, message, on_confirm=None, confirm_text="Confirm"):
        super().__init__(master)
        self.title(title)
        self.geometry("420x190")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["surface"])
        self.transient(master)
        self.grab_set()
        self._on_confirm = on_confirm

        ctk.CTkLabel(
            self,
            text=title,
            font=FONTS["section_title"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=22, pady=(20, 6))

        ctk.CTkLabel(
            self,
            text=message,
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
            wraplength=376,
            justify="left",
        ).pack(anchor="w", padx=22, pady=(0, 20))

        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(fill="x", padx=22, pady=(0, 18))

        SecondaryButton(btn_row, text="Cancel", width=96, height=34, command=self.destroy).pack(
            side="right"
        )
        PrimaryButton(
            btn_row,
            text=confirm_text,
            width=108,
            height=34,
            command=self._confirm,
        ).pack(side="right", padx=(0, 10))

    def _confirm(self):
        self.destroy()
        if self._on_confirm:
            self._on_confirm()
