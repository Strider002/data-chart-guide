# 看生存与质量

图表目录 v1.1.0。识别删失、寿命分布及过程异常。

## 泳道随访图

- **问题**　每个对象观察多久，末端发生了什么？
- **何时用**　适合少量对象的随访叙述。总体推断应使用时间结局估计。
- **画法**　每对象一条，从开始画到观察结束并以符号标注最后状态。需要时叠加对齐后的时间事件。
- **例图口径**　取固定的前 17 台并按时长排序，末端形状区分两类失效与右删失。
- **模型**　个体时间区间与终点状态
- **评分**　难度 2.5/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/swimmer.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/swimmer.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/swimmer.csv)

## 单值控制图

- **问题**　后续观测是否出现值得排查的特殊波动？
- **何时用**　适合连续记录的过程监控。若强自相关或频繁改变工况，应重新评估控制口径。
- **画法**　用稳定基线算中心和移动极差，再将固定的控制限延伸到监测阶段。
- **例图口径**　前 30 期估计中心线和控制限，并用同一组控制限检查后续记录。
- **模型**　基于移动极差的单值控制图
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/control-chart.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/control-chart.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/control-chart.csv)

## Kaplan–Meier 生存曲线

- **问题**　存在观测截止时，未失效概率怎样随时间下降？
- **何时用**　适合随访或可靠性问题。删失机制会影响估计解释，比较组别最好同时报告风险集。
- **画法**　先统计每个事件时点的风险集与事件数，算乘积并画阶梯，单独标记删失。
- **例图口径**　每组 70 台模拟设备。加号表示右删失，曲线只在失效时下降。
- **模型**　右删失下的乘积极限估计
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/kaplan-meier.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/kaplan-meier.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/kaplan-meier.csv)

## 威布尔概率图

- **问题**　设备寿命近似符合威布尔分布吗？
- **何时用**　适合检查寿命分布。删失资料需用能处理删失的位置或模型。
- **画法**　排序正的失效时间，指定与删失口径匹配的绘图位置并进行双对数变换。
- **例图口径**　60 个完整模拟失效时间。纵轴使用近似中位秩位置的双对数变换。
- **模型**　威布尔概率变换
- **评分**　难度 3.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/weibull.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/weibull.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/weibull.csv)

## 平均剩余寿命图

- **问题**　已经运行一段时间的设备平均还能运行多久？
- **何时用**　适合可靠性曲线探索。若有右删失，用可靠性估计整合删失。
- **画法**　逐运行龄筛选满足 T>a 的样本，再对剩余时长求平均并显示有效数。
- **例图口径**　用超过当前运行龄的完整失效记录计算。点面积辅助表示还能纳入的记录数。
- **模型**　条件剩余时长期望
- **评分**　难度 3.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/mean-residual-life.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/mean-residual-life.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/mean-residual-life.csv)

## 过程能力图

- **问题**　一个稳定过程距上下规格限有多远？
- **何时用**　适合可用稳定过程概括产品质量的资料。先用控制图检查时间稳定性。
- **画法**　画测量分布与真实规格，同时报告标准差口径、中心和双侧能力。
- **例图口径**　用 170 条模拟记录画密度直方图，叠加正态拟合和人工规定的规格限。
- **模型**　基于整体样本标准差的过程绩效指数
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/process-capability.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/process-capability.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/process-capability.csv)

## Nelson–Aalen 累计风险图

- **问题**　风险随随访时长积累得多快？
- **何时用**　适合检查事件风险是否随时间变化。概率问题可并看生存曲线。
- **画法**　对事件时点的风险增量累加，使用向右延续的阶梯并注明累计风险单位。
- **例图口径**　同一批模拟设备的右删失记录。阶梯仅在失效时点向上跳。
- **模型**　Nelson–Aalen 累计风险
- **评分**　难度 4/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/nelson-aalen.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/nelson-aalen.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/nelson-aalen.csv)

## 分段原因别事件率图

- **问题**　失效事件相对在险时长的强度是否随阶段变化？
- **何时用**　适合展示时变失效强度。分段宽度与尾部事件少会影响稳定性。
- **画法**　按区间分割随访，将各对象在险时间累加做分母，并按原因画阶梯。
- **例图口径**　在预先确定的四个月区间内统计事件数和所有设备的实际在险月份。
- **模型**　分段常数的原因别事件率
- **评分**　难度 4/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/hazard-by-interval.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/hazard-by-interval.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/hazard-by-interval.csv)

## 双侧累积和控制图

- **问题**　持续的小偏移何时变得值得排查？
- **何时用**　适合识别持续的小变化。监控方案要预先说明越界后的调查与复位。
- **画法**　从预定中心和尺度标准化观测，按顺序画上下累计量、参考量和报警限。
- **例图口径**　目标中心零，参考量 0.5，控制界限 ±4.5。图保留越界后的后续累计值。
- **模型**　双侧累计递推
- **评分**　难度 4/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/cusum.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/cusum.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/cusum.csv)

## 竞争风险累积发生图

- **问题**　同时存在多种失效原因时，各原因累积发生多少？
- **何时用**　适合多个互斥的首次事件。观察截止与竞争事件要清楚地区分。
- **画法**　用全部失效更新总体生存曲线，再按事件类别累计相应的风险加权增量。
- **例图口径**　180 台模拟设备，记录首次失效类型与观察截止。用 Aalen–Johansen 的事件风险集更新。
- **模型**　竞争风险累积发生函数
- **评分**　难度 4.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/cumulative-incidence.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/cumulative-incidence.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/cumulative-incidence.csv)
