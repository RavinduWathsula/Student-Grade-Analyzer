"""Professional minimalist vector-style icon generator using Pillow (no emojis)."""

import customtkinter as ctk
from PIL import Image, ImageDraw


def _canvas(size=44):
    """Create a transparent high-DPI RGBA canvas for smooth anti-aliased icons."""
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    return image, ImageDraw.Draw(image)


def _make_ctk_image(light_img, dark_img=None, display_size=18):
    target = (display_size * 2, display_size * 2)
    l_resized = light_img.resize(target, Image.Resampling.LANCZOS)
    d_resized = (dark_img or light_img).resize(target, Image.Resampling.LANCZOS)
    return ctk.CTkImage(light_image=l_resized, dark_image=d_resized, size=(display_size, display_size))


def _draw_icon(name, color):
    img, d = _canvas()

    if name == "logo":
        # Rounded violet/navy academic shield + graduation cap
        d.rounded_rectangle([3, 3, 41, 41], radius=10, fill="#5145CD")
        d.polygon([(22, 11), (35, 18), (22, 25), (9, 18)], outline="#FFFFFF", width=3)
        d.line([(14, 22), (14, 30), (22, 34), (30, 30), (30, 22)], fill="#FFFFFF", width=3)
        d.line([(35, 18), (35, 28)], fill="#FFFFFF", width=3)

    elif name == "overview":
        d.rounded_rectangle([6, 6, 19, 19], radius=3, outline=color, width=3)
        d.rounded_rectangle([25, 6, 38, 19], radius=3, outline=color, width=3)
        d.rounded_rectangle([6, 25, 19, 38], radius=3, outline=color, width=3)
        d.rounded_rectangle([25, 25, 38, 38], radius=3, outline=color, width=3)

    elif name == "students":
        d.ellipse([14, 7, 30, 23], outline=color, width=3)
        d.arc([7, 25, 37, 46], start=190, end=350, fill=color, width=3)

    elif name == "marks":
        d.rounded_rectangle([7, 9, 32, 37], radius=4, outline=color, width=3)
        d.line([(17, 27), (37, 7)], fill=color, width=3)
        d.line([(13, 18), (22, 18)], fill=color, width=3)

    elif name == "analytics":
        d.line([(6, 37), (38, 37)], fill=color, width=3)
        d.rectangle([10, 24, 15, 37], fill=color)
        d.rectangle([19, 15, 24, 37], fill=color)
        d.rectangle([28, 9, 33, 37], fill=color)

    elif name == "top_performers":
        d.polygon(
            [(22, 5), (27, 16), (39, 17), (30, 25), (32, 38), (22, 31), (12, 38), (14, 25), (5, 17), (17, 16)],
            outline=color,
            width=3,
        )

    elif name == "reports":
        d.rounded_rectangle([9, 5, 35, 39], radius=4, outline=color, width=3)
        d.line([(15, 15), (29, 15)], fill=color, width=3)
        d.line([(15, 22), (29, 22)], fill=color, width=3)
        d.line([(15, 29), (24, 29)], fill=color, width=3)

    elif name == "settings":
        d.ellipse([15, 15, 29, 29], outline=color, width=3)
        d.ellipse([8, 8, 36, 36], outline=color, width=2)
        d.line([(22, 3), (22, 9)], fill=color, width=3)
        d.line([(22, 35), (22, 41)], fill=color, width=3)
        d.line([(3, 22), (9, 22)], fill=color, width=3)
        d.line([(35, 22), (41, 22)], fill=color, width=3)

    elif name == "search":
        d.ellipse([7, 7, 28, 28], outline=color, width=3)
        d.line([(26, 26), (37, 37)], fill=color, width=3)

    elif name == "empty":
        d.rounded_rectangle([7, 10, 37, 34], radius=5, outline=color, width=3)
        d.line([(7, 24), (16, 24), (19, 28), (25, 28), (28, 24), (37, 24)], fill=color, width=3)

    elif name == "info":
        d.ellipse([6, 6, 38, 38], outline=color, width=3)
        d.line([(22, 19), (22, 31)], fill=color, width=3)
        d.ellipse([20, 12, 24, 16], fill=color)

    return img


def load_icon_set():
    """Build and return the complete GradeSphere CTkImage icon registry."""
    icons = {
        "logo": _make_ctk_image(_draw_icon("logo", "#FFFFFF"), display_size=34),
    }

    sidebar_keys = (
        "overview",
        "students",
        "marks",
        "analytics",
        "top_performers",
        "reports",
        "settings",
    )
    for key in sidebar_keys:
        icons[f"nav_{key}"] = _make_ctk_image(_draw_icon(key, "#CBD5E1"), display_size=18)
        icons[f"nav_{key}_active"] = _make_ctk_image(_draw_icon(key, "#FFFFFF"), display_size=18)

    # Dual-mode content icons (Light Navy / Dark Slate)
    for key, size in (("search", 15), ("empty", 36), ("info", 16)):
        light_img = _draw_icon(key, "#718096")
        dark_img = _draw_icon(key, "#94A3B8")
        icons[key] = _make_ctk_image(light_img, dark_img, display_size=size)

    return icons
