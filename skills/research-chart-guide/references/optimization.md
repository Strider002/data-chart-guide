# 做优化与决策

图表目录 v1.1.0。展示约束、收敛、排程和多目标方案。

## 甘特图

- **问题**　工序何时开始和结束？设备在哪里空闲？
- **何时用**　适合排程结果展示。若需要判断前置依赖，还要提供依赖关系和资源约束。
- **画法**　按设备或工作流建泳道，把每道工序画为起止时间对应的水平条。
- **例图口径**　每条水平带是一台设备，条的两端是计划的开始与结束。
- **模型**　工序时间区间编码
- **评分**　难度 1.5/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/gantt.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/gantt.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/gantt.csv)

## 多准则决策热图

- **问题**　各候选在哪些准则上相对占优？
- **何时用**　适合透明呈现决策依据。禁止把方向相反的原始指标直接共用效用尺度。
- **画法**　先注明权重是否使用和定向变换，再用共同色标画方案×准则矩阵并标数值。
- **例图口径**　各项事先转换为 0–100 效用分，方向统一为分高更好。
- **模型**　统一方向的效用评分
- **评分**　难度 2.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/decision-matrix.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/decision-matrix.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/decision-matrix.csv)

## 优化收敛曲线

- **问题**　优化速度如何，继续算还有明显收益吗？
- **何时用**　适合优化器诊断。对数轴只能展示正值，带噪评估应明确平滑与重复口径。
- **画法**　在一致起点、停止口径和计算预算下，记录各迭代的目标值并画曲线。
- **例图口径**　相同起点和正定二次目标。目标值采用对数轴。
- **模型**　梯度下降
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/convergence.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/convergence.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/convergence.csv)

## 线性规划可行域图

- **问题**　约束允许哪些组合？最优点在哪里？
- **何时用**　适合两个决策变量的线性模型。高维切片要写明固定的变量。
- **画法**　描出约束边界、填充同时满足约束的区域，再比较顶点目标值。
- **例图口径**　x、y 非负，且 2x+y≤14、x+2y≤14。目标是最大化 4x+3y。
- **模型**　二维线性规划
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/feasible-region.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/feasible-region.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/feasible-region.csv)

## 约束余量图

- **问题**　各方案距哪些约束最近，是否越界？
- **何时用**　适合可行性和资源瓶颈诊断。约束单位不同应转换为相对余量或分面。
- **画法**　逐约束求有符号余量，在统一尺度上并列展示，标出零线。
- **例图口径**　分别计算三条同尺度上界约束的右端值减左端值。
- **模型**　不等式余量
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/constraint-slack.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/constraint-slack.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/constraint-slack.csv)

## 帕累托前沿图

- **问题**　既想省钱又想缩短时间，哪些方案值得进入下一轮比较？
- **何时用**　适合跨成本、效率、风险等目标选方案。若只搜索了部分可行域，图中的前沿只针对这些候选；最终选择仍要结合预算、时限或其他偏好。
- **画法**　画所有已评估方案，在目标空间单独标识非支配点，注明各轴优化方向。
- **例图口径**　枚举 144 种模拟调度方案。横轴和纵轴都越小越好。红色菱形是在本批方案中未被支配的方案。
- **模型**　双目标最小化与非支配筛选
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/pareto-front.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/pareto-front.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/pareto-front.csv)

## 优化迭代等高线图

- **问题**　优化器在参数空间怎么走？
- **何时用**　适合二维诊断。高维切片必须注明固定值或投影口径。
- **画法**　在包含路径的网格上计算目标，绘制等高线并按迭代顺序连接真实参数。
- **例图口径**　红线按顺序连接十五次更新与起点，背景为实际二参数目标等高线。
- **模型**　梯度更新
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/iteration-trajectory.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/iteration-trajectory.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/iteration-trajectory.csv)

## 情景排名稳健性图

- **问题**　权重变化后，哪些候选还能经常排第一？
- **何时用**　适合比较结果对偏好或情景假设的依赖。重要时同时呈现第二名与最差表现。
- **画法**　声明情景生成方法，在每个情景完整重算排序，再汇总名次占比。
- **例图口径**　使用 160 组 Dirichlet 权重情景，真实含义取决于所设情景分布。
- **模型**　情景下的优胜频率
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/scenario-robustness.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/scenario-robustness.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/scenario-robustness.csv)

## 超体积进展图

- **问题**　随着评估次数增加，双目标折中区前进了多少？
- **何时用**　适合比较多目标进展。跨问题或不同参考点的数值不可直接比较。
- **画法**　在每个预算节点收集已知非支配解，按同一参考点计算面积，画随预算变化的轨迹。
- **例图口径**　两目标都最小化，参考点固定为 (1.4,1.4)，越过参考点的边不计入。
- **模型**　支配矩形并集面积
- **评分**　难度 4.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/hypervolume.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/hypervolume.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/hypervolume.csv)
