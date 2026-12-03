"""Reproduce the interval-envelope-3d example from the Data Chart Guide.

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
from scipy.stats import t
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'interval-envelope-3d'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


TEAL = "#257265"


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


def interval_envelope():
    rng=np.random.default_rng(827)
    a,b=np.meshgrid(np.linspace(-1.5,1.5,7),np.linspace(-1.5,1.5,7))
    x=np.c_[np.ones(a.size),a.ravel(),b.ravel(),(a*b).ravel()]
    y=x @ [4.2,1.2,-.74,.62]+rng.normal(0,.43,len(x))
    inverse=np.linalg.inv(x.T@x)
    beta=np.linalg.lstsq(x,y,rcond=None)[0]
    df=len(x)-x.shape[1]
    s=np.sqrt(np.sum((y-x@beta)**2)/df)
    grid=np.linspace(-1.5,1.5,28)
    gx,gy=np.meshgrid(grid,grid)
    design=np.c_[np.ones(gx.size),gx.ravel(),gy.ravel(),(gx*gy).ravel()]
    pred=(design@beta).reshape(gx.shape)
    h=np.einsum("ij,jk,ik->i",design,inverse,design).reshape(gx.shape)
    margin=t.ppf(.975,df)*s*np.sqrt(1+h)
    fig,ax=spatial_axes()
    ax.plot_surface(gx,gy,pred-margin,color=TEAL,alpha=.27,rstride=2,cstride=2)
    ax.plot_surface(gx,gy,pred+margin,color=TEAL,alpha=.27,rstride=2,cstride=2)
    ax.plot_wireframe(gx,gy,pred,color=BLUE,rstride=4,cstride=4,lw=.8)
    ax.set(xlabel="因素 A",ylabel="因素 B",zlabel="响应")
    emit("interval-envelope-3d",fig,["因素 A","因素 B","响应"],a.ravel(),b.ravel(),y)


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
    interval_envelope()


if __name__ == "__main__":
    main()
