---
name: research-chart-guide
description: Select, draw, revise, or review evidence-based research figures from statistical data or model outputs, including experiments, forecasts, optimization, and spatial data. Use for chart choice, reproducible Python figures, figure audits, and multi-panel scientific figures.
---

# 科研图表选型与绘制

## 按任务处理

| 用户需要 | 从哪里开始 |
| --- | --- |
| 只选图 | 说清读者要判断什么，再查 [什么时候用哪些图](references/selection.md)。给出主图、必要字段和选择理由。只有候选回答的问题不同时，才列出备选。 |
| 从数据画图 | 先抽查数据，再读对应分册。需要绘制多面板、投稿图或整组图件时，查 [制图与验收](references/production.md)。配对比较、概率校准和拟合曲面可参考 [Python 绘制模板](references/python-patterns.md)。 |
| 审查或定向修改 | 从用户当前确认过的图、代码和数据出发。审查先核对统计口径，再按交付尺寸查看原图。修改按用户指定的范围改动，用相同尺寸复核导出结果。 |

这个 Skill 负责表达可由数据或模型输出支撑的结论。研究流程、模型结构或实验装置的示意图按对象与关系另行规划。混合图件应在图注中说明哪些面板来自数据，哪些面板用于解释过程。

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

## 绘图时核对

- 明确观测单位与推断单位。按标识配对，核对重复键和缺失，按实际研究设计选择聚合或重采样单位。预测评估标明训练、留出或回测，回测只使用预测时点可知的信息。
- 从用户数据重算图中数字、区间与分母。网站脚本随附的是模拟输入。手头只有汇总值时，仅画可从汇总值支持的图层，并指出缺少哪些可用于推断的输入。
- 第三轴要有可解释的单位或定义。曲面标出观测支持范围。遇到遮挡或需要精确读数时，加正交投影、切片或等高线，并对齐范围和色标。
- 打开实际导出的图，检查有效字号、裁切、叠放和图注。交付说明应能让读者把图中关键数值对应到原始字段、统计口径和数据来源。
