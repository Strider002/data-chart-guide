"""Reproduce the forecast-fan example from the Data Chart Guide.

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
from scipy.stats import norm
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'forecast-fan'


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


def fan():
    rng=np.random.default_rng(553)
    history=np.zeros(30)
    history[0]=52
    for i in range(1,len(history)):
        history[i]=51+.78*(history[i-1]-51)+rng.normal(0,2.2)
    horizon=np.arange(1,13)
    predicted=51+.78**horizon*(history[-1]-51)
    sigma=2.2*np.sqrt((1-.78**(2*horizon))/(1-.78**2))
    fig,ax=panel(grid_axis="y")
    bounds=[]
    for probability,color in [(.95,"#e6eff8"),(.8,"#bcd3ed"),(.5,"#85add4")]:
        margin=norm.ppf((1+probability)/2)*sigma
        ax.fill_between(30+horizon,predicted-margin,predicted+margin,
                        facecolor=color,edgecolor="#7195bb",linewidth=.75,label=f"{probability:.0%} 预测区间")
        bounds.extend([predicted-margin,predicted+margin])
    ax.plot(np.arange(1,31),history,color=BLUE,linewidth=1.6)
    ax.plot(30+horizon,predicted,color=RED,ls="--",linewidth=1.7)
    ax.axvline(30.5,color=MUTED,ls=":")
    ax.set(xlabel="时序期数",ylabel="一次未来观测",xlim=(1,43))
    ax.legend(frameon=False,fontsize=10,loc="upper left")
    rows=[(i,y,"","","","","","","") for i,y in enumerate(history,1)]
    rows.extend((i,"",p,*b) for i,p,*b in zip(30+horizon,predicted,*bounds))
    save_example("forecast-fan",fig,["期","观测","点预测","95%下","95%上","80%下","80%上","50%下","50%上"],rows)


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
    fan()


if __name__ == "__main__":
    main()
