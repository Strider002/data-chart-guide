"""Reproduce the model-error example from the Data Chart Guide.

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
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold
from sklearn.model_selection import cross_val_score
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'model-error'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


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


def cross_model():
    rng=np.random.default_rng(209)
    x=rng.normal(size=(225,5))
    y=2*x[:,0]+1.6*x[:,1]**2-x[:,2]*x[:,0]+rng.normal(0,.8,len(x))
    names=["线性回归","岭回归","随机森林"]
    splitter=KFold(7,shuffle=True,random_state=42)
    errors=np.stack([-cross_val_score(m,x,y,cv=splitter,scoring="neg_mean_absolute_error")
                     for m in (LinearRegression(),Ridge(alpha=22),RandomForestRegressor(n_estimators=55,min_samples_leaf=5,random_state=22))])
    fig,ax=panel(grid_axis="y")
    for row in errors.T:
        ax.plot(np.arange(3),row,color="#9db2c9",lw=.95,marker="o",markersize=3)
    ax.scatter(range(3),errors.mean(axis=1),marker="D",color=RED,s=48,label="各折均值",zorder=4)
    ax.set(xticks=range(3),xticklabels=names,ylabel="验证折 MAE")
    ax.legend(frameon=False,loc="upper right")
    save_example("model-error",fig,["模型","折","MAE"],((n,i,e) for n,row in zip(names,errors) for i,e in enumerate(row,1)))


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
    cross_model()


if __name__ == "__main__":
    main()
