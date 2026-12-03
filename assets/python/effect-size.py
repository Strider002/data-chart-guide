"""Reproduce the effect-size example from the Data Chart Guide.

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
SELECTED_EXAMPLE = 'effect-size'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


BLUE = "#244e83"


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


def interval_comparison(kind):
    groups = ["甲组", "乙组", "丙组"]
    samples = sample_groups(24)
    fig, ax = panel(grid_axis="x", margins=(.18,.95,.17,.92))
    values = np.array([v.mean() for v in samples])
    std = np.array([v.std(ddof=1) for v in samples])
    n = len(samples[0])
    if kind == "mean-ci":
        margin = t.ppf(.975, n-1)*std / np.sqrt(n)
        label = "均值及 95% t 置信区间"
    else:
        rng = np.random.default_rng(78)
        replicates = np.array([rng.choice(v, (2500,n)).mean(axis=1) for v in samples])
        comp = replicates[1:] - replicates[0]
        values = values[1:] - values[0]
        lower, upper = np.quantile(comp, [.025,.975], axis=1)
        margin = [values-lower, upper-values]
        ax.axvline(0, color=RED, linestyle="--", linewidth=1.2)
        groups = ["乙组减甲组", "丙组减甲组"]
        fig.subplots_adjust(left=.26)
        label = "均值差及 95% Bootstrap 区间"
    y = np.arange(len(groups))
    ax.errorbar(values, y, xerr=margin, fmt="o", color=BLUE, capsize=5)
    ax.set(xlabel=label, yticks=y, yticklabels=groups, ylim=(-.5,len(groups)-.5))
    labels = ["甲组","乙组","丙组"]
    save_example(kind, fig, ["组别","测量值"], ((a,v) for a, group in zip(labels,samples) for v in group))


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
    interval_comparison('effect-size')


if __name__ == "__main__":
    main()
