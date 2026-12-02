"""Plot the distribution, diagnostic, time-series and model evaluation examples."""

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import PercentFormatter
import numpy as np
from scipy.cluster.hierarchy import dendrogram, linkage, set_link_color_palette
from scipy.stats import gaussian_kde, norm, t
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_recall_curve, roc_auc_score, roc_curve
from statsmodels.nonparametric.smoothers_lowess import lowess

from chart_base import BLUE, GOLD, LINE, MUTED, PALE, RED, TEAL, panel, sales_sample, save_example


DASH = (0, (6, 3))


def density():
    rng = np.random.default_rng(513)
    samples = [rng.normal(22, 3.25, 140), 14 + rng.gamma(4, 3, 140)]
    grid = np.linspace(7, 61, 300)
    fig, ax = panel(grid_axis="y")
    for label, values, color, style in zip(["甲批次", "乙批次"], samples, [BLUE, TEAL], ["-", DASH]):
        estimated = gaussian_kde(values, bw_method="scott")(grid)
        ax.fill_between(grid, estimated, color=color, alpha=.11)
        ax.plot(grid, estimated, color=color, linestyle=style, linewidth=2.4, label=label)
        ax.plot(values, np.zeros_like(values) + .0015, "|", color=color, alpha=.23, markersize=6)
    ax.set(xlabel="等待时间（分钟）", ylabel="概率密度",
           xlim=(8, 57), ylim=(0, None))
    ax.legend(loc="upper right", frameon=False)
    rows = ((name, value) for name, values in zip(["甲批次", "乙批次"], samples) for value in values)
    save_example("density", fig, ["批次", "等待时间（分钟）"], rows)


def ecdf():
    rng = np.random.default_rng(341)
    samples = [rng.normal(21.5, 5.3, 90), rng.normal(27.8, 6.4, 90)]
    threshold = 25
    start = 5 * np.floor(min(values.min() for values in samples) / 5)
    stop = 5 * np.ceil(max(values.max() for values in samples) / 5)
    fig, ax = panel(grid_axis="both")
    ax.axvline(threshold, color=RED, linewidth=1.5, linestyle=DASH, zorder=2)
    for label, values, color, style in zip(["线路甲", "线路乙"], samples, [BLUE, TEAL], ["-", DASH]):
        sorted_values = np.sort(values)
        cumulative = np.arange(1, len(values) + 1) / len(values)
        share = np.mean(values <= threshold)
        ax.step(np.r_[start, sorted_values, stop], np.r_[0, cumulative, 1], where="post", color=color,
                linestyle=style, linewidth=2.1, label=label)
        ax.scatter(threshold, share, color="white", edgecolor=color, linewidth=1.8, s=64, zorder=4)
        ax.annotate(f"{share:.0%}", (threshold, share), xytext=(7, 7), textcoords="offset points",
                    color=color, fontsize=14)
    ax.set(xlabel="送达门槛（分钟）", ylabel="累计送达比例", xlim=(start, stop), ylim=(0, 1.05),
           yticks=np.linspace(0, 1, 5))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(loc="lower right", frameon=False)
    rows = ((name, value) for name, values in zip(["线路甲", "线路乙"], samples) for value in values)
    save_example("ecdf", fig, ["线路", "送达时间（分钟）"], rows)


def qq():
    rng = np.random.default_rng(108)
    sample = rng.standard_t(3.5, 100)
    standardized = np.sort((sample - sample.mean()) / sample.std(ddof=1))
    positions = (np.arange(1, len(sample) + 1) - .5) / len(sample)
    theoretical = norm.ppf(positions)
    fig, ax = panel()
    ax.plot([-3, 3], [-3, 3], color=RED, linewidth=1.55, linestyle=DASH)
    ax.scatter(theoretical, standardized, color=BLUE, s=38, alpha=.81, edgecolor="white", linewidth=.45)
    ax.set(xlabel="标准正态理论分位数", ylabel="标准化样本分位数", xlim=(-3, 3))
    save_example("qq", fig, ["绘图位置", "理论分位数", "样本分位数", "样本排序原值"],
                 zip(positions, theoretical, standardized, np.sort(sample)))


def hexbin():
    rng = np.random.default_rng(647)
    minutes = rng.gamma(shape=2.8, scale=5, size=3000)
    spend = np.maximum(0, 32 + 1.32 * minutes + rng.normal(0, 11 + .12 * minutes))
    fig, ax = panel(margins=(.16, .92, .17, .93))
    scale = LinearSegmentedColormap.from_list("orders", ["#e9f1f7", "#719ab9", "#244e83", "#112744"])
    bins = ax.hexbin(minutes, spend, gridsize=29, mincnt=1, cmap=scale, linewidths=.30, edgecolors="#edf3f8")
    colorbar = fig.colorbar(bins, ax=ax, pad=.035)
    colorbar.set_label("格内记录数")
    colorbar.outline.set_visible(False)
    ax.set(xlabel="浏览时长（分钟）", ylabel="消费金额（元）")
    save_example("hexbin", fig, ["浏览时长（分钟）", "消费金额（元）"], zip(minutes, spend))


def coefficients():
    rng = np.random.default_rng(83)
    raw = rng.normal(size=(180, 4))
    outcome = 1.08 * raw[:, 0] + .57 * raw[:, 1] - .43 * raw[:, 2] + .025 * raw[:, 3] + rng.normal(0, .94, 180)
    x = (raw - raw.mean(axis=0)) / raw.std(axis=0, ddof=1)
    y = (outcome - outcome.mean()) / outcome.std(ddof=1)
    design = np.column_stack((np.ones(len(x)), x))
    estimates = np.linalg.lstsq(design, y, rcond=None)[0]
    df = len(x) - design.shape[1]
    variance = np.sum((y - design @ estimates) ** 2) / df
    se = np.sqrt(variance * np.diag(np.linalg.inv(design.T @ design)))[1:]
    margin = t.ppf(.975, df) * se
    terms = ["客流", "客单价", "退款率", "促销"]
    fig, ax = panel(grid_axis="x", margins=(.17, .94, .16, .92))
    ax.axvline(0, color=RED, linewidth=1.45, linestyle=DASH)
    ax.errorbar(estimates[1:], np.arange(4), xerr=margin, color=BLUE, fmt="o",
                markersize=8, linewidth=2, capsize=4, markerfacecolor="white", markeredgewidth=1.6)
    ax.set(xlabel="标准化系数（95% 置信区间）", yticks=np.arange(4), yticklabels=terms,
           ylim=(3.65, -.65), xlim=(-.53, .86))
    save_example("coefficients", fig, ["变量", "系数", "标准误", "95% 下界", "95% 上界"],
                 zip(terms, estimates[1:], se, estimates[1:] - margin, estimates[1:] + margin))


def interaction():
    rng = np.random.default_rng(322)
    wait = np.tile(np.linspace(2, 17, 54), 2) + rng.normal(0, .34, 108)
    group = np.repeat([0, 1], 54)
    outcome = 84 - .61 * wait + 7 * group - 1.34 * wait * group + rng.normal(0, 2.5, 108)
    design = np.column_stack((np.ones(len(wait)), wait, group, wait * group))
    fitted = design @ np.linalg.lstsq(design, outcome, rcond=None)[0]
    fig, ax = panel()
    for index, label, marker, style, color in [(0, "布局甲", "o", "-", BLUE), (1, "布局乙", "^", DASH, TEAL)]:
        selected = np.flatnonzero(group == index)
        order = selected[np.argsort(wait[selected])]
        ax.scatter(wait[selected], outcome[selected], color=color, marker=marker, alpha=.43, s=33, linewidth=0)
        ax.plot(wait[order], fitted[order], color=color, linestyle=style, linewidth=2.3, label=label)
    ax.set(xlabel="等待时间（秒）", ylabel="满意度评分")
    ax.legend(frameon=False, loc="lower left")
    save_example("interaction", fig, ["布局（0 为甲）", "等待时间（秒）", "满意度", "拟合满意度"],
                 zip(group, wait, outcome, fitted))


def scale_location():
    x, observed, fitted = sales_sample()
    residuals = observed - fitted
    leverage = 1 / len(x) + (x - x.mean()) ** 2 / np.sum((x - x.mean()) ** 2)
    scale = np.sqrt(np.sum(residuals ** 2) / (len(x) - 2))
    standardized = residuals / (scale * np.sqrt(1 - leverage))
    absolute_root = np.sqrt(np.abs(standardized))
    smooth = lowess(absolute_root, fitted, frac=.5)
    fig, ax = panel()
    ax.scatter(fitted, absolute_root, color=BLUE, alpha=.72, s=38, edgecolor="white", linewidth=.45)
    ax.plot(smooth[:, 0], smooth[:, 1], color=RED, linewidth=2.2, label="LOWESS 平滑")
    ax.set(xlabel="拟合值（千元）", ylabel="标准化残差绝对值的平方根", ylim=(0, None))
    ax.legend(loc="upper left", frameon=False)
    save_example("scale-location", fig, ["拟合值", "残差", "杠杆值", "内部学生化残差", "绝对值平方根"],
                 zip(fitted, residuals, leverage, standardized, absolute_root))


def cooks_distance():
    rng = np.random.default_rng(41)
    x = rng.uniform(2, 11, 58)
    x[[11, 39, 52]] = [1.3, 14, 11.9]
    y = 9 + 2.75 * x + rng.normal(0, 2, len(x))
    y[[11, 39, 52]] += [6.3, -9.3, 4.9]
    residuals = y - np.polyval(np.polyfit(x, y, 1), x)
    leverage = 1 / len(x) + (x - x.mean()) ** 2 / np.sum((x - x.mean()) ** 2)
    variance = np.sum(residuals ** 2) / (len(x) - 2)
    distances = residuals ** 2 / (2 * variance) * leverage / (1 - leverage) ** 2
    index = np.arange(1, len(x) + 1)
    selected = np.argsort(distances)[-3:]
    fig, ax = panel(grid_axis="y")
    ax.vlines(index, 0, distances, color="#7394b5", linewidth=1.35)
    ax.vlines(index[selected], 0, distances[selected], color=RED, linewidth=2.3)
    ax.scatter(index[selected], distances[selected], color=RED, s=26)
    for point in selected:
        ax.annotate(str(index[point]), (index[point], distances[point]), xytext=(0, 6),
                    textcoords="offset points", color=RED, ha="center", fontsize=13)
    ax.axhline(4 / len(x), color=MUTED, linestyle=DASH, linewidth=1.25, label="4/n 参考线")
    ax.set(xlabel="观测序号", ylabel="Cook 距离", ylim=(0, distances.max() * 1.22))
    ax.legend(loc="upper left", frameon=False)
    save_example("cooks-distance", fig, ["观测序号", "输入", "响应", "残差", "杠杆值", "Cook 距离"],
                 zip(index, x, y, residuals, leverage, distances))


def partial_dependence():
    rng = np.random.default_rng(942)

    def sample(size):
        columns = [rng.uniform(15, 50, size), rng.uniform(0, 1, size), rng.uniform(0, 1, size)]
        return np.column_stack(columns)

    x = sample(480)
    price, promotion, traffic = x.T
    y = 111 - (1.2 + .55 * promotion) * price + 31 * promotion + 14 * traffic + rng.normal(0, 4.2, len(x))
    model = RandomForestRegressor(n_estimators=100, min_samples_leaf=5, random_state=41).fit(x, y)
    background = sample(160)
    grid = np.linspace(16, 49, 55)
    individual = np.empty((len(grid), len(background)))
    for index, value in enumerate(grid):
        substituted = background.copy()
        substituted[:, 0] = value
        individual[index] = model.predict(substituted)
    chosen = np.linspace(0, len(background) - 1, 14, dtype=int)
    displayed = individual[:, chosen]
    average = individual.mean(axis=1)
    fig, ax = panel()
    ax.plot(grid, displayed, color="#789cba", alpha=.48, linewidth=.8)
    ax.plot(grid, average, color=BLUE, linewidth=2.65, label="平均部分依赖")
    ax.set(xlabel="替换后的价格（元）", ylabel="预测需求（件）")
    ax.legend(loc="upper right", frameon=False)
    columns = ["替换后的价格（元）", "全体平均预测"] + [f"个体预测 {i + 1}" for i in chosen]
    save_example("partial-dependence", fig, columns, np.column_stack((grid, average, displayed)))


def time_series():
    rng = np.random.default_rng(94)
    month = np.arange(1, 37)
    traffic = 52 + .63 * month + 8 * np.sin((month - 2) * np.pi / 6) + rng.normal(0, 1.9, len(month))
    average = np.r_[np.full(5, np.nan), np.convolve(traffic, np.ones(6) / 6, mode="valid")]
    fig, ax = panel(grid_axis="y")
    ax.plot(month, traffic, color=BLUE, marker="o", markersize=4, linewidth=1.8, label="月客流")
    ax.plot(month, average, color=TEAL, linestyle=DASH, linewidth=2.25, label="6 个月移动平均")
    ax.axvline(12.5, color=LINE, linewidth=1)
    ax.axvline(24.5, color=LINE, linewidth=1)
    ax.set(xlabel="月份序号", ylabel="客流（千人次）", xticks=[1, 6, 12, 18, 24, 30, 36])
    ax.legend(frameon=False, loc="upper left")
    rows = ((m, y, smoothed if np.isfinite(smoothed) else "") for m, y, smoothed in zip(month, traffic, average))
    save_example("time-series", fig, ["月份序号", "月客流（千人次）", "6 期向后平均"], rows)


def acf():
    rng = np.random.default_rng(381)
    innovations = rng.normal(size=240)
    y = np.zeros(len(innovations))
    for index in range(1, len(y)):
        y[index] = .69 * y[index - 1] + innovations[index]
    centered = y[-180:] - y[-180:].mean()
    lag = np.arange(1, 21)
    autocorrelation = np.array([centered[k:] @ centered[:-k] / (centered @ centered) for k in lag])
    band = 1.96 / np.sqrt(len(centered))
    fig, ax = panel(grid_axis="y")
    ax.axhspan(-band, band, color=PALE, zorder=0)
    ax.axhline(0, color="#7d8ca0", linewidth=1)
    ax.vlines(lag, 0, autocorrelation, color=BLUE, linewidth=1.7)
    ax.scatter(lag, autocorrelation, color=BLUE, s=31)
    ax.set(xlabel="滞后期数", ylabel="样本自相关", xlim=(.4, 20.6),
           ylim=(min(-.31, autocorrelation.min() - .04), .84), xticks=[1, 4, 8, 12, 16, 20])
    save_example("acf", fig, ["滞后期数", "样本自相关", "白噪声下近似下界", "白噪声下近似上界"],
                 zip(lag, autocorrelation, np.full(len(lag), -band), np.full(len(lag), band)))


def rolling_error():
    rng = np.random.default_rng(70)
    phase = np.r_[np.full(38, .53), np.full(16, 1.88), np.full(32, -.24)]
    series = 31 + phase.cumsum() + rng.normal(0, np.r_[np.full(45, 1.4), np.full(13, 4.1), np.full(28, 1.6)])
    eligible = np.arange(9, len(series))
    simple = series[eligible - 1]
    trend = np.array([np.polyval(np.polyfit(np.arange(9), series[index - 9:index], 1), 9) for index in eligible])
    error_simple = np.abs(series[eligible] - simple)
    error_trend = np.abs(series[eligible] - trend)
    average_simple = np.convolve(error_simple, np.ones(8) / 8, mode="valid")
    average_trend = np.convolve(error_trend, np.ones(8) / 8, mode="valid")
    periods = eligible[7:] + 1
    fig, ax = panel(grid_axis="y")
    ax.axvspan(46, 58, color=PALE, alpha=.65, zorder=0)
    ax.plot(periods, average_simple, color=BLUE, linewidth=2.1, label="一步朴素法")
    ax.plot(periods, average_trend, color=TEAL, linestyle=DASH, linewidth=2.0, label="近 9 期线性趋势")
    ax.set(xlabel="滚动窗口结束期", ylabel="8 期平均绝对误差", ylim=(0, None))
    ax.legend(frameon=False, loc="upper left")
    save_example("rolling-error", fig, ["窗口结束期", "实际值", "朴素预测值", "局部趋势预测值", "朴素滚动MAE", "趋势滚动MAE"],
                 zip(periods, series[eligible[7:]], simple[7:], trend[7:], average_simple, average_trend))


def pca_biplot():
    rng = np.random.default_rng(122)
    offsets = np.array([[-1.2, -.65], [1.1, -.50], [0, 1.10]])
    groups = np.repeat(np.arange(3), 36)
    latent = rng.normal(size=(len(groups), 2)) * [.48, .53] + offsets[groups]
    raw = latent @ np.array([[1, .85, -.12, -.52], [.10, -.36, .93, .64]]) + rng.normal(0, .27, (len(groups), 4))
    standardized = (raw - raw.mean(axis=0)) / raw.std(axis=0, ddof=1)
    values, vectors = np.linalg.eigh(np.corrcoef(standardized, rowvar=False))
    ordered = np.argsort(values)[::-1]
    values, vectors = values[ordered], vectors[:, ordered]
    for column in range(2):
        if vectors[column, column] < 0:
            vectors[:, column] *= -1
    scores = standardized @ vectors[:, :2]
    directions = vectors[:, :2] * np.sqrt(values[:2])
    fig, ax = panel(margins=(.15, .94, .17, .91))
    ax.axvline(0, color="#a3b0c0", linewidth=.9)
    ax.axhline(0, color="#a3b0c0", linewidth=.9)
    for index, label, marker, color in [(0, "组甲", "o", BLUE), (1, "组乙", "s", TEAL), (2, "组丙", "^", GOLD)]:
        ax.scatter(*scores[groups == index].T, s=35, marker=marker, color=color, alpha=.66,
                   edgecolor="white", linewidth=.45, label=label)
    for vector, label in zip(2.32 * directions, ["指标 A", "指标 B", "指标 C", "指标 D"]):
        ax.annotate("", xy=vector, xytext=(0, 0), arrowprops={"arrowstyle": "-|>", "color": RED, "lw": 1.5})
        ax.annotate(label, xy=vector, xytext=(5 if vector[0] >= 0 else -5, 5 if vector[1] >= 0 else -5),
                    textcoords="offset points", ha="left" if vector[0] >= 0 else "right", color=RED, fontsize=13,
                    bbox={"facecolor": "white", "edgecolor": "none", "alpha": .87, "pad": .8})
    ax.set(xlabel=f"PC1（{values[0]/values.sum():.0%}）", ylabel=f"PC2（{values[1]/values.sum():.0%}）",
           xlim=(-4, 4), ylim=(-3.4, 3.4), aspect="equal")
    ax.legend(frameon=False, loc="lower right")
    save_example("pca-biplot", fig, ["组别", "标准化指标 A", "标准化指标 B", "标准化指标 C", "标准化指标 D", "PC1", "PC2"],
                 np.column_stack((groups + 1, standardized, scores)))


def clustered_tree():
    rng = np.random.default_rng(622)
    centers = np.array([[-2.8, -.8], [.1, 2.8], [2.7, -.55]])
    sampling = np.repeat(centers, 6, axis=0) + rng.normal(0, .29, (18, 2))
    z = (sampling - sampling.mean(axis=0)) / sampling.std(axis=0, ddof=1)
    tree = linkage(z, method="ward", optimal_ordering=True)
    cutoff = (tree[-3, 2] + tree[-2, 2]) / 2
    labels = [f"S{i:02d}" for i in range(1, 19)]
    fig, ax = panel(grid_axis="y", margins=(.13, .96, .19, .93))
    set_link_color_palette([BLUE, TEAL, GOLD])
    try:
        dendrogram(tree, labels=labels, color_threshold=cutoff, above_threshold_color=MUTED,
                   leaf_rotation=45, leaf_font_size=11, ax=ax)
    finally:
        set_link_color_palette(None)
    ax.axhline(cutoff, color=RED, linestyle=DASH, linewidth=1.5)
    ax.annotate("切割高度", xy=(ax.get_xlim()[1], cutoff), xytext=(-1, 6),
                textcoords="offset points", ha="right", color=RED, fontsize=13)
    ax.set(ylabel="Ward 合并距离")
    save_example("dendrogram", fig, ["样本", "标准化指标 A", "标准化指标 B"],
                 zip(labels, z[:, 0], z[:, 1]))


def classifier_curves():
    rng = np.random.default_rng(544)

    def sample(size):
        features = rng.normal(size=(size, 3))
        logit = -2.95 + 1.72 * features[:, 0] + 1.46 * features[:, 1] - .75 * features[:, 2]
        label = rng.binomial(1, 1 / (1 + np.exp(-logit)))
        return features, label

    train, train_y = sample(800)
    test, truth = sample(260)
    logistic = LogisticRegression().fit(train, train_y).predict_proba(test)[:, 1]
    baseline = test[:, 0]
    columns = ["实际标签", "逻辑回归分数", "单指标基线分数"]

    for mode in ("roc", "precision-recall"):
        fig, ax = panel()
        for label, score, color, style in [("逻辑回归", logistic, BLUE, "-"), ("单指标基线", baseline, TEAL, DASH)]:
            if mode == "roc":
                x, y, _ = roc_curve(truth, score)
                metric = f"AUC {roc_auc_score(truth, score):.2f}"
            else:
                y, x, _ = precision_recall_curve(truth, score)
                metric = f"AP {average_precision_score(truth, score):.2f}"
            ax.step(x, y, where="post", linewidth=2.05, color=color, linestyle=style,
                    label=f"{label} · {metric}")

        if mode == "roc":
            ax.plot([0, 1], [0, 1], color=RED, linewidth=1.35, linestyle=":", label="随机排序参考")
            ax.set(xlabel="假正率", ylabel="真正率")
            ax.legend(frameon=False, loc="lower right")
        else:
            positive_rate = truth.mean()
            ax.axhline(positive_rate, color=RED, linewidth=1.35, linestyle=":", label=f"正例率 · {positive_rate:.0%}")
            ax.set(xlabel="召回率", ylabel="精确率")
            ax.legend(frameon=False, loc="upper right")
        ax.set(xlim=(0, 1.02), ylim=(0, 1.04), xticks=np.linspace(0, 1, 6), yticks=np.linspace(0, 1, 6))
        save_example(mode, fig, columns, zip(truth, logistic, baseline))
