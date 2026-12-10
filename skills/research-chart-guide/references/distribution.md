# 看数据与分布

图表目录 v1.2.0。先看取值范围、离群和缺失，再读分布形态。

## 平面直方图

- **问题**　一个连续变量主要落在哪些区间？分布偏斜吗？
- **何时用**　适合第一次检查连续数据，也可查看回归残差的分布。遇到不稳定的峰形，试几组箱宽再判断。
- **画法**　指定等宽箱和箱边界，横轴放数值、纵轴放记录数，从零起画相邻柱。
- **例图口径**　120 次模拟配送记录。区间宽度为 5 分钟，柱高表示区间内的记录数。
- **模型**　频数统计与经验密度
- **评分**　难度 1/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/histogram.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/histogram.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/histogram.csv)

## 箱线图

- **问题**　不同组的典型水平、离散程度和极端值有何差别？
- **何时用**　可用于组间检验前的探索。样本量小或怀疑有多个峰时，加原始点或分布图。离开须的点值得查看，是否排除取决于数据来源和分析目的。
- **画法**　按组算中位数与四分位数，画箱体和 1.5 倍四分位距规则下的须，并标出须外观测。
- **例图口径**　每站 36 条模拟记录。箱体从第一四分位数到第三四分位数，须外观测单独绘制。
- **模型**　四分位数汇总与 Tukey 箱线图
- **评分**　难度 1.5/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/boxplot.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/boxplot.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/boxplot.csv)

## 堆叠点图

- **问题**　每个离散值出现几次？
- **何时用**　适合较小的离散样本。连续值需按有意义的精度分箱，并说明精度。
- **画法**　横轴放观测取值，把相同取值的点从第 1 层向上堆叠。
- **例图口径**　56 条模拟计数，每个点对应一条观测。
- **模型**　离散频数
- **评分**　难度 1.5/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/dot-frequency.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/dot-frequency.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/dot-frequency.csv)

## 缺失矩阵图

- **问题**　缺失是否集中在某段时间或某几个字段？
- **何时用**　适合找连续断采和共缺。比较频数时可进一步画缺失模式条形图。
- **画法**　沿原记录顺序排列行，把掩码画成按单元格显示的矩阵。
- **例图口径**　60 行、5 列模拟记录，保留采集顺序。深色显示缺失。
- **模型**　二元缺失掩码
- **评分**　难度 1.5/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/missing-matrix.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/missing-matrix.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/missing-matrix.csv)

## 帕累托图

- **问题**　最常见的几类问题占了多少？
- **何时用**　适合按影响规模排查类别。累计份额只适用于同一总体口径。
- **画法**　先按单类频数排序，再计算累计比例。把计数和比例标在各自的纵轴。
- **例图口径**　柱形按同一分母下的频数降序排列，右轴为累计占比。
- **模型**　排序与累计占比
- **评分**　难度 1.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/pareto-chart.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/pareto-chart.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/pareto-chart.csv)

## 缺失模式条形图

- **问题**　哪些字段常一起缺失？每种缺失组合影响了多少行？
- **何时用**　适合在插补或删行前排查缺失。图能提示哪些字段共缺和影响规模，缺失机制还需要结合采集条件、时间和维度判断。
- **画法**　对每行构造缺失掩码并计数，左侧标出每组缺失字段，右侧画相同顺序的频数条。
- **例图口径**　120 条模拟观测和 4 个字段。每一行是一种缺失组合，叉号表示缺失，右侧柱长表示对应的记录数。
- **模型**　缺失掩码与组合计数
- **评分**　难度 2/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/missing-patterns.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/missing-patterns.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/missing-patterns.csv)

## 经验累积分布图

- **问题**　给定一个门槛，有多少记录达到要求？
- **何时用**　适合达标率、分位数和两组分布比较。比较不同样本量时读累计比例，小样本曲线的每一级阶梯会更大。
- **画法**　排序数据，把每个取值处的累计频率画成右连续阶梯，并标记需要比较的业务门槛。
- **例图口径**　每条线路 90 条模拟记录。红色竖线标出 25 分钟门槛，圆点是对应的累计比例。
- **模型**　经验累积分布函数（ECDF）
- **评分**　难度 2/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/ecdf.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/ecdf.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/ecdf.csv)

## 小提琴图

- **问题**　组间的峰形和分位数有何差别？
- **何时用**　适合比较多组连续分布。宽度归一方式和带宽应交代。
- **画法**　沿数值轴计算每组密度，在组中心两侧镜像绘制，叠加四分位范围。
- **例图口径**　每组 84 条模拟记录。各组核密度的宽度独立归一到相同最大值。
- **模型**　镜像核密度
- **评分**　难度 2/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/violin.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/violin.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/violin.csv)

## 二维频数直方图

- **问题**　大量散点重叠时，记录聚集在哪？
- **何时用**　适合有明确边界或需跨资料对照的密集散点。对照应共用网格和色标。
- **画法**　指定两轴分箱的边界与起点，计算每格的频数，用带单位的顺序色标呈现。
- **例图口径**　18×18 的矩形网格，以格内观测数着色。
- **模型**　二维分箱
- **评分**　难度 2/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/bivariate-frequency.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/bivariate-frequency.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/bivariate-frequency.csv)

## 核密度图

- **问题**　把随机波动画平一点后，分布里还能看出几个峰？
- **何时用**　适合比较连续分布形状。对于小样本、离散数据或有硬边界的数据，先看看原始点或 ECDF，并检查核在边界外的延伸。
- **画法**　选定核函数和带宽规则，沿共用数轴估计各组密度并叠加原始值短线。
- **例图口径**　两组模拟等待时间，各 140 条记录。线型区分批次，底部短线表示原始观测。
- **模型**　高斯核密度估计（KDE）
- **评分**　难度 2.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/density.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/density.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/density.csv)

## Q–Q 图

- **问题**　数据的分位数和理论分布吻合吗？偏差主要在中间还是尾部？
- **何时用**　可检查连续数据或回归残差是否接近某个参考分布。残差彼此相关时，要结合模型设定以及时序图一起判断。
- **画法**　将排序后的样本值与理论分位数一一配对，注明分布参考与标准化方式。
- **例图口径**　100 条模拟厚尾观测先按样本均值和标准差标准化。虚线为两轴相等的参考线。
- **模型**　正态概率图与分布诊断
- **评分**　难度 2.5/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/qq.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/qq.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/qq.csv)

## 雨云图

- **问题**　能同时保留原始值、分位数和密度吗？
- **何时用**　适合样本量中等、要看分布细节的组间比较。抖动只沿分组轴，加到数值轴会改变读数。
- **画法**　把半小提琴、四分位摘要及抖动点按同一数值尺度排列。
- **例图口径**　每组 84 条模拟记录。一侧是独立归一的核密度，另一侧是带轻微抖动的原始点。
- **模型**　原始观测、核密度与分位数
- **评分**　难度 2.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/raincloud.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/raincloud.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/raincloud.csv)

## 山脊图

- **问题**　许多批次的分布整体移向哪边？
- **何时用**　适合比较多个分布。小样本或严重重叠时补分面或原始点。
- **画法**　在同一数值范围计算各组密度，按组加垂直偏移，再用同一密度缩放画曲线和填充。
- **例图口径**　各批用固定规则的高斯核密度，共用纵向缩放。
- **模型**　平移后的核密度
- **评分**　难度 2.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/ridgeline.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/ridgeline.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/ridgeline.csv)

## P–P 图

- **问题**　经验概率与拟合概率偏离多少？
- **何时用**　适合分布拟合的探索。要细看极端分位时可加 Q–Q 图。
- **画法**　排序、计算两种累计位置，再以共同的零到一尺度绘制概率对与等值线。
- **例图口径**　对 90 个模拟值，使用样本均值和标准差代入正态 CDF。
- **模型**　模型 CDF 对经验绘图位置
- **评分**　难度 2.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/pp-plot.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/pp-plot.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/pp-plot.csv)

## 双样本 Q–Q 图

- **问题**　两个样本的分布在哪些分位分开？
- **何时用**　适合比较连续分布。样本量小的尾端应谨慎解读。
- **画法**　用同一分位网格对两组分别插值，叠加一比一参考线。
- **例图口径**　在相同的 2%–98% 分位网格上估计两样本的分位数。
- **模型**　同分位配对
- **评分**　难度 2.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/qq-two-sample.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/qq-two-sample.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/qq-two-sample.csv)

## 字母值图

- **问题**　较大的样本里，各组的尾部范围差多少？
- **何时用**　适合关注尾部的组间比较。小组别的深层分位不稳定，框层数应减少。
- **画法**　先画覆盖中间一半的框，再朝两端加入更靠尾部的分位区间。
- **例图口径**　每组 84 条模拟记录，依次展示 25%、12.5%、6.25% 与 3.125% 两侧分位形成的区间。
- **模型**　成对的嵌套分位数
- **评分**　难度 3/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/boxen.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/boxen.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/boxen.csv)

## 洛伦兹曲线

- **问题**　总量是否集中在少数样本？
- **何时用**　适合收入、消耗等非负总量的集中分析。用相同样本权重口径比较。
- **画法**　排序后同时累计样本份额和数值份额，加入完全均等的对角线。
- **例图口径**　分别从小到大排序，每组都归一到样本总量。
- **模型**　排序值的累计份额
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/lorenz.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/lorenz.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/lorenz.csv)

## 均值–方差图

- **问题**　计数波动是否随平均水平快速增加？
- **何时用**　适合检查计数过度离散。零值统计量需单独处理，异质组应先查分组。
- **画法**　汇总每组均值与样本方差，比较同一尺度上的 Poisson 参考线。
- **例图口径**　每个点是一组 45 次观测，坐标采用对数尺度，虚线为方差等于均值。
- **模型**　计数均值与离散程度
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/mean-variance.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/mean-variance.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/mean-variance.csv)
