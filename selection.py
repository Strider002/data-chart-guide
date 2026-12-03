"""Question-led routes shared by the website and the offline skill."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Route:
    question: str
    starting_point: str
    charts: tuple[str, ...]
    checks: str


ROUTES = {
    "distribution": (
        Route("第一次拿到一列连续数据", "先看中心、尾部与离群，再判断是否要拟合分布。", ("histogram","ecdf","qq"), "记录观测单位和缺失处理。对直方图注明箱宽，对 Q–Q 图注明参考分布。"),
        Route("多个批次的分布可能有双峰", "需要保留组内形状和原始记录。", ("violin","raincloud","ridgeline"), "注明核带宽、密度宽度是否归一和各组样本量。小样本优先保留原始点。"),
        Route("检查断采、整行缺失与共同缺项", "保留采集顺序，查看哪些字段同时缺失。", ("missing-matrix","missing-patterns"), "区分缺测、零和未适用。图上的模式可指导回查采集流程。"),
    ),
    "comparison": (
        Route("比较同一对象的两次测量", "先配对再计算个体差，重点看差值分布。", ("paired-lines","bland-altman"), "按对象键对齐，记录不完整配对。方法一致性应结合事先确定的实际容差。"),
        Route("两组独立，想报告具体差多少", "画目标差值及估计区间，必要时附原始分布。", ("effect-size","mean-ci","raincloud"), "写明差值方向和区间类型。若有配对或成簇数据，估计与重采样要保持相关结构。"),
        Route("若干规则共享同一批记录", "先确定是交集、流向还是类别构成。", ("upset","sankey","stacked-share"), "同一记录多标签用交集，状态之间有起终点用流向，组内构成用百分比堆叠。"),
        Route("干预前后读相对变化", "先看两组时间趋势，再以共同基准画动态组差。", ("did","event-study","standardized-balance"), "识别假设随研究设计而定。把基准期、干预时点和区间计算写进图注。"),
    ),
    "relationships": (
        Route("两个连续变量是否有关联", "先查看原始点，再看是否需要分箱、平滑或分组。", ("scatter-fit","loess","facet-scatter","hexbin"), "取值范围有限时不要过度外推。跨组比较共享刻度，注明平滑带宽。"),
        Route("固定其他变量后还剩多少关联", "把未调整与控制变量后的关系分开检查。", ("correlation","partial-correlation","added-variable"), "说明控制矩阵、样本处理和线性假设。因果解释还需研究设计。"),
        Route("份额数据只能加到 100%", "按组分数量和研究问题选坐标。", ("ternary","tetrahedral-composition"), "核对非负和总和，说明零点及闭合数据的解释；避免把份额当独立连续输入。"),
    ),
    "classification": (
        Route("预测一个数值，想看错在哪里", "将同一条样本的实际值与预测配对，按用途补误差诊断。", ("actual-predicted","error-ecdf","model-error"), "优先使用留出集。组间比较共享样本、数据拆分和误差定义。"),
        Route("模型给出概率以及预警阈值", "拆开排序能力、概率可靠性和决策代价。", ("precision-recall","calibration","decision-curve"), "用独立测试资料。标明基准发生率、阈值、样本量和净获益的成本假设。"),
        Route("模型数据量、参数还是组件的问题", "按问题分别变动训练规模、单一参数或一个组件。", ("learning-curve","validation-curve","ablation"), "保持数据划分、指标和其他模型配置一致。训练分数与验证分数分列。"),
        Route("区间是否又窄又可靠", "在留出预测上按步长检查覆盖率及宽度。", ("interval-coverage","prediction-interval-width","horizon-error"), "区分未来观测的逐点覆盖与整条路径同时覆盖。报告各步长的回测样本数。"),
    ),
    "time": (
        Route("原序列有趋势、周期或短期依赖", "先在原时间轴辨认结构，再判断是否分解和看滞后。", ("time-series","stl","acf","pacf"), "检查等间距、缺测、趋势和季节性。ACF 与 PACF 要看序列口径和逐阶界限。"),
        Route("振荡频率的强弱是否随时间变化", "稳定频率看周期图，时变频率看局部时频。", ("periodogram","spectrogram","wavelet"), "写明采样率、窗长、重叠与归一方法。时频图要检查边缘效应。"),
        Route("复盘模型当时对未来的判断", "保留每一次预测的起点和当时的数据。", ("forecast-origin","rolling-error","forecast-fan"), "按时间回测；同一目标值可对应不同提前期。保持各模型同起点、同数据版本。"),
    ),
    "diagnostics": (
        Route("回归哪里失准或被单个样本拉偏", "看残差形态，再区分异方差、杠杆与整体影响。", ("residual","scale-location","leverage","cooks-distance"), "异常点应回到数据和采样机制验证。保留稳健或包容性分析。"),
        Route("模型依赖哪些输入，以及预测怎样变化", "全局重要性、局部变化和单样本贡献各回答一个问题。", ("permutation-importance","ale","two-way-pdp","shap-waterfall"), "说明参考背景、特征依赖和评估样本。变量重要性随模型和指标改变。"),
        Route("正则化如何影响变量和系数", "先判断是 L1 选择还是 L2 收缩。", ("vif","lasso-path","ridge-trace"), "固定标准化口径和数据拆分，在验证体系内选择惩罚。"),
        Route("贝叶斯链和观测分布是否合理", "先诊断抽样，再检查模型是否能复制数据特征。", ("mcmc-trace","mcmc-rank","posterior-predictive"), "秩图和轨迹是诊断线索。结合 R-hat、有效样本量与面向任务的预测检验。"),
    ),
    "structure": (
        Route("降维多少，结果怎样解释", "选取维度后同时看成分和它保留的原变量结构。", ("scree","pca-loading","pca-biplot"), "声明中心化、标准化和轴解释率。变量尺度差异会影响成分方向。"),
        Route("聚类有几个，结果是否稳", "分离程度与重复拟合后的稳定性同时查看。", ("cluster-elbow","silhouette","cluster-stability","consensus-matrix"), "交代距离、初始化、预处理和重采样规则。高稳定性仍需解释分组意义。"),
        Route("想比较局部近邻还是整体距离", "根据保留目标选择嵌入并对空间距离保持谨慎。", ("tsne","mds","distance-heatmap"), "t-SNE 对局部邻域更敏感。MDS 需检查目标维数保留相异度的程度。"),
    ),
    "quality": (
        Route("随访中出现删失或不同结局", "先明确是任意事件的无事件概率，还是某一特定结局。", ("kaplan-meier","cumulative-incidence","swimmer"), "报告风险集、删失以及竞争事件。事件概率与累计风险的纵轴不可混用。"),
        Route("监测过程何时漂移", "用稳定历史基线定口径，区分孤立突变和持续的小变化。", ("control-chart","cusum","process-capability"), "控制限用于过程监测，规格限来自外部要求。能力指数应取稳定过程的数据。"),
    ),
    "optimization": (
        Route("方案是否可行，哪里是约束瓶颈", "先检验约束，再比较可行方案的目标。", ("feasible-region","constraint-slack","decision-matrix"), "核对约束单位、自然方向和指标的效用变换。"),
        Route("多个目标互相牵制", "先识别非支配方案，再看推荐是否随预算或偏好变化。", ("pareto-front","hypervolume","scenario-robustness"), "标注目标方向与参考点，说明候选范围和权重来源。"),
    ),
    "spatial": (
        Route("空间数据要预测附近未测位置", "先检查距离相关，再并看插值和不确定性。", ("semivariogram","kriging-map","residual-spatial"), "保留坐标单位、距组点对数，必要时采用空间分块验证。"),
        Route("第三轴是位置、时间、响应或方向", "先确定几何意义，再看视角能否让读者比较目标量。", ("scatter-3d","space-time-trajectory","response-surface","unit-sphere-directions"), "标出三轴单位。曲面区分观测支持和外推，组成和方向使用合适的几何约束。"),
        Route("体数据内部结构被表面挡住", "定量比较优先切片，阈值边界用等值面。", ("orthogonal-slices","isosurface","voxel-histogram"), "注明切片位置、色标和阈值。多视图保持尺度、单位和坐标一致。"),
    ),
}
