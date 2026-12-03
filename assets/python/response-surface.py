"""Reproduce the response-surface example from the Data Chart Guide.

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
from scipy.spatial import Delaunay
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'response-surface'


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


def colorbar(fig, image, label):
    axis=fig.add_axes([.88,.28,.02,.47])
    bar=fig.colorbar(image,cax=axis)
    bar.ax.tick_params(labelsize=9)
    bar.set_label(label,fontsize=11)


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


def response_surface():
    rng=np.random.default_rng(918)
    x,y=rng.uniform(-2,2,(2,75))
    target=7.5-.63*x**2-.82*y**2+.62*x*y+.55*x-.27*y+rng.normal(0,.24,len(x))

    def design(a,b):
        return np.column_stack((np.ones(a.size),a.ravel(),b.ravel(),(a*a).ravel(),(b*b).ravel(),(a*b).ravel()))

    coef=np.linalg.lstsq(design(x,y),target,rcond=None)[0]
    xx,yy=np.meshgrid(np.linspace(-2,2,37),np.linspace(-2,2,37))
    z=(design(xx,yy)@coef).reshape(xx.shape)
    covered = Delaunay(np.c_[x, y]).find_simplex(np.c_[xx.ravel(), yy.ravel()]) >= 0
    z = np.where(covered.reshape(xx.shape), z, np.nan)
    floor=min(0,np.nanmin(z))
    fig,ax=spatial_axes()
    image=ax.plot_surface(xx,yy,z,cmap="viridis",alpha=.75,rstride=2,cstride=2)
    ax.contour(xx,yy,z,zdir="z",offset=floor,cmap="viridis",linewidths=.9)
    ax.scatter(x,y,target,color=INK,s=8,depthshade=False,alpha=.55)
    ax.set(xlabel="因子 A（编码）",ylabel="因子 B（编码）",zlabel="预测响应",zlim=(floor,np.nanmax(z)+.6))
    colorbar(fig,image,"拟合响应")
    emit("response-surface",fig,["因子 A","因子 B","观测响应"],x,y,target)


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
    response_surface()


if __name__ == "__main__":
    main()
