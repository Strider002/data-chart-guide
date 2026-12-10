"""The versioned catalogue and its task-based reading order."""

from dataclasses import replace

from guide import GROUPS as ORIGINAL, Group
from v1_catalog import (
    COMPARISONS, DIAGNOSTICS, EVALUATION, EXPLORATION, OPTIMIZATION,
    RELATIONSHIPS, RELIABILITY, SERIES, STRUCTURE, THREE_D,
)
import v11_catalog as expanded


VERSION = "1.2.0"
_LEGACY = {chart.slug: chart for group in ORIGINAL for chart in group.charts}
_LEGACY_RECIPES = {
    "histogram": (1, "指定等宽箱和箱边界，横轴放数值、纵轴放记录数，从零起画相邻柱。"),
    "boxplot": (1.5, "按组算中位数与四分位数，画箱体和 1.5 倍四分位距规则下的须，并标出须外观测。"),
    "missing-patterns": (2, "对每行构造缺失掩码并计数，左侧标出每组缺失字段，右侧画相同顺序的频数条。"),
    "ecdf": (2, "排序数据，把每个取值处的累计频率画成右连续阶梯，并标记需要比较的业务门槛。"),
    "density": (2.5, "选定核函数和带宽规则，沿共用数轴估计各组密度并叠加原始值短线。"),
    "qq": (2.5, "将排序后的样本值与理论分位数一一配对，注明分布参考与标准化方式。"),
    "paired-lines": (1.5, "按对象标识配对，在两根条件轴上画原始测量，再把每个对象的两个点相连。"),
    "coefficients": (3, "拟合后提取各系数和区间，按共用轴画点线，标明零差参考和标准化口径。"),
    "interaction": (3, "保留组别，在共同的解释变量范围内画各组观测与交互模型的拟合线。"),
    "scatter-fit": (1.5, "先画完整观测散点，在数据支持的横轴范围内叠加最小二乘拟合线。"),
    "hexbin": (2, "用固定六边形网格统计每格记录数，绘制非空格子并添加计数色标。"),
    "correlation": (2.5, "计算成对相关，将矩阵下三角画在以零为中心的发散色标中，并注记数值。"),
    "actual-predicted": (2, "配对测试集真实值与预测值，轴刻度保持可比，叠加一比一虚线。"),
    "confusion-matrix": (2, "用真实类作行、预测类作列计数，注明归一化方向，单元格保留频数和比例。"),
    "roc": (3, "扫描阈值，横轴画假正率、纵轴画真正率，加入随机排序对角线。"),
    "precision-recall": (3, "每个阈值计算召回率与精确率，以测试集正例率作为基线。"),
    "calibration": (3.5, "按测试概率等宽分箱，绘制箱内均值与实际发生率，并同时呈现各箱样本数。"),
    "learning-curve": (3.5, "在共同验证划分内改变训练样本量，汇总训练与验证得分并注明色带口径。"),
    "time-series": (1, "按观测时间排序画线，标注单位和缺测，平滑线另用线型并说明窗口。"),
    "acf": (3, "对去均值的序列计算各滞后的样本相关，画带零参考线的针状图。"),
    "stl": (3.5, "给定明确季节周期做 STL，把原序列、趋势、季节和余项按共同时间轴排列。"),
    "rolling-error": (3.5, "逐期只用历史观察生成样本外预测，再计算固定窗长的滚动 MAE。"),
    "forecast": (3, "沿时间轴以不同线型绘制历史和预测，用色带显示逐期预测区间并说明覆盖对象。"),
    "residual": (2.5, "从同一模型获取拟合值与原始残差，画点并加零参考线。"),
    "scale-location": (3, "取内部学生化残差绝对值的平方根，与拟合值作散点，叠加局部平滑。"),
    "cooks-distance": (3.5, "计算每条观测的 Cook 距离，标出典型高影响点和参考线，保留行标识。"),
    "partial-dependence": (4, "在一组特征格点上逐项替换背景数据，取得预测平均并叠加少量个体曲线。"),
    "permutation-importance": (3.5, "在固定留出集重复置换单个输入列，画每轮误差相对原误差的变化。"),
    "scree": (2.5, "按从大到小排列 PCA 特征值，换成解释比例。以成分序号为横轴标出变化。"),
    "pca-biplot": (3.5, "以样本的前两维得分为点，叠加明确缩放的变量相关载荷箭头并注明轴解释率。"),
    "dendrogram": (3, "按选定距离与 Ward 连接准则生成合并树，展示样本叶节点和一个候选切割高度。"),
    "silhouette": (3.5, "以簇为单位排序单样本轮廓系数，绘制水平带并标出零和全体平均值。"),
    "pareto-front": (3.5, "画所有已评估方案，在目标空间单独标识非支配点，注明各轴优化方向。"),
    "vector-field": (3.5, "按三维位置画箭头，用相同尺度把速度分量映射到箭头，保留空间比例和参考速度。"),
}


def legacy(*slugs):
    return tuple(replace(_LEGACY[slug], difficulty=_LEGACY_RECIPES[slug][0],
                         recipe=_LEGACY_RECIPES[slug][1], is_3d=slug == "vector-field")
                 for slug in slugs)


_CLARITY = {
    slug: rating
    for rating, slugs in {
        5: "histogram boxplot dot-frequency missing-matrix bar paired-lines dumbbell scatter-fit actual-predicted confusion-matrix time-series residual gantt",
        4.5: "missing-patterns ecdf violin raincloud grouped-bar stacked-share mean-ci coefficients interaction effect-size forest power hexbin loess binned-relationship calibration learning-curve gains training-loss model-error time-calendar forecast rolling-error stl forecast-fan changepoint vif bootstrap tornado cooks-distance permutation-importance scree cluster-elbow cluster-profile control-chart kaplan-meier convergence feasible-region pareto-front",
        3.5: "boxen qq bubble parallel-coordinates ellipse ks pacf periodogram ale mcmc-trace distance-heatmap pca-biplot tsne space-time-trajectory vector-field coordinate-errors-3d triangulated-surface covariance-ellipsoid ecdf-surface tetrahedral-composition spectral-waterfall",
    }.items()
    for slug in slugs.split()
}


def group(slug, name, description, *parts):
    charts = (
        chart if chart.clarity else replace(chart, clarity=_CLARITY.get(chart.slug, 4))
        for entries in parts for chart in entries
    )
    return Group(slug, name, description, tuple(sorted(charts, key=lambda chart: chart.difficulty)))


GROUPS = (
    group("distribution", "看数据与分布", "先看取值范围、离群和缺失，再读分布形态。",
          legacy("histogram", "boxplot", "missing-patterns", "ecdf", "density", "qq"), EXPLORATION, expanded.DISTRIBUTIONS),
    group("comparison", "比较组别与效果", "比较总量、构成、配对变化、效应量和区间。",
          legacy("paired-lines", "coefficients", "interaction"), COMPARISONS, expanded.COMPARISONS),
    group("relationships", "分析变量关系", "看相关方向、局部趋势、高维剖面和列联结构。",
          legacy("scatter-fit", "hexbin", "correlation"), RELATIONSHIPS, expanded.RELATIONSHIPS),
    group("classification", "评估模型表现", "核对预测误差、分类阈值、概率校准和验证稳定性。",
          legacy("actual-predicted", "confusion-matrix", "roc", "precision-recall", "calibration", "learning-curve"), EVALUATION, expanded.EVALUATION),
    group("time", "分析时序与预测", "从趋势、季节和滞后出发，再看回测与未来区间。",
          legacy("time-series", "acf", "stl", "rolling-error", "forecast"), SERIES, expanded.SERIES),
    group("diagnostics", "诊断与解释模型", "检查拟合误差、影响点、参数敏感性和预测贡献。",
          legacy("residual", "scale-location", "cooks-distance", "partial-dependence", "permutation-importance"), DIAGNOSTICS, expanded.DIAGNOSTICS),
    group("structure", "做降维与聚类", "比较成分、样本距离、簇数和组内分离程度。",
          legacy("scree", "pca-biplot", "dendrogram", "silhouette"), STRUCTURE, expanded.STRUCTURE),
    group("quality", "看生存与质量", "识别删失、寿命分布及过程异常。",
          RELIABILITY, expanded.QUALITY),
    group("optimization", "做优化与决策", "展示约束、收敛、排程和多目标方案。",
          legacy("pareto-front"), OPTIMIZATION, expanded.OPTIMIZATION),
    group("spatial", "画三维与空间图", "当第三维有实际含义时，切换视角查看点云、曲面与工程场。",
          legacy("vector-field"), THREE_D, expanded.SPATIAL_ENTRIES),
)

CHARTS = tuple(chart for category in GROUPS for chart in category.charts)
