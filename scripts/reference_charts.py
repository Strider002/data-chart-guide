"""Examples for data quality, model evaluation, clustering, and optimization."""

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
from scipy.special import expit
from sklearn.cluster import KMeans
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, silhouette_samples
from sklearn.model_selection import StratifiedKFold, learning_curve
from sklearn.tree import DecisionTreeClassifier
from statsmodels.tsa.seasonal import STL

from chart_base import (
    BLUE, FIGURE_SIZE, GOLD, INK, LINE, MUTED, PALE, RED, TEAL, panel, save_example,
)


def missing_patterns():
    rng = np.random.default_rng(694)
    fields = ["气温", "湿度", "流量", "压力"]
    patterns = np.array([
        [0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 1],
        [1, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0],
    ], dtype=bool)
    counts = np.array([65, 20, 14, 10, 7, 4])
    mask = np.repeat(patterns, counts, axis=0)
    rng.shuffle(mask)
    readings = rng.normal([23, 66, 45, 104], [2, 6, 8, 3], mask.shape)

    fig, (matrix, bars) = plt.subplots(1, 2, sharey=True, figsize=FIGURE_SIZE,
                                        gridspec_kw={"width_ratios": (1, 1.35)})
    fig.subplots_adjust(left=.07, right=.95, top=.83, bottom=.16, wspace=.12)
    row = np.arange(len(counts))
    col = np.arange(len(fields))
    for j in row:
        if j % 2 == 0:
            for ax in (matrix, bars):
                ax.axhspan(j - .5, j + .5, color="#f5f8fb", zorder=0)
        matrix.scatter(col[~patterns[j]], np.full(np.count_nonzero(~patterns[j]), j),
                       s=50, facecolors="white", edgecolors="#9cabc0", linewidths=1.1)
        matrix.scatter(col[patterns[j]], np.full(np.count_nonzero(patterns[j]), j),
                       s=65, color=RED, marker="x", linewidths=2)
    matrix.set(xlim=(-.55, len(fields) - .45), xticks=col, xticklabels=fields)
    matrix.xaxis.tick_top()
    matrix.set_xlabel("× 缺失   ○ 有值", labelpad=11, color=MUTED)
    matrix.tick_params(left=False, labelleft=False, length=0, pad=6)
    matrix.spines[:].set_visible(False)

    bars.barh(row, counts, color=[BLUE] + ["#668bb3"] * 5, height=.56)
    for j, count in zip(row, counts):
        bars.text(count + 1.2, j, f"{count}", ha="left", va="center", fontsize=13)
    bars.set(xlim=(0, 74), ylim=(len(row) - .5, -.5), xticks=(0, 20, 40, 60), xlabel="记录数")
    bars.tick_params(left=False, labelleft=False, length=0)
    bars.spines[["top", "right", "left"]].set_visible(False)
    rows = ((i, *["" if absent else value for value, absent in zip(values, missing)])
            for i, (values, missing) in enumerate(zip(readings, mask), 1))
    save_example("missing-patterns", fig, ["记录序号", *fields], rows)


def paired_lines():
    rng = np.random.default_rng(193)
    before = rng.normal(62, 8.3, 36)
    after = before + rng.normal(-6.7, 6.2, len(before))
    fig, ax = panel(grid_axis="y", margins=(.155, .95, .17, .925))
    for a, b in zip(before, after):
        longer = b > a
        ax.plot([0, 1], [a, b], color=RED if longer else BLUE, alpha=.40,
                linestyle="--" if longer else "-", linewidth=1.1)
    ax.scatter(np.repeat(0, len(before)), before, color=BLUE, s=15, alpha=.55)
    ax.scatter(np.repeat(1, len(after)), after, color=TEAL, s=15, alpha=.60)
    ax.plot([0, 1], [before.mean(), after.mean()], color=INK, marker="D", markersize=6.5,
            linewidth=2.2, label="两次测量的均值")
    ax.set(xlim=(-.35, 1.35), xticks=[0, 1], xticklabels=["界面 A", "界面 B"], ylabel="任务耗时（秒）")
    ax.legend(frameon=False, loc="upper right")
    save_example("paired-lines", fig, ["参与者", "界面 A（秒）", "界面 B（秒）", "B 减 A（秒）"],
                 zip(range(1, len(before) + 1), before, after, after - before))


def confusion_heatmap():
    rng = np.random.default_rng(83)
    means = [[-.8, .2], [.85, .28], [.1, 2.3]]
    names = np.array(["咨询", "退换", "配送"])

    def simulate(sizes):
        return np.vstack([rng.normal(mean, [.83, .73], (n, 2)) for mean, n in zip(means, sizes)]), np.repeat(
            np.arange(len(names)), sizes
        )

    train, train_labels = simulate([120, 100, 100])
    test, truth = simulate([75, 45, 60])
    predicted = LogisticRegression().fit(train, train_labels).predict(test)
    counts = confusion_matrix(truth, predicted, labels=np.arange(len(names)))
    fraction = counts / counts.sum(axis=1, keepdims=True)
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    fig.subplots_adjust(left=.18, right=.88, top=.91, bottom=.19)
    cells = ax.imshow(fraction, cmap="Blues", vmin=0, vmax=1)
    for (i, j), count in np.ndenumerate(counts):
        value = fraction[i, j]
        ax.text(j, i, f"{count} 条\n{value:.0%}", ha="center", va="center",
                color="white" if value >= .64 else INK, fontsize=15, linespacing=1.3)
    ax.set(xlabel="模型预测类别", ylabel="真实类别", xticks=[0, 1, 2], yticks=[0, 1, 2],
           xticklabels=names, yticklabels=names)
    ax.set_xticks(np.arange(-.5, 3, 1), minor=True)
    ax.set_yticks(np.arange(-.5, 3, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.2)
    ax.tick_params(which="both", length=0, pad=7)
    ax.spines[:].set_visible(False)
    colorbar = fig.colorbar(cells, ax=ax, fraction=.06, pad=.08, ticks=np.linspace(0, 1, 5))
    colorbar.ax.yaxis.set_major_formatter(PercentFormatter(1))
    colorbar.outline.set_visible(False)
    save_example("confusion-matrix", fig, ["真实类别", "预测类别"], zip(names[truth], names[predicted]))


def calibration_plot():
    rng = np.random.default_rng(292)

    def simulate(n):
        features = rng.normal(size=(n, 3))
        prob = expit(-.31 + features @ [1.62, -.81, .48])
        return features, rng.binomial(1, prob)

    train, labels = simulate(1400)
    test, truth = simulate(1600)
    scores = LogisticRegression().fit(train, labels).decision_function(test)
    original, sharpened = expit(scores), expit(2.35 * scores)
    fig, (ax, counts) = plt.subplots(2, 1, sharex=True, figsize=FIGURE_SIZE,
                                      gridspec_kw={"height_ratios": (3, 1)})
    fig.subplots_adjust(left=.15, right=.95, top=.94, bottom=.15, hspace=.17)
    edges = np.linspace(0, 1, 11)
    ax.plot([0, 1], [0, 1], color=MUTED, linestyle=":", linewidth=1.35, label="理想校准")
    for label, probs, color, marker, style, offset in [
        ("逻辑回归", original, BLUE, "o", "-", -.017),
        ("放大置信程度", sharpened, RED, "s", "--", .017),
    ]:
        bin_id = np.digitize(probs, edges[1:-1])
        n = np.bincount(bin_id, minlength=10)
        pred_sum = np.bincount(bin_id, weights=probs, minlength=10)
        obs_sum = np.bincount(bin_id, weights=truth, minlength=10)
        shown = n > 0
        ax.plot(pred_sum[shown] / n[shown], obs_sum[shown] / n[shown],
                marker=marker, markersize=4.5, color=color, linestyle=style, linewidth=1.7, label=label)
        centers = (edges[:-1] + edges[1:]) / 2
        counts.bar(centers + offset, n, width=.031, color=color, alpha=.75,
                   hatch="//" if color == RED else None)
    ax.set(ylabel="实际正例比例", ylim=(0, 1.04), yticks=(0, .25, .5, .75, 1))
    ax.legend(loc="upper left", frameon=False, fontsize=12)
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    counts.xaxis.set_major_formatter(PercentFormatter(1))
    counts.set(xlabel="预测概率", ylabel="箱内样本数", xlim=(0, 1), xticks=np.linspace(0, 1, 6))
    for part in (ax, counts):
        part.set_axisbelow(True)
        part.grid(axis="y", color=LINE, linewidth=.75)
        part.spines[["top", "right"]].set_visible(False)
        part.tick_params(length=0, labelsize=13)
    save_example("calibration", fig, ["实际标签", "原始预测概率", "置信程度放大后的概率"],
                 zip(truth, original, sharpened))


def training_size_curve():
    features, labels = make_classification(n_samples=650, n_features=12, n_informative=5,
                                           class_sep=.92, flip_y=.025, random_state=518)
    sizes, train, held_out = learning_curve(
        DecisionTreeClassifier(max_depth=7, min_samples_leaf=6, random_state=41),
        features, labels, train_sizes=np.linspace(.15, 1, 7), scoring="accuracy",
        cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=103), shuffle=True, random_state=21,
    )
    fig, ax = panel(grid_axis="y")
    for scores, color, label, style, marker in [
        (train, BLUE, "训练得分", "-", "o"),
        (held_out, TEAL, "验证得分", "--", "s"),
    ]:
        mean = scores.mean(axis=1)
        deviation = scores.std(axis=1, ddof=1)
        ax.fill_between(sizes, mean - deviation, mean + deviation, color=color, alpha=.13)
        ax.plot(sizes, mean, color=color, linewidth=2.05, linestyle=style,
                marker=marker, markersize=4.5, label=label)
    lowest = min(.60, np.floor((held_out.mean(axis=1) - held_out.std(axis=1, ddof=1)).min() * 10) / 10)
    ax.set(xlabel="每折训练样本数", ylabel="准确率", ylim=(lowest, 1.015))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(frameon=False, loc="lower right")
    rows = ((size, fold, tr, va)
            for size, ts, vs in zip(sizes, train, held_out)
            for fold, (tr, va) in enumerate(zip(ts, vs), 1))
    save_example("learning-curve", fig, ["每折训练样本数", "折号", "训练准确率", "验证准确率"], rows)


def stl_decomposition():
    rng = np.random.default_rng(121)
    months = np.arange(1, 61)
    series = 63 + .41 * months + .003 * months ** 2 + 8 * np.sin((months - 2) * np.pi / 6)
    series += rng.normal(0, 1.65, len(months))
    series[36] += 8
    fit = STL(series, period=12, robust=True).fit()
    fig, axes = plt.subplots(4, 1, sharex=True, figsize=FIGURE_SIZE)
    fig.subplots_adjust(left=.19, right=.95, top=.96, bottom=.15, hspace=.33)
    fig.supylabel("用量（千件）", x=.025, fontsize=13)
    for ax, label, values, color in zip(
        axes, ["原序列", "趋势", "季节项", "余项"],
        [series, fit.trend, fit.seasonal, fit.resid], [INK, BLUE, TEAL, RED],
    ):
        ax.plot(months, values, color=color, linewidth=1.45)
        ax.set_ylabel(label, fontsize=13, rotation=0, labelpad=25, va="center")
        ax.grid(axis="y", color=LINE, linewidth=.7)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(length=0, labelsize=12)
    axes[-1].axhline(0, color=MUTED, linewidth=.8, linestyle=":")
    axes[-1].set(xlabel="月份序号", xticks=[1, 12, 24, 36, 48, 60], xlim=(1, 60))
    save_example("stl", fig, ["月份序号", "观测", "趋势", "季节项", "余项"],
                 zip(months, series, fit.trend, fit.seasonal, fit.resid))


def shuffled_importance():
    rng = np.random.default_rng(380)
    names = np.array(["客流", "价格", "促销", "气温", "随机编号"])

    def simulate(n):
        x = rng.normal(size=(n, 5))
        y = 90 + 13 * x[:, 0] - 8 * x[:, 1] + 6 * x[:, 2] + 2 * x[:, 3] + rng.normal(0, 4, n)
        return x, y

    training, train_y = simulate(450)
    test, test_y = simulate(200)
    model = RandomForestRegressor(n_estimators=70, min_samples_leaf=4, random_state=35).fit(training, train_y)
    result = permutation_importance(model, test, test_y, scoring="neg_mean_absolute_error",
                                    n_repeats=24, random_state=41)
    order = np.argsort(np.median(result.importances, axis=1))
    fig, ax = panel(grid_axis="x", margins=(.20, .95, .17, .91))
    ax.axvline(0, color=RED, linestyle="--", linewidth=1.3)
    ax.boxplot(result.importances[order].T, orientation="horizontal", widths=.54, patch_artist=True,
               tick_labels=names[order], boxprops={"facecolor": PALE, "edgecolor": BLUE},
               whiskerprops={"color": BLUE}, capprops={"color": BLUE},
               medianprops={"color": BLUE, "linewidth": 2},
               flierprops={"marker": "o", "markersize": 3, "markeredgecolor": MUTED})
    ax.set(xlabel="置换后增加的平均绝对误差（件）")
    rows = ((name, i, value) for name, repeats in zip(names, result.importances)
            for i, value in enumerate(repeats, 1))
    save_example("permutation-importance", fig, ["特征", "重复编号", "置换后 MAE 的变化（件）"], rows)


def cluster_silhouette():
    rng = np.random.default_rng(702)
    blocks = [rng.normal(c, spread, size=(n, 2)) for c, spread, n in [
        ([-2, 0], [.60, .55], 37), ([.95, 1.15], [.86, .67], 41), ([1.1, -1.85], [.71, .64], 31),
    ]]
    raw = np.vstack(blocks)
    x = (raw - raw.mean(axis=0)) / raw.std(axis=0, ddof=1)
    raw_labels = KMeans(n_clusters=3, n_init=10, random_state=16).fit_predict(x)
    centers = [x[raw_labels == label, 0].mean() for label in range(3)]
    ordered_labels = np.argsort(np.argsort(centers))[raw_labels]
    scores = silhouette_samples(x, ordered_labels)
    fig, ax = panel(grid_axis="x")
    y_start = 2
    tick_pos = []
    for label, color in enumerate([BLUE, TEAL, GOLD]):
        selected = np.sort(scores[ordered_labels == label])[::-1]
        rows = y_start + np.arange(len(selected))
        ax.barh(rows, selected, height=1.0, color=color, alpha=.81)
        tick_pos.append(rows.mean())
        y_start = rows[-1] + 7
    ax.axvline(scores.mean(), color=RED, linewidth=1.5, linestyle="--",
               label=f"全体均值 {scores.mean():.2f}")
    ax.axvline(0, color=MUTED, linewidth=.8)
    ax.set(xlabel="样本轮廓系数", xlim=(min(-.20, scores.min() - .04), 1),
           ylim=(y_start + 2, 0), yticks=tick_pos, yticklabels=["簇 1", "簇 2", "簇 3"])
    ax.legend(frameon=False, loc="lower right")
    save_example("silhouette", fig, ["标准化特征 A", "标准化特征 B", "聚类标签", "样本轮廓系数"],
                 zip(x[:, 0], x[:, 1], ordered_labels + 1, scores))


def pareto_front():
    workers, vehicles, priority = np.meshgrid(np.arange(2, 11), np.arange(1, 9), [0, 1], indexing="ij")
    workers, vehicles, priority = workers.ravel(), vehicles.ravel(), priority.ravel()
    costs = 98 + 12 * workers + 7 * vehicles + 15 * priority
    times = 26 / (workers + .9 * vehicles + 1.5 * priority) + .025 * (workers - 5) ** 2 + .04 * (vehicles - 4) ** 2
    objectives = np.column_stack((costs, times))
    no_worse = (objectives[:, None, :] <= objectives[None, :, :]).all(axis=-1)
    better = (objectives[:, None, :] < objectives[None, :, :]).any(axis=-1)
    frontier = ~(no_worse & better).any(axis=0)
    fig, ax = panel()
    ax.scatter(costs[~frontier], times[~frontier], marker="o", facecolors="none", edgecolors="#7190b1",
               s=28, alpha=.66, label="其他可行方案")
    ax.scatter(costs[frontier], times[frontier], marker="D", color=RED,
               s=33, zorder=3, label="非支配方案")
    ax.set(xlabel="配送成本（元）", ylabel="完成时间（小时）")
    ax.legend(frameon=False, loc="upper right")
    save_example("pareto-front", fig, ["人员数", "车辆数", "是否采用优先调度", "配送成本（元）", "完成时间（小时）", "是否非支配"],
                 zip(workers, vehicles, priority, costs, times, frontier.astype(int)))


REFERENCE_CHARTS = (
    missing_patterns, paired_lines, confusion_heatmap, calibration_plot, training_size_curve,
    stl_decomposition, shuffled_importance, cluster_silhouette, pareto_front,
)
