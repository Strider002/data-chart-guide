"""Reproduce the prediction-interval-width example from the Data Chart Guide.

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
from scipy.stats import norm
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'prediction-interval-width'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


BLUE = "#244e83"


TEAL = "#257265"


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


def emit(slug, fig, labels, *columns):
    save_example(slug, fig, labels, zip(*columns))


def forecast_evaluation(kind):
    _, data=backtest()
    origins,h,actual,ar,naive,sd=data.T
    fig,ax=panel()
    steps=np.unique(h).astype(int)
    if kind=="interval-coverage":
        levels=np.array([.50,.65,.80,.90,.95])
        for lead,c,style in [(1,BLUE,"-"),(5,TEAL,"--"),(9,GOLD,":")]:
            selected=h==lead
            err=np.abs(actual[selected]-ar[selected])
            width=sd[selected,None]*norm.ppf((1+levels)/2)
            ax.plot(levels,np.mean(err[:,None]<=width,axis=0),marker="o",ms=4,color=c,ls=style,label=f"提前 {lead} 期")
        ax.plot([.45,1],[.45,1],color=MUTED,ls="--",label="标称水平")
        ax.set(xlabel="标称覆盖率",ylabel="实际覆盖率",xlim=(.48,.99),ylim=(.38,1.02))
        ax.xaxis.set_major_formatter(PercentFormatter(1)); ax.yaxis.set_major_formatter(PercentFormatter(1))
    elif kind=="prediction-interval-width":
        for level,c,style in [(.8,BLUE,"-"),(.95,TEAL,"--")]:
            series=[np.median(2*norm.ppf((1+level)/2)*sd[h==lead]) for lead in steps]
            ax.plot(steps,series,color=c,ls=style,marker="o",ms=4,label=f"{level:.0%} 区间")
        ax.set(xlabel="预测步长",ylabel="区间宽度中位数",xticks=steps,ylim=(0,None))
    elif kind=="horizon-error":
        for name, model,c,style in [("AR(1)",ar,BLUE,"-"),("朴素法",naive,TEAL,"--")]:
            scores=[np.abs(actual[h==lead]-model[h==lead]).mean() for lead in steps]
            ax.plot(steps,scores,color=c,ls=style,marker="o",ms=4,label=name)
        ax.set(xlabel="预测步长",ylabel="滚动回测 MAE",xticks=steps,ylim=(0,None))
    else:
        q=h==3
        for model,c,style,label in [(ar,BLUE,"-","AR(1)"),(naive,TEAL,"--","朴素法")]:
            d=np.sort(np.abs(actual[q]-model[q]))
            ax.step(np.r_[0,d],np.arange(len(d)+1)/len(d),where="post",color=c,ls=style,label=label)
        ax.set(xlabel="提前 3 期的绝对误差",ylabel="容差内的预测比例",ylim=(0,1.02))
        ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(frameon=False,fontsize=11,loc="best")
    emit(kind,fig,["起点","步长","观测","AR1预测","朴素预测","AR1预测标准差"],
         origins.astype(int),h.astype(int),actual,ar,naive,sd)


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
    forecast_evaluation('prediction-interval-width')


if __name__ == "__main__":
    main()
