"""Reproduce the silhouette example from the Data Chart Guide.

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
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_samples
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'silhouette'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


BLUE = "#244e83"


TEAL = "#257265"


GOLD = "#9a6825"


RED = "#9f3f39"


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


def cluster_silhouette():
    rng = np.random.default_rng(702)
    blocks = [rng.normal(c, spread, size=(n, 2)) for c, spread, n in [
        ([-2, 0], [.60, .55], 37), ([.95, 1.15], [.86, .67], 41), ([1.1, -1.85], [.71, .64], 31),
    ]]
    raw = np.vstack(blocks)
    x = (raw - raw.mean(axis=0)) / raw.std(axis=0, ddof=1)
    raw_labels = KMeans(n_clusters=3, n_init=10, random_state=16).fit_predict(x)
    centers = [x[raw_labels == label, 0].mean() for label in range(3)]
    ordered_labels = np.argsort(np.argsort(centers))[raw_labels]
    scores = silhouette_samples(x, ordered_labels)
    fig, ax = panel(grid_axis="x")
    y_start = 2
    tick_pos = []
    for label, color in enumerate([BLUE, TEAL, GOLD]):
        selected = np.sort(scores[ordered_labels == label])[::-1]
        rows = y_start + np.arange(len(selected))
        ax.barh(rows, selected, height=1.0, color=color, alpha=.81)
        tick_pos.append(rows.mean())
        y_start = rows[-1] + 7
    ax.axvline(scores.mean(), color=RED, linewidth=1.5, linestyle="--",
               label=f"全体均值 {scores.mean():.2f}")
    ax.axvline(0, color=MUTED, linewidth=.8)
    ax.set(xlabel="样本轮廓系数", xlim=(min(-.20, scores.min() - .04), 1),
           ylim=(y_start + 2, 0), yticks=tick_pos, yticklabels=["簇 1", "簇 2", "簇 3"])
    ax.legend(frameon=False, loc="lower right")
    save_example("silhouette", fig, ["标准化特征 A", "标准化特征 B", "聚类标签", "样本轮廓系数"],
                 zip(x[:, 0], x[:, 1], ordered_labels + 1, scores))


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
    cluster_silhouette()


if __name__ == "__main__":
    main()
