"""Reproduce the sankey example from the Data Chart Guide.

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
from matplotlib.patches import PathPatch
from matplotlib.patches import Rectangle
from matplotlib.path import Path
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'sankey'


INK = "#172538"


MUTED = "#455469"


BLUE = "#244e83"


TEAL = "#257265"


GOLD = "#9a6825"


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


def sankey():
    counts=np.array([[35,13,5],[9,23,15],[4,9,27]])
    labels_left=["甲","乙","丙"]
    labels_right=["留下","转组","退出"]
    palette=[BLUE,TEAL,GOLD]
    width=counts/counts.sum()*.82
    left=np.r_[.02,np.cumsum(width.sum(axis=1))[:-1]+.02]+np.arange(3)*.055
    right=np.r_[.02,np.cumsum(width.sum(axis=0))[:-1]+.02]+np.arange(3)*.055
    fig,ax=panel()
    for i in range(3):
        ax.add_patch(Rectangle((.08,left[i]),.035,width[i].sum(),color=palette[i]))
        ax.text(.065,left[i]+width[i].sum()/2,labels_left[i],ha="right",va="center")
        ax.add_patch(Rectangle((.88,right[i]),.035,width[:,i].sum(),color=MUTED))
        ax.text(.93,right[i]+width[:,i].sum()/2,labels_right[i],ha="left",va="center")
    for i,row in enumerate(width):
        for j,w in enumerate(row):
            y=left[i]+row[:j].sum()
            z=right[j]+width[:i,j].sum()
            points=[(.115,y),(.38,y),(.60,z),(.88,z),(.88,z+w),(.60,z+w),(.38,y+w),(.115,y+w),(.115,y)]
            codes=[Path.MOVETO,*([Path.CURVE4]*3),Path.LINETO,*([Path.CURVE4]*3),Path.CLOSEPOLY]
            ax.add_patch(PathPatch(Path(points,codes),facecolor=palette[i],edgecolor="none",alpha=.44))
    ax.set(xlim=(0,1.04),ylim=(0,1),xticks=[],yticks=[])
    ax.set_axis_off()
    save_example("sankey",fig,["起点","终点","人数"],((a,b,counts[i,j]) for i,a in enumerate(labels_left) for j,b in enumerate(labels_right)))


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
    sankey()


if __name__ == "__main__":
    main()
