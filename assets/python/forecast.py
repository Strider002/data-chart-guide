"""Reproduce the forecast example from the Data Chart Guide.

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
from scipy.stats import t
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'forecast'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


BLUE = "#244e83"


RED = "#9f3f39"


PALE = "#e1edf8"


FORECAST_LEVEL = 0.95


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


def forecast():
    months = np.arange(1, 13)
    observed = np.array([43, 47, 45, 49, 54, 51, 55, 52, 57, 58, 54, 61])
    future = np.arange(13, 19)
    model = np.polyfit(months, observed, 1)
    means = np.polyval(model, future)
    df = len(months) - 2
    residual_sd = np.sqrt(np.sum((observed - np.polyval(model, months)) ** 2) / df)
    leverage = (1 / len(months)) + (future - months.mean()) ** 2 / np.sum((months - months.mean()) ** 2)
    margin = t.ppf((1 + FORECAST_LEVEL) / 2, df) * residual_sd * np.sqrt(1 + leverage)
    lower, upper = means - margin, means + margin

    fig, ax = panel(grid_axis="y", margins=(.16, .96, .16, .88))
    ax.plot(months, observed, color=BLUE, marker="o", markersize=4.5, linewidth=1.8, label="历史记录")
    ax.plot(future, means, color=RED, marker="s", markersize=4.5, linewidth=1.8,
            linestyle=(0, (6, 4)), label="点预测")
    ax.fill_between(future, lower, upper, color=PALE, edgecolor="#6d90b3", linewidth=1, label="95% 预测区间")
    ax.axvline(12.5, color="#778296", linewidth=1, linestyle=":")
    ax.set(xlabel="月份序号", ylabel="用水量（千立方米）", xlim=(.6, 18.5),
           xticks=[1, 4, 7, 10, 13, 16, 18])
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncols=3, frameon=False,
              borderaxespad=0, columnspacing=1.05, handlelength=1.65)
    rows = [(month, value, "", "", "") for month, value in zip(months, observed)]
    rows += [(month, "", mean, lo, hi) for month, mean, lo, hi in zip(future, means, lower, upper)]
    save_example("forecast", fig, ["月份序号", "历史用水量", "点预测", "95% 下界", "95% 上界"], rows)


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
    forecast()


if __name__ == "__main__":
    main()
