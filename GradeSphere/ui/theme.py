"""GradeSphere UI/UX Design System tokens (colors, typography, spacing).

Follows the official GradeSphere academic SaaS palette:
- Primary:        #5145CD (Indigo Violet)
- Secondary:      #3478F6 (Soft Royal Blue)
- Dark Navy:      #17233B (Sidebar & Light Primary Text)
- Background:     #F5F7FC (Light Canvas)
- Surface:        #FFFFFF (Cards)
- Secondary Text: #718096
- Success:        #16A36A
- Warning:        #E9A23B
- Danger:         #DC4C4C
"""

# Dual-mode (Light, Dark) color tuples for CustomTkinter
COLORS = {
    "primary": ("#5145CD", "#6C63E6"),
    "primary_hover": ("#4338B8", "#5B52D6"),
    "primary_soft": ("#EEF0FF", "#272357"),
    "secondary": ("#3478F6", "#4D8DF8"),
    "secondary_hover": ("#2563EB", "#3478F6"),
    "secondary_soft": ("#EAF2FF", "#1C2E4F"),
    "navy": ("#17233B", "#0F182B"),
    "sidebar_bg": ("#17233B", "#0D1526"),
    "sidebar_hover": ("#223252", "#1A2742"),
    "sidebar_active": ("#5145CD", "#5145CD"),
    "sidebar_divider": ("#253554", "#1F2D4A"),
    "sidebar_text": ("#CBD5E1", "#CBD5E1"),
    "sidebar_text_active": ("#FFFFFF", "#FFFFFF"),
    "bg": ("#F5F7FC", "#0E1525"),
    "surface": ("#FFFFFF", "#17233B"),
    "surface_alt": ("#F8FAFD", "#1D2B47"),
    "border": ("#E2E8F0", "#2A3958"),
    "text_primary": ("#17233B", "#F8FAFC"),
    "text_secondary": ("#718096", "#94A3B8"),
    "success": ("#16A36A", "#22C58B"),
    "success_soft": ("#E6F7F0", "#103D2E"),
    "warning": ("#E9A23B", "#F5B759"),
    "warning_soft": ("#FEF5E7", "#4A3616"),
    "danger": ("#DC4C4C", "#EF6B6B"),
    "danger_soft": ("#FDECEC", "#4C1D24"),
    "table_header": ("#F1F4FB", "#1F2E4D"),
}

FONTS = {
    "brand": ("Segoe UI", 19, "bold"),
    "brand_sub": ("Segoe UI", 10),
    "header_title": ("Segoe UI", 21, "bold"),
    "header_sub": ("Segoe UI", 12),
    "section_title": ("Segoe UI", 15, "bold"),
    "card_title": ("Segoe UI", 12, "bold"),
    "stat_value": ("Segoe UI", 26, "bold"),
    "body": ("Segoe UI", 13),
    "body_bold": ("Segoe UI", 13, "bold"),
    "small": ("Segoe UI", 11),
    "small_bold": ("Segoe UI", 11, "bold"),
    "nav": ("Segoe UI", 13, "bold"),
    "table_head": ("Segoe UI", 10, "bold"),
}

SPACING = {
    "sidebar_width": 252,
    "header_height": 76,
    "page_pad_x": 28,
    "page_pad_y": 22,
    "card_radius": 14,
    "control_radius": 9,
    "card_gap": 16,
}

WINDOW_CONFIG = {
    "initial_width": 1440,
    "initial_height": 900,
    "min_width": 1100,
    "min_height": 700,
}
