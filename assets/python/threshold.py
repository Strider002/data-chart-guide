"""Reproduce the threshold example from the Data Chart Guide.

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
SELECTED_EXAMPLE = 'threshold'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


BLUE = "#244e83"


TEAL = "#257265"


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


def score_sample():
    rng = np.random.default_rng(219)
    design = rng.normal(size=(840,3))
    p = expit(design @ [1.5,-.9,.74]-.85)
    y = rng.binomial(1,p)
    fitted = LogisticRegression().fit(design[:520],y[:520])
    return y[520:],fitted.predict_proba(design[520:])[:,1]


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


def emit(slug, fig, labels, *columns):
    save_example(slug, fig, labels, zip(*columns))


def score_curves(kind):
    y,p=score_sample()
    fig,ax=panel()
    if kind in ("threshold","ks"):
        threshold=np.r_[0,np.sort(np.unique(p)),1]
        hits=p[None,:]>=threshold[:,None]
        tpr=hits[:,y==1].mean(axis=1)
        fpr=hits[:,y==0].mean(axis=1)
        ax.plot(threshold,tpr,color=BLUE,lw=2,label="真正率")
        if kind=="threshold":
            specificity=1-fpr
            ax.plot(threshold,specificity,color=TEAL,ls="--",lw=2,label="真负率")
            ax.axvline(.5,color=MUTED,ls=":",lw=1)
        else:
            ax.plot(threshold,fpr,color=RED,ls="--",lw=2,label="假正率")
            i=np.argmax(tpr-fpr)
            ax.vlines(threshold[i],fpr[i],tpr[i],color=INK,lw=2,label="最大距离")
        ax.set(xlabel="分类阈值",ylabel="组内比例",xlim=(0,1),ylim=(0,1.025))
        ax.yaxis.set_major_formatter(PercentFormatter(1))
    else:
        d=y[np.argsort(p)[::-1]]
        x=np.arange(1,len(d)+1)/len(d)
        cumulative=d.cumsum()/d.sum()
        if kind=="gains":
            ax.plot(np.r_[0,x],np.r_[0,cumulative],color=BLUE,lw=2,label="模型排序")
            ax.plot([0,1],[0,1],color=MUTED,ls="--",label="随机排序参考")
            ax.set(ylabel="累计覆盖的正例比例",ylim=(0,1.025))
            ax.yaxis.set_major_formatter(PercentFormatter(1))
        else:
            ax.plot(x[x>=.05],(cumulative/x)[x>=.05],color=BLUE,lw=2,label="累计提升倍数")
            ax.axhline(1,color=MUTED,ls="--",label="随机排序参考")
            ax.set(ylabel="相对随机排序的倍数",ylim=(0,None))
        ax.set(xlabel="按分数从高到低覆盖的样本比例",xlim=(0,1))
        ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(frameon=False,loc="best",fontsize=12)
    emit(kind,fig,["实际标签","样本外概率"],y,p)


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
    score_curves('threshold')


if __name__ == "__main__":
    main()
