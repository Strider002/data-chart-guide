"""Reproduce the pca-biplot example from the Data Chart Guide.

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
SELECTED_EXAMPLE = 'pca-biplot'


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


def pca_biplot():
    rng = np.random.default_rng(122)
    offsets = np.array([[-1.2, -.65], [1.1, -.50], [0, 1.10]])
    groups = np.repeat(np.arange(3), 36)
    latent = rng.normal(size=(len(groups), 2)) * [.48, .53] + offsets[groups]
    raw = latent @ np.array([[1, .85, -.12, -.52], [.10, -.36, .93, .64]]) + rng.normal(0, .27, (len(groups), 4))
    standardized = (raw - raw.mean(axis=0)) / raw.std(axis=0, ddof=1)
    values, vectors = np.linalg.eigh(np.corrcoef(standardized, rowvar=False))
    ordered = np.argsort(values)[::-1]
    values, vectors = values[ordered], vectors[:, ordered]
    for column in range(2):
        if vectors[column, column] < 0:
            vectors[:, column] *= -1
    scores = standardized @ vectors[:, :2]
    directions = vectors[:, :2] * np.sqrt(values[:2])
    fig, ax = panel(margins=(.15, .94, .17, .91))
    ax.axvline(0, color="#a3b0c0", linewidth=.9)
    ax.axhline(0, color="#a3b0c0", linewidth=.9)
    for index, label, marker, color in [(0, "组甲", "o", BLUE), (1, "组乙", "s", TEAL), (2, "组丙", "^", GOLD)]:
        ax.scatter(*scores[groups == index].T, s=35, marker=marker, color=color, alpha=.66,
                   edgecolor="white", linewidth=.45, label=label)
    for vector, label in zip(2.32 * directions, ["指标 A", "指标 B", "指标 C", "指标 D"]):
        ax.annotate("", xy=vector, xytext=(0, 0), arrowprops={"arrowstyle": "-|>", "color": RED, "lw": 1.5})
        ax.annotate(label, xy=vector, xytext=(5 if vector[0] >= 0 else -5, 5 if vector[1] >= 0 else -5),
                    textcoords="offset points", ha="left" if vector[0] >= 0 else "right", color=RED, fontsize=13,
                    bbox={"facecolor": "white", "edgecolor": "none", "alpha": .87, "pad": .8})
    ax.set(xlabel=f"PC1（{values[0]/values.sum():.0%}）", ylabel=f"PC2（{values[1]/values.sum():.0%}）",
           xlim=(-4, 4), ylim=(-3.4, 3.4), aspect="equal")
    ax.legend(frameon=False, loc="lower right")
    save_example("pca-biplot", fig, ["组别", "标准化指标 A", "标准化指标 B", "标准化指标 C", "标准化指标 D", "PC1", "PC2"],
                 np.column_stack((groups + 1, standardized, scores)))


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
    pca_biplot()


if __name__ == "__main__":
    main()
