---
name: research-chart-guide
description: Select, draw, or review research charts for statistical analyses, fitted models, time series, optimization, and three-dimensional data. Use when the user asks which figure fits a research question, needs a plotting recipe, or wants a model result visualized from data.
---

# 科研图表选型与绘制

先确定要比较或估计的量、观测单位、分组或配对结构，以及结果来自哪一批数据。选主图时以要回答的具体问题为起点。希望解释模型或证明模型有效时，分别核对训练、验证、留出和时序回测的口径。

## 从问题选图

| 要回答的问题 | 常用起点 | 需要时再看 |
| --- | --- | --- |
| 数据分布如何，哪些字段缺失？ | 直方图、箱线图、缺失矩阵 | [数据与分布](references/distribution.md) |
| 组间差多少，估计有多不确定？ | 配对连线、均值差区间、森林图 | [组别与效果](references/comparison.md) |
| 变量之间有怎样的关系？ | 散点拟合、相关热图、局部平滑 | [变量关系](references/relationships.md) |
| 模型在新数据上表现怎样？ | 实际–预测、混淆矩阵、校准 | [模型评估](references/classification.md) |
| 时间上有什么结构，还能预测多远？ | 时间折线、STL、ACF、预测区间 | [时序与预测](references/time.md) |
| 模型哪里失准，最依赖哪些输入？ | 残差、杠杆、置换重要性 | [诊断与解释](references/diagnostics.md) |
| 高维数据怎样分组？ | 碎石、PCA、树状图、轮廓系数 | [降维与聚类](references/structure.md) |
| 失效风险或过程波动怎样变化？ | Kaplan–Meier、单值控制图 | [生存与质量](references/quality.md) |
| 约束下应选择哪个方案？ | 可行域、收敛曲线、帕累托前沿 | [优化与决策](references/optimization.md) |
| 第三个坐标或曲面高度有何实际含义？ | 三维散点、响应面、时空轨迹 | [三维与空间](references/spatial.md) |

每个分册列出图表的适用问题、画法、区间或数据口径和例图。遇到多个候选时，优先选择最容易读出目标量的图。只有补图能回答另一项必要问题时才成组推荐。星级是阅读和实现难度，满分 5 星，允许半星。

## 绘制与验收

- **数据与模型先对齐。** 组间设计先查独立、配对或分层。预测评估记录数据划分，时序回测只使用预测时点前可知的信息。需要重采样时，保留配对、聚类或时间结构。
- **把图上的统计量说清。** 标出轴单位、比例分母、参考线与区间类型。区分原始波动、估计不确定性、未来观测、缺失和删失。分类模型注明阈值，校准图补分箱样本量。
- **三维有定义才用。** 分别标注空间位置、时间、响应高度或组成份额。比较视角时保持坐标、比例和色标一致。遮挡较重时加正交视图、切片或二维等高线，保留可复核读数。
- **最后看实际导出图。** 检查文字、重叠、色标、零基线、对齐和图注。重要类别或曲线同时用形状、线型或文字区分。代码写清输入字段、随机种子和统计口径。

需要代码时，先看对应分册中的画法。需要从头写出可运行的示例时，参考 [Python 绘制模板](references/python-patterns.md)。模拟数据应明确标识，并与真实研究结果区分。
