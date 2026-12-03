"""Reproduce the cumulative-incidence example from the Data Chart Guide.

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
SELECTED_EXAMPLE = 'cumulative-incidence'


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


def competing_data():
    rng=np.random.default_rng(902)
    first=rng.exponential(16,180)
    second=rng.exponential(25,180)
    censor=rng.uniform(9,24,180)
    records=np.c_[censor,first,second]
    return records.min(axis=1),np.argmin(records,axis=1)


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


def event_outcomes(kind):
    duration,event=competing_data()
    fig,ax=panel()
    if kind=="cumulative-incidence":
        event_time=np.unique(duration[event>0])
        at_risk=np.array([np.sum(duration>=q) for q in event_time])
        outcomes=np.array([[np.sum((duration==q)&(event==i)) for q in event_time] for i in [1,2]])
        s=np.r_[1,np.cumprod(1-outcomes.sum(axis=0)/at_risk)]
        for j,c in enumerate([BLUE,TEAL]):
            curve=np.cumsum(s[:-1]*outcomes[j]/at_risk)
            ax.step(np.r_[0,event_time,duration.max()],np.r_[0,curve,curve[-1]],where="post",
                    color=c,ls="-" if j==0 else "--",label=f"原因 {j+1}")
        ax.set(xlabel="观测时间（月）",ylabel="累积发生概率",ylim=(0,.85))
    elif kind=="hazard-by-interval":
        edges=np.arange(0,25,4)
        history=[]
        for a,b in zip(edges[:-1],edges[1:]):
            exposure=np.maximum(np.minimum(duration,b)-a,0).sum()
            history.append([np.sum((duration>=a)&(duration<b)&(event==j))/exposure for j in (1,2)])
        for i,c in enumerate([BLUE,TEAL]):
            values=np.asarray(history)[:,i]
            ax.step(edges,np.r_[values,values[-1]],where="post",color=c,ls="-" if i==0 else "--",label=f"原因 {i+1}")
        ax.set(xlabel="观测时间（月）",ylabel="每设备月事件率",ylim=(0,None))
    else:
        subset=np.arange(17)
        order=subset[np.argsort(duration[subset])]
        for row,i in enumerate(order):
            c=[MUTED,BLUE,TEAL][event[i]]
            ax.barh(row,duration[i],height=.42,color=c,alpha=.72)
            ax.scatter(duration[i],row,marker=[">","o","D"][event[i]],color=c,s=24)
        for index,name in enumerate(["删失","原因 1","原因 2"]):
            ax.scatter([],[],marker=[">","o","D"][index],color=[MUTED,BLUE,TEAL][index],label=name)
        ax.set(xlabel="观察到的设备时长（月）",ylabel="设备（按时长排序）",yticks=[])
    ax.legend(frameon=False,fontsize=11)
    emit(kind,fig,["时长（月）","状态（0删失，1和2为原因）"],duration,event)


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
    event_outcomes('cumulative-incidence')


if __name__ == "__main__":
    main()
