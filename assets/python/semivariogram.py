"""Reproduce the semivariogram example from the Data Chart Guide.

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
from scipy.spatial.distance import cdist
from scipy.spatial.distance import pdist
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'semivariogram'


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


def spatial_data():
    rng=np.random.default_rng(460)
    coords=rng.uniform(0,10,(56,2))
    covariance=np.exp(-cdist(coords,coords)/2.5)
    values=rng.multivariate_normal(np.zeros(len(coords)),covariance+.17*np.eye(len(coords)))
    return coords,values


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


def panel(*, grid_axis="both", margins=(.15, .95, .17, .93)):
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    left, right, bottom, top = margins
    fig.subplots_adjust(left=left, right=right, bottom=bottom, top=top)
    ax.set_axisbelow(True)
    ax.grid(axis=grid_axis, color=LINE, linewidth=.72)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(length=0, pad=7)
    return fig, ax


def spatial_prediction(kind):
    points,y=spatial_data()
    if kind=="semivariogram":
        distance=pdist(points)
        gamma=.5*pdist(y[:,None],metric="sqeuclidean")
        edges=np.linspace(0,10,12)
        ids=np.digitize(distance,edges)-1
        n=np.array([np.sum(ids==i) for i in range(len(edges)-1)])
        d=np.array([distance[ids==i].mean() for i in range(len(n))])
        estimate=np.array([gamma[ids==i].mean() for i in range(len(n))])
        fig,ax=panel()
        ax.scatter(d,estimate,color=BLUE,s=18+75*n/n.max(),label="经验半方差")
        k=np.linspace(0,10,110)
        ax.plot(k,1.17-np.exp(-k/2.5),color=RED,ls="--",label="生成模型")
        ax.set(xlabel="点对间距（公里）",ylabel="半方差",ylim=(0,None))
        ax.legend(frameon=False)
    else:
        coordinates=np.linspace(0,10,52)
        x,z=np.meshgrid(coordinates,coordinates)
        grid=np.c_[x.ravel(),z.ravel()]
        cov=np.exp(-cdist(points,points)/2.5)+np.eye(len(points))*.17
        crossing=np.exp(-cdist(points,grid)/2.5)
        solved=np.linalg.solve(cov,crossing)
        prediction=(y@solved).reshape(x.shape)
        uncertainty=np.sqrt(np.maximum(0,1-np.sum(crossing*solved,axis=0))).reshape(x.shape)
        fig,axes=plt.subplots(1,2,figsize=FIGURE_SIZE,sharex=True,sharey=True)
        fig.subplots_adjust(left=.13, right=.94, bottom=.14, top=.91, wspace=.39)
        for ax,field,variation,label in zip(axes,[prediction,uncertainty],["RdBu","viridis"],["潜在场预测","预测标准差"]):
            im=ax.pcolormesh(x,z,field,cmap=variation,shading="auto")
            ax.scatter(*points.T,s=9,facecolor="white",edgecolor=INK,lw=.48)
            ax.set(title=label,xlabel="东向（公里）",aspect="equal")
            fig.colorbar(im,ax=ax,pad=.03,shrink=.73)
        axes[0].set_ylabel("北向（公里）")
    emit(kind,fig,["东向","北向","观测"],*points.T,y)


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
    spatial_prediction('semivariogram')


if __name__ == "__main__":
    main()
