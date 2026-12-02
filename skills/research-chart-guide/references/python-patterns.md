# Python 绘制模板

这些例子的输入是用户提供或明确标记的模拟数据。输出时把示例字段名换成数据的实际变量与单位。需要出版图时按交付尺寸重新检查字号和图注。

## 比较配对观测

同一对象在两个条件下都有观测时，将观测整理成一行一个对象。主图画配对变化，区间应针对配对差值计算。

~~~python
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import t


def paired_change(before, after):
    a, b = np.asarray(before), np.asarray(after)
    if a.ndim != 1 or a.shape != b.shape:
        raise ValueError("Align the input vectors by subject first.")
    valid = np.isfinite(a) & np.isfinite(b)
    a, b = a[valid], b[valid]
    if len(a) < 2:
        raise ValueError("Need at least two complete pairs.")
    difference = b - a
    half = t.ppf(.975, len(difference) - 1) * difference.std(ddof=1) / np.sqrt(len(difference))
    fig, ax = plt.subplots()
    ax.plot([0, 1], [a, b], color="#244e83", alpha=.4, marker="o")
    ax.set(xticks=[0, 1], xticklabels=["Before", "After"], ylabel="Measurement")
    return fig, (difference.mean() - half, difference.mean() + half)
~~~

若输入原本是独立组，改为独立组差异估计。遇到按设备、门店或受试者成簇的观测，统计单位需要单独明确。

## 测试集校准

先固定模型，再用未参与拟合的测试概率。横轴为各箱平均预测概率，纵轴为各箱实际正例比例。

~~~python
import matplotlib.pyplot as plt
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
    predicted = np.bincount(index, weights=probability, minlength=10)[valid] / count[valid]
    observed = np.bincount(index, weights=label, minlength=10)[valid] / count[valid]
    fig, (top, bottom) = plt.subplots(2, 1, sharex=True, layout="constrained")
    top.plot(predicted, observed, "o-", color="#244e83")
    top.plot([0, 1], [0, 1], "--", color="#455469")
    top.set(ylabel="Observed share", xlim=(0, 1), ylim=(0, 1))
    bottom.bar((edges[1:] + edges[:-1]) / 2, count, width=.08, color="#244e83")
    bottom.set(xlabel="Predicted probability", ylabel="Count")
    return fig
~~~

少样本的箱应保留人数。若用于对比多个模型，测试记录和分箱规则需要可比。

## 拟合曲面与俯视图

拟合模型或读取模型的预测网格。坐标色标使用同一范围，三维图可与二维等高线一起交付。

~~~python
import matplotlib.pyplot as plt
import numpy as np


def compare_views(x_grid, y_grid, fitted):
    x, y, z = np.asarray(x_grid), np.asarray(y_grid), np.asarray(fitted)
    if x.ndim != 2 or min(x.shape) < 2 or x.shape != y.shape or y.shape != z.shape:
        raise ValueError("Use matching two-dimensional coordinate and prediction grids.")
    finite = z[np.isfinite(z)]
    if not finite.size or finite.min() == finite.max():
        raise ValueError("Contours require a finite range of fitted values.")
    z = np.ma.masked_invalid(z)
    fig = plt.figure(layout="constrained")
    three = fig.add_subplot(1, 2, 1, projection="3d", proj_type="ortho")
    plan = fig.add_subplot(1, 2, 2)
    levels = np.linspace(finite.min(), finite.max(), 9)
    floor, ceiling = levels[0], levels[-1]
    three.plot_surface(x, y, z, cmap="viridis", vmin=floor, vmax=ceiling)
    fill = plan.contourf(x, y, z, levels=levels, cmap="viridis", vmin=floor, vmax=ceiling)
    three.set(xlabel="Factor A", ylabel="Factor B", zlabel="Predicted response")
    plan.set(xlabel="Factor A", ylabel="Factor B")
    fig.colorbar(fill, ax=plan, label="Predicted response")
    return fig
~~~

有不可行域或缺测区时先做遮罩，避免曲面跨越不可解释的区域。若要展示预测不确定性，另画预测区间上下界或区间宽度并注明覆盖口径。
