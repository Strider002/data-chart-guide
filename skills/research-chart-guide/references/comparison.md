# 比较组别与效果

图表目录 v1.2.0。比较总量、构成、配对变化、效应量和区间。

## 条形图

- **问题**　哪个类别数量更多？
- **何时用**　适合分类汇总。连续数值的分布可用直方图。
- **画法**　用计数或事先定义的汇总值画条，保留零基线和计量单位。
- **例图口径**　条从零开始，标注总次数。
- **模型**　分类汇总
- **评分**　难度 1/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/bar.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/bar.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/bar.csv)

## 配对连线图

- **问题**　同一对象在两种条件下怎么变？平均变化能代表大多数对象吗？
- **何时用**　适合同对象前后比较、交叉试验或匹配样本。应保留真实的配对标识。若要推断界面造成的变化，还需考虑任务顺序、练习效应和设计。
- **画法**　按对象标识配对，在两根条件轴上画原始测量，再把每个对象的两个点相连。
- **例图口径**　36 组模拟配对记录。细线连接同一个人，红虚线表示 B 的耗时更长，深色菱形是每种条件的均值。
- **模型**　配对差值与配对 t 检验
- **评分**　难度 1.5/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/paired-lines.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/paired-lines.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/paired-lines.csv)

## 分组条形图

- **问题**　同一站点内，三种类别谁更常见？
- **何时用**　适合少量类别的并列比较。各站分母差异大时可改画比例。
- **画法**　以主类别分区，用并排小条表示亚组，保持同一量纲与计数口径。
- **例图口径**　三类柱使用共用零基线，站点为主分组。
- **模型**　分类交叉频数
- **评分**　难度 1.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/grouped-bar.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/grouped-bar.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/grouped-bar.csv)

## 百分比堆叠条形图

- **问题**　每个站点的记录由哪些类别组成？
- **何时用**　适合看构成。若要比较中间段或看总量，同时给出明细、原始计数或分组条形图。
- **画法**　先逐组归一，再从零开始堆叠类别的比例。
- **例图口径**　各柱归一到 100%，分段用颜色和纹理区分。
- **模型**　分组构成
- **评分**　难度 1.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/stacked-share.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/stacked-share.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/stacked-share.csv)

## 哑铃图

- **问题**　哪些组前后变化更明显？
- **何时用**　适合比较两期或两种条件的组级汇总。若有个体配对信息，可用配对连线图。
- **画法**　每组在同一条数值轴上画两个点，再以水平线连起来。
- **例图口径**　两种点形分别表示前、后期达标率。
- **模型**　同尺度差值
- **评分**　难度 2/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/dumbbell.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/dumbbell.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/dumbbell.csv)

## 均值与置信区间图

- **问题**　各组平均水平估计有多不确定？
- **何时用**　适合说明均值精度。若关心组间差多少，直接画差值的区间。
- **画法**　以组为单位算均值和标准误，画共用轴的点和对称区间。
- **例图口径**　每组 84 条模拟记录，独立绘制 95% t 置信区间。
- **模型**　样本均值的 t 区间
- **评分**　难度 2.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/mean-ci.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/mean-ci.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/mean-ci.csv)

## Likert 分歧堆叠图

- **问题**　各题的支持、中立和反对如何分布？
- **何时用**　适合有序问卷。不同题的分母、缺失项和反向题需提前处理。
- **画法**　按原量表顺序计算比例，将中立段横跨零线并在两侧堆叠其他类别。
- **例图口径**　逐题换算比例，中央的中立段均分到零线两边。
- **模型**　类别占比与居中堆叠
- **评分**　难度 2.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/likert.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/likert.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/likert.csv)

## 回归系数区间图

- **问题**　控制模型中的其他变量后，每个系数的估计和不确定性有多大？
- **何时用**　适合阅读回归参数。检查标准误所依赖的条件，必要时使用稳健或聚类标准误；多区间逐项显示时，不能把各自 95% 当作同时覆盖率。
- **画法**　拟合后提取各系数和区间，按共用轴画点线，标明零差参考和标准化口径。
- **例图口径**　180 条模拟记录。点是 OLS 系数，横线是逐项 95% t 置信区间，虚线标出零。
- **模型**　多元线性回归与系数区间
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/coefficients.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/coefficients.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/coefficients.csv)

## 交互效应图

- **问题**　一个变量的效应会随着组别改变吗？
- **何时用**　适合展示一个连续变量与一个分类变量的交互。应在两组共同覆盖的 x 范围内解读；需要比较差异大小时，可补充交互项区间。
- **画法**　保留组别，在共同的解释变量范围内画各组观测与交互模型的拟合线。
- **例图口径**　每组 54 条模拟评分。点是观测，两条不同线型为同一个交互模型给出的组别拟合线。
- **模型**　带交互项的线性模型
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/interaction.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/interaction.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/interaction.csv)

## 均值差区间图

- **问题**　平均差有多大，包括零差的可能吗？
- **何时用**　适合展示效果的大小和单位；配对或分组相关数据应使用能保持依赖的重采样。
- **画法**　为每个比较绘制差值点和重采样分位区间，标出零差参考线。
- **例图口径**　各组独立有放回重采样 2,500 次，区间为 2.5% 和 97.5% 分位。
- **模型**　独立组的均值差与 Bootstrap
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/effect-size.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/effect-size.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/effect-size.csv)

## Bland–Altman 图

- **问题**　方法 B 相对 A 有什么系统差异？个体差值多宽？
- **何时用**　适合判断方法能否按预先设定的容差互换。存在异方差时检查比例差或合适的变换。
- **画法**　画每对观测的均值和差值，加上均差及上下的一致性限。
- **例图口径**　50 对模拟测量，横轴是两法均值，纵轴是 B−A。
- **模型**　配对差值与一致性限
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/bland-altman.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/bland-altman.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/bland-altman.csv)

## UpSet 交集图

- **问题**　多个筛选规则共同命中了哪些记录？
- **何时用**　适合三个以上集合。说明排序、截断和使用精确交集的口径。
- **画法**　把集合成员转为固定长度的二进制签名，汇总频数后联排组合点阵和数量柱。
- **例图口径**　只画频数最大的十个非空成员组合，柱高为组合频数。
- **模型**　成员签名计数
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/upset.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/upset.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/upset.csv)

## 桑基流向图

- **问题**　各来源的人或记录最终流向哪里？
- **何时用**　适合少量节点的多方向转移。节点多时可用矩阵核对精确值。
- **画法**　先检验流量守恒，再计算每个节点上的带宽与起止位置，平滑连接相应端点。
- **例图口径**　两列节点使用相同的总量尺度，带宽与流量成比例。
- **模型**　流量矩阵
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/sankey.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/sankey.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/sankey.csv)

## MA 图

- **问题**　估计的变化是否依赖原信号强度？
- **何时用**　适合质量诊断、归一化检查及看强度相关偏差。
- **画法**　先在对数尺度对齐记录，计算 M 和 A，再加零差参考线。
- **例图口径**　横轴为两条件对数强度均值，纵轴为对数差。菱形为校正后 p 小于 0.05。
- **模型**　平均强度与对数比
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/ma-plot.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/ma-plot.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/ma-plot.csv)

## 随机化检验分布图

- **问题**　观测差在可交换标签下有多极端？
- **何时用**　适合能明确标签可交换性的比较。配对、分层和时序需要相应约束。
- **画法**　按设计重分配标签，每次计算同一统计量，并在分布上标原始统计量。
- **例图口径**　两组各 26 条，以固定组大小重新分配 2,000 次。
- **模型**　随机化下的参考统计量
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/randomization-distribution.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/randomization-distribution.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/randomization-distribution.csv)

## 森林图

- **问题**　各研究结果是否同向？合并估计有多精确？
- **何时用**　适合汇总定义一致的研究。若研究效应预计异质，模型和区间需另行选择。
- **画法**　把估计与区间排列在共用横轴，用方块面积辅助表示权重，并单独画合并行。
- **例图口径**　八项模拟研究，区间为正态近似 95% 置信区间。合并行使用固定效应逆方差权重。
- **模型**　逆方差固定效应合并
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/forest.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/forest.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/forest.csv)

## 漏斗图

- **问题**　精度较低的研究是否呈现不对称分布？
- **何时用**　适合元分析的探索。异质性和研究设计差异也可产生不对称。
- **画法**　横轴放效应、纵轴放精度或标准误，标注选择的方向和参考漏斗。
- **例图口径**　36 项模拟研究，纵轴以较小标准误在上，虚线按合并值加减 1.96 倍标准误。
- **模型**　效应与研究精度
- **评分**　难度 3.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/funnel.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/funnel.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/funnel.csv)

## 统计功效曲线

- **问题**　在不同效应假设下，每组要多少记录？
- **何时用**　适合研究前比较设计。效应、方差和多重检验假设需要按真实设计调整。
- **画法**　固定检验、显著性水平和样本分配，在每组大小网格上计算功效。
- **例图口径**　双侧独立样本 t 检验，显著性水平 0.05，两组数量相等。
- **模型**　双样本 t 检验功效
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/power.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/power.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/power.csv)

## 火山图

- **问题**　哪些并行检验同时有较大差异和较强证据？
- **何时用**　适合高通量比较。应同时报告效应大小和校正口径。
- **画法**　对每项按预定模型估效应和 p 值，再按同一检验族校正，在共同尺度画散点。
- **例图口径**　230 项模拟观测，纵轴为 BH 校正后的 p 值的负对数。
- **模型**　有符号效应与多重检验
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/volcano.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/volcano.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/volcano.csv)

## 双重差分趋势图

- **问题**　干预组相对对照组的变化有多大？
- **何时用**　适合共同干预时点的组间设计。检查前趋势、同时发生的冲击和稳健性。
- **画法**　把两组放在同一时间轴与尺度，画出干预时点及平移后的对照趋势。
- **例图口径**　使用两组模拟均值，以干预前一期的组差平移对照趋势作为参考。
- **模型**　双重差分
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/did.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/did.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/did.csv)

## 协变量平衡图

- **问题**　加权后处理组和对照组更可比吗？
- **何时用**　适合匹配、加权诊断。另查分布形态、权重极端值和重叠程度。
- **画法**　计算干预与对照的标准化均值差，在同一横轴上并列画匹配或加权前后的值。
- **例图口径**　使用已知倾向概率的逆概率权重，前后均以相同的未加权组内标准差口径标准化。
- **模型**　绝对标准化均值差
- **评分**　难度 4/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/standardized-balance.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/standardized-balance.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/standardized-balance.csv)

## 事件研究图

- **问题**　干预前后相对组差何时改变？
- **何时用**　适合有多个前后时点的设计。分期干预与异质效应需采用与设计匹配的估计器。
- **画法**　按相对时点计算组差并以基准期归零，正式研究可加合适估计器及区间。
- **例图口径**　此示例是共同干预时点的两组汇总差，未估计置信区间。
- **模型**　基准期归零的组差
- **评分**　难度 4/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/event-study.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/event-study.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/event-study.csv)
