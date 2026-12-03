"""Reproduce the stl example from the Data Chart Guide.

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
from statsmodels.tsa.seasonal import STL
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'stl'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


BLUE = "#244e83"


TEAL = "#257265"


RED = "#9f3f39"


LINE = "#dae3eb"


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


def stl_decomposition():
    rng = np.random.default_rng(121)
    months = np.arange(1, 61)
    series = 63 + .41 * months + .003 * months ** 2 + 8 * np.sin((months - 2) * np.pi / 6)
    series += rng.normal(0, 1.65, len(months))
    series[36] += 8
    fit = STL(series, period=12, robust=True).fit()
    fig, axes = plt.subplots(4, 1, sharex=True, figsize=FIGURE_SIZE)
    fig.subplots_adjust(left=.19, right=.95, top=.96, bottom=.15, hspace=.33)
    fig.supylabel("用量（千件）", x=.025, fontsize=13)
    for ax, label, values, color in zip(
        axes, ["原序列", "趋势", "季节项", "余项"],
        [series, fit.trend, fit.seasonal, fit.resid], [INK, BLUE, TEAL, RED],
    ):
        ax.plot(months, values, color=color, linewidth=1.45)
        ax.set_ylabel(label, fontsize=13, rotation=0, labelpad=25, va="center")
        ax.grid(axis="y", color=LINE, linewidth=.7)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(length=0, labelsize=12)
    axes[-1].axhline(0, color=MUTED, linewidth=.8, linestyle=":")
    axes[-1].set(xlabel="月份序号", xticks=[1, 12, 24, 36, 48, 60], xlim=(1, 60))
    save_example("stl", fig, ["月份序号", "观测", "趋势", "季节项", "余项"],
                 zip(months, series, fit.trend, fit.seasonal, fit.resid))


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
    stl_decomposition()


if __name__ == "__main__":
    main()
