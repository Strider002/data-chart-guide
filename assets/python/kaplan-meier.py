"""Reproduce the kaplan-meier example from the Data Chart Guide.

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
from matplotlib.ticker import PercentFormatter
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'kaplan-meier'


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


def survival_data():
    rng=np.random.default_rng(804)
    result=[]
    for scale in [10,15]:
        failure=rng.weibull(1.5,70)*scale
        right=rng.uniform(9,19,len(failure))
        result.append((np.minimum(failure,right), failure<=right))
    return result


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


def survival_plot(kind):
    results=survival_data()
    fig,ax=panel()
    for i,(duration,event) in enumerate(results):
        time=np.unique(duration[event])
        at_risk=np.array([np.sum(duration>=t) for t in time])
        failures=np.array([np.sum(event & (duration==t)) for t in time])
        term=failures/at_risk
        value=np.cumprod(1-term) if kind=="kaplan-meier" else np.cumsum(term)
        steps=np.r_[1 if kind=="kaplan-meier" else 0,value]
        ax.step(np.r_[0,time,max(duration)],np.r_[steps,steps[-1]],where="post",color=[BLUE,TEAL][i],
                linestyle=["-","--"][i],lw=1.8,label=f"设备组 {i+1}")
        if kind=="kaplan-meier":
            censored=duration[~event]
            ax.scatter(censored,steps[np.searchsorted(time,censored,side="right")],marker="+",
                       color=[BLUE,TEAL][i],s=26)
    ax.set(xlabel="随访时长（月）",ylabel="尚未失效的比例" if kind=="kaplan-meier" else "累计风险",
           ylim=(0,1.035) if kind=="kaplan-meier" else (0,None))
    if kind=="kaplan-meier":
        ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(frameon=False)
    save_example(kind,fig,["设备组","观测时长","失效事件（1）"],
                 ((i+1,t,int(d)) for i,(times,events) in enumerate(results) for t,d in zip(times,events)))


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
    survival_plot('kaplan-meier')


if __name__ == "__main__":
    main()
