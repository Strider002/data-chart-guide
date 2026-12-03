"""Reproduce the correlation example from the Data Chart Guide.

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
from matplotlib.colors import LinearSegmentedColormap
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'correlation'


INK = "#172538"


MUTED = "#455469"


RED = "#9f3f39"


BLUE = "#244e83"


FIGURE_SIZE = (7.0, 4.475)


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


def correlation():
    rng = np.random.default_rng(64)
    air = rng.normal(24, 4.5, 96)
    humidity = 65 - .9 * (air - 24) + rng.normal(0, 8, 96)
    wind = rng.normal(6, 1.5, 96)
    load = 20 + .60 * air - 1.35 * wind + rng.normal(0, 2.4, 96)
    names = ["气温", "湿度", "风速", "用电量"]
    observations = np.column_stack((air, humidity, wind, load))
    matrix = np.corrcoef(observations, rowvar=False)
    mask = np.triu(np.ones_like(matrix, dtype=bool), k=1)
    colors = LinearSegmentedColormap.from_list("correlation", [RED, "#f8f9fc", BLUE])
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    fig.subplots_adjust(left=.14, right=.85, bottom=.14, top=.95)
    mesh = ax.imshow(np.ma.array(matrix, mask=mask), cmap=colors, vmin=-1, vmax=1)
    ax.set(xticks=np.arange(4), yticks=np.arange(4), xticklabels=names, yticklabels=names)
    ax.tick_params(length=0, pad=7)
    ax.spines[:].set_visible(False)
    ax.set_xticks(np.arange(-.5, 4, 1), minor=True)
    ax.set_yticks(np.arange(-.5, 4, 1), minor=True)
    ax.tick_params(which="minor", length=0)
    ax.grid(which="minor", color=LINE, linewidth=.7)
    for row in range(4):
        for column in range(row + 1):
            value = matrix[row, column]
            rgb = np.array(colors((value + 1) / 2)[:3])
            linear = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
            luminance = linear @ [.2126, .7152, .0722]
            ax.text(column, row, f"{value:.2f}", ha="center", va="center",
                    color="white" if luminance < .179 else "black")
    fig.colorbar(mesh, ax=ax, ticks=[-1, 0, 1], fraction=.055, pad=.07).set_label("相关系数")
    save_example("correlation", fig, ["气温（摄氏度）", "湿度（%）", "风速（米/秒）", "用电量（千瓦时）"],
                 observations)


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
    correlation()


if __name__ == "__main__":
    main()
