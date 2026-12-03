"""Reproduce the missing-patterns example from the Data Chart Guide.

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
SELECTED_EXAMPLE = 'missing-patterns'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


RED = "#9f3f39"


BLUE = "#244e83"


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


def missing_patterns():
    rng = np.random.default_rng(694)
    fields = ["气温", "湿度", "流量", "压力"]
    patterns = np.array([
        [0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 1],
        [1, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0],
    ], dtype=bool)
    counts = np.array([65, 20, 14, 10, 7, 4])
    mask = np.repeat(patterns, counts, axis=0)
    rng.shuffle(mask)
    readings = rng.normal([23, 66, 45, 104], [2, 6, 8, 3], mask.shape)

    fig, (matrix, bars) = plt.subplots(1, 2, sharey=True, figsize=FIGURE_SIZE,
                                        gridspec_kw={"width_ratios": (1, 1.35)})
    fig.subplots_adjust(left=.07, right=.95, top=.83, bottom=.16, wspace=.12)
    row = np.arange(len(counts))
    col = np.arange(len(fields))
    for j in row:
        if j % 2 == 0:
            for ax in (matrix, bars):
                ax.axhspan(j - .5, j + .5, color="#f5f8fb", zorder=0)
        matrix.scatter(col[~patterns[j]], np.full(np.count_nonzero(~patterns[j]), j),
                       s=50, facecolors="white", edgecolors="#9cabc0", linewidths=1.1)
        matrix.scatter(col[patterns[j]], np.full(np.count_nonzero(patterns[j]), j),
                       s=65, color=RED, marker="x", linewidths=2)
    matrix.set(xlim=(-.55, len(fields) - .45), xticks=col, xticklabels=fields)
    matrix.xaxis.tick_top()
    matrix.set_xlabel("× 缺失   ○ 有值", labelpad=11, color=MUTED)
    matrix.tick_params(left=False, labelleft=False, length=0, pad=6)
    matrix.spines[:].set_visible(False)

    bars.barh(row, counts, color=[BLUE] + ["#668bb3"] * 5, height=.56)
    for j, count in zip(row, counts):
        bars.text(count + 1.2, j, f"{count}", ha="left", va="center", fontsize=13)
    bars.set(xlim=(0, 74), ylim=(len(row) - .5, -.5), xticks=(0, 20, 40, 60), xlabel="记录数")
    bars.tick_params(left=False, labelleft=False, length=0)
    bars.spines[["top", "right", "left"]].set_visible(False)
    rows = ((i, *["" if absent else value for value, absent in zip(values, missing)])
            for i, (values, missing) in enumerate(zip(readings, mask), 1))
    save_example("missing-patterns", fig, ["记录序号", *fields], rows)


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
    missing_patterns()


if __name__ == "__main__":
    main()
