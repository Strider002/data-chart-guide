"""Shared plot styling and the original nine simulated examples."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from scipy.stats import t


ROOT = Path(__file__).resolve().parents[1]
SELECTED_EXAMPLE = None
BLUE = "#244e83"
RED = "#9f3f39"
TEAL = "#257265"
GOLD = "#9a6825"
INK = "#172538"
MUTED = "#455469"
LINE = "#dae3eb"
PALE = "#e1edf8"
FIGURE_SIZE = (7.0, 4.475)
FORECAST_LEVEL = 0.95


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


def histogram():
    rng = np.random.default_rng(27)
    durations = np.round(rng.lognormal(mean=2.99, sigma=.35, size=120), 1)
    bins = np.arange(5, 5 * (np.ceil(durations.max() / 5) + 1), 5)
    fig, ax = panel(grid_axis="y")
    ax.hist(durations, bins=bins, color="#4a76a8", edgecolor="white", linewidth=1.25)
    ax.set(xlabel="配送耗时（分钟）", ylabel="记录数", xticks=bins[::2], ylim=(0, None))
    save_example("histogram", fig, ["配送耗时（分钟）"], zip(durations))


def boxplot():
    rng = np.random.default_rng(117)
    station_names = ["甲站", "乙站", "丙站"]
    durations = [rng.normal(20, 3, 36), rng.normal(27, 4.3, 36), rng.normal(22, 2.8, 36)]
    durations[2][-1] = 39.4
    fig, ax = panel(grid_axis="x")
    ax.boxplot(
        durations, orientation="horizontal", tick_labels=station_names, patch_artist=True, widths=.48,
        boxprops={"facecolor": PALE, "edgecolor": BLUE, "linewidth": 1.5},
        medianprops={"color": RED, "linewidth": 2.5},
        whiskerprops={"color": BLUE, "linewidth": 1.4},
        capprops={"color": BLUE, "linewidth": 1.4},
        flierprops={"marker": "o", "markerfacecolor": "white", "markeredgecolor": RED},
    )
    ax.set(xlabel="配送耗时（分钟）", ylim=(.5, 3.5))
    rows = ((name, value) for name, group in zip(station_names, durations) for value in group)
    save_example("boxplot", fig, ["配送站点", "配送耗时（分钟）"], rows)


def correlation():
    rng = np.random.default_rng(64)
    air = rng.normal(24, 4.5, 96)
    humidity = 65 - .9 * (air - 24) + rng.normal(0, 8, 96)
    wind = rng.normal(6, 1.5, 96)
    load = 20 + .60 * air - 1.35 * wind + rng.normal(0, 2.4, 96)
    names = ["气温", "湿度", "风速", "用电量"]
    observations = np.column_stack((air, humidity, wind, load))
    matrix = np.corrcoef(observations, rowvar=False)
    mask = np.triu(np.ones_like(matrix, dtype=bool), k=1)
    colors = LinearSegmentedColormap.from_list("correlation", [RED, "#f8f9fc", BLUE])
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    fig.subplots_adjust(left=.14, right=.85, bottom=.14, top=.95)
    mesh = ax.imshow(np.ma.array(matrix, mask=mask), cmap=colors, vmin=-1, vmax=1)
    ax.set(xticks=np.arange(4), yticks=np.arange(4), xticklabels=names, yticklabels=names)
    ax.tick_params(length=0, pad=7)
    ax.spines[:].set_visible(False)
    ax.set_xticks(np.arange(-.5, 4, 1), minor=True)
    ax.set_yticks(np.arange(-.5, 4, 1), minor=True)
    ax.tick_params(which="minor", length=0)
    ax.grid(which="minor", color=LINE, linewidth=.7)
    for row in range(4):
        for column in range(row + 1):
            value = matrix[row, column]
            rgb = np.array(colors((value + 1) / 2)[:3])
            linear = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
            luminance = linear @ [.2126, .7152, .0722]
            ax.text(column, row, f"{value:.2f}", ha="center", va="center",
                    color="white" if luminance < .179 else "black")
    fig.colorbar(mesh, ax=ax, ticks=[-1, 0, 1], fraction=.055, pad=.07).set_label("相关系数")
    save_example("correlation", fig, ["气温（摄氏度）", "湿度（%）", "风速（米/秒）", "用电量（千瓦时）"],
                 observations)


def sales_sample():
    rng = np.random.default_rng(230)
    visitors = np.linspace(40, 200, 72) + rng.uniform(-3, 3, 72)
    sales = 1.6 + .046 * visitors + rng.normal(0, .4 + .008 * (visitors - 40), 72)
    fit = np.polyfit(visitors, sales, 1)
    predictions = np.polyval(fit, visitors)
    return visitors, sales, predictions


def regression_examples():
    visitors, sales, predictions = sales_sample()
    residuals = sales - predictions

    fig, ax = panel()
    ax.scatter(visitors, sales, color=BLUE, alpha=.68, s=37, edgecolor="white", linewidth=.45)
    ax.plot(visitors, predictions, color=RED, linewidth=2.2)
    ax.set(xlabel="日客流量（人次）", ylabel="日销售额（千元）")
    save_example("scatter-fit", fig, ["日客流量（人次）", "日销售额（千元）", "拟合销售额（千元）"],
                 zip(visitors, sales, predictions))

    fig, ax = panel()
    ax.scatter(predictions, residuals, color=BLUE, alpha=.71, s=38, edgecolor="white", linewidth=.45)
    ax.axhline(0, color=RED, linestyle=(0, (6, 4)), linewidth=1.8)
    ax.set(xlabel="拟合值（千元）", ylabel="残差（千元）")
    save_example("residual", fig, ["拟合值（千元）", "实际值（千元）", "残差（千元）"],
                 zip(predictions, sales, residuals))


def actual_predicted():
    rng = np.random.default_rng(131)

    def simulate(visitors):
        return 19 + 1.25 * visitors + .45 * np.maximum(visitors - 120, 0) + rng.normal(0, 12, len(visitors))

    train_visitors = rng.uniform(15, 139, 96)
    model = np.polyfit(train_visitors, simulate(train_visitors), 1)
    test_visitors = np.linspace(26, 170, 32)
    observed = simulate(test_visitors)
    predicted = np.polyval(model, test_visitors)
    low = 25 * np.floor(min(observed.min(), predicted.min()) / 25)
    high = 25 * np.ceil(max(observed.max(), predicted.max()) / 25)
    fig, ax = panel(margins=(.17, .89, .175, .94))
    ax.plot([low, high], [low, high], color=RED, linestyle=(0, (6, 4)), linewidth=1.8)
    ax.scatter(observed, predicted, color=BLUE, alpha=.78, s=36)
    ticks = np.arange(50, high + 1, 50)
    ax.set(xlabel="实际销量（件）", ylabel="预测销量（件）", xlim=(low, high), ylim=(low, high),
           xticks=ticks, yticks=ticks, aspect="equal")
    save_example("actual-predicted", fig, ["实际销量（件）", "预测销量（件）"], zip(observed, predicted))


def forecast():
    months = np.arange(1, 13)
    observed = np.array([43, 47, 45, 49, 54, 51, 55, 52, 57, 58, 54, 61])
    future = np.arange(13, 19)
    model = np.polyfit(months, observed, 1)
    means = np.polyval(model, future)
    df = len(months) - 2
    residual_sd = np.sqrt(np.sum((observed - np.polyval(model, months)) ** 2) / df)
    leverage = (1 / len(months)) + (future - months.mean()) ** 2 / np.sum((months - months.mean()) ** 2)
    margin = t.ppf((1 + FORECAST_LEVEL) / 2, df) * residual_sd * np.sqrt(1 + leverage)
    lower, upper = means - margin, means + margin

    fig, ax = panel(grid_axis="y", margins=(.16, .96, .16, .88))
    ax.plot(months, observed, color=BLUE, marker="o", markersize=4.5, linewidth=1.8, label="历史记录")
    ax.plot(future, means, color=RED, marker="s", markersize=4.5, linewidth=1.8,
            linestyle=(0, (6, 4)), label="点预测")
    ax.fill_between(future, lower, upper, color=PALE, edgecolor="#6d90b3", linewidth=1, label="95% 预测区间")
    ax.axvline(12.5, color="#778296", linewidth=1, linestyle=":")
    ax.set(xlabel="月份序号", ylabel="用水量（千立方米）", xlim=(.6, 18.5),
           xticks=[1, 4, 7, 10, 13, 16, 18])
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncols=3, frameon=False,
              borderaxespad=0, columnspacing=1.05, handlelength=1.65)
    rows = [(month, value, "", "", "") for month, value in zip(months, observed)]
    rows += [(month, "", mean, lo, hi) for month, mean, lo, hi in zip(future, means, lower, upper)]
    save_example("forecast", fig, ["月份序号", "历史用水量", "点预测", "95% 下界", "95% 上界"], rows)


def scree():
    rng = np.random.default_rng(109)
    target_variances = np.array([44, 25, 14, 7, 4, 3, 2, 1])
    samples = rng.normal(size=(120, len(target_variances)))
    sample_basis, _ = np.linalg.qr(samples - samples.mean(axis=0))
    variable_basis, _ = np.linalg.qr(rng.normal(size=(8, 8)))
    observations = (sample_basis * np.sqrt(target_variances)) @ variable_basis.T
    eigenvalues = np.linalg.eigvalsh(np.cov(observations, rowvar=False))[::-1]
    explained = 100 * eigenvalues / eigenvalues.sum()
    components = np.arange(1, len(target_variances) + 1)
    fig, ax = panel(grid_axis="y", margins=(.145, .955, .165, .93))
    ax.plot(components, explained, color=BLUE, marker="o", markersize=6, linewidth=2.25)
    ax.scatter(3, explained[2], s=132, facecolor="white", edgecolor=RED, linewidth=2, zorder=3)
    ax.annotate("斜率开始放缓", xy=(3.07, explained[2] + 1), xytext=(3.85, 23),
                color=RED, ha="left", va="center",
                arrowprops={"arrowstyle": "-", "color": RED, "linewidth": 1.25})
    ax.set(xlabel="主成分序号", ylabel="解释方差（%）", xlim=(.7, 8.3), ylim=(0, 50),
           xticks=components, yticks=np.arange(0, 51, 10))
    save_example("scree", fig, ["主成分序号", "解释方差（%）", "累计解释方差（%）"],
                 zip(components, explained, np.cumsum(explained)))


def vector_field():
    x, y, z = np.meshgrid([-2.1, -.7, .7, 2.1], [-2, -.9, 0, .9, 2], [.25, 1.6])
    # Add four points per level to show the flow around the center.
    x = np.r_[x.ravel(), [-1.4, 1.4, -1.4, 1.4] * 2]
    y = np.r_[y.ravel(), [-1.4, -1.4, 1.4, 1.4] * 2]
    z = np.r_[z.ravel(), [.25] * 4, [1.6] * 4]
    u, v, w = -.68 * y, .68 * x, .15 + .06 * z
    fig = plt.figure(figsize=FIGURE_SIZE)
    ax = fig.add_axes([.10, .075, .77, .91], projection="3d", proj_type="ortho")
    ax.view_init(elev=24, azim=-61)
    ax.set_box_aspect((6, 6, 3.2))
    ax.quiver(x, y, z, u, v, w, length=.73, arrow_length_ratio=.24,
              color=BLUE, linewidth=1.45)
    ax.quiver(-2.55, -2.55, .03, 1, 0, 0, length=.73, arrow_length_ratio=.24,
              color=RED, linewidth=1.9)
    ax.text(-2.82, -2.62, .22, "1 米/秒", color=RED, fontsize=13)
    ax.set(xlim=(-2.8, 2.8), ylim=(-2.8, 2.8), zlim=(0, 2.2),
           xticks=[-2, 0, 2], yticks=[-2, 0, 2], zticks=[0, 1, 2])
    for axis, label in zip((ax.xaxis, ax.yaxis, ax.zaxis), ("x（米）", "y（米）", "z（米）")):
        axis.set_label_text(label)
        axis.pane.set_facecolor("#f5f7fc")
        axis.pane.set_edgecolor(LINE)
        axis.labelpad = 7
    save_example("vector-field", fig, ["x（米）", "y（米）", "z（米）", "u（米/秒）", "v（米/秒）",
                                       "w（米/秒）", "速度（米/秒）"],
                 zip(x, y, z, u, v, w, np.sqrt(u ** 2 + v ** 2 + w ** 2)))
