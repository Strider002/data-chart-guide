---
name: research-chart-guide
description: Select, draw, or review research charts for statistical analyses, fitted models, time series, optimization, and three-dimensional data. Use when the user asks which figure fits a research question, needs a plotting recipe, or wants a model result visualized from data.
---

# 科研图表选型与绘制

## 工作顺序

1. 用一句话概括读者需要从图中判断什么。确认观测单位、目标量、分组或配对、时间顺序和已有模型输出。
2. 先查 [什么时候用哪些图](references/selection.md)。沿对应问题的候选顺序选主图。只有需要显示另一种关键信息时才加补图，并说明补图回答什么。
3. 在下方分册中打开图表条目，确认输入字段、统计口径、轴、参考线和区间。详情页提供公式、独立运行的 Python 和配套 CSV。处理用户数据时，先将脚本中的模拟输入替换为用户数据，并按研究设计复算统计量。
4. 如果数据结构或模型输出不足以支持图表，列出缺少的明细并给出能用现有字段绘制的图。回归和预测先查结果来自训练、验证、留出还是滚动回测，再决定用图支持哪些判断。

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

10 个分册共收录 176 种图。难度衡量计算、绘制及解释的统计门槛，直观性衡量该例图回答对应问题的直接程度。两项均以五星和半星呈现，选型仍取决于数据与研究问题。

## 绘制与验收

- **数据与模型先对齐。** 组间设计先查独立、配对或分层。预测评估记录数据划分，时序回测只使用预测时点前可知的信息。需要重采样时，保留配对、聚类或时间结构。
- **把图上的统计量说清。** 标出轴单位、比例分母、参考线与区间类型。区分原始波动、估计不确定性、未来观测、缺失和删失。分类模型注明阈值，校准图补分箱样本量。
- **三维有定义才用。** 分别标注空间位置、时间、响应高度或组成份额。比较视角时保持坐标、比例和色标一致。遮挡较重时加正交视图、切片或二维等高线，保留可复核读数。
- **最后看实际导出图。** 检查文字、重叠、色标、零基线、对齐和图注。重要类别或曲线同时用形状、线型或文字区分。代码写清输入字段、随机种子和统计口径。

需要写代码时，优先结合分册和专用下载脚本，也可参考 [Python 绘制模板](references/python-patterns.md)。交付时给出选图理由、适用前提、实际用到的数据列和统计量，注明模拟或真实数据。
