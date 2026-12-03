"""Reproduce the cluster-stability example from the Data Chart Guide.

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
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'cluster-stability'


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


def cluster_stability(kind):
    x,origin=cluster_data()
    rng=np.random.default_rng(845)
    k_range=range(2,7) if kind=="cluster-stability" else [3]
    assignments={}
    for k in k_range:
        predictions=[]
        for i in range(14):
            train=rng.choice(len(x),77,replace=False)
            model=KMeans(n_clusters=k,n_init=7,random_state=i).fit(x[train])
            predictions.append(model.predict(x))
        assignments[k]=np.asarray(predictions)
    fig,ax=panel()
    if kind=="cluster-stability":
        rows=[]
        for k,labels in assignments.items():
            scores=[adjusted_rand_score(a,b) for a,b in zip(labels[::2],labels[1::2])]
            rows.extend((k,i+1,v) for i,v in enumerate(scores))
        for k in k_range:
            values=[r[-1] for r in rows if r[0]==k]
            ax.scatter([k]*len(values),values,color=BLUE,alpha=.64,s=23)
            ax.scatter(k,np.median(values),color=RED,marker="D",s=32)
        ax.set(xlabel="候选簇数",ylabel="独立子样本拟合的配对 ARI",xticks=list(k_range),ylim=(0,1.05))
        header=["簇数","配对编号","ARI"]
    else:
        labels=assignments[3]
        matrix=(labels[:,:,None]==labels[:,None,:]).mean(axis=0)
        order=np.argsort(origin,kind="stable")
        im=ax.imshow(matrix[np.ix_(order,order)],vmin=0,vmax=1,cmap="Blues")
        ax.grid(False)
        fig.colorbar(im,ax=ax,pad=.025).set_label("同簇频率")
        ax.set(xlabel="按模拟组排序的样本",ylabel="同一排序的样本")
        header=["排序位置",*[f"运行{i+1}" for i in range(len(labels))]]
        rows=((i+1,*labels[:,j]) for i,j in enumerate(order))
    save_example(kind,fig,header,rows)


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
    cluster_stability('cluster-stability')


if __name__ == "__main__":
    main()
