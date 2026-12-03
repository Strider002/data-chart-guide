"""Reproduce the marginal-scatter example from the Data Chart Guide.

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
SELECTED_EXAMPLE = 'marginal-scatter'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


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


def scatter_groups(kind):
    rng=np.random.default_rng(52)
    group=np.repeat([0,1,2],62)
    x=rng.normal(group*.7,1.05)
    y=np.array([.72,.08,-.62])[group]*x+group*1.5+rng.normal(0,.60,len(x))
    fig=plt.figure(figsize=FIGURE_SIZE)
    if kind=="marginal-scatter":
        layout=fig.add_gridspec(4,4,wspace=.10,hspace=.10,left=.15,bottom=.16,right=.95,top=.94)
        ax=fig.add_subplot(layout[1:,:3]); hx=fig.add_subplot(layout[0,:3],sharex=ax); hy=fig.add_subplot(layout[1:,3],sharey=ax)
        ax.scatter(x,y,color=BLUE,s=17,alpha=.58)
        hx.hist(x,bins=15,color="#678aaf"); hy.hist(y,bins=15,orientation="horizontal",color="#678aaf")
        hx.tick_params(labelbottom=False,labelleft=False); hy.tick_params(labelbottom=False,labelleft=False)
        ax.set(xlabel="指标 X",ylabel="指标 Y")
    else:
        axes=fig.subplots(1,3,sharex=True,sharey=True)
        fig.subplots_adjust(left=.13,bottom=.19,right=.95,top=.86,wspace=.15)
        for i,ax in enumerate(axes):
            q=group==i
            ax.scatter(x[q],y[q],color=[BLUE,TEAL,RED][i],s=18,alpha=.7)
            ax.set(title=f"组 {i+1}",xlabel="指标 X")
        axes[0].set_ylabel("指标 Y")
    emit(kind,fig,["组","X","Y"],group+1,x,y)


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
    scatter_groups('marginal-scatter')


if __name__ == "__main__":
    main()
