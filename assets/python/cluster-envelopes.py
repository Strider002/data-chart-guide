"""Reproduce the cluster-envelopes example from the Data Chart Guide.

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
from matplotlib.patches import Polygon
from scipy.cluster.hierarchy import cophenet
from scipy.cluster.hierarchy import linkage
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist
from scipy.spatial.distance import squareform
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'cluster-envelopes'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


BLUE = "#244e83"


RED = "#9f3f39"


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


def cluster_data():
    rng=np.random.default_rng(689)
    labels=np.repeat(np.arange(3),35)
    centers=np.array([[-1.6,.6,1.4,.3],[.4,-1.4,-.9,1.2],[1.4,1.1,-.3,-1.35]])
    values=centers[labels]+rng.normal(0,.67,(len(labels),4))
    return (values-values.mean(axis=0))/values.std(axis=0,ddof=1), labels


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


def geometric_view(kind):
    x,origin=cluster_data()
    fig,ax=panel()
    if kind=="cophenetic":
        distances=pdist(x)
        r,c=cophenet(linkage(x,method="average"),distances)
        ax.scatter(distances,c,alpha=.22,color=BLUE,s=13)
        ax.plot([0,max(distances)],[0,max(distances)],color=RED,ls="--")
        ax.set(xlabel="样本对原始距离",ylabel=f"合并高度（相关 {r:.2f}）")
        emit(kind,fig,["原始距离","树上距离"],distances,c)
    else:
        if kind=="mds":
            n=len(x); distances=squareform(pdist(x))
            center=np.eye(n)-np.ones((n,n))/n
            eig,vec=np.linalg.eigh(-.5*center@(distances**2)@center)
            coords=vec[:,-2:][:,::-1]*np.sqrt(eig[-2:][::-1])
        else:
            coords=PCA(2).fit_transform(x)
            origin=KMeans(n_clusters=3,n_init=10,random_state=42).fit_predict(coords)
        for i,c in enumerate((BLUE,TEAL,GOLD)):
            selected=coords[origin==i]
            ax.scatter(*selected.T,color=c,alpha=.68,s=22,label=f"组 {i+1}",marker=["o","s","^"][i])
            if kind=="cluster-envelopes" and len(selected)>=3:
                hull=ConvexHull(selected)
                ax.add_patch(Polygon(selected[hull.vertices],closed=True,facecolor=c,alpha=.13,edgecolor=c))
        ax.set(xlabel="二维坐标 1",ylabel="二维坐标 2",aspect="equal")
        ax.legend(frameon=False,fontsize=10)
        emit(kind,fig,["组","坐标 1","坐标 2"],origin+1,*coords.T)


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
    geometric_view('cluster-envelopes')


if __name__ == "__main__":
    main()
