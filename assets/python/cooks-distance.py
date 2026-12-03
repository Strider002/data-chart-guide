"""Reproduce the cooks-distance example from the Data Chart Guide.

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
SELECTED_EXAMPLE = 'cooks-distance'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


RED = "#9f3f39"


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


def cooks_distance():
    rng = np.random.default_rng(41)
    x = rng.uniform(2, 11, 58)
    x[[11, 39, 52]] = [1.3, 14, 11.9]
    y = 9 + 2.75 * x + rng.normal(0, 2, len(x))
    y[[11, 39, 52]] += [6.3, -9.3, 4.9]
    residuals = y - np.polyval(np.polyfit(x, y, 1), x)
    leverage = 1 / len(x) + (x - x.mean()) ** 2 / np.sum((x - x.mean()) ** 2)
    variance = np.sum(residuals ** 2) / (len(x) - 2)
    distances = residuals ** 2 / (2 * variance) * leverage / (1 - leverage) ** 2
    index = np.arange(1, len(x) + 1)
    selected = np.argsort(distances)[-3:]
    fig, ax = panel(grid_axis="y")
    ax.vlines(index, 0, distances, color="#7394b5", linewidth=1.35)
    ax.vlines(index[selected], 0, distances[selected], color=RED, linewidth=2.3)
    ax.scatter(index[selected], distances[selected], color=RED, s=26)
    for point in selected:
        ax.annotate(str(index[point]), (index[point], distances[point]), xytext=(0, 6),
                    textcoords="offset points", color=RED, ha="center", fontsize=13)
    ax.axhline(4 / len(x), color=MUTED, linestyle=DASH, linewidth=1.25, label="4/n 参考线")
    ax.set(xlabel="观测序号", ylabel="Cook 距离", ylim=(0, distances.max() * 1.22))
    ax.legend(loc="upper left", frameon=False)
    save_example("cooks-distance", fig, ["观测序号", "输入", "响应", "残差", "杠杆值", "Cook 距离"],
                 zip(index, x, y, residuals, leverage, distances))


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
    cooks_distance()


if __name__ == "__main__":
    main()
