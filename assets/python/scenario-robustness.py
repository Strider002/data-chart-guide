"""Reproduce the scenario-robustness example from the Data Chart Guide.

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
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'scenario-robustness'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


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


def decision_matrix(kind):
    rng=np.random.default_rng(430)
    scores=np.clip(rng.normal([72,66,84,70],[15,10,8,16],(6,4)),0,100)
    weights=rng.dirichlet([2,2,2,2],160)
    labels=[f"方案 {i+1}" for i in range(6)]
    fig,ax=panel()
    if kind=="decision-matrix":
        ax.grid(False)
        im=ax.imshow(scores,cmap="Blues",vmin=0,vmax=100,aspect="auto")
        for (i,j),v in np.ndenumerate(scores):
            ax.text(j,i,f"{v:.0f}",ha="center",va="center",color="white" if v>67 else INK,fontsize=13)
        ax.set(xticks=range(4),xticklabels=["成本","可靠性","速度","维护性"],yticks=range(6),yticklabels=labels)
        fig.colorbar(im,ax=ax,pad=.025).set_label("同尺度效用分")
        headers=["方案","成本效用","可靠性","速度","维护性"]
        rows=((name,*v) for name,v in zip(labels,scores))
    else:
        utilities=weights@scores.T
        counts=np.bincount(utilities.argmax(axis=1),minlength=6)
        ax.barh(range(6),counts/len(weights),color=BLUE)
        ax.xaxis.set_major_formatter(PercentFormatter(1))
        ax.set(xlabel="权重情景中成为第一名的比例",yticks=range(6),yticklabels=labels,xlim=(0,1.01))
        headers=["权重情景",*[f"权重{i+1}" for i in range(4)],*labels]
        rows=((i,*w,*row) for i,(w,row) in enumerate(zip(weights,utilities),1))
    save_example(kind,fig,headers,rows)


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
    decision_matrix('scenario-robustness')


if __name__ == "__main__":
    main()
