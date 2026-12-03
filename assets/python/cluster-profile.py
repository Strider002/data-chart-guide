"""Reproduce the cluster-profile example from the Data Chart Guide.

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
from matplotlib.colors import TwoSlopeNorm
from sklearn.cluster import KMeans
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'cluster-profile'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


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


def cluster_heatmap(kind):
    x,_=cluster_data()
    labels=KMeans(n_clusters=3,n_init=10,random_state=54).fit_predict(x)
    fig,ax=panel(margins=(.17,.92,.16,.93))
    ax.grid(False)
    if kind=="cluster-profile":
        matrix=np.stack([x[labels==i].mean(axis=0) for i in range(3)])
        vmin,vmax=-1.65,1.65
        names=list("ABCD")
        row_names=["簇 1","簇 2","簇 3"]
        columns=["簇",*names]
        rows=((i+1,*v) for i,v in enumerate(matrix))
    else:
        corr=np.corrcoef(x,rowvar=False)
        eig,vec=np.linalg.eigh(corr)
        matrix=vec[:,::-1][:,:3]*np.sqrt(eig[::-1][:3])
        for j in range(matrix.shape[1]):
            dominant=np.argmax(np.abs(matrix[:,j]))
            if matrix[dominant,j]<0:
                matrix[:,j]*=-1
        vmin,vmax=-1,1
        names=["PC1","PC2","PC3"]
        row_names=list("ABCD")
        columns=["变量",*names]
        rows=((name,*v) for name,v in zip(row_names,matrix))
    image=ax.imshow(matrix,cmap="RdBu",aspect="auto",norm=TwoSlopeNorm(vmin=vmin,vcenter=0,vmax=vmax))
    for (i,j),v in np.ndenumerate(matrix):
        ax.text(j,i,f"{v:.2f}",ha="center",va="center",color="white" if abs(v)>.65*vmax else INK,fontsize=12)
    ax.set(xticks=np.arange(matrix.shape[1]),xticklabels=names,
           yticks=np.arange(matrix.shape[0]),yticklabels=row_names)
    fig.colorbar(image,ax=ax,pad=.025)
    save_example(kind,fig,columns,rows)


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
    cluster_heatmap('cluster-profile')


if __name__ == "__main__":
    main()
