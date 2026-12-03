"""Reproduce the scatter-matrix example from the Data Chart Guide.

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
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'scatter-matrix'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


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


def relation_sample():
    rng=np.random.default_rng(921)
    x=rng.normal(0,1,180)
    z=.75*x+rng.normal(0,.85,len(x))
    y=.9*x-.29*x**2+rng.normal(0,.54,len(x))
    return x,y,z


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


def scatter_matrix():
    x,y,z = relation_sample()
    fig,axes = plt.subplots(3,3,figsize=FIGURE_SIZE)
    fig.subplots_adjust(left=.10,right=.95,bottom=.16,top=.94,wspace=.25,hspace=.22)
    fields=["指标 A","指标 B","指标 C"]
    for i,a in enumerate([x,y,z]):
        for j,b in enumerate([x,y,z]):
            ax=axes[i,j]
            if i==j:
                ax.hist(a,bins=11,color="#678db1",edgecolor="white",lw=.65)
            else:
                ax.scatter(b,a,s=7,color=BLUE,alpha=.34)
            ax.tick_params(length=0,labelsize=9,labelbottom=i==2,labelleft=False)
            ax.spines[["top","right","left"]].set_visible(False)
            if i==2:
                ax.set_xlabel(fields[j],fontsize=11)
            if j==0:
                ax.set_ylabel(fields[i],fontsize=11)
    emit("scatter-matrix",fig,fields,x,y,z)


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
    scatter_matrix()


if __name__ == "__main__":
    main()
