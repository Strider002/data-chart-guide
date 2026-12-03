"""Reproduce the raincloud example from the Data Chart Guide.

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
from matplotlib.patches import Rectangle
from scipy.stats import gaussian_kde
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'raincloud'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


BLUE = "#244e83"


TEAL = "#257265"


GOLD = "#9a6825"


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


def sample_groups(seed):
    rng = np.random.default_rng(seed)
    return [
        rng.normal(20, 3, 84),
        np.r_[rng.normal(18, 1.5, 42), rng.normal(27, 2, 42)],
        rng.normal(24, 4, 84),
    ]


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


def group_distribution(kind):
    samples = sample_groups(107)
    groups = ["甲组", "乙组", "丙组"]
    fig, ax = panel(grid_axis="x")
    for i, (values, color) in enumerate(zip(samples, (BLUE, TEAL, GOLD))):
        if kind in ("violin", "raincloud"):
            grid = np.linspace(values.min(), values.max(), 115)
            density = gaussian_kde(values)(grid)
            width = .31 * density / density.max()
            low = i - width if kind == "violin" else i
            ax.fill_between(grid, low, i + width, color=color, alpha=.25, edgecolor=color, linewidth=1.2)
            if kind == "raincloud":
                jitter = np.random.default_rng(180 + i).uniform(.12, .29, len(values))
                ax.scatter(values, i - jitter, s=10, color=color, alpha=.52)
            q1, mid, q3 = np.quantile(values, [.25, .5, .75])
            ax.plot([q1, q3], [i, i], color=INK, lw=2.1)
            ax.scatter(mid, i, s=24, facecolor="white", edgecolor=INK, zorder=4)
        else:
            for j, tail in enumerate((.03125, .0625, .125, .25)):
                left, right = np.quantile(values, [tail, 1-tail])
                height = .18 + .13*j
                ax.add_patch(Rectangle((left, i-height/2), right-left, height,
                                       facecolor=color, alpha=.23+.15*j, edgecolor="white"))
            ax.vlines(np.median(values), i-.29, i+.29, color=INK, linewidth=1.5)
            tail_values = values[(values < np.quantile(values,.03125)) | (values > np.quantile(values,.96875))]
            ax.scatter(tail_values, np.full(len(tail_values), i), s=14, color=color)
    ax.set(xlabel="测量值（单位）", xlim=(9, 39), ylim=(-.46, 2.46), yticks=[0, 1, 2], yticklabels=groups)
    save_example(kind, fig, ["组别", "测量值"], ((name, v) for name, group in zip(groups, samples) for v in group))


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
    group_distribution('raincloud')


if __name__ == "__main__":
    main()
