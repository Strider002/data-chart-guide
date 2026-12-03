"""Reproduce the orthogonal-slices example from the Data Chart Guide.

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
from matplotlib.colors import Normalize
from matplotlib.ticker import MaxNLocator
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'orthogonal-slices'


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


def orthogonal_slices():
    g=np.linspace(-2.1,2.1,19)
    u,v,w=np.meshgrid(g,g,g,indexing="ij")
    field=np.exp(-((u-.65)**2+(v+.4)**2+w*w)/.9)+.8*np.exp(-((u+.65)**2+(v-.5)**2+(w-.7)**2)/.50)
    i,j,k=10,7,11
    fig,ax=spatial_axes(square=True)
    cm=plt.get_cmap("viridis")
    scale=Normalize(0,field.max())
    for x,y,z,vals in [(u[i],v[i],w[i],field[i]),(u[:,j],v[:,j],w[:,j],field[:,j]),(u[:,:,k],v[:,:,k],w[:,:,k],field[:,:,k])]:
        ax.plot_surface(x,y,z,facecolors=cm(scale(vals)),rstride=1,cstride=1,shade=False,alpha=.79)
    colorbar(fig,plt.cm.ScalarMappable(norm=scale,cmap=cm),"场强")
    ax.set(xlabel="x",ylabel="y",zlabel="z")
    emit("orthogonal-slices",fig,["x","y","z","场强"],u.ravel(),v.ravel(),w.ravel(),field.ravel())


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
    orthogonal_slices()


if __name__ == "__main__":
    main()
