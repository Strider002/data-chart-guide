"""Reproduce the shap-waterfall example from the Data Chart Guide.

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
from sklearn.linear_model import LinearRegression
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'shap-waterfall'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


TEAL = "#257265"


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


def shap_waterfall():
    rng=np.random.default_rng(119)
    x=rng.normal(0,1,(210,4))
    y=12+x @ [2.4,-1.2,1.1,.45]+rng.normal(0,.3,len(x))
    model=LinearRegression().fit(x,y)
    sample=np.array([1.25,1.4,.8,-1.15])
    center=x.mean(axis=0)
    contributions=model.coef_*(sample-center)
    order=np.argsort(-np.abs(contributions))
    contributions=contributions[order]
    names=np.array(["客流","等待","人员","补货"])[order]
    base=model.predict(center.reshape(1,-1))[0]
    limits=base+np.r_[0,contributions.cumsum()]
    fig,ax=panel(grid_axis="x")
    y_pos=np.arange(len(names))
    ax.barh(y_pos,np.abs(contributions),left=np.minimum(limits[:-1],limits[1:]),
            color=np.where(contributions>=0,BLUE,RED),height=.48)
    for i,(a,b) in enumerate(zip(limits[:-1],limits[1:])):
        ax.text((a+b)/2,i,f"{b-a:+.2f}",ha="center",va="center",color="white",fontsize=11)
        if i<3:
            ax.vlines(b,i+.25,i+.75,linestyle=":",color=MUTED)
    ax.axvline(base,color=INK,linestyle=":",label="背景平均预测")
    ax.axvline(limits[-1],color=TEAL,linestyle="--",label="样本预测")
    ax.set(xlabel="预测值",yticks=y_pos,yticklabels=names,ylim=(3.7,-.65))
    ax.legend(frameon=False,fontsize=10,loc="lower right")
    emit("shap-waterfall",fig,["特征","样本值","背景均值","线性系数","贡献","起点","终点"],
         names,sample[order],center[order],model.coef_[order],contributions,limits[:-1],limits[1:])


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
    shap_waterfall()


if __name__ == "__main__":
    main()
