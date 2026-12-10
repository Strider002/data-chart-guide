# 画三维与空间图

图表目录 v1.2.0。当第三维有实际含义时，切换视角查看点云、曲面与工程场。

## 三维散点图

- **问题**　分组是在三个变量中哪几个方向上拉开的？
- **何时用**　第三变量是实质坐标时适用。定量比较建议配分面散点。
- **画法**　把三个原始量分别映射到三个轴；需要判断几何距离时统一单位、比例和视角。
- **例图口径**　114 条模拟记录，三轴使用相同刻度范围，颜色和形状对应模拟组别。
- **模型**　三个定量坐标
- **评分**　难度 2.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/scatter-3d.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/scatter-3d.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/scatter-3d.csv)

## 三维时空轨迹图

- **问题**　对象在哪里停留，两个对象什么时候走到附近？
- **何时用**　适合移动路径和同时性。若要精准比较速度或预测相遇，可补速度图与平面轨迹。
- **画法**　按对象分线，并严格按时间连接各轨迹。用统一空间比例和时间刻度。
- **例图口径**　两个平面轴为位置，竖轴为时间。起点用圆点标记。
- **模型**　按时间连接观测
- **评分**　难度 3/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/space-time-trajectory.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/space-time-trajectory.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/space-time-trajectory.csv)

## 空间矢量图

- **问题**　空间里每个位置的运动指向哪里，速度有多大？
- **何时用**　适合展示 CFD 流场、位移场和空间插值后的速度场。遮挡明显时可补充平面切片、正交视图或分量图。
- **画法**　按三维位置画箭头，用相同尺度把速度分量映射到箭头，保留空间比例和参考速度。
- **例图口径**　两个高度层共 48 个模拟位置。所有箭头对速度使用同一比例，红箭头代表沿 x 轴的 1 米/秒。
- **模型**　三维矢量场与流场模拟
- **评分**　难度 3.5/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/vector-field.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/vector-field.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/vector-field.csv)

## 三维坐标误差棒图

- **问题**　哪个测点在哪个方向的重复值更不稳定？
- **何时用**　适合查看方向性散布。联合不确定性需要协方差椭球或相应模型。
- **画法**　先按测点计算各轴的均值与区间，再沿三轴分别画中心和误差棒。
- **例图口径**　每个测点有 12 次模拟重复，误差棒为各轴单独计算的均值加减一个样本标准差。
- **模型**　三轴分量的重复测量摘要
- **评分**　难度 3.5/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/coordinate-errors-3d.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/coordinate-errors-3d.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/coordinate-errors-3d.csv)

## 三维响应曲面与等高线

- **问题**　预测最优区域在哪里，因素之间是否存在交互形状？
- **何时用**　适合响应面设计与两个输入的模型诊断。若有约束或预测区间，另外标出来。
- **画法**　拟合模型，在观测支持的输入网格上预测；画曲面、投影等高线及观测点。
- **例图口径**　对 75 条模拟观测拟合二次面。小点是观测，底面投影显示等高线，样本凸包之外留空。
- **模型**　二次响应面回归
- **评分**　难度 3.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/response-surface.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/response-surface.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/response-surface.csv)

## 不规则三角网曲面图

- **问题**　如何把分布不规则的测点连成连续地表？
- **何时用**　适合不规则采样的地形和场值。三角网可视化并不等于测到了三角片内部。
- **画法**　先对位置做三角剖分，再把观测值设为三角片顶点高度；必要时屏蔽跨空洞的片。
- **例图口径**　93 个模拟测点，以平面三角剖分和片内线性插值连接。
- **模型**　三角片重心插值
- **评分**　难度 3.5/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/triangulated-surface.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/triangulated-surface.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/triangulated-surface.csv)

## 三维位置残差向量图

- **问题**　三维预测在哪些方向系统偏移？
- **何时用**　适合位置拟合、多目重建或传感器误差。投影遮挡时切换视角。
- **画法**　先对齐坐标系统与点标识，再以预测为起点绘制差向量并保留单位长度。
- **例图口径**　圆点为预测、方块为观测，箭头从同一个位置对的预测指向观测。
- **模型**　空间误差向量
- **评分**　难度 3.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/residual-vectors-3d.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/residual-vectors-3d.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/residual-vectors-3d.csv)

## 三维协方差椭球图

- **问题**　点云的主要变化方向是什么？
- **何时用**　用于探索协方差与散布。均值的联合置信区域需要估计量的协方差。
- **画法**　对协方差特征分解，将单位球按半轴缩放后再旋转和平移，叠加原始散点。
- **例图口径**　160 个模拟观测。椭球是高斯模型下的标称 95% 散布区域，参数由样本估计。
- **模型**　协方差的三维二次型
- **评分**　难度 4/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/covariance-ellipsoid.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/covariance-ellipsoid.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/covariance-ellipsoid.csv)

## 二元经验累积分布曲面

- **问题**　两个指标都小于各自阈值的记录有多少？
- **何时用**　适合联合达标问题。精确跳点应以原始数据计算，而非依赖曲面插值。
- **画法**　对两轴阈值的笛卡尔积按记录逐一计数并归一，输出共用色标。
- **例图口径**　145 对模拟观测。在等距阈值网格处计算比例，表面连接网格点。
- **模型**　联合经验分布函数
- **评分**　难度 4/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/ecdf-surface.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/ecdf-surface.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/ecdf-surface.csv)

## 四元四面体组成图

- **问题**　四种份额总和固定时，两种配方偏向哪些成分？
- **何时用**　适合配方、概率组成和混合设计。外推与相关推断应考虑闭合组成的特殊性质。
- **画法**　先验证非负与闭合约束，再把四列比例映射到四面体的四个顶点，并标注纯组分。
- **例图口径**　两组各 65 份模拟配方，四项比例和为 1。顶点分别代表 A、B、C、D 的纯组分。
- **模型**　四元组成的重心映射
- **评分**　难度 4/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/tetrahedral-composition.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/tetrahedral-composition.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/tetrahedral-composition.csv)

## 三维体素频数图

- **问题**　三个连续变量在哪些联合区间拥挤？
- **何时用**　适合大量联合记录的探索。可配剖面或散点查低频区域。
- **画法**　固定三轴箱边与显示阈值，计数并按共用顺序色标画体素。
- **例图口径**　只展示箱内至少 5 条记录的立方格，颜色为格内记录数。
- **模型**　三维分箱计数
- **评分**　难度 4/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/voxel-histogram.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/voxel-histogram.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/voxel-histogram.csv)

## 单位球方向图

- **问题**　一批三维向量主要指向什么方向？
- **何时用**　适合方向统计。若正负方向代表同一轴，需要按轴向数据处理。
- **画法**　排除无定义方向的记录并归一，使用等比例三轴和单位球网线。
- **例图口径**　对每个非零向量除以自身长度，组别由符号和颜色区分。
- **模型**　向量的球面归一化
- **评分**　难度 4/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/unit-sphere-directions.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/unit-sphere-directions.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/unit-sphere-directions.csv)

## 三维流线轨迹图

- **问题**　同一向量场里不同种子对应什么路径？
- **何时用**　适合理解稳态速度场。非稳态时区分流线、迹线与染线。
- **画法**　确定种子、积分步长和边界，用场值求切向路径并按相同尺度三维绘制。
- **例图口径**　使用常系数无时间变化的解析向量场，每条线从一个种子出发。
- **模型**　向量场流线方程
- **评分**　难度 4/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/flowlines-3d.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/flowlines-3d.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/flowlines-3d.csv)

## 三维频谱瀑布图

- **问题**　主要频率峰随条件或时间窗口怎么移动？
- **何时用**　适合慢变振荡。扫描密集或遮挡较重时并列二维时频热图。
- **画法**　用同一方法计算各窗口的频谱，按窗口序号沿第二轴错开绘制。
- **例图口径**　每个窗口包含 128 个等间隔模拟样本，采用同一 Hann 窗和谱密度定义。
- **模型**　分窗口的谱密度
- **评分**　难度 4.5/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/spectral-waterfall.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/spectral-waterfall.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/spectral-waterfall.csv)

## 经验半变异函数图

- **问题**　空间距离增加后，数值相似性如何衰减？
- **何时用**　适合空间相关与克里金建模准备。比较方向时保持分箱口径。
- **画法**　先选物理距离和距组，计算每组实际平均距离与半方差并报告点对数。
- **例图口径**　按欧氏距离分箱，点面积辅助表示点对数。虚线为模拟生成用的理论曲线。
- **模型**　Matheron 经验半方差
- **评分**　难度 4.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/semivariogram.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/semivariogram.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/semivariogram.csv)

## 简单克里金预测与误差图

- **问题**　在哪里预测较高，哪里的预测不确定？
- **何时用**　适合有明确空间模型的插值。实际研究可做留点或空间分块验证。
- **画法**　用已知均值及选定协方差，求各格的条件预测和标准差，并在共用地理轴并排画。
- **例图口径**　假定已知零均值和指数协方差，含独立测量噪声，绘制潜在场的条件预测。
- **模型**　高斯协方差下的空间条件预测
- **评分**　难度 4.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/kriging-map.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/kriging-map.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/kriging-map.csv)

## 三维正交切片图

- **问题**　体数据内部不同方位的高值区在哪里？
- **何时用**　适合场值或体数据的内部结构。读数精细时再并排提供二维切面。
- **画法**　先校对坐标原点、采样间距和数组轴，再从三个方向取切片并用同一色标渲染。
- **例图口径**　在给定 x、y、z 网格位置取三切片，共用数值色标。
- **模型**　三维标量场的定轴截面
- **评分**　难度 4.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/orthogonal-slices.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/orthogonal-slices.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/orthogonal-slices.csv)

## 三维等值面图

- **问题**　同一个标量值在空间中构成怎样的边界？
- **何时用**　适合展示边界和内部壳层。遮挡明显时使用切片或另视图。
- **画法**　解析场可直接参数化；规则体素可用等值面提取算法，再用固定色标确认不同阈值。
- **例图口径**　以二次型的两个阈值构造嵌套解析曲面，外层用浅色半透明呈现。
- **模型**　标量场的水平集合
- **评分**　难度 4.5/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/isosurface.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/isosurface.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/isosurface.csv)

## 三维预测区间包络面

- **问题**　两项输入同时改变时，单次预测范围怎样变？
- **何时用**　适合双输入且需比较条件预测不确定性。覆盖假设与验证口径须同时给出。
- **画法**　用同一输入网格求拟合值与新观测区间，在同一镜头和坐标下绘制上下包络。
- **例图口径**　网格上分别绘制点预测面与 95% 逐点新观测预测区间。网格有观测设计边界。
- **模型**　含噪声的线性模型预测区间
- **评分**　难度 4.5/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/interval-envelope-3d.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/interval-envelope-3d.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/interval-envelope-3d.csv)
