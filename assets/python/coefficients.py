"""Reproduce the coefficients example from the Data Chart Guide.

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
SELECTED_EXAMPLE = 'coefficients'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


RED = "#9f3f39"


DASH = (0, (6, 3))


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


def coefficients():
    rng = np.random.default_rng(83)
    raw = rng.normal(size=(180, 4))
    outcome = 1.08 * raw[:, 0] + .57 * raw[:, 1] - .43 * raw[:, 2] + .025 * raw[:, 3] + rng.normal(0, .94, 180)
    x = (raw - raw.mean(axis=0)) / raw.std(axis=0, ddof=1)
    y = (outcome - outcome.mean()) / outcome.std(ddof=1)
    design = np.column_stack((np.ones(len(x)), x))
    estimates = np.linalg.lstsq(design, y, rcond=None)[0]
    df = len(x) - design.shape[1]
    variance = np.sum((y - design @ estimates) ** 2) / df
    se = np.sqrt(variance * np.diag(np.linalg.inv(design.T @ design)))[1:]
    margin = t.ppf(.975, df) * se
    terms = ["客流", "客单价", "退款率", "促销"]
    fig, ax = panel(grid_axis="x", margins=(.17, .94, .16, .92))
    ax.axvline(0, color=RED, linewidth=1.45, linestyle=DASH)
    ax.errorbar(estimates[1:], np.arange(4), xerr=margin, color=BLUE, fmt="o",
                markersize=8, linewidth=2, capsize=4, markerfacecolor="white", markeredgewidth=1.6)
    ax.set(xlabel="标准化系数（95% 置信区间）", yticks=np.arange(4), yticklabels=terms,
           ylim=(3.65, -.65), xlim=(-.53, .86))
    save_example("coefficients", fig, ["变量", "系数", "标准误", "95% 下界", "95% 上界"],
                 zip(terms, estimates[1:], se, estimates[1:] - margin, estimates[1:] + margin))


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
    coefficients()


if __name__ == "__main__":
    main()
