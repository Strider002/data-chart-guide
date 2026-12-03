"""Reproduce the binned-relationship example from the Data Chart Guide.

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
from matplotlib.patches import Ellipse
from scipy.stats import chi2
from scipy.stats import gaussian_kde
from statsmodels.nonparametric.smoothers_lowess import lowess
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'binned-relationship'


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


def relation_sample():
    rng=np.random.default_rng(921)
    x=rng.normal(0,1,180)
    z=.75*x+rng.normal(0,.85,len(x))
    y=.9*x-.29*x**2+rng.normal(0,.54,len(x))
    return x,y,z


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


def relationship(kind):
    x,y,z=relation_sample()
    fig,ax=panel()
    if kind=="bubble":
        size=(z[:38]+4.2)*26
        ax.scatter(x[:38],y[:38],s=size,facecolor="#6f9dbf",edgecolor=BLUE,alpha=.62)
        for value in [50,100,150]:
            ax.scatter([],[],s=value,facecolor="#6f9dbf",edgecolor=BLUE,alpha=.62,label=f"{value//2} 单位")
        ax.legend(title="第三变量",frameon=False,fontsize=10,title_fontsize=11,loc="lower right")
    elif kind=="density-contour":
        grid=np.mgrid[-3:3:90j,-3.5:2.5:90j]
        kde=gaussian_kde(np.vstack([x,y]))
        d=kde(grid.reshape(2,-1)).reshape(grid.shape[1:])
        colors=ax.contour(*grid,d,levels=6,cmap="Blues")
        ax.scatter(x,y,s=9,color=BLUE,alpha=.20)
        ax.clabel(colors,fontsize=9,fmt="%.02f")
    elif kind=="ellipse":
        ax.scatter(x,y,s=18,color=BLUE,alpha=.5)
        values,vectors=np.linalg.eigh(np.cov(x,y))
        angle=np.degrees(np.arctan2(vectors[1,-1],vectors[0,-1]))
        width,height=2*np.sqrt(values[::-1]*chi2.ppf(.95,2))
        ax.add_patch(Ellipse((x.mean(),y.mean()),width,height,angle=angle,fill=False,edgecolor=RED,linewidth=1.7))
        ax.set_aspect("equal",adjustable="datalim")
    elif kind=="binned-relationship":
        ax.scatter(x,y,color=BLUE,s=13,alpha=.29)
        order=np.argsort(x)
        subsets=np.array_split(order,8)
        mean=[y[ix].mean() for ix in subsets]
        xx=[x[ix].mean() for ix in subsets]
        lo,hi=np.array([np.quantile(y[ix],[.25,.75]) for ix in subsets]).T
        ax.vlines(xx,lo,hi,color=RED,lw=1.5)
        ax.scatter(xx,mean,marker="D",color=RED,s=35,label="箱内均值")
        ax.legend(frameon=False,loc="lower right")
    else:
        ax.scatter(x,y,color=BLUE,s=15,alpha=.37)
        smooth=lowess(y,x,frac=.34)
        ax.plot(*smooth.T,color=RED,lw=2.1,label="LOWESS")
        ax.legend(frameon=False,loc="lower right")
    ax.set(xlabel="解释变量 x",ylabel="响应 y")
    if kind=="bubble":
        emit(kind,fig,["解释变量","响应","第三变量"],x[:38],y[:38],size/2)
    else:
        emit(kind,fig,["解释变量","响应"],x,y)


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
    relationship('binned-relationship')


if __name__ == "__main__":
    main()
