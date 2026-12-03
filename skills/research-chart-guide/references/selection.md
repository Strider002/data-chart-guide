# 什么时候用哪些图

从目标量和数据结构找到对应的问题。用候选图中的主图回答问题，用补图检查关键假设或交代不确定性。

## 看数据与分布

### 第一次拿到一列连续数据

先看中心、尾部与离群，再判断是否要拟合分布。

候选图表　[平面直方图](https://strider002.github.io/data-chart-guide/charts/histogram.html) · [经验累积分布图](https://strider002.github.io/data-chart-guide/charts/ecdf.html) · [Q–Q 图](https://strider002.github.io/data-chart-guide/charts/qq.html)

检查事项　记录观测单位和缺失处理。对直方图注明箱宽，对 Q–Q 图注明参考分布。

### 多个批次的分布可能有双峰

需要保留组内形状和原始记录。

候选图表　[小提琴图](https://strider002.github.io/data-chart-guide/charts/violin.html) · [雨云图](https://strider002.github.io/data-chart-guide/charts/raincloud.html) · [山脊图](https://strider002.github.io/data-chart-guide/charts/ridgeline.html)

检查事项　注明核带宽、密度宽度是否归一和各组样本量。小样本优先保留原始点。

### 检查断采、整行缺失与共同缺项

保留采集顺序，查看哪些字段同时缺失。

候选图表　[缺失矩阵图](https://strider002.github.io/data-chart-guide/charts/missing-matrix.html) · [缺失模式条形图](https://strider002.github.io/data-chart-guide/charts/missing-patterns.html)

检查事项　区分缺测、零和未适用。图上的模式可指导回查采集流程。

## 比较组别与效果

### 比较同一对象的两次测量

先配对再计算个体差，重点看差值分布。

候选图表　[配对连线图](https://strider002.github.io/data-chart-guide/charts/paired-lines.html) · [Bland–Altman 图](https://strider002.github.io/data-chart-guide/charts/bland-altman.html)

检查事项　按对象键对齐，记录不完整配对。方法一致性应结合事先确定的实际容差。

### 两组独立，想报告具体差多少

画目标差值及估计区间，必要时附原始分布。

候选图表　[均值差区间图](https://strider002.github.io/data-chart-guide/charts/effect-size.html) · [均值与置信区间图](https://strider002.github.io/data-chart-guide/charts/mean-ci.html) · [雨云图](https://strider002.github.io/data-chart-guide/charts/raincloud.html)

检查事项　写明差值方向和区间类型。若有配对或成簇数据，估计与重采样要保持相关结构。

### 若干规则共享同一批记录

先确定是交集、流向还是类别构成。

候选图表　[UpSet 交集图](https://strider002.github.io/data-chart-guide/charts/upset.html) · [桑基流向图](https://strider002.github.io/data-chart-guide/charts/sankey.html) · [百分比堆叠条形图](https://strider002.github.io/data-chart-guide/charts/stacked-share.html)

检查事项　同一记录多标签用交集，状态之间有起终点用流向，组内构成用百分比堆叠。

### 干预前后读相对变化

先看两组时间趋势，再以共同基准画动态组差。

候选图表　[双重差分趋势图](https://strider002.github.io/data-chart-guide/charts/did.html) · [事件研究图](https://strider002.github.io/data-chart-guide/charts/event-study.html) · [协变量平衡图](https://strider002.github.io/data-chart-guide/charts/standardized-balance.html)

检查事项　识别假设随研究设计而定。把基准期、干预时点和区间计算写进图注。

## 分析变量关系

### 两个连续变量是否有关联

先查看原始点，再看是否需要分箱、平滑或分组。

候选图表　[散点拟合图](https://strider002.github.io/data-chart-guide/charts/scatter-fit.html) · [局部回归平滑图](https://strider002.github.io/data-chart-guide/charts/loess.html) · [分面散点图](https://strider002.github.io/data-chart-guide/charts/facet-scatter.html) · [六边形分箱图](https://strider002.github.io/data-chart-guide/charts/hexbin.html)

检查事项　取值范围有限时不要过度外推。跨组比较共享刻度，注明平滑带宽。

### 固定其他变量后还剩多少关联

把未调整与控制变量后的关系分开检查。

候选图表　[相关系数热图](https://strider002.github.io/data-chart-guide/charts/correlation.html) · [偏相关热图](https://strider002.github.io/data-chart-guide/charts/partial-correlation.html) · [增量变量图](https://strider002.github.io/data-chart-guide/charts/added-variable.html)

检查事项　说明控制矩阵、样本处理和线性假设。因果解释还需研究设计。

### 份额数据只能加到 100%

按组分数量和研究问题选坐标。

候选图表　[三元组成图](https://strider002.github.io/data-chart-guide/charts/ternary.html) · [四元四面体组成图](https://strider002.github.io/data-chart-guide/charts/tetrahedral-composition.html)

检查事项　核对非负和总和，说明零点及闭合数据的解释；避免把份额当独立连续输入。

## 评估模型表现

### 预测一个数值，想看错在哪里

将同一条样本的实际值与预测配对，按用途补误差诊断。

候选图表　[实际值与预测值对比图](https://strider002.github.io/data-chart-guide/charts/actual-predicted.html) · [预测绝对误差的经验分布](https://strider002.github.io/data-chart-guide/charts/error-ecdf.html) · [交叉验证误差对比图](https://strider002.github.io/data-chart-guide/charts/model-error.html)

检查事项　优先使用留出集。组间比较共享样本、数据拆分和误差定义。

### 模型给出概率以及预警阈值

拆开排序能力、概率可靠性和决策代价。

候选图表　[精确率–召回率曲线](https://strider002.github.io/data-chart-guide/charts/precision-recall.html) · [概率校准图](https://strider002.github.io/data-chart-guide/charts/calibration.html) · [决策净获益曲线](https://strider002.github.io/data-chart-guide/charts/decision-curve.html)

检查事项　用独立测试资料。标明基准发生率、阈值、样本量和净获益的成本假设。

### 模型数据量、参数还是组件的问题

按问题分别变动训练规模、单一参数或一个组件。

候选图表　[学习曲线](https://strider002.github.io/data-chart-guide/charts/learning-curve.html) · [验证曲线](https://strider002.github.io/data-chart-guide/charts/validation-curve.html) · [消融对比图](https://strider002.github.io/data-chart-guide/charts/ablation.html)

检查事项　保持数据划分、指标和其他模型配置一致。训练分数与验证分数分列。

### 区间是否又窄又可靠

在留出预测上按步长检查覆盖率及宽度。

候选图表　[预测区间覆盖率图](https://strider002.github.io/data-chart-guide/charts/interval-coverage.html) · [预测区间宽度图](https://strider002.github.io/data-chart-guide/charts/prediction-interval-width.html) · [预测步长误差图](https://strider002.github.io/data-chart-guide/charts/horizon-error.html)

检查事项　区分未来观测的逐点覆盖与整条路径同时覆盖。报告各步长的回测样本数。

## 分析时序与预测

### 原序列有趋势、周期或短期依赖

先在原时间轴辨认结构，再判断是否分解和看滞后。

候选图表　[时间序列折线图](https://strider002.github.io/data-chart-guide/charts/time-series.html) · [STL 时序分解图](https://strider002.github.io/data-chart-guide/charts/stl.html) · [自相关函数图（ACF）](https://strider002.github.io/data-chart-guide/charts/acf.html) · [偏自相关图（PACF）](https://strider002.github.io/data-chart-guide/charts/pacf.html)

检查事项　检查等间距、缺测、趋势和季节性。ACF 与 PACF 要看序列口径和逐阶界限。

### 振荡频率的强弱是否随时间变化

稳定频率看周期图，时变频率看局部时频。

候选图表　[周期图](https://strider002.github.io/data-chart-guide/charts/periodogram.html) · [短时傅里叶时频图](https://strider002.github.io/data-chart-guide/charts/spectrogram.html) · [小波尺度谱图](https://strider002.github.io/data-chart-guide/charts/wavelet.html)

检查事项　写明采样率、窗长、重叠与归一方法。时频图要检查边缘效应。

### 复盘模型当时对未来的判断

保留每一次预测的起点和当时的数据。

候选图表　[多起点预测轨迹图](https://strider002.github.io/data-chart-guide/charts/forecast-origin.html) · [滚动预测误差图](https://strider002.github.io/data-chart-guide/charts/rolling-error.html) · [预测扇形图](https://strider002.github.io/data-chart-guide/charts/forecast-fan.html)

检查事项　按时间回测；同一目标值可对应不同提前期。保持各模型同起点、同数据版本。

## 诊断与解释模型

### 回归哪里失准或被单个样本拉偏

看残差形态，再区分异方差、杠杆与整体影响。

候选图表　[残差图](https://strider002.github.io/data-chart-guide/charts/residual.html) · [尺度–位置图](https://strider002.github.io/data-chart-guide/charts/scale-location.html) · [残差与杠杆图](https://strider002.github.io/data-chart-guide/charts/leverage.html) · [Cook 距离图](https://strider002.github.io/data-chart-guide/charts/cooks-distance.html)

检查事项　异常点应回到数据和采样机制验证。保留稳健或包容性分析。

### 模型依赖哪些输入，以及预测怎样变化

全局重要性、局部变化和单样本贡献各回答一个问题。

候选图表　[置换重要性箱线图](https://strider002.github.io/data-chart-guide/charts/permutation-importance.html) · [累积局部效应图（ALE）](https://strider002.github.io/data-chart-guide/charts/ale.html) · [双变量部分依赖等高线](https://strider002.github.io/data-chart-guide/charts/two-way-pdp.html) · [SHAP 瀑布图](https://strider002.github.io/data-chart-guide/charts/shap-waterfall.html)

检查事项　说明参考背景、特征依赖和评估样本。变量重要性随模型和指标改变。

### 正则化如何影响变量和系数

先判断是 L1 选择还是 L2 收缩。

候选图表　[方差膨胀因子图](https://strider002.github.io/data-chart-guide/charts/vif.html) · [Lasso 系数路径图](https://strider002.github.io/data-chart-guide/charts/lasso-path.html) · [岭回归迹线图](https://strider002.github.io/data-chart-guide/charts/ridge-trace.html)

检查事项　固定标准化口径和数据拆分，在验证体系内选择惩罚。

### 贝叶斯链和观测分布是否合理

先诊断抽样，再检查模型是否能复制数据特征。

候选图表　[MCMC 轨迹图](https://strider002.github.io/data-chart-guide/charts/mcmc-trace.html) · [MCMC 秩直方图](https://strider002.github.io/data-chart-guide/charts/mcmc-rank.html) · [后验预测检验图](https://strider002.github.io/data-chart-guide/charts/posterior-predictive.html)

检查事项　秩图和轨迹是诊断线索。结合 R-hat、有效样本量与面向任务的预测检验。

## 做降维与聚类

### 降维多少，结果怎样解释

选取维度后同时看成分和它保留的原变量结构。

候选图表　[碎石图](https://strider002.github.io/data-chart-guide/charts/scree.html) · [PCA 载荷热图](https://strider002.github.io/data-chart-guide/charts/pca-loading.html) · [PCA 双标图](https://strider002.github.io/data-chart-guide/charts/pca-biplot.html)

检查事项　声明中心化、标准化和轴解释率。变量尺度差异会影响成分方向。

### 聚类有几个，结果是否稳

分离程度与重复拟合后的稳定性同时查看。

候选图表　[聚类肘部图](https://strider002.github.io/data-chart-guide/charts/cluster-elbow.html) · [轮廓系数图](https://strider002.github.io/data-chart-guide/charts/silhouette.html) · [聚类稳定性图](https://strider002.github.io/data-chart-guide/charts/cluster-stability.html) · [共识聚类矩阵](https://strider002.github.io/data-chart-guide/charts/consensus-matrix.html)

检查事项　交代距离、初始化、预处理和重采样规则。高稳定性仍需解释分组意义。

### 想比较局部近邻还是整体距离

根据保留目标选择嵌入并对空间距离保持谨慎。

候选图表　[t-SNE 嵌入图](https://strider002.github.io/data-chart-guide/charts/tsne.html) · [多维尺度分析图](https://strider002.github.io/data-chart-guide/charts/mds.html) · [样本距离热图](https://strider002.github.io/data-chart-guide/charts/distance-heatmap.html)

检查事项　t-SNE 对局部邻域更敏感。MDS 需检查目标维数保留相异度的程度。

## 看生存与质量

### 随访中出现删失或不同结局

先明确是任意事件的无事件概率，还是某一特定结局。

候选图表　[Kaplan–Meier 生存曲线](https://strider002.github.io/data-chart-guide/charts/kaplan-meier.html) · [竞争风险累积发生图](https://strider002.github.io/data-chart-guide/charts/cumulative-incidence.html) · [泳道随访图](https://strider002.github.io/data-chart-guide/charts/swimmer.html)

检查事项　报告风险集、删失以及竞争事件。事件概率与累计风险的纵轴不可混用。

### 监测过程何时漂移

用稳定历史基线定口径，区分孤立突变和持续的小变化。

候选图表　[单值控制图](https://strider002.github.io/data-chart-guide/charts/control-chart.html) · [双侧累积和控制图](https://strider002.github.io/data-chart-guide/charts/cusum.html) · [过程能力图](https://strider002.github.io/data-chart-guide/charts/process-capability.html)

检查事项　控制限用于过程监测，规格限来自外部要求。能力指数应取稳定过程的数据。

## 做优化与决策

### 方案是否可行，哪里是约束瓶颈

先检验约束，再比较可行方案的目标。

候选图表　[线性规划可行域图](https://strider002.github.io/data-chart-guide/charts/feasible-region.html) · [约束余量图](https://strider002.github.io/data-chart-guide/charts/constraint-slack.html) · [多准则决策热图](https://strider002.github.io/data-chart-guide/charts/decision-matrix.html)

检查事项　核对约束单位、自然方向和指标的效用变换。

### 多个目标互相牵制

先识别非支配方案，再看推荐是否随预算或偏好变化。

候选图表　[帕累托前沿图](https://strider002.github.io/data-chart-guide/charts/pareto-front.html) · [超体积进展图](https://strider002.github.io/data-chart-guide/charts/hypervolume.html) · [情景排名稳健性图](https://strider002.github.io/data-chart-guide/charts/scenario-robustness.html)

检查事项　标注目标方向与参考点，说明候选范围和权重来源。

## 画三维与空间图

### 空间数据要预测附近未测位置

先检查距离相关，再并看插值和不确定性。

候选图表　[经验半变异函数图](https://strider002.github.io/data-chart-guide/charts/semivariogram.html) · [简单克里金预测与误差图](https://strider002.github.io/data-chart-guide/charts/kriging-map.html) · [空间残差分布图](https://strider002.github.io/data-chart-guide/charts/residual-spatial.html)

检查事项　保留坐标单位、距组点对数，必要时采用空间分块验证。

### 第三轴是位置、时间、响应或方向

先确定几何意义，再看视角能否让读者比较目标量。

候选图表　[三维散点图](https://strider002.github.io/data-chart-guide/charts/scatter-3d.html) · [三维时空轨迹图](https://strider002.github.io/data-chart-guide/charts/space-time-trajectory.html) · [三维响应曲面与等高线](https://strider002.github.io/data-chart-guide/charts/response-surface.html) · [单位球方向图](https://strider002.github.io/data-chart-guide/charts/unit-sphere-directions.html)

检查事项　标出三轴单位。曲面区分观测支持和外推，组成和方向使用合适的几何约束。

### 体数据内部结构被表面挡住

定量比较优先切片，阈值边界用等值面。

候选图表　[三维正交切片图](https://strider002.github.io/data-chart-guide/charts/orthogonal-slices.html) · [三维等值面图](https://strider002.github.io/data-chart-guide/charts/isosurface.html) · [三维体素频数图](https://strider002.github.io/data-chart-guide/charts/voxel-histogram.html)

检查事项　注明切片位置、色标和阈值。多视图保持尺度、单位和坐标一致。
