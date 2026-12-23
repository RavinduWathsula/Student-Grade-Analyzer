"""Crisp minimalist sidebar and brand icons drawn with Pillow (no external image files needed)."""

import customtkinter as ctk
from PIL import Image, ImageDraw


def _new_canvas(size=40):
    """Create a transparent 2x RGBA canvas for smooth anti-aliased icon drawing."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _to_ctk_image(img, display_size=18):
    resized = img.resize((display_size * 2, display_size * 2), Image.Resampling.LANCZOS)
    return ctk.CTkImage(light_image=resized, dark_image=resized, size=(display_size, display_size))


def get_sidebar_icons(color="#FFFFFF", size=18):
    """Return a dictionary of crisp CTkImage icons for the GradeSphere sidebar."""
    icons = {}

    # Brand icon: Graduation cap / academic diamond
    img, d = _new_canvas()
    d.polygon([(20, 6), (36, 15), (20, 24), (4, 15)], outline=color, width=3)
    d.line([(10, 19), (10, 29), (20, 34), (30, 29), (30, 19)], fill=color, width=3)
    d.line([(36, 15), (36, 27)], fill=color, width=3)
    icons["brand"] = _to_ctk_image(img, display_size=24)

    # Dashboard: 4-square grid
    img, d = _new_canvas()
    d.rounded_rectangle([5, 5, 17, 17], radius=3, outline=color, width=3)
    d.rounded_rectangle([23, 5, 35, 17], radius=3, outline=color, width=3)
    d.rounded_rectangle([5, 23, 17, 35], radius=3, outline=color, width=3)
    d.rounded_rectangle([23, 23, 35, 35], radius=3, outline=color, width=3)
    icons["dashboard"] = _to_ctk_image(img, display_size=size)

    # Students: user silhouette
    img, d = _new_canvas()
    d.ellipse([13, 6, 27, 20], outline=color, width=3)
    d.arc([6, 23, 34, 42], start=190, end=350, fill=color, width=3)
    icons["students"] = _to_ctk_image(img, display_size=size)

    # Marks Entry: pencil / edit box
    img, d = _new_canvas()
    d.rounded_rectangle([6, 8, 30, 34], radius=4, outline=color, width=3)
    d.line([(16, 24), (34, 6)], fill=color, width=3)
    icons["marks_entry"] = _to_ctk_image(img, display_size=size)

    # Analytics: rising bar chart
    img, d = _new_canvas()
    d.line([(6, 34), (34, 34)], fill=color, width=3)
    d.rectangle([9, 22, 14, 34], fill=color)
    d.rectangle([18, 14, 23, 34], fill=color)
    d.rectangle([27, 8, 32, 34], fill=color)
    icons["analytics"] = _to_ctk_image(img, display_size=size)

    # Top Performers: trophy / star
    img, d = _new_canvas()
    d.polygon(
        [(20, 4), (24, 14), (35, 15), (27, 22), (29, 34), (20, 28), (11, 34), (13, 22), (5, 15), (16, 14)],
        outline=color,
        width=3,
    )
    icons["top_performers"] = _to_ctk_image(img, display_size=size)

    # Reports: document with lines
    img, d = _new_canvas()
    d.rounded_rectangle([8, 4, 32, 36], radius=4, outline=color, width=3)
    d.line([(14, 14), (26, 14)], fill=color, width=3)
    d.line([(14, 21), (26, 21)], fill=color, width=3)
    d.line([(14, 28), (22, 28)], fill=color, width=3)
    icons["reports"] = _to_ctk_image(img, display_size=size)

    # Settings: gear circle
    img, d = _new_canvas()
    d.ellipse([13, 13, 27, 27], outline=color, width=3)
    d.ellipse([6, 6, 34, 34], outline=color, width=2)
    d.line([(20, 3), (20, 8)], fill=color, width=3)
    d.line([(20, 32), (20, 37)], fill=color, width=3)
    d.line([(3, 20), (8, 20)], fill=color, width=3)
    d.line([(32, 20), (37, 20)], fill=color, width=3)
    icons["settings"] = _to_ctk_image(img, display_size=size)

    return icons
