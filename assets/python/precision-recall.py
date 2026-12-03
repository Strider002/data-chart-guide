"""Reproduce the precision-recall example from the Data Chart Guide.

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
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.metrics import precision_recall_curve
from sklearn.metrics import roc_auc_score
from sklearn.metrics import roc_curve
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'precision-recall'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


BLUE = "#244e83"


TEAL = "#257265"


DASH = (0, (6, 3))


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


def classifier_curves():
    rng = np.random.default_rng(544)

    def sample(size):
        features = rng.normal(size=(size, 3))
        logit = -2.95 + 1.72 * features[:, 0] + 1.46 * features[:, 1] - .75 * features[:, 2]
        label = rng.binomial(1, 1 / (1 + np.exp(-logit)))
        return features, label

    train, train_y = sample(800)
    test, truth = sample(260)
    logistic = LogisticRegression().fit(train, train_y).predict_proba(test)[:, 1]
    baseline = test[:, 0]
    columns = ["实际标签", "逻辑回归分数", "单指标基线分数"]

    for mode in ("roc", "precision-recall"):
        fig, ax = panel()
        for label, score, color, style in [("逻辑回归", logistic, BLUE, "-"), ("单指标基线", baseline, TEAL, DASH)]:
            if mode == "roc":
                x, y, _ = roc_curve(truth, score)
                metric = f"AUC {roc_auc_score(truth, score):.2f}"
            else:
                y, x, _ = precision_recall_curve(truth, score)
                metric = f"AP {average_precision_score(truth, score):.2f}"
            ax.step(x, y, where="post", linewidth=2.05, color=color, linestyle=style,
                    label=f"{label} · {metric}")

        if mode == "roc":
            ax.plot([0, 1], [0, 1], color=RED, linewidth=1.35, linestyle=":", label="随机排序参考")
            ax.set(xlabel="假正率", ylabel="真正率")
            ax.legend(frameon=False, loc="lower right")
        else:
            positive_rate = truth.mean()
            ax.axhline(positive_rate, color=RED, linewidth=1.35, linestyle=":", label=f"正例率 · {positive_rate:.0%}")
            ax.set(xlabel="召回率", ylabel="精确率")
            ax.legend(frameon=False, loc="upper right")
        ax.set(xlim=(0, 1.02), ylim=(0, 1.04), xticks=np.linspace(0, 1, 6), yticks=np.linspace(0, 1, 6))
        save_example(mode, fig, columns, zip(truth, logistic, baseline))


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
    classifier_curves()


if __name__ == "__main__":
    main()
