"""Reproduce the forecast-origin example from the Data Chart Guide.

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
SELECTED_EXAMPLE = 'forecast-origin'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


BLUE = "#244e83"


TEAL = "#257265"


RED = "#9f3f39"


GOLD = "#9a6825"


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


def backtest():
    rng = np.random.default_rng(650)
    y = np.zeros(184)
    for i in range(1, len(y)):
        y[i] = .68*y[i-1]+rng.normal(0,1.1)
    origins = np.arange(68, len(y)-9, 2)
    results = []
    for origin in origins:
        train = y[:origin+1]
        p = np.c_[np.ones(origin), train[:-1]]
        intercept, slope = np.linalg.lstsq(p,train[1:],rcond=None)[0]
        slope = float(np.clip(slope,-.98,.98))
        scale = np.sqrt(np.sum((train[1:]-intercept-slope*train[:-1])**2)/(origin-2))
        center = intercept/(1-slope)
        for h in range(1,10):
            point = center+slope**h*(train[-1]-center)
            sd = scale*np.sqrt(np.sum(slope**(2*np.arange(h))))
            results.append((origin,h,y[origin+h],point,train[-1],sd))
    return y, np.asarray(results)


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


def forecast_origin():
    y,data=backtest()
    fig,ax=panel()
    left,right=80,118
    ax.plot(np.arange(left,right+1),y[left:right+1],color=INK,label="实际记录")
    for origin,c in [(86,BLUE),(94,TEAL),(102,RED),(110,GOLD)]:
        selected=data[:,0]==origin
        ax.plot(np.r_[origin,origin+data[selected,1]],np.r_[y[origin],data[selected,3]],
                color=c,ls="--",marker="o",ms=3,label=f"起点 {origin}")
    ax.set(xlabel="期数",ylabel="观测与预测",xlim=(left,right+1))
    ax.legend(frameon=False,fontsize=9,ncol=2)
    save_example("forecast-origin",fig,["起点","步长","观测","AR1预测","朴素预测","标准差"],data)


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
    forecast_origin()


if __name__ == "__main__":
    main()
