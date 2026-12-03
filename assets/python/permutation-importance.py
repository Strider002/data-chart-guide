"""Reproduce the permutation-importance example from the Data Chart Guide.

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
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'permutation-importance'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


RED = "#9f3f39"


PALE = "#e1edf8"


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


def shuffled_importance():
    rng = np.random.default_rng(380)
    names = np.array(["客流", "价格", "促销", "气温", "随机编号"])

    def simulate(n):
        x = rng.normal(size=(n, 5))
        y = 90 + 13 * x[:, 0] - 8 * x[:, 1] + 6 * x[:, 2] + 2 * x[:, 3] + rng.normal(0, 4, n)
        return x, y

    training, train_y = simulate(450)
    test, test_y = simulate(200)
    model = RandomForestRegressor(n_estimators=70, min_samples_leaf=4, random_state=35).fit(training, train_y)
    result = permutation_importance(model, test, test_y, scoring="neg_mean_absolute_error",
                                    n_repeats=24, random_state=41)
    order = np.argsort(np.median(result.importances, axis=1))
    fig, ax = panel(grid_axis="x", margins=(.20, .95, .17, .91))
    ax.axvline(0, color=RED, linestyle="--", linewidth=1.3)
    ax.boxplot(result.importances[order].T, orientation="horizontal", widths=.54, patch_artist=True,
               tick_labels=names[order], boxprops={"facecolor": PALE, "edgecolor": BLUE},
               whiskerprops={"color": BLUE}, capprops={"color": BLUE},
               medianprops={"color": BLUE, "linewidth": 2},
               flierprops={"marker": "o", "markersize": 3, "markeredgecolor": MUTED})
    ax.set(xlabel="置换后增加的平均绝对误差（件）")
    rows = ((name, i, value) for name, repeats in zip(names, result.importances)
            for i, value in enumerate(repeats, 1))
    save_example("permutation-importance", fig, ["特征", "重复编号", "置换后 MAE 的变化（件）"], rows)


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
    shuffled_importance()


if __name__ == "__main__":
    main()
