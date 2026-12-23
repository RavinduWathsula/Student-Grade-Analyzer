"""Matplotlib chart generation for student and class performance visuals."""

from matplotlib.figure import Figure


def _get_chart_colors(dark_mode=False):
    """Return theme-aware colors for Matplotlib figures."""
    if dark_mode:
        return {
            "bg": "#1E293B",
            "text": "#F1F5F9",
            "muted": "#94A3B8",
            "grid": "#334155",
            "blue": "#3B82F6",
            "purple": "#8B5CF6",
            "indigo": "#6366F1",
            "teal": "#14B8A6",
            "amber": "#F59E0B",
            "rose": "#F43F5E",
        }
    return {
        "bg": "#FFFFFF",
        "text": "#0F172A",
        "muted": "#64748B",
        "grid": "#E2E8F0",
        "blue": "#2563EB",
        "purple": "#7C3AED",
        "indigo": "#4F46E5",
        "teal": "#0D9488",
        "amber": "#D97706",
        "rose": "#E11D48",
    }


def _style_empty_axis(ax, message, palette):
    """Display a clean centered message when there is no chart data."""
    ax.set_facecolor(palette["bg"])
    ax.text(
        0.5,
        0.5,
        message,
        ha="center",
        va="center",
        fontsize=10,
        color=palette["muted"],
        transform=ax.transAxes,
    )
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)


def create_grade_distribution_figure(grade_distribution, dark_mode=False, figsize=(5.2, 3.0)):
    """Create a Matplotlib bar chart showing the number of students per grade."""
    palette = _get_chart_colors(dark_mode)
    fig = Figure(figsize=figsize, dpi=100, facecolor=palette["bg"])
    ax = fig.add_subplot(111)
    ax.set_facecolor(palette["bg"])

    labels = list(grade_distribution.keys())
    counts = list(grade_distribution.values())

    if len(labels) == 0 or sum(counts) == 0:
        _style_empty_axis(ax, "No graded student records yet", palette)
        fig.tight_layout()
        return fig

    bar_colors = [
        palette["blue"],
        palette["purple"],
        palette["indigo"],
        palette["amber"],
        palette["rose"],
    ]
    colors_for_bars = [bar_colors[i % len(bar_colors)] for i in range(len(labels))]

    bars = ax.bar(labels, counts, color=colors_for_bars, width=0.55, zorder=3)
    ax.grid(axis="y", linestyle="--", alpha=0.6, color=palette["grid"], zorder=0)
    ax.set_ylabel("Students", fontsize=9, color=palette["muted"])
    ax.tick_params(axis="x", colors=palette["text"], labelsize=9)
    ax.tick_params(axis="y", colors=palette["muted"], labelsize=8)
    ax.yaxis.get_major_locator().set_params(integer=True)

    max_count = max(counts)
    ax.set_ylim(0, max_count + max(1, max_count * 0.25))

    for bar, count in zip(bars, counts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.08,
            str(count),
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color=palette["text"],
        )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(palette["grid"])
    ax.spines["bottom"].set_color(palette["grid"])

    fig.tight_layout()
    return fig


def create_subject_performance_figure(
    subject_averages,
    pass_mark=40.0,
    dark_mode=False,
    figsize=(5.2, 3.0),
):
    """Create a Matplotlib bar chart of average marks per subject."""
    palette = _get_chart_colors(dark_mode)
    fig = Figure(figsize=figsize, dpi=100, facecolor=palette["bg"])
    ax = fig.add_subplot(111)
    ax.set_facecolor(palette["bg"])

    if not subject_averages:
        _style_empty_axis(ax, "Add subject marks to view performance", palette)
        fig.tight_layout()
        return fig

    subjects = list(subject_averages.keys())
    averages = list(subject_averages.values())

    bar_colors = [
        palette["rose"] if avg < pass_mark else palette["purple"] if i % 2 == 1 else palette["blue"]
        for i, avg in enumerate(averages)
    ]

    bars = ax.bar(subjects, averages, color=bar_colors, width=0.55, zorder=3)
    ax.axhline(
        pass_mark,
        color=palette["amber"],
        linestyle="--",
        linewidth=1.2,
        label=f"Pass ({pass_mark:.0f})",
        zorder=4,
    )
    ax.grid(axis="y", linestyle="--", alpha=0.6, color=palette["grid"], zorder=0)
    ax.set_ylim(0, 112)
    ax.set_ylabel("Avg Mark", fontsize=9, color=palette["muted"])
    ax.tick_params(axis="x", colors=palette["text"], labelsize=8)
    ax.tick_params(axis="y", colors=palette["muted"], labelsize=8)

    if len(subjects) > 4:
        ax.set_xticks(range(len(subjects)))
        ax.set_xticklabels(subjects, rotation=18, ha="right")

    for bar, avg in zip(bars, averages):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 2,
            f"{avg:.1f}",
            ha="center",
            va="bottom",
            fontsize=8,
            fontweight="bold",
            color=palette["text"],
        )

    ax.legend(frameon=False, fontsize=8, loc="upper right", labelcolor=palette["muted"])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(palette["grid"])
    ax.spines["bottom"].set_color(palette["grid"])

    fig.tight_layout()
    return fig


def create_pass_fail_figure(passed_count, failed_count, dark_mode=False, figsize=(4.6, 3.0)):
    """Create a Matplotlib donut chart showing Pass vs Fail breakdown."""
    palette = _get_chart_colors(dark_mode)
    fig = Figure(figsize=figsize, dpi=100, facecolor=palette["bg"])
    ax = fig.add_subplot(111)
    ax.set_facecolor(palette["bg"])

    total = passed_count + failed_count
    if total == 0:
        _style_empty_axis(ax, "No pass/fail data yet", palette)
        fig.tight_layout()
        return fig

    values = [passed_count, failed_count]
    labels = [f"Pass ({passed_count})", f"Fail ({failed_count})"]
    wedge_colors = [palette["teal"], palette["rose"]]

    wedges, texts, autotexts = ax.pie(
        values,
        labels=labels,
        colors=wedge_colors,
        autopct="%1.0f%%",
        startangle=90,
        wedgeprops={"width": 0.42, "edgecolor": palette["bg"], "linewidth": 2},
        textprops={"color": palette["text"], "fontsize": 9},
    )
    for autotext in autotexts:
        autotext.set_color("#FFFFFF")
        autotext.set_fontweight("bold")
        autotext.set_fontsize(8)

    ax.axis("equal")
    fig.tight_layout()
    return fig


def create_student_average_comparison_figure(
    student_comparisons,
    class_average,
    dark_mode=False,
    figsize=(8.5, 3.2),
):
    """Create a Matplotlib bar chart comparing each student's average vs. the class average."""
    palette = _get_chart_colors(dark_mode)
    fig = Figure(figsize=figsize, dpi=100, facecolor=palette["bg"])
    ax = fig.add_subplot(111)
    ax.set_facecolor(palette["bg"])

    if not student_comparisons:
        _style_empty_axis(ax, "Add graded students to compare averages", palette)
        fig.tight_layout()
        return fig

    names = [item["name"].split()[0] + f" ({item['student_id']})" for item in student_comparisons]
    averages = [item["average_marks"] for item in student_comparisons]

    bar_colors = [
        palette["blue"] if avg >= class_average else palette["rose"]
        for avg in averages
    ]

    bars = ax.bar(range(len(names)), averages, color=bar_colors, width=0.55, zorder=3)
    ax.axhline(
        class_average,
        color=palette["purple"],
        linestyle="--",
        linewidth=1.5,
        label=f"Class Average ({class_average:.1f}%)",
        zorder=4,
    )

    ax.grid(axis="y", linestyle="--", alpha=0.6, color=palette["grid"], zorder=0)
    ax.set_ylim(0, 114)
    ax.set_ylabel("Average (%)", fontsize=9, color=palette["muted"])
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names, rotation=16 if len(names) > 4 else 0, ha="right" if len(names) > 4 else "center")
    ax.tick_params(axis="x", colors=palette["text"], labelsize=8)
    ax.tick_params(axis="y", colors=palette["muted"], labelsize=8)

    for bar, avg in zip(bars, averages):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 2,
            f"{avg:.1f}%",
            ha="center",
            va="bottom",
            fontsize=8,
            fontweight="bold",
            color=palette["text"],
        )

    ax.legend(frameon=False, fontsize=8, loc="upper right", labelcolor=palette["text"])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(palette["grid"])
    ax.spines["bottom"].set_color(palette["grid"])

    fig.tight_layout()
    return fig

