# 分析时序与预测

图表目录 v1.2.0。从趋势、季节和滞后出发，再看回测与未来区间。

## 时间序列折线图

- **问题**　记录按时间排开后，能看出趋势、周期或突变吗？
- **何时用**　适合作为时序分析的第一张图。窗口宽度关系到平滑与滞后；缺测月份应保留间隔或明确标记插补。
- **画法**　按观测时间排序画线，标注单位和缺测，平滑线另用线型并说明窗口。
- **例图口径**　36 期模拟月度客流。从第 6 期起，虚线表示截至当月的最近 6 期平均。
- **模型**　滑动平均与趋势初探
- **评分**　难度 1/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/time-series.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/time-series.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/time-series.csv)

## 滞后散点图

- **问题**　上一期偏高时，当期通常也偏高吗？
- **何时用**　适合检查序列的相邻关系。趋势、季节性也会造成关联，必要时先处理这些结构。
- **画法**　沿时间索引对齐滞后的值与当前值，绘成配对散点。
- **例图口径**　横、纵轴分别是上一期与当期的模拟观测。
- **模型**　时序观测的滞后配对
- **评分**　难度 2/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/lag.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/lag.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/lag.csv)

## 日历热力图

- **问题**　有稳定的周内节奏或某一周集中偏高吗？
- **何时用**　适合日度业务或测量值。缺测应另外编码，免得与零计数混淆。
- **画法**　按日期顺序铺到周和星期的矩阵，以共用顺序色标编码计数。
- **例图口径**　连续 12 周模拟计数，周一至周日为纵轴。单一色标表示每日记录数。
- **模型**　周期索引映射
- **评分**　难度 2/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/time-calendar.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/time-calendar.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/time-calendar.csv)

## 季节子序列图

- **问题**　哪些月份持续偏高，同一个月在不同年份是否变化？
- **何时用**　适合周期明确、跨越多个周期的观测。存在缺期时应保留原时间说明。
- **画法**　按周期内位置分组，将各年的同期值依序排在同一小组，叠加均值线。
- **例图口径**　按年内月份分成 12 小组，组内依观测年份前后排列。红线是该月五年的均值。
- **模型**　同季节位置分组
- **评分**　难度 2.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/seasonal-subseries.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/seasonal-subseries.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/seasonal-subseries.csv)

## 事件对齐轨迹图

- **问题**　多个个体在同类事件前后的典型反应如何？
- **何时用**　适合重复事件反应。若退出与状态相关，应分析每个相对时点的样本数。
- **画法**　将每条轨迹重新标到相对时间轴，按时间点汇总中位数与分位区间。
- **例图口径**　按相对时间对齐。中心线为中位数，色带为实际观测四分位范围。
- **模型**　相对时间汇总
- **评分**　难度 2.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/event-aligned.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/event-aligned.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/event-aligned.csv)

## 自相关函数图（ACF）

- **问题**　序列隔几期仍然相关？预测模型的残差还有时间结构吗？
- **何时用**　先判断序列是否含趋势、季节或结构变化。带外尖峰可提示进一步调查，检验整组残差可以使用合适自由度的 Ljung–Box 检验。
- **画法**　对去均值的序列计算各滞后的样本相关，画带零参考线的针状图。
- **例图口径**　180 期模拟观测。浅蓝带表示白噪声假设下的近似逐滞后 95% 参考界限。
- **模型**　自相关估计与 ARIMA 诊断
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/acf.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/acf.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/acf.csv)

## 预测区间图

- **问题**　未来可能落在什么范围？不确定性会随预测距离增加吗？
- **何时用**　本例的 t 区间依赖独立、同方差、近似正态的误差和正确的线性趋势。复杂季节序列更适合有相应结构的预测模型，区间覆盖可用留出期核验。
- **画法**　沿时间轴以不同线型绘制历史和预测，用色带显示逐期预测区间并说明覆盖对象。
- **例图口径**　12 期模拟历史值，未来 6 期使用线性趋势模型预测。浅蓝区域是逐期 95% 预测区间。
- **模型**　线性趋势与单个未来观测的预测区间
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/forecast.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/forecast.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/forecast.csv)

## 滚动相关图

- **问题**　关联强度和方向是不是一直一样？
- **何时用**　适合探索关系漂移。比较不同窗长可确认变化的稳健性。
- **画法**　按时间对齐两变量，使用固定窗长计算窗口内相关，把结果画在窗口结束时点。
- **例图口径**　在每个截至当期的 18 期窗口内计算 Pearson 相关。
- **模型**　滑动窗口 Pearson 相关
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/rolling-correlation.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/rolling-correlation.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/rolling-correlation.csv)

## 滚动波动率图

- **问题**　最近一段的变化幅度是否放大？
- **何时用**　适合看过程波动变化。需区分快速漂移、趋势和真实方差变化。
- **画法**　在统一频率的数据上使用固定历史窗口，将每个窗口的观测标准差画在末端。
- **例图口径**　使用向后固定窗口，不作年化。各点以窗口结束时间标示。
- **模型**　移动窗口样本标准差
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/rolling-volatility.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/rolling-volatility.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/rolling-volatility.csv)

## 滚动分位带图

- **问题**　单序列的近期分布范围怎样变化？
- **何时用**　适合显示时变分布，若目的是未来覆盖，应改用预测区间。
- **画法**　按固定观察窗口计算分位数，画带及中心线并保留低对比度的原始序列。
- **例图口径**　向后 18 期算中位数、P10 和 P90。色带为窗口中历史观测的分位数。
- **模型**　样本滑动分位数
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/rolling-quantiles.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/rolling-quantiles.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/rolling-quantiles.csv)

## STL 时序分解图

- **问题**　原序列里的变化，哪些来自长期趋势，哪些会按季节重复？
- **何时用**　适用于有已知周期的等间隔序列。检查各面板纵轴后再比较振幅。如果需要做样本外预测，应在每个训练窗口内单独拟合分解。
- **画法**　给定明确季节周期做 STL，把原序列、趋势、季节和余项按共同时间轴排列。
- **例图口径**　60 期模拟月度观测，单位为千件。使用周期为 12 的稳健 STL。各面板横轴对齐，纵轴各自缩放。
- **模型**　基于局部回归的季节–趋势分解
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/stl.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/stl.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/stl.csv)

## 滚动预测误差图

- **问题**　模型在哪些时段预测更稳？平均误差掩盖了短期失准吗？
- **何时用**　用于选择在不同时间段更稳的模型。比较时应对齐预测起点、预测步长、窗口和数据截止时间。
- **画法**　逐期只用历史观察生成样本外预测，再计算固定窗长的滚动 MAE。
- **例图口径**　对同一份模拟序列比较一步朴素法与局部趋势法。浅蓝区域为模拟中人为设置的高波动时段。
- **模型**　滚动起点验证与 MAE
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/rolling-error.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/rolling-error.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/rolling-error.csv)

## 偏自相关图（PACF）

- **问题**　控制较短滞后后，还剩哪些滞后关系？
- **何时用**　适合辅助识别平稳 AR 结构。图上的逐阶界限不能替代诊断整组滞后。
- **画法**　对每个阶数估计控制中间滞后的相关，画正负柱和近似参考范围。
- **例图口径**　用 Yule–Walker 估计 1–18 阶偏自相关，色带为白噪声下近似逐阶界限。
- **模型**　给定中间滞后的线性关系
- **评分**　难度 3.5/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/pacf.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/pacf.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/pacf.csv)

## 周期图

- **问题**　哪些频率贡献了较多波动？
- **何时用**　适合寻找周期。峰宽还会受到有限长度、窗函数和频率分辨率影响。
- **画法**　在等间隔数据上去均值、加窗并做频谱估计，标注频率单位和功率归一化。
- **例图口径**　256 个等间隔样本，使用 Hann 窗，绘制单边功率谱密度。
- **模型**　加窗离散傅里叶谱
- **评分**　难度 3.5/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/periodogram.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/periodogram.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/periodogram.csv)

## 预测扇形图

- **问题**　未来的中央范围如何随预测期变宽？
- **何时用**　适合同时描述多层预测范围。逐期覆盖水平不能直接理解为整段序列同时覆盖。
- **画法**　在同一时间轴画历史、点预测及多层逐期区间，较宽的色带先画。
- **例图口径**　给定模拟 AR(1) 参数，绘制逐期中央 50%、80% 和 95% 新观测预测区间。
- **模型**　高斯 AR(1) 条件预测分布
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/forecast-fan.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/forecast-fan.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/forecast-fan.csv)

## 变点图

- **问题**　序列大致在哪个时点切换到不同水平？
- **何时用**　适合有明确台阶变化的探索。趋势或自相关可能制造似是而非的分界。
- **画法**　计算候选分界的拟合误差，并在原时间轴标出最优分界及各段中心。
- **例图口径**　模拟序列枚举一个变点，左右段各保留至少 10 个样本。
- **模型**　单变点的分段常数模型
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/changepoint.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/changepoint.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/changepoint.csv)

## 交叉相关图

- **问题**　一个信号是否比另一个提前若干期？
- **何时用**　适合探索共同变化和先后次序。需要时去趋势或预白化。
- **画法**　定义正滞后含义，按时间对齐并逐滞后计算相关，使用零基线。
- **例图口径**　每个滞后对其重叠部分分别计算 Pearson 相关，正滞后表示 X 先于 Y。
- **模型**　重叠配对的 Pearson 相关
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/ccf.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/ccf.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/ccf.csv)

## 多起点预测轨迹图

- **问题**　随着新数据到来，模型怎样修订自己的预测轨迹？
- **何时用**　适合复盘，模型比较可再汇总分步长误差。
- **画法**　挑选间隔适中的起点，按同一时间轴叠加每次的独立预测轨迹与实际观测。
- **例图口径**　每条虚线只使用该起点以前及当期的观测，起点不同但竖轴相同。
- **模型**　按滚动起点条件化的预测
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/forecast-origin.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/forecast-origin.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/forecast-origin.csv)

## 动力系统相图

- **问题**　状态轨迹是振荡、发散还是趋于平衡？
- **何时用**　适合二维状态动力学。由离散数据差分得到速度时要评估测量噪声。
- **画法**　按时序连接位移与速度的配对点，附时间色标和初值标记。
- **例图口径**　坐标为解析位移及其时间导数，颜色编码时间，菱形为起点。
- **模型**　随时间参数化的状态曲线
- **评分**　难度 3.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/time-phase.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/time-phase.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/time-phase.csv)

## 短时傅里叶时频图

- **问题**　某个频率在什么时候出现或消失？
- **何时用**　适合局部频率变化。窗长决定时间与频率的分辨率折中。
- **画法**　选择窗长和重叠，估计各窗谱密度，用时间和频率铺成等尺度热图。
- **例图口径**　采样率 80 Hz，Hann 窗长 96 点、重叠 78 点，展示功率谱密度的 dB 值。
- **模型**　单边短时功率谱密度
- **评分**　难度 4/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/spectrogram.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/spectrogram.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/spectrogram.csv)

## 局部滞后热图

- **问题**　序列的滞后结构是否随窗口改变？
- **何时用**　适合发现自相关随时间变化。窗口、趋势和缺失都会影响图样。
- **画法**　按同一窗口长度对每个滞后计算相关，排列成窗口×滞后的矩阵。
- **例图口径**　每窗 90 点，窗口间隔 40 点；每格为该窗口中重叠配对样本的相关。
- **模型**　样本窗口内的滞后配对
- **评分**　难度 4/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/lag-heatmap.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/lag-heatmap.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/lag-heatmap.csv)

## 小波尺度谱图

- **问题**　变化过程既有短高频事件也有长低频周期吗？
- **何时用**　适合短暂变化与不同尺度共存。比较带宽和边缘影响，避免把小波功率当傅里叶 PSD。
- **画法**　对不同中心频率构造单位能量复核，逐尺度卷积并画模平方。
- **例图口径**　对各中心频率计算能量归一的有限 Morlet 滤波系数，未做边缘锥遮罩。
- **模型**　连续小波型局部系数
- **评分**　难度 4.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/wavelet.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/wavelet.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/wavelet.csv)
