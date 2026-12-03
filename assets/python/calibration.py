"""Reproduce the calibration example from the Data Chart Guide.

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
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'calibration'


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


def calibration_plot():
    rng = np.random.default_rng(292)

    def simulate(n):
        features = rng.normal(size=(n, 3))
        prob = expit(-.31 + features @ [1.62, -.81, .48])
        return features, rng.binomial(1, prob)

    train, labels = simulate(1400)
    test, truth = simulate(1600)
    scores = LogisticRegression().fit(train, labels).decision_function(test)
    original, sharpened = expit(scores), expit(2.35 * scores)
    fig, (ax, counts) = plt.subplots(2, 1, sharex=True, figsize=FIGURE_SIZE,
                                      gridspec_kw={"height_ratios": (3, 1)})
    fig.subplots_adjust(left=.15, right=.95, top=.94, bottom=.15, hspace=.17)
    edges = np.linspace(0, 1, 11)
    ax.plot([0, 1], [0, 1], color=MUTED, linestyle=":", linewidth=1.35, label="理想校准")
    for label, probs, color, marker, style, offset in [
        ("逻辑回归", original, BLUE, "o", "-", -.017),
        ("放大置信程度", sharpened, RED, "s", "--", .017),
    ]:
        bin_id = np.digitize(probs, edges[1:-1])
        n = np.bincount(bin_id, minlength=10)
        pred_sum = np.bincount(bin_id, weights=probs, minlength=10)
        obs_sum = np.bincount(bin_id, weights=truth, minlength=10)
        shown = n > 0
        ax.plot(pred_sum[shown] / n[shown], obs_sum[shown] / n[shown],
                marker=marker, markersize=4.5, color=color, linestyle=style, linewidth=1.7, label=label)
        centers = (edges[:-1] + edges[1:]) / 2
        counts.bar(centers + offset, n, width=.031, color=color, alpha=.75,
                   hatch="//" if color == RED else None)
    ax.set(ylabel="实际正例比例", ylim=(0, 1.04), yticks=(0, .25, .5, .75, 1))
    ax.legend(loc="upper left", frameon=False, fontsize=12)
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    counts.xaxis.set_major_formatter(PercentFormatter(1))
    counts.set(xlabel="预测概率", ylabel="箱内样本数", xlim=(0, 1), xticks=np.linspace(0, 1, 6))
    for part in (ax, counts):
        part.set_axisbelow(True)
        part.grid(axis="y", color=LINE, linewidth=.75)
        part.spines[["top", "right"]].set_visible(False)
        part.tick_params(length=0, labelsize=13)
    save_example("calibration", fig, ["实际标签", "原始预测概率", "置信程度放大后的概率"],
                 zip(truth, original, sharpened))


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
    calibration_plot()


if __name__ == "__main__":
    main()
