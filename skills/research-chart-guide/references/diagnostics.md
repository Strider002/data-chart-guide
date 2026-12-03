# 诊断与解释模型

图表目录 v1.1.0。检查拟合误差、影响点、参数敏感性和预测贡献。

## 残差图

- **问题**　拟合误差是否随着预测水平产生系统变化？
- **何时用**　适合检查线性回归和其他有连续响应的拟合。对异方差判断可搭配尺度–位置图；评估新样本误差则使用独立测试集或交叉验证。
- **画法**　从同一模型获取拟合值与原始残差，画点并加零参考线。
- **例图口径**　72 条模拟记录。横轴为拟合值，红色虚线为零残差。
- **模型**　线性回归的残差诊断
- **评分**　难度 2.5/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/residual.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/residual.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/residual.csv)

## 尺度–位置图

- **问题**　残差的波动幅度会随拟合值系统增大吗？
- **何时用**　适合辅助诊断同方差。发现趋势后，可结合业务机制决定是否变换响应、使用稳健标准误，或对误差方差单独建模。
- **画法**　取内部学生化残差绝对值的平方根，与拟合值作散点，叠加局部平滑。
- **例图口径**　与残差图使用相同的 72 条模拟记录。蓝点是标准化残差绝对值的平方根，红线为 LOWESS 平滑。
- **模型**　内部学生化残差与局部回归
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/scale-location.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/scale-location.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/scale-location.csv)

## 方差膨胀因子图

- **问题**　哪些回归输入可能因共线性难以单独估计？
- **何时用**　用于线性或类似设计矩阵的共线性检查。应结合变量编码与估计目标解读。
- **画法**　从拟合设计矩阵逐列计算 VIF，按共用横轴展示。
- **例图口径**　横条为各变量的 VIF，虚线是 5 的示例参考。
- **模型**　辅助回归的方差膨胀因子
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/vif.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/vif.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/vif.csv)

## Bootstrap 分布图

- **问题**　均值估计在重抽样下有多大波动？
- **何时用**　适合模拟估计量的抽样波动。关联、配对或成簇观测应按相应单元重采样。
- **画法**　按观测单位重复重采样，每次重算统计量，再画重采样分布及选定分位。
- **例图口径**　对 56 条模拟观测进行同样本量的有放回重采样。虚线是 95% 百分位区间。
- **模型**　非参数样本重采样
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/bootstrap.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/bootstrap.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/bootstrap.csv)

## 龙卷风敏感性图

- **问题**　改变哪个输入最能改变基准结论？
- **何时用**　适合初筛主导假设。交互很强时应补充多因素或全局敏感性分析。
- **画法**　同一基准下逐项改变一个参数，按输出跨度排序，分别标出低值与高值影响。
- **例图口径**　每次只调整一项输入到给定低值或高值。其他输入保持在基准值。
- **模型**　单因素敏感性分析
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/tornado.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/tornado.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/tornado.csv)

## Cook 距离图

- **问题**　去掉哪条记录后，整组线性拟合可能改变最多？
- **何时用**　适合核查线性模型受个别记录影响的程度。先查观测的来源和有效性；应根据记录质量与研究目标决定是否排除。
- **画法**　计算每条观测的 Cook 距离，标出典型高影响点和参考线，保留行标识。
- **例图口径**　58 条模拟记录。突出显示距离最大的三个观测，虚线是在图中用于筛查的 4/n 参考值。
- **模型**　OLS 影响诊断
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/cooks-distance.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/cooks-distance.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/cooks-distance.csv)

## 置换重要性箱线图

- **问题**　如果打乱某项输入，模型在新数据上的预测会差多少？
- **何时用**　适合解释一个已有较好测试表现的模型。重要性依赖评估指标和数据分布；相关特征可以相互替代，解读时可结合相关图。
- **画法**　在固定留出集重复置换单个输入列，画每轮误差相对原误差的变化。
- **例图口径**　在 200 条模拟测试记录上逐列打乱 24 次。每个箱对应某列打乱后，平均绝对误差相对原模型的增量。
- **模型**　随机森林与样本外置换重要性
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/permutation-importance.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/permutation-importance.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/permutation-importance.csv)

## 残差与杠杆图

- **问题**　异常是因为响应偏离，还是因为输入位置远？
- **何时用**　用于找可能影响拟合的点。是否剔除取决于核查的观测质量与分析目标。
- **画法**　从同一 OLS 模型导出杠杆和学生化残差，横放杠杆、纵放残差。
- **例图口径**　横轴是帽子矩阵的对角元素，纵轴是内部学生化残差。
- **模型**　最小二乘的杠杆和残差
- **评分**　难度 3.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/leverage.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/leverage.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/leverage.csv)

## Lasso 系数路径图

- **问题**　惩罚加大时，哪些变量的系数先归零？
- **何时用**　适合探索变量筛选的稳定性。正式选择还需独立验证并检查相关特征。
- **画法**　在对数网格拟合不同 α，画同一变量的系数线。可另加交叉验证选择的 α。
- **例图口径**　每个惩罚参数重新拟合，同一数据和标准化口径。
- **模型**　L1 惩罚回归
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/lasso-path.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/lasso-path.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/lasso-path.csv)

## 岭回归迹线图

- **问题**　系数随 L2 惩罚怎样收缩？
- **何时用**　适合观察共线情形的收缩和方向。最优惩罚需结合预测评估。
- **画法**　固定数据和标准化，在 α 网格上重复拟合，将各系数连成线。
- **例图口径**　横轴为对数惩罚参数，协变量先按组统一标准化。
- **模型**　L2 惩罚回归
- **评分**　难度 3.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/ridge-trace.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/ridge-trace.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/ridge-trace.csv)

## 系数重采样区间图

- **问题**　系数估计经重新抽样后是否稳定？
- **何时用**　适合检查估计稳定性。成簇、配对或时间依赖需使用匹配方案。
- **画法**　按有效分析单位抽样，每轮完整拟合，汇总各参数分布并画零参考线。
- **例图口径**　独立记录按行重采样 500 次，每次重拟合 OLS，显示重采样中位数和百分位区间。
- **模型**　回归系数的百分位 Bootstrap
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/coefficient-bootstrap.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/coefficient-bootstrap.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/coefficient-bootstrap.csv)

## 空间残差分布图

- **问题**　拟合误差是否在地图上的一片区域同向？
- **何时用**　适合检查拟合遗漏的空间结构。必要时进一步做空间相关诊断。
- **画法**　保持投影和距离单位，将残差以零为中心映射成颜色和形状。
- **例图口径**　圆点表示非负，倒三角表示负，颜色和点大小体现残差。
- **模型**　按原位置映射回归残差
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/residual-spatial.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/residual-spatial.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/residual-spatial.csv)

## 部分依赖图

- **问题**　固定查看某个变量时，模型的平均预测怎么变？
- **何时用**　适合解释预测模型的全局响应。特征强相关时，替换可能生成训练数据罕见的组合；解读时应检查样本覆盖和个体曲线。
- **画法**　在一组特征格点上逐项替换背景数据，取得预测平均并叠加少量个体曲线。
- **例图口径**　在模拟验证集上做暴力替换平均。浅色细线为 14 条个体条件期望曲线（ICE），粗线为全体 160 条记录的平均。
- **模型**　随机森林与部分依赖（PDP）
- **评分**　难度 4/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/partial-dependence.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/partial-dependence.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/partial-dependence.csv)

## 累积局部效应图（ALE）

- **问题**　模型在样本实际出现的区域里，如何响应某个输入？
- **何时用**　适合解释相关输入的拟合模型。极端稀疏区域和分箱选择仍会影响曲线。
- **画法**　按目标特征分箱，仅在每箱内用其两端分别替换目标特征并预测，再累积平均差。
- **例图口径**　对 x 做等人数分箱。在各箱内保持其他输入，计算预测差、累积并中心化。
- **模型**　分箱局部差分与累积
- **评分**　难度 4/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/ale.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/ale.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/ale.csv)

## SHAP 瀑布图

- **问题**　当前样本的哪些输入把预测从背景均值推高或拉低？
- **何时用**　适合解释单条预测。非线性或相关特征问题要说明所用 SHAP 定义和背景。
- **画法**　算背景预测及每项有符号贡献，按绝对贡献排序，并用浮动条连接到最终预测。
- **例图口径**　独立模拟特征上的线性模型。画出该样本相对背景均值的边缘贡献。
- **模型**　线性模型的边缘 SHAP
- **评分**　难度 4/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/shap-waterfall.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/shap-waterfall.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/shap-waterfall.csv)

## 双变量部分依赖等高线

- **问题**　两个输入一起设定时，模型平均预测怎样变？
- **何时用**　适合模型交互探索。相关输入的罕见组合可能使预测外推。
- **画法**　固定目标模型和背景记录，在两维替换网格重复预测，按点取平均并着色。
- **例图口径**　对每个替换组合固定另外一个变量的经验背景分布，绘制平均预测。
- **模型**　二特征部分依赖
- **评分**　难度 4/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/two-way-pdp.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/two-way-pdp.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/two-way-pdp.csv)

## MCMC 秩直方图

- **问题**　不同链是否覆盖了相近的抽样区域？
- **何时用**　适合直观检查链间混合。需要同时检查时间轨迹、有效样本量与 R-hat。
- **画法**　去除热身后将所有链合并排名，再按链画同一分箱的秩频数。
- **例图口径**　四条模拟自相关序列中的第四条被平移，用于示范偏离。虚线为均匀占用参考。
- **模型**　合并抽样秩
- **评分**　难度 4/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/mcmc-rank.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/mcmc-rank.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/mcmc-rank.csv)

## 似然等高线图

- **问题**　哪些参数组合提供近似相同的支持？
- **何时用**　适合二维参数诊断。若给出置信区域，注明阈值和正则条件。
- **画法**　先找到模型最大似然值，在合法参数网格重算对数似然，再画相对损失等值线。
- **例图口径**　图中水平是最大对数似然减当前对数似然；红菱形为最大似然估计。
- **模型**　联合相对对数似然
- **评分**　难度 4/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/likelihood-contour.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/likelihood-contour.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/likelihood-contour.csv)

## MCMC 轨迹图

- **问题**　链是否探索了相似的区域，有没有明显滞留？
- **何时用**　适合检查采样顺序上的滞留与漂移。多模态问题还需比较覆盖与采样诊断。
- **画法**　横轴保留迭代顺序，每条链同尺度画一条轨迹并标明热身区。
- **例图口径**　三条链以不同初值采样同一已知正态目标。起始色带辅助观察初值影响。
- **模型**　对称提议的 Metropolis 采样
- **评分**　难度 4.5/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/mcmc-trace.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/mcmc-trace.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/mcmc-trace.csv)

## 后验预测检验图

- **问题**　模型能产生与观测相近的关键特征吗？
- **何时用**　适合模型拟合诊断。图依赖选定的统计量，宜同时看多个不同特征。
- **画法**　固定有研究意义的差异统计量，从后验抽参数并生成复制数据，比对观测值与复制分布。
- **例图口径**　已知正态噪声尺度，新复制组按参数的后验抽样生成；竖线是观测组的计数。
- **模型**　后验预测分布
- **评分**　难度 4.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/posterior-predictive.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/posterior-predictive.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/posterior-predictive.csv)

## Sobol 全局敏感性图

- **问题**　哪些输入自身和交互共同贡献了输出方差？
- **何时用**　适合非线性模型全局敏感性。相关输入需要考虑不同分解方法。
- **画法**　定义独立输入分布，解析或采样计算一阶和总效应，在同轴用并列条显示。
- **例图口径**　示例模型为 2A + B + 2AB + 0.5C，各输入独立且在 −1 至 1 均匀。
- **模型**　Sobol 方差分解
- **评分**　难度 4.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/sobol.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/sobol.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/sobol.csv)
