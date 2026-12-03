"""Reproduce the taylor example from the Data Chart Guide.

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
SELECTED_EXAMPLE = 'taylor'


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


def taylor():
    rng=np.random.default_rng(852)
    y=rng.normal(0,1,165)
    predictions=[.8*y+rng.normal(0,.38,len(y)),1.18*y+rng.normal(0,.34,len(y)),.75*y+rng.normal(0,.89,len(y))]
    reference=y.std(ddof=1)
    fig=plt.figure(figsize=FIGURE_SIZE)
    ax=fig.add_subplot(projection="polar")
    fig.subplots_adjust(left=.10, bottom=.14, right=.78, top=.84)
    corr=np.array([1,.98,.9,.8,.6,.4,.2,0])
    ax.set_thetamin(0); ax.set_thetamax(90)
    ax.set_thetagrids(np.degrees(np.arccos(corr)), [f"{v:g}" for v in corr])
    ax.set_rticks(np.arange(0, 1.7, .3))
    ax.set_ylim(0,1.7)
    ax.plot(0, reference, "*", color=INK, ms=10, clip_on=False, label="观测")
    theta,r=np.meshgrid(np.linspace(0,np.pi/2,90),np.linspace(0,1.72,80))
    distance=np.sqrt(np.maximum(0,r*r+reference**2-2*r*reference*np.cos(theta)))
    ax.contour(theta,r,distance,levels=[.4,.8,1.2],colors="#afbdc9",linewidths=.85)
    for j,p in enumerate(predictions):
        ax.scatter(np.arccos(np.corrcoef(y,p)[0,1]),p.std(ddof=1),color=[BLUE,TEAL,RED][j],s=48,label=f"模型 {j+1}")
    ax.set_title("角度刻度为相关系数，径向为样本标准差",fontsize=13,pad=9)
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.06, .48), fontsize=11)
    emit("taylor",fig,["观测","模型1","模型2","模型3"],y,*predictions)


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
    taylor()


if __name__ == "__main__":
    main()
