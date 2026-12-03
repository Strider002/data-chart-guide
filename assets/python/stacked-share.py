"""Reproduce the stacked-share example from the Data Chart Guide.

The seeded observations or model fit are reconstructed here. Running the script
writes its PNG and CSV, and alternate views where applicable. The guide's CSV
contains that same example's inputs or plotted statistics.

Use --font with a Chinese font file if your system has no supported installed
Chinese font. Dependencies are listed in the guide's requirements.txt.
"""

import argparse
from pathlib import Path as FilePath

import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager
from matplotlib.ticker import PercentFormatter
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'stacked-share'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


BLUE = "#244e83"


TEAL = "#257265"


GOLD = "#9a6825"


def configure_plotting(font_path):
    if font_path:
        font_manager.fontManager.addfont(font_path)
        family = font_manager.FontProperties(fname=font_path).get_name()
    else:
        for candidate in ["SimSun", "Songti SC", "Noto Serif CJK SC", "Noto Sans CJK SC"]:
            try:
                font_manager.findfont(candidate, fallback_to_default=False)
            except ValueError:
                continue
            family = candidate
            break
        else:
            raise SystemExit("Install a Chinese font or pass --font with its file path.")

    plt.rcParams.update({
        "font.family": [family, "DejaVu Sans"],
        "font.size": 16,
        "axes.labelcolor": INK,
        "axes.edgecolor": "#71839a",
        "axes.linewidth": .85,
        "axes.unicode_minus": False,
        "text.color": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelsize": 15,
        "ytick.labelsize": 15,
        "legend.fontsize": 14,
        "lines.solid_capstyle": "round",
        "savefig.facecolor": "white",
    })


def panel(*, grid_axis="both", margins=(.15, .95, .17, .93)):
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    left, right, bottom, top = margins
    fig.subplots_adjust(left=left, right=right, bottom=bottom, top=top)
    ax.set_axisbelow(True)
    ax.grid(axis=grid_axis, color=LINE, linewidth=.72)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(length=0, pad=7)
    return fig, ax


def save_example(slug, fig, columns, rows):
    if SELECTED_EXAMPLE is not None and SELECTED_EXAMPLE != slug:
        plt.close(fig)
        return
    fig.savefig(ROOT / "assets" / "charts" / f"{slug}.png", dpi=160)
    spatial = next((axis for axis in fig.axes if axis.name == "3d"), None)
    if spatial is not None:
        views = ROOT / "assets" / "views"
        views.mkdir(exist_ok=True)
        azimuth = spatial.azim
        spatial.view_init(elev=25, azim=azimuth + 95)
        fig.savefig(views / f"{slug}-reverse.png", dpi=160)
        spatial.view_init(elev=90, azim=azimuth)
        spatial.set_zticks([])
        spatial.set_zlabel("")
        fig.savefig(views / f"{slug}-top.png", dpi=160)
    plt.close(fig)
    with (ROOT / "assets" / "data" / f"{slug}.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        for row in rows:
            writer.writerow([float(value) if isinstance(value, (float, np.floating))
                             else value for value in row])


def bars(kind):
    labels = ["甲站", "乙站", "丙站", "丁站", "戊站"]
    values = np.array([[18, 26, 29, 21, 31], [11, 14, 22, 25, 17], [5, 9, 6, 12, 16]])
    fig, ax = panel(grid_axis="y")
    x = np.arange(len(labels))
    if kind == "bar":
        total = values.sum(axis=0)
        ax.bar(x, total, color="#537da8", width=.66)
        ax.bar_label(ax.containers[0], padding=4, fontsize=13)
        ax.set(ylabel="观测次数", ylim=(0, 75))
        rows = zip(labels, total)
        headers = ["站点", "观测次数"]
    else:
        shares = values / values.sum(axis=0)
        for i,(v,color) in enumerate(zip(values,[BLUE,TEAL,GOLD])):
            if kind == "grouped-bar":
                ax.bar(x+(i-1)*.22, v, width=.20, color=color, label=["类别 A","类别 B","类别 C"][i])
            else:
                ax.bar(x, shares[i], bottom=shares[:i].sum(axis=0), width=.67,
                       color=color, hatch=["", "//", ".."][i], label=["类别 A","类别 B","类别 C"][i])
        ax.set(ylabel="记录数" if kind == "grouped-bar" else "组内比例",
               ylim=(0, 39 if kind == "grouped-bar" else 1.15))
        if kind == "stacked-share":
            ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.legend(frameon=False, ncols=3, loc="upper center", fontsize=12)
        rows = zip(labels, *values)
        headers = ["站点", "A 组数", "B 组数", "C 组数"]
    ax.set(xticks=x, xticklabels=labels)
    save_example(kind, fig, headers, rows)


def main():
    global ROOT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", help="Path to a Chinese font file")
    parser.add_argument("--output", type=FilePath, default=ROOT, help="Output directory")
    options = parser.parse_args()
    ROOT = options.output
    configure_plotting(options.font)
    for folder in ("charts", "data"):
        (ROOT / "assets" / folder).mkdir(parents=True, exist_ok=True)
    bars('stacked-share')


if __name__ == "__main__":
    main()
