"""Reproduce the confusion-matrix example from the Data Chart Guide.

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
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'confusion-matrix'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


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


def confusion_heatmap():
    rng = np.random.default_rng(83)
    means = [[-.8, .2], [.85, .28], [.1, 2.3]]
    names = np.array(["咨询", "退换", "配送"])

    def simulate(sizes):
        return np.vstack([rng.normal(mean, [.83, .73], (n, 2)) for mean, n in zip(means, sizes)]), np.repeat(
            np.arange(len(names)), sizes
        )

    train, train_labels = simulate([120, 100, 100])
    test, truth = simulate([75, 45, 60])
    predicted = LogisticRegression().fit(train, train_labels).predict(test)
    counts = confusion_matrix(truth, predicted, labels=np.arange(len(names)))
    fraction = counts / counts.sum(axis=1, keepdims=True)
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    fig.subplots_adjust(left=.18, right=.88, top=.91, bottom=.19)
    cells = ax.imshow(fraction, cmap="Blues", vmin=0, vmax=1)
    for (i, j), count in np.ndenumerate(counts):
        value = fraction[i, j]
        ax.text(j, i, f"{count} 条\n{value:.0%}", ha="center", va="center",
                color="white" if value >= .64 else INK, fontsize=15, linespacing=1.3)
    ax.set(xlabel="模型预测类别", ylabel="真实类别", xticks=[0, 1, 2], yticks=[0, 1, 2],
           xticklabels=names, yticklabels=names)
    ax.set_xticks(np.arange(-.5, 3, 1), minor=True)
    ax.set_yticks(np.arange(-.5, 3, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.2)
    ax.tick_params(which="both", length=0, pad=7)
    ax.spines[:].set_visible(False)
    colorbar = fig.colorbar(cells, ax=ax, fraction=.06, pad=.08, ticks=np.linspace(0, 1, 5))
    colorbar.ax.yaxis.set_major_formatter(PercentFormatter(1))
    colorbar.outline.set_visible(False)
    save_example("confusion-matrix", fig, ["真实类别", "预测类别"], zip(names[truth], names[predicted]))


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
    confusion_heatmap()


if __name__ == "__main__":
    main()
