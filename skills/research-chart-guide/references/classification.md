# 评估模型表现

图表目录 v1.1.0。核对预测误差、分类阈值、概率校准和验证稳定性。

## 实际值与预测值对比图

- **问题**　评估集上的预测离实际有多远？高值和低值的误差一样吗？
- **何时用**　适合比较不同预测模型。各模型应使用相同样本和坐标；时间序列中还应画按时间顺序排列的误差以发现漂移。
- **画法**　配对测试集真实值与预测值，轴刻度保持可比，叠加一比一虚线。
- **例图口径**　32 条模拟测试记录，模型在另一批记录上拟合。两轴使用相同的尺度，虚线为一比一参考线。
- **模型**　留出集评估与回归误差
- **评分**　难度 2/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/actual-predicted.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/actual-predicted.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/actual-predicted.csv)

## 混淆矩阵热力图

- **问题**　分类模型经常把哪个真实类别判成哪一类？
- **何时用**　适合定位类别之间的错分。做横向比较前先确认归一化方向，少数类的比例波动可结合样本量和误判代价解读。
- **画法**　用真实类作行、预测类作列计数，注明归一化方向，单元格保留频数和比例。
- **例图口径**　180 条模拟测试工单。行是真实类别，列是模型预测类别。颜色按行归一化，格内同时显示条数和行内比例。
- **模型**　多分类逻辑回归与混淆矩阵
- **评分**　难度 2/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/confusion-matrix.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/confusion-matrix.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/confusion-matrix.csv)

## 累计增益图

- **问题**　只查看最高分的一部分样本，能覆盖多少正例？
- **何时用**　适合资源有限的筛查和排序任务。比较模型要用相同评估样本。
- **画法**　从最高分开始累加正例，横轴用已检查样本比例，纵轴用已覆盖的正例比例。
- **例图口径**　按模型分数降序排列测试记录，虚线表示随机排序的期望基准。
- **模型**　按预测分数排序的累计覆盖
- **评分**　难度 2.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/gains.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/gains.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/gains.csv)

## 训练与验证损失曲线

- **问题**　迭代还在改善模型吗？验证表现有没有转差？
- **何时用**　适合监控训练，或确定早停候选点。最终评价另用未参与早停的数据。
- **画法**　固定数据划分，每个迭代点用当时模型分别算训练、验证损失。
- **例图口径**　同一线性模型用梯度下降拟合。训练和验证都采用均方误差。
- **模型**　训练迭代与均方损失
- **评分**　难度 2.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/training-loss.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/training-loss.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/training-loss.csv)

## 预测绝对误差的经验分布

- **问题**　给定业务容差，有多少预测能够达标？
- **何时用**　适合解释可接受误差和尾部风险。注明评估样本、尺度和极端误差。
- **画法**　在共同预测跨度上算每条绝对误差，排序后画累积分布。
- **例图口径**　各模型用相同滚动起点，纵轴为误差不超过容差的比例。
- **模型**　绝对误差的 ECDF
- **评分**　难度 2.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/error-ecdf.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/error-ecdf.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/error-ecdf.csv)

## ROC 曲线

- **问题**　模型多识别一些正例时，会增加多少误报？
- **何时用**　适合比较模型区分正负类的排序能力。正例稀少、且关心告警里有多少是真的时，应同时查看精确率–召回率曲线。
- **画法**　扫描阈值，横轴画假正率、纵轴画真正率，加入随机排序对角线。
- **例图口径**　使用 260 条模拟测试记录比较逻辑回归与仅用一项指标的基线。图例中的 AUC 按测试分数计算。
- **模型**　二分类分数、阈值与 ROC AUC
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/roc.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/roc.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/roc.csv)

## 精确率–召回率曲线

- **问题**　要找出更多正例，得接受多少误报？
- **何时用**　适合异常筛查、检索和少数类识别。精确率受正例比例影响，跨数据集比较时要同时看测试集构成和应用阈值。
- **画法**　每个阈值计算召回率与精确率，以测试集正例率作为基线。
- **例图口径**　使用与 ROC 图相同的 260 条测试记录。红色水平线是测试集正例率，图例报告平均精确率 AP。
- **模型**　二分类阈值与平均精确率（AP）
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/precision-recall.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/precision-recall.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/precision-recall.csv)

## 阈值权衡曲线

- **问题**　调高报警阈值后，会多漏掉多少正例？
- **何时用**　适合阈值决策。上线前要结合误报、漏报的代价和验证范围。
- **画法**　针对同一测试集逐个阈值重算两类召回率，并画在同一横轴上。
- **例图口径**　在一批独立测试记录上扫描分数阈值。虚线标出 0.5。
- **模型**　概率阈值决策
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/threshold.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/threshold.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/threshold.csv)

## 累计提升图

- **问题**　查看前一部分样本，比随机抽同样数量能多找出几倍正例？
- **何时用**　适合比较资源受限的选样方案。前几个样本波动大，可设最低展示覆盖比例。
- **画法**　先算累计增益，再除以同一覆盖比例，画出 1 倍参考线。
- **例图口径**　横轴为高分样本的覆盖比例，纵轴为相对随机排序的倍数。为便于阅读，从覆盖 5% 起展示。
- **模型**　累计覆盖与随机基准之比
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/lift.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/lift.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/lift.csv)

## 验证曲线

- **问题**　模型容量加大，得到的是更好泛化还是只提高训练分数？
- **何时用**　适合观察一个超参数。若同时选多个参数，应采用合适的搜索和独立评估。
- **画法**　固定数据和其他超参数，在一维网格上重训，汇总匹配的训练与验证分数。
- **例图口径**　在每个树深度上做五折交叉验证，色带是均值上下一个样本标准差，限制在合法准确率范围内。
- **模型**　固定样本量的超参数比较
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/validation-curve.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/validation-curve.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/validation-curve.csv)

## 交叉验证误差对比图

- **问题**　哪种模型在多数验证折上表现更好？
- **何时用**　适合比较候选模型的折间稳定性。交叉验证折之间通常存在依赖。
- **画法**　保持验证划分相同，逐折记录各模型误差，在模型间连接同一折。
- **例图口径**　三种回归器共用七折。细线连接同一验证折的 MAE，菱形表示折均值。
- **模型**　跨模型的配对验证
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/model-error.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/model-error.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/model-error.csv)

## 预测步长误差图

- **问题**　模型提前预测几期后开始不可靠？
- **何时用**　适合多步预测验证。公平比较需要相同样本、步长和数据版本。
- **画法**　留存起点、目标时点、步长和预测，再按模型与步长汇总误差。
- **例图口径**　AR(1) 和朴素预测使用相同起点和实际观测，展示 1–9 期 MAE。
- **模型**　逐预测步长的 MAE
- **评分**　难度 3/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/horizon-error.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/horizon-error.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/horizon-error.csv)

## 概率校准图

- **问题**　模型预测为 70% 的事件，在相似样本中大约有多常发生？
- **何时用**　适合风险预测和需要使用概率的决策。在独立验证数据上评估，并结合各箱样本数。对小样本，可试等频分箱或检查不同分箱划分是否给出类似结论。
- **画法**　按测试概率等宽分箱，绘制箱内均值与实际发生率，并同时呈现各箱样本数。
- **例图口径**　同一批 1,600 条模拟测试记录。上图按 10 个等宽区间比较平均预测和实际频率，下图显示每组概率在各区间的样本数。
- **模型**　逻辑回归概率与等宽分箱校准
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/calibration.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/calibration.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/calibration.csv)

## 学习曲线

- **问题**　增加训练样本，验证表现还会改善吗？训练与验证的差距有多大？
- **何时用**　适合判断收集更多样本是否值得。样本有关联时，验证应按组或时间划分。比较算法时应使用同样的训练规模、数据划分和评分指标。
- **画法**　在共同验证划分内改变训练样本量，汇总训练与验证得分并注明色带口径。
- **例图口径**　650 条模拟记录，做五折分层交叉验证。横轴是每折用于拟合的样本数，色带为各折得分的均值上下一个样本标准差。
- **模型**　按训练样本量重复交叉验证
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/learning-curve.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/learning-curve.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/learning-curve.csv)

## 分类 KS 曲线

- **问题**　在哪个阈值上两类分数最能区分？
- **何时用**　适合评估排序区分能力。分数越大应代表越可能为正，阈值仍需按决策目标选。
- **画法**　分别求两类的分数生存函数，在共同阈值上标出最大间隔。
- **例图口径**　曲线表示阈值以上的正例率、假正率，竖线标出其最大正向差。
- **模型**　分数分布间的最大正向差
- **评分**　难度 3.5/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/ks.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/ks.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/ks.csv)

## 预测区间覆盖率图

- **问题**　标称覆盖率在滚动回测中达到了吗？
- **何时用**　适合验证概率预测。重复起点共享未来数据时，覆盖率的不确定性应考虑关联。
- **画法**　逐起点只用当时已知数据构造区间，按步长和标称水平分组计算实际命中率，再与对角线比较。
- **例图口径**　在相同的滚动起点检验 AR(1) 逐点预测区间，比较提前 1、5、9 期。示例区间使用拟合后的创新方差近似，不计参数估计不确定性。
- **模型**　按步长分层的经验覆盖率
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/interval-coverage.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/interval-coverage.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/interval-coverage.csv)

## 预测区间宽度图

- **问题**　预测走远后，区间会宽到什么程度？
- **何时用**　适合衡量区间锐度，优先比较覆盖水平足够接近的模型。
- **画法**　在相同预测任务上提取上下限，按步长与标称水平汇总宽度。
- **例图口径**　每个步长用所有滚动起点的区间宽度中位数，展示 80% 和 95% 逐点区间。
- **模型**　预测区间宽度
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/prediction-interval-width.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/prediction-interval-width.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/prediction-interval-width.csv)

## 消融对比图

- **问题**　移除某一输入后，验证表现变化多少？
- **何时用**　适合核查模块或输入贡献。配套控制预处理与超参数，避免把相关组件解释成因果。
- **画法**　只改变预定组件，在同一折内独立重训练，再汇总对基线的变化。
- **例图口径**　完整与删减模型共用六折。每点是折内差值，红菱形是平均差。
- **模型**　相同划分上的配对模型差值
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/ablation.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/ablation.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/ablation.csv)

## 多分类逐类 ROC 曲线

- **问题**　哪些类别难以从其他类别里识别？
- **何时用**　适合多分类分数诊断。宏平均、微平均与逐类结果各有分母口径。
- **画法**　固定独立测试集与类别顺序，对每类一对多计算 ROC 和 AUC，再在共用轴绘制。
- **例图口径**　每类作为正类、其余合并为负类。图例给出逐类 AUC。
- **模型**　一对多二分类评估
- **评分**　难度 3.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/multiclass-roc.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/multiclass-roc.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/multiclass-roc.csv)

## 风险–覆盖率图

- **问题**　允许模型拒答时，能保留多少自动决策？
- **何时用**　适合人工复核或拒答系统。不同任务可选择不同损失，并报告被拒绝样本特征。
- **画法**　固定分类阈值，用另一个置信度门槛决定是否保留预测，画覆盖比例与子集错误率。
- **例图口径**　独立测试集，按最大预测概率降序纳入，展示已判定部分的错误率。
- **模型**　有拒答机制的选择性风险
- **评分**　难度 3.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/selective-risk.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/selective-risk.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/selective-risk.csv)

## 决策净获益曲线

- **问题**　在哪个阈值范围内，按模型采取行动更划算？
- **何时用**　适合分数会触发行动的二分类。解释需交代概率适用性和目标人群。
- **画法**　扫描事先有意义的阈值，逐阈值计算净获益，与两种基准策略使用同一分母比较。
- **例图口径**　使用模拟的独立测试记录。纵轴按各阈值权衡假阳性损失。
- **模型**　决策曲线净获益
- **评分**　难度 4.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/decision-curve.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/decision-curve.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/decision-curve.csv)

## 泰勒图

- **问题**　如何同时比较相关、振幅和去除均值后的误差？
- **何时用**　适合少量模型的模式一致性比较。先给读者轴说明，并另报均值误差。
- **画法**　对齐配对序列，计算标准差和相关系数，用角度 arccos(r) 放点并画中心化误差等值线。
- **例图口径**　正相关示例，径向为样本标准差，角度刻度表示相关系数，等距弧为中心化 RMSE。
- **模型**　中心化均方误差的余弦恒等式
- **评分**　难度 4.5/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/taylor.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/taylor.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/taylor.csv)
