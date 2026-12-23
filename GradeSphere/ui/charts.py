"""Theme-aware Matplotlib chart builders styled with GradeSphere design tokens."""

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch


def _palette(dark_mode=False):
    if dark_mode:
        return {
            "bg": "#17233B",
            "track": "#0E1525",
            "text": "#F8FAFC",
            "muted": "#94A3B8",
            "grid": "#2A3958",
            "primary": "#6C63E6",
            "secondary": "#4D8DF8",
            "success": "#22C58B",
            "warning": "#F5B759",
            "danger": "#EF6B6B",
        }
    return {
        "bg": "#FFFFFF",
        "track": "#F1F4FB",
        "text": "#17233B",
        "muted": "#718096",
        "grid": "#E2E8F0",
        "primary": "#5145CD",
        "secondary": "#3478F6",
        "success": "#16A36A",
        "warning": "#E9A23B",
        "danger": "#DC4C4C",
    }


def _empty_axis(ax, message, pal):
    ax.set_facecolor(pal["bg"])
    ax.text(
        0.5,
        0.5,
        message,
        ha="center",
        va="center",
        fontsize=10,
        fontweight="bold",
        color=pal["muted"],
        transform=ax.transAxes,
    )
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)


def build_grade_distribution_figure(grade_distribution, dark_mode=False, figsize=(5.4, 3.0)):
    """Create a rounded jewel-tone bar chart of student grade distribution."""
    pal = _palette(dark_mode)
    fig = Figure(figsize=figsize, dpi=100, facecolor=pal["bg"])
    ax = fig.add_subplot(111)
    ax.set_facecolor(pal["bg"])

    labels = list(grade_distribution.keys())
    counts = list(grade_distribution.values())
    total = sum(counts)

    if not labels or total == 0:
        _empty_axis(ax, "No student records yet — add students to view distribution", pal)
        fig.tight_layout()
        return fig

    grade_colors = {
        "A": pal["success"],
        "B": pal["secondary"],
        "C": pal["primary"],
        "D": pal["warning"],
        "F": pal["danger"],
    }
    max_count = max(counts)
    y_limit = max_count + max(1.0, max_count * 0.32)

    ax.grid(axis="y", linestyle=":", alpha=0.7, color=pal["grid"], zorder=0)

    for idx, (label, count) in enumerate(zip(labels, counts)):
        color = grade_colors.get(label, pal["primary"])
        ax.add_patch(
            FancyBboxPatch(
                (idx - 0.28, 0),
                0.56,
                max_count * 1.04,
                boxstyle="round,pad=0.0,rounding_size=0.08",
                facecolor=pal["track"],
                edgecolor="none",
                zorder=1,
            )
        )
        if count > 0:
            ax.add_patch(
                FancyBboxPatch(
                    (idx - 0.28, 0),
                    0.56,
                    count,
                    boxstyle="round,pad=0.0,rounding_size=0.08",
                    facecolor=color,
                    edgecolor="none",
                    zorder=3,
                )
            )
        pct = (count / total) * 100
        callout = f"{count} ({pct:.0f}%)" if count > 0 else "0"
        ax.text(
            idx,
            count + (y_limit * 0.04),
            callout,
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color=color if count > 0 else pal["muted"],
            zorder=5,
        )

    ax.set_xlim(-0.6, len(labels) - 0.4)
    ax.set_ylim(0, y_limit)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels([f"Grade {lbl}" for lbl in labels], fontsize=8.5, fontweight="bold", color=pal["text"])
    ax.tick_params(axis="y", colors=pal["muted"], labelsize=8)
    ax.tick_params(axis="x", length=0, pad=6)
    ax.yaxis.get_major_locator().set_params(integer=True)
    ax.set_ylabel("Students", fontsize=8.5, color=pal["muted"])

    for name in ("top", "right", "left"):
        ax.spines[name].set_visible(False)
    ax.spines["bottom"].set_color(pal["grid"])

    fig.tight_layout()
    return fig


def build_subject_performance_figure(subject_averages, pass_mark=40.0, dark_mode=False, figsize=(5.4, 3.0)):
    """Create a horizontal mastery track bar chart for subject class averages."""
    pal = _palette(dark_mode)
    fig = Figure(figsize=figsize, dpi=100, facecolor=pal["bg"])
    ax = fig.add_subplot(111)
    ax.set_facecolor(pal["bg"])

    if not subject_averages:
        _empty_axis(ax, "No subject marks recorded yet", pal)
        fig.tight_layout()
        return fig

    sorted_items = sorted(subject_averages.items(), key=lambda item: item[1])
    subjects = [item[0] for item in sorted_items]
    averages = [item[1] for item in sorted_items]
    y_pos = list(range(len(subjects)))

    ax.barh(y_pos, [100] * len(subjects), height=0.45, color=pal["track"], zorder=1)

    bar_colors = [
        pal["danger"] if avg < pass_mark else pal["success"] if avg >= 75 else pal["secondary"] if avg >= 65 else pal["primary"]
        for avg in averages
    ]
    ax.barh(y_pos, averages, height=0.45, color=bar_colors, zorder=3)
    ax.scatter(averages, y_pos, color=bar_colors, s=46, zorder=4, edgecolors=pal["bg"], linewidths=1.5)
    ax.axvline(pass_mark, color=pal["warning"], linestyle="--", linewidth=1.3, label=f"Pass ({pass_mark:.0f}%)", zorder=5)

    for pos, avg in zip(y_pos, averages):
        ax.text(
            min(99, avg + 3.0),
            pos,
            f"{avg:.1f}%",
            va="center",
            ha="left",
            fontsize=8.5,
            fontweight="bold",
            color=pal["text"],
            zorder=6,
        )

    ax.set_xlim(0, 114)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(subjects, fontsize=8.5, fontweight="bold", color=pal["text"])
    ax.tick_params(axis="x", colors=pal["muted"], labelsize=8)
    ax.tick_params(axis="y", length=0, pad=6)
    ax.set_xlabel("Class Average (%)", fontsize=8.5, color=pal["muted"])
    ax.legend(frameon=False, fontsize=8, loc="lower right", labelcolor=pal["muted"])

    for name in ("top", "right", "left"):
        ax.spines[name].set_visible(False)
    ax.spines["bottom"].set_color(pal["grid"])

    fig.tight_layout()
    return fig


def embed_figure(parent, figure):
    """Embed a Matplotlib Figure into a CustomTkinter widget."""
    canvas = FigureCanvasTkAgg(figure, master=parent)
    canvas.draw()
    widget = canvas.get_tk_widget()
    widget.pack(fill="both", expand=True)
    return canvas
