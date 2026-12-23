"""Creative, executive-grade Matplotlib chart generation for GradeSphere.

All charts use the object-oriented Matplotlib Figure API and adapt
automatically to Light and Dark modes.
"""

from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch


def _get_chart_colors(dark_mode=False):
    """Return theme-aware academic color tokens for Matplotlib figures."""
    if dark_mode:
        return {
            "bg": "#1E293B",
            "track": "#0F172A",
            "text": "#F8FAFC",
            "muted": "#94A3B8",
            "grid": "#334155",
            "blue": "#3B82F6",
            "purple": "#8B5CF6",
            "indigo": "#6366F1",
            "emerald": "#10B981",
            "teal": "#14B8A6",
            "amber": "#F59E0B",
            "rose": "#F43F5E",
            "pass_zone": "#064E3B",
        }
    return {
        "bg": "#FFFFFF",
        "track": "#F1F5F9",
        "text": "#0F172A",
        "muted": "#64748B",
        "grid": "#E2E8F0",
        "blue": "#2563EB",
        "purple": "#7C3AED",
        "indigo": "#4F46E5",
        "emerald": "#059669",
        "teal": "#0D9488",
        "amber": "#D97706",
        "rose": "#E11D48",
        "pass_zone": "#ECFDF5",
    }


def _style_empty_axis(ax, message, palette):
    """Display a clean centered message when no chart data is available."""
    ax.set_facecolor(palette["bg"])
    ax.text(
        0.5,
        0.5,
        message,
        ha="center",
        va="center",
        fontsize=10,
        fontweight="bold",
        color=palette["muted"],
        transform=ax.transAxes,
    )
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)


def create_grade_distribution_figure(grade_distribution, dark_mode=False, figsize=(5.2, 3.1)):
    """Create a stylized jewel-tone bar chart with rounded tops and count + % callouts."""
    palette = _get_chart_colors(dark_mode)
    fig = Figure(figsize=figsize, dpi=100, facecolor=palette["bg"])
    ax = fig.add_subplot(111)
    ax.set_facecolor(palette["bg"])

    labels = list(grade_distribution.keys())
    counts = list(grade_distribution.values())
    total = sum(counts)

    if len(labels) == 0 or total == 0:
        _style_empty_axis(ax, "No graded student records yet", palette)
        fig.tight_layout()
        return fig

    grade_palette = {
        "A": palette["emerald"],
        "B": palette["blue"],
        "C": palette["purple"],
        "D": palette["amber"],
        "F": palette["rose"],
    }
    fallback = [palette["blue"], palette["purple"], palette["indigo"], palette["amber"], palette["rose"]]

    max_count = max(counts)
    y_limit = max_count + max(1.0, max_count * 0.32)

    ax.grid(axis="y", linestyle=":", alpha=0.75, color=palette["grid"], zorder=0)

    for idx, (label, count) in enumerate(zip(labels, counts)):
        color = grade_palette.get(label, fallback[idx % len(fallback)])
        # Subtle full-height track behind each bar
        track = FancyBboxPatch(
            (idx - 0.28, 0),
            0.56,
            max_count * 1.04,
            boxstyle="round,pad=0.0,rounding_size=0.08",
            facecolor=palette["track"],
            edgecolor="none",
            zorder=1,
        )
        ax.add_patch(track)

        if count > 0:
            bar_patch = FancyBboxPatch(
                (idx - 0.28, 0),
                0.56,
                count,
                boxstyle="round,pad=0.0,rounding_size=0.08",
                facecolor=color,
                edgecolor="none",
                zorder=3,
            )
            ax.add_patch(bar_patch)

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
            color=color if count > 0 else palette["muted"],
            zorder=5,
        )

    ax.set_xlim(-0.6, len(labels) - 0.4)
    ax.set_ylim(0, y_limit)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels([f"Grade {lbl}" for lbl in labels], fontsize=8.5, fontweight="bold", color=palette["text"])
    ax.tick_params(axis="y", colors=palette["muted"], labelsize=8)
    ax.tick_params(axis="x", length=0, pad=6)
    ax.yaxis.get_major_locator().set_params(integer=True)
    ax.set_ylabel("Students", fontsize=8.5, color=palette["muted"])

    for spine_name in ("top", "right", "left"):
        ax.spines[spine_name].set_visible(False)
    ax.spines["bottom"].set_color(palette["grid"])

    fig.tight_layout()
    return fig


def create_subject_performance_figure(
    subject_averages,
    pass_mark=40.0,
    dark_mode=False,
    figsize=(5.6, 3.1),
):
    """Create a creative horizontal progress-bar & endpoint chart for subject averages."""
    palette = _get_chart_colors(dark_mode)
    fig = Figure(figsize=figsize, dpi=100, facecolor=palette["bg"])
    ax = fig.add_subplot(111)
    ax.set_facecolor(palette["bg"])

    if not subject_averages:
        _style_empty_axis(ax, "Add subject marks to view performance", palette)
        fig.tight_layout()
        return fig

    # Sort highest average at the top for executive readability
    sorted_items = sorted(subject_averages.items(), key=lambda item: item[1])
    subjects = [item[0] for item in sorted_items]
    averages = [item[1] for item in sorted_items]
    y_positions = list(range(len(subjects)))
    overall_avg = sum(averages) / len(averages)

    # Full 0-100 track bars
    ax.barh(
        y_positions,
        [100] * len(subjects),
        height=0.46,
        color=palette["track"],
        zorder=1,
    )

    bar_colors = []
    for avg in averages:
        if avg < pass_mark:
            bar_colors.append(palette["rose"])
        elif avg >= 80:
            bar_colors.append(palette["emerald"])
        elif avg >= 65:
            bar_colors.append(palette["blue"])
        else:
            bar_colors.append(palette["purple"])

    ax.barh(y_positions, averages, height=0.46, color=bar_colors, zorder=3)

    # Crisp circular endpoint markers
    ax.scatter(averages, y_positions, color=bar_colors, s=48, zorder=4, edgecolors=palette["bg"], linewidths=1.5)

    # Reference lines: Pass mark & Overall subject mean
    ax.axvline(
        pass_mark,
        color=palette["amber"],
        linestyle="--",
        linewidth=1.3,
        label=f"Pass ({pass_mark:.0f}%)",
        zorder=5,
    )
    ax.axvline(
        overall_avg,
        color=palette["indigo"],
        linestyle=":",
        linewidth=1.3,
        label=f"Mean ({overall_avg:.1f}%)",
        zorder=5,
    )

    for y_pos, avg, color in zip(y_positions, averages, bar_colors):
        ax.text(
            min(99, avg + 3.0),
            y_pos,
            f"{avg:.1f}%",
            va="center",
            ha="left",
            fontsize=8.5,
            fontweight="bold",
            color=palette["text"],
            zorder=6,
        )

    ax.set_xlim(0, 114)
    ax.set_yticks(y_positions)
    ax.set_yticklabels(subjects, fontsize=8.5, fontweight="bold", color=palette["text"])
    ax.tick_params(axis="x", colors=palette["muted"], labelsize=8)
    ax.tick_params(axis="y", length=0, pad=6)
    ax.set_xlabel("Class Average (%)", fontsize=8.5, color=palette["muted"])

    ax.legend(
        frameon=False,
        fontsize=7.8,
        loc="lower right",
        labelcolor=palette["muted"],
    )

    for spine_name in ("top", "right", "left"):
        ax.spines[spine_name].set_visible(False)
    ax.spines["bottom"].set_color(palette["grid"])

    fig.tight_layout()
    return fig


def create_pass_fail_figure(passed_count, failed_count, dark_mode=False, figsize=(4.2, 3.1)):
    """Create a modern donut chart with a bold Pass Rate KPI centered in the ring."""
    palette = _get_chart_colors(dark_mode)
    fig = Figure(figsize=figsize, dpi=100, facecolor=palette["bg"])
    ax = fig.add_subplot(111)
    ax.set_facecolor(palette["bg"])

    total = passed_count + failed_count
    if total == 0:
        _style_empty_axis(ax, "No pass/fail data yet", palette)
        fig.tight_layout()
        return fig

    pass_rate = (passed_count / total) * 100
    values = [passed_count, failed_count]
    wedge_colors = [palette["emerald"], palette["rose"]]

    ax.pie(
        values,
        colors=wedge_colors,
        startangle=90,
        counterclock=False,
        wedgeprops={"width": 0.34, "edgecolor": palette["bg"], "linewidth": 3},
    )

    # Center KPI callout inside the donut hole
    ax.text(
        0,
        0.08,
        f"{pass_rate:.0f}%",
        ha="center",
        va="center",
        fontsize=20,
        fontweight="bold",
        color=palette["text"],
    )
    ax.text(
        0,
        -0.22,
        "PASS RATE",
        ha="center",
        va="center",
        fontsize=7.5,
        fontweight="bold",
        color=palette["muted"],
    )

    ax.legend(
        [f"Passed ({passed_count})", f"Failed ({failed_count})"],
        loc="lower center",
        bbox_to_anchor=(0.5, -0.10),
        ncol=2,
        frameon=False,
        fontsize=8.5,
        labelcolor=palette["text"],
    )

    ax.axis("equal")
    fig.tight_layout()
    return fig


def create_student_average_comparison_figure(
    student_comparisons,
    class_average,
    dark_mode=False,
    figsize=(5.6, 3.1),
):
    """Create a creative Lollipop chart comparing each student's average vs. class average."""
    palette = _get_chart_colors(dark_mode)
    fig = Figure(figsize=figsize, dpi=100, facecolor=palette["bg"])
    ax = fig.add_subplot(111)
    ax.set_facecolor(palette["bg"])

    if not student_comparisons:
        _style_empty_axis(ax, "Add graded students to compare averages", palette)
        fig.tight_layout()
        return fig

    names = [item["name"].split()[0] for item in student_comparisons]
    averages = [item["average_marks"] for item in student_comparisons]
    x_positions = list(range(len(names)))

    # Subtle shaded region above class average
    ax.axhspan(class_average, 100, color=palette["pass_zone"], alpha=0.45, zorder=0)
    ax.grid(axis="y", linestyle=":", alpha=0.75, color=palette["grid"], zorder=1)

    # Class average dashed reference line
    ax.axhline(
        class_average,
        color=palette["purple"],
        linestyle="--",
        linewidth=1.5,
        label=f"Class Avg ({class_average:.1f}%)",
        zorder=2,
    )

    # Lollipop stems and dots
    for x_pos, avg in zip(x_positions, averages):
        dot_color = palette["blue"] if avg >= class_average else palette["rose"]
        ax.vlines(x=x_pos, ymin=0, ymax=avg, color=dot_color, linewidth=2.6, alpha=0.85, zorder=3)
        ax.scatter(
            [x_pos],
            [avg],
            color=dot_color,
            s=80,
            zorder=4,
            edgecolors=palette["bg"],
            linewidths=1.8,
        )
        ax.text(
            x_pos,
            avg + 4.0,
            f"{avg:.1f}%",
            ha="center",
            va="bottom",
            fontsize=8,
            fontweight="bold",
            color=dot_color,
            zorder=5,
        )

    ax.set_xlim(-0.6, len(names) - 0.4)
    ax.set_ylim(0, 114)
    ax.set_xticks(x_positions)
    ax.set_xticklabels(
        names,
        rotation=15 if len(names) > 5 else 0,
        ha="right" if len(names) > 5 else "center",
        fontsize=8.5,
        fontweight="bold",
        color=palette["text"],
    )
    ax.tick_params(axis="y", colors=palette["muted"], labelsize=8)
    ax.tick_params(axis="x", length=0, pad=6)
    ax.set_ylabel("Average (%)", fontsize=8.5, color=palette["muted"])

    ax.legend(frameon=False, fontsize=8, loc="upper right", labelcolor=palette["text"])
    for spine_name in ("top", "right", "left"):
        ax.spines[spine_name].set_visible(False)
    ax.spines["bottom"].set_color(palette["grid"])

    fig.tight_layout()
    return fig
