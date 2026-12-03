"""Reproduce the unit-sphere-directions example from the Data Chart Guide.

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
from matplotlib.ticker import MaxNLocator
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'unit-sphere-directions'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


BLUE = "#244e83"


TEAL = "#257265"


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


def spatial_axes(*, square=False):
    fig=plt.figure(figsize=FIGURE_SIZE)
    ax=fig.add_axes([.07,.085,.79,.87],projection="3d",proj_type="ortho")
    ax.view_init(elev=27,azim=-58)
    ax.set_box_aspect((1,1,1 if square else .74))
    for axis in (ax.xaxis,ax.yaxis,ax.zaxis):
        axis.pane.set_facecolor("#f2f6fa")
        axis.pane.set_edgecolor(LINE)
        axis.set_tick_params(labelsize=10,pad=1)
        axis.labelpad=7
        axis.set_major_locator(MaxNLocator(nbins=5))
    return fig,ax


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


def unit_sphere():
    rng=np.random.default_rng(68)
    directions=np.r_[rng.normal([.8,0,1],.37,(65,3)),rng.normal([-.7,-.55,.60],.40,(65,3))]
    unit=directions/np.linalg.norm(directions,axis=1,keepdims=True)
    a,b=np.meshgrid(np.linspace(0,2*np.pi,40),np.linspace(0,np.pi,24))
    fig,ax=spatial_axes(square=True)
    ax.plot_wireframe(np.cos(a)*np.sin(b),np.sin(a)*np.sin(b),np.cos(b),rstride=4,cstride=5,color=MUTED,alpha=.26,lw=.55)
    for d,c,m in [(unit[:65],BLUE,"o"),(unit[65:],TEAL,"s")]:
        ax.scatter(*d.T,color=c,marker=m,s=18,alpha=.75,depthshade=False)
    ax.set(xlabel="单位方向 x",ylabel="单位方向 y",zlabel="单位方向 z",xlim=(-1,1),ylim=(-1,1),zlim=(-1,1))
    emit("unit-sphere-directions",fig,["原向量 x","原向量 y","原向量 z"],*directions.T)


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
    unit_sphere()


if __name__ == "__main__":
    main()
