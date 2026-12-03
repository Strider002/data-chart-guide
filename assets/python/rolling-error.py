"""Reproduce the rolling-error example from the Data Chart Guide.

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
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'rolling-error'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


PALE = "#e1edf8"


BLUE = "#244e83"


TEAL = "#257265"


DASH = (0, (6, 3))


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


def rolling_error():
    rng = np.random.default_rng(70)
    phase = np.r_[np.full(38, .53), np.full(16, 1.88), np.full(32, -.24)]
    series = 31 + phase.cumsum() + rng.normal(0, np.r_[np.full(45, 1.4), np.full(13, 4.1), np.full(28, 1.6)])
    eligible = np.arange(9, len(series))
    simple = series[eligible - 1]
    trend = np.array([np.polyval(np.polyfit(np.arange(9), series[index - 9:index], 1), 9) for index in eligible])
    error_simple = np.abs(series[eligible] - simple)
    error_trend = np.abs(series[eligible] - trend)
    average_simple = np.convolve(error_simple, np.ones(8) / 8, mode="valid")
    average_trend = np.convolve(error_trend, np.ones(8) / 8, mode="valid")
    periods = eligible[7:] + 1
    fig, ax = panel(grid_axis="y")
    ax.axvspan(46, 58, color=PALE, alpha=.65, zorder=0)
    ax.plot(periods, average_simple, color=BLUE, linewidth=2.1, label="一步朴素法")
    ax.plot(periods, average_trend, color=TEAL, linestyle=DASH, linewidth=2.0, label="近 9 期线性趋势")
    ax.set(xlabel="滚动窗口结束期", ylabel="8 期平均绝对误差", ylim=(0, None))
    ax.legend(frameon=False, loc="upper left")
    save_example("rolling-error", fig, ["窗口结束期", "实际值", "朴素预测值", "局部趋势预测值", "朴素滚动MAE", "趋势滚动MAE"],
                 zip(periods, series[eligible[7:]], simple[7:], trend[7:], average_simple, average_trend))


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
    rolling_error()


if __name__ == "__main__":
    main()
