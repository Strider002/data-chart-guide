"""Reproduce the mcmc-rank example from the Data Chart Guide.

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
from scipy.stats import rankdata
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'mcmc-rank'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


RED = "#9f3f39"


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


def mcmc_rank():
    rng=np.random.default_rng(842)
    chains=[]
    for shift in [0,0,0,.75]:
        x=np.zeros(210)
        for k in range(1,len(x)):
            x[k]=.50*x[k-1]+rng.normal(0,np.sqrt(.75))
        chains.append(x[30:]+shift)
    chains=np.asarray(chains)
    ranks=rankdata(chains.ravel()).reshape(chains.shape)
    edges=np.linspace(.5,chains.size+.5,13)
    fig,axes=plt.subplots(2,2,figsize=FIGURE_SIZE,sharex=True,sharey=True)
    fig.subplots_adjust(left=.13,right=.95,bottom=.15,top=.91,hspace=.34)
    for j,ax in enumerate(axes.flat):
        ax.hist(ranks[j],bins=edges,color=RED if j==3 else BLUE,edgecolor="white")
        ax.axhline(chains.shape[1]/12,color=MUTED,ls="--",lw=1)
        ax.set_title(f"链 {j+1}",fontsize=12)
    fig.supxlabel("所有链合并后的秩",fontsize=13)
    fig.supylabel("箱内次数",fontsize=13)
    emit("mcmc-rank",fig,[f"链{i+1}" for i in range(4)],*chains)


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
    mcmc_rank()


if __name__ == "__main__":
    main()
