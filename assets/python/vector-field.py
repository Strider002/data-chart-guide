"""Reproduce the vector-field example from the Data Chart Guide.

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
SELECTED_EXAMPLE = 'vector-field'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


BLUE = "#244e83"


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


def vector_field():
    x, y, z = np.meshgrid([-2.1, -.7, .7, 2.1], [-2, -.9, 0, .9, 2], [.25, 1.6])
    # Add four points per level to show the flow around the center.
    x = np.r_[x.ravel(), [-1.4, 1.4, -1.4, 1.4] * 2]
    y = np.r_[y.ravel(), [-1.4, -1.4, 1.4, 1.4] * 2]
    z = np.r_[z.ravel(), [.25] * 4, [1.6] * 4]
    u, v, w = -.68 * y, .68 * x, .15 + .06 * z
    fig = plt.figure(figsize=FIGURE_SIZE)
    ax = fig.add_axes([.10, .075, .77, .91], projection="3d", proj_type="ortho")
    ax.view_init(elev=24, azim=-61)
    ax.set_box_aspect((6, 6, 3.2))
    ax.quiver(x, y, z, u, v, w, length=.73, arrow_length_ratio=.24,
              color=BLUE, linewidth=1.45)
    ax.quiver(-2.55, -2.55, .03, 1, 0, 0, length=.73, arrow_length_ratio=.24,
              color=RED, linewidth=1.9)
    ax.text(-2.82, -2.62, .22, "1 米/秒", color=RED, fontsize=13)
    ax.set(xlim=(-2.8, 2.8), ylim=(-2.8, 2.8), zlim=(0, 2.2),
           xticks=[-2, 0, 2], yticks=[-2, 0, 2], zticks=[0, 1, 2])
    for axis, label in zip((ax.xaxis, ax.yaxis, ax.zaxis), ("x（米）", "y（米）", "z（米）")):
        axis.set_label_text(label)
        axis.pane.set_facecolor("#f5f7fc")
        axis.pane.set_edgecolor(LINE)
        axis.labelpad = 7
    save_example("vector-field", fig, ["x（米）", "y（米）", "z（米）", "u（米/秒）", "v（米/秒）",
                                       "w（米/秒）", "速度（米/秒）"],
                 zip(x, y, z, u, v, w, np.sqrt(u ** 2 + v ** 2 + w ** 2)))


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
    vector_field()


if __name__ == "__main__":
    main()
