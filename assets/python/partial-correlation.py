"""Reproduce the partial-correlation example from the Data Chart Guide.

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
SELECTED_EXAMPLE = 'partial-correlation'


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


def emit(slug, fig, labels, *columns):
    save_example(slug, fig, labels, zip(*columns))


def relationship_controls(kind):
    rng=np.random.default_rng(62)
    z=rng.normal(size=170)
    x=z+rng.normal(size=len(z))
    y=.75*x+.9*z+rng.normal(0,1,len(z))
    w=.63*x+rng.normal(size=len(z))
    variables=np.c_[x,y,z,w]
    fig,ax=panel()
    if kind=="partial-correlation":
        precision=np.linalg.inv(np.corrcoef(variables,rowvar=False))
        partial=-precision/np.sqrt(np.outer(precision.diagonal(),precision.diagonal()))
        np.fill_diagonal(partial,1)
        ax.grid(False)
        image=ax.imshow(partial,vmin=-1,vmax=1,cmap="RdBu")
        ax.set(xticks=range(4),yticks=range(4),xticklabels=["X","Y","Z","W"],yticklabels=["X","Y","Z","W"])
        for (i,j),value in np.ndenumerate(partial):
            ax.text(j,i,f"{value:.2f}",ha="center",va="center",fontsize=12,color="white" if abs(value)>.70 else INK)
        fig.colorbar(image,ax=ax,pad=.03)
    else:
        design=np.c_[np.ones(len(z)),z,w]
        residuals=variables[:,:2]-design@np.linalg.lstsq(design,variables[:,:2],rcond=None)[0]
        a,b=residuals.T
        grid=np.array([a.min(),a.max()])
        ax.scatter(a,b,color=BLUE,alpha=.6,s=22)
        ax.plot(grid,np.polyval(np.polyfit(a,b,1),grid),color=RED,lw=1.7)
        ax.set(xlabel="X 对 Z、W 回归后的残差",ylabel="Y 对 Z、W 回归后的残差")
    emit(kind,fig,["X","Y","Z","W"],x,y,z,w)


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
    relationship_controls('partial-correlation')


if __name__ == "__main__":
    main()
