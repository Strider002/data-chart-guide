# Python 绘制模板

这些函数接受已读取的数组。接入用户文件时先核对变量、单位和观测标识，把代码里的显示标签改成项目用语。保留实际输入路径、筛选条件和统计口径，按 [制图与验收](production.md) 在交付尺寸下查看导出结果。

## 比较配对观测

同一对象在两个条件下都有观测时，先按对象标识对齐成一行一个对象。如果每个对象在同一条件下还有重复测量，先按研究设计确定对象级汇总或层次分析。左图展示个体变化，右图用同一差值轴展示每对差值和平均差的 95% t 区间。

~~~python
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import t


def paired_change(before, after):
    a, b = np.asarray(before, dtype=float), np.asarray(after, dtype=float)
    if a.ndim != 1 or a.shape != b.shape:
        raise ValueError("Align the input vectors by subject first.")
    valid = np.isfinite(a) & np.isfinite(b)
    total = len(a)
    a, b = a[valid], b[valid]
    if len(a) < 2:
        raise ValueError("Need at least two complete pairs.")
    difference = b - a
    mean = difference.mean()
    half = t.ppf(.975, len(difference) - 1) * difference.std(ddof=1) / np.sqrt(len(difference))
    fig, (paired, change) = plt.subplots(1, 2, figsize=(6, 2.7), layout="constrained")
    paired.plot([0, 1], [a, b], color="#244e83", alpha=.45, marker="o", markersize=3)
    paired.set(xticks=[0, 1], xticklabels=["Before", "After"], ylabel="Measurement")
    paired.set_title(f"Complete pairs: {len(a)}/{total}", loc="left", fontsize=10)
    change.axvline(0, color="#455469", linestyle=":", linewidth=1)
    change.plot(difference, np.zeros(len(a)), "|", color="#244e83", alpha=.65)
    change.errorbar(mean, 1, xerr=half, color="#9f3f39", fmt="D", capsize=3)
    change.set(xlabel="After − before", yticks=[0, 1],
               yticklabels=["Pairs", "Mean + 95% CI"], ylim=(-.5, 1.5))
    return fig, (mean - half, mean + half)
~~~

区间针对相互独立的配对差值，小样本时尤其需要评估差值分布的适用性。模板做完整配对分析，图注需交代丢失比例和可能的选择偏差。存在聚类或重复测量时按研究设计重算区间。

## 测试集校准

先固定模型，再用未参与拟合的测试概率。横轴为各箱平均预测概率，纵轴为各箱实际正例比例。

~~~python
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np


def calibration(y, probability):
    label, probability = np.asarray(y), np.asarray(probability)
    if label.ndim != 1 or label.shape != probability.shape or not label.size:
        raise ValueError("Expected matching nonempty label and probability vectors.")
    if not (np.isin(label, [0, 1]).all() and
            np.isfinite(probability).all() and
            np.all((probability >= 0) & (probability <= 1))):
        raise ValueError("Expected binary labels and finite probabilities from zero to one.")
    edges = np.linspace(0, 1, 11)
    index = np.digitize(probability, edges[1:-1])
    count = np.bincount(index, minlength=10)
    valid = count > 0
    predicted = np.full(10, np.nan)
    observed = np.full(10, np.nan)
    predicted[valid] = np.bincount(index, weights=probability, minlength=10)[valid] / count[valid]
    observed[valid] = np.bincount(index, weights=label, minlength=10)[valid] / count[valid]
    fig, (top, bottom) = plt.subplots(2, 1, sharex=True, layout="constrained")
    top.plot(predicted, observed, "o-", color="#244e83", clip_on=False, markersize=5)
    top.plot([0, 1], [0, 1], "--", color="#455469")
    top.set(ylabel="Observed share", xlim=(0, 1), ylim=(0, 1))
    bottom.bar((edges[1:] + edges[:-1]) / 2, count, width=.08, color="#244e83")
    bottom.set(xlabel="Predicted probability", ylabel="Count")
    bottom.yaxis.set_major_locator(MaxNLocator(integer=True))
    return fig
~~~

空箱保留在样本量图中，校准曲线经过空箱时断开。少样本的箱应保留人数。若用于对比多个模型，测试记录和分箱规则需要可比。

## 拟合曲面与俯视图

拟合模型或读取模型的预测网格。坐标色标使用同一范围，三维图可与二维等高线一起交付。

~~~python
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np


def compare_views(x_grid, y_grid, fitted, *, supported=None):
    x, y = np.asarray(x_grid, dtype=float), np.asarray(y_grid, dtype=float)
    z = np.ma.asarray(fitted, dtype=float).filled(np.nan)
    if x.ndim != 2 or min(x.shape) < 2 or x.shape != y.shape or y.shape != z.shape:
        raise ValueError("Use matching two-dimensional coordinate and prediction grids.")
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError("Coordinate grids must be finite.")
    x_span, y_span = np.ptp(x), np.ptp(y)
    if min(x_span, y_span) <= 0:
        raise ValueError("Both coordinate axes need a nonzero range.")
    if supported is not None:
        supported = np.asarray(supported)
        if supported.shape != z.shape or supported.dtype.kind != "b":
            raise ValueError("The support mask must be a Boolean array matching the grid.")
        z = np.where(supported, z, np.nan)
    finite = z[np.isfinite(z)]
    if not finite.size or finite.min() == finite.max():
        raise ValueError("Contours require a finite range of fitted values.")
    z = np.ma.masked_invalid(z)
    fig = plt.figure(figsize=(8.4, 4.2))
    layout = fig.add_gridspec(1, 3, width_ratios=[1, 1, .05], wspace=.42,
                             left=.14, right=.89, bottom=.15, top=.92)
    three = fig.add_subplot(layout[0, 0], projection="3d", proj_type="ortho")
    plan = fig.add_subplot(layout[0, 1], aspect="equal")
    legend_axis = fig.add_subplot(layout[0, 2])
    levels = np.linspace(finite.min(), finite.max(), 9)
    floor, ceiling = levels[0], levels[-1]
    three.plot_surface(x, y, z, cmap="viridis", vmin=floor, vmax=ceiling)
    fill = plan.contourf(x, y, z, levels=levels, cmap="viridis",
                         vmin=floor, vmax=ceiling, corner_mask=False)
    three.set(xlabel="Factor A", ylabel="Factor B", zlabel="Predicted response")
    three.view_init(elev=27, azim=35)
    three.set_box_aspect((x_span, y_span, .75 * max(x_span, y_span)))
    plan.set(xlabel="Factor A", ylabel="Factor B")
    plan.yaxis.set_major_locator(MaxNLocator(nbins=4))
    fig.colorbar(fill, cax=legend_axis, label="Predicted response",
                 ticks=MaxNLocator(nbins=5))
    return fig
~~~

用 `supported` 明确标出已有研究支持的网格。网格通常以观测范围、适用域或可行域划界，应在图注写清规则。不规则网格缺乏足够支持时，可改画带边界的点或三角剖分。若要展示预测不确定性，另画预测区间上下界或区间宽度并注明覆盖口径。
