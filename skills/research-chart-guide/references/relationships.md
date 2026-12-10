# 分析变量关系

图表目录 v1.2.0。看相关方向、局部趋势、高维剖面和列联结构。

## 散点拟合图

- **问题**　两个连续变量怎么一起变化？一条直线能描述主要趋势吗？
- **何时用**　适合先查看二元关系。出现弧形趋势时可比较样条或局部回归。若关心控制其他因素后的关联，应使用包含这些变量的模型。
- **画法**　先画完整观测散点，在数据支持的横轴范围内叠加最小二乘拟合线。
- **例图口径**　72 天的模拟经营数据。每个点对应一天，红线是最小二乘直线。
- **模型**　简单线性回归（OLS）
- **评分**　难度 1.5/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/scatter-fit.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/scatter-fit.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/scatter-fit.csv)

## 六边形分箱图

- **问题**　散点彼此遮住时，样本最密集的区域在哪里？
- **何时用**　适合大样本。比较两张图时应使用同一网格和色阶；查找单条记录时仍需原始数据。
- **画法**　用固定六边形网格统计每格记录数，绘制非空格子并添加计数色标。
- **例图口径**　3,000 条模拟订单。按二维位置分进六边形，颜色表示每个非空格中的样本数。
- **模型**　二维分箱与频数聚合
- **评分**　难度 2/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/hexbin.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/hexbin.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/hexbin.csv)

## 气泡图

- **问题**　二维关系里，较大值的第三变量聚集在哪？
- **何时用**　适合少量点。大量遮挡时可改用分面或颜色编码。
- **画法**　以两个连续变量定位置，把第三个非负量映射到面积并提供面积图例。
- **例图口径**　38 个模拟点，面积与示例第三变量成正比。
- **模型**　位置与面积编码
- **评分**　难度 2/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/bubble.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/bubble.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/bubble.csv)

## 散点图矩阵

- **问题**　多变量中哪些关系值得单独检查？
- **何时用**　适合较少连续变量的探索。列数很多时先按任务选变量。
- **画法**　对角画单变量分布，非对角按相同的顺序绘制同一行的观测对。
- **例图口径**　对角线是各变量的直方图，其余面板是同一批 180 条记录的配对散点。
- **模型**　变量两两配对
- **评分**　难度 2/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/scatter-matrix.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/scatter-matrix.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/scatter-matrix.csv)

## 边际分布散点图

- **问题**　二维关系和两个变量各自的分布如何？
- **何时用**　适合双变量探索。样本遮挡严重时中心图可改二维分箱。
- **画法**　设立共享横、纵轴的三块区域，中央画点，两侧分别沿共享轴分箱。
- **例图口径**　边缘直方图使用与中间散点同一批记录、同一轴尺度。
- **模型**　成对观测与边际汇总
- **评分**　难度 2/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/marginal-scatter.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/marginal-scatter.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/marginal-scatter.csv)

## 分面散点图

- **问题**　整体关联是否掩盖了组间差异？
- **何时用**　适合分组内关系的直观比较。若组间样本量差很大，同时报告组大小。
- **画法**　按组施图，保留单位和共享刻度。需要检验组差时另建含交互项的模型。
- **例图口径**　三列分面各含 62 个点，横轴和纵轴分别共享范围。
- **模型**　条件分布的分面
- **评分**　难度 2/5，直观性 5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/facet-scatter.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/facet-scatter.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/facet-scatter.csv)

## 相关系数热图

- **问题**　变量很多时，哪些变量对的线性关联更明显？
- **何时用**　适合建模前快速筛查线性关系与潜在共线性。单调但弯曲的关系可考虑 Spearman；对密集非线性结构可看六边形分箱。
- **画法**　计算成对相关，将矩阵下三角画在以零为中心的发散色标中，并注记数值。
- **例图口径**　96 条模拟记录。显示 Pearson 相关矩阵的下三角，颜色以 0 为中心，格内给出数值。
- **模型**　Pearson 相关分析
- **评分**　难度 2.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/correlation.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/correlation.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/correlation.csv)

## 局部回归平滑图

- **问题**　双变量的主要趋势是一条直线吗？
- **何时用**　用于探索均值形态。跨度改变会影响弯曲程度，不宜跨观测范围外推。
- **画法**　先画散点，再沿解释变量依次做邻域加权拟合并连线。
- **例图口径**　每个点是一条观测，红线为局部线性 LOWESS。
- **模型**　局部加权最小二乘
- **评分**　难度 2.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/loess.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/loess.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/loess.csv)

## 平行坐标图

- **问题**　两组是在一个指标上分开，还是在一串指标上同时分开？
- **何时用**　适合少量多变量剖面。轴顺序会改变所见结构，应保持可比并交代变换。
- **画法**　为每个变量建立一个平行轴，以固定列序连起每行标准化值。
- **例图口径**　各列标准化后，每条折线是一条记录。线型区分两组。
- **模型**　多维样本的标准化剖面
- **评分**　难度 2.5/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/parallel-coordinates.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/parallel-coordinates.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/parallel-coordinates.csv)

## 分箱均值图

- **问题**　相似解释变量取值下，响应的中心如何变化？
- **何时用**　适合辅助读密集散点。描述箱内散布和画均值置信区间是不同口径。
- **画法**　沿 x 排序切箱，用箱内 x 均值定位，再叠加响应均值与分布范围。
- **例图口径**　按解释变量排序分成八组，红点为箱内均值，红段为箱内响应的四分位范围。
- **模型**　等人数分箱
- **评分**　难度 2.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/binned-relationship.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/binned-relationship.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/binned-relationship.csv)

## 马赛克图

- **问题**　站点总量和各方案构成能一起看吗？
- **何时用**　适合两个分类变量，稀少类别过多时应先检查可读性。
- **画法**　按第一类别频率切分宽度，再按第二类别条件分布切分各列高度。
- **例图口径**　每列宽度随站点总量变化，分块高度为该站内方案占比。
- **模型**　联合频率与条件频率
- **评分**　难度 2.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/mosaic.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/mosaic.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/mosaic.csv)

## 二维核密度等高线图

- **问题**　重叠的散点里哪里最密集？
- **何时用**　适合看联合分布。比较不同组时使用一致的带宽口径和水平。
- **画法**　在二维网格上估计密度，再提取等值线；叠加淡色原始点以判断平滑。
- **例图口径**　180 对模拟值，等高线是高斯核密度的固定密度值。
- **模型**　二维高斯核密度估计
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/density-contour.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/density-contour.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/density-contour.csv)

## 二维协方差椭圆

- **问题**　点云主要沿什么方向延展？
- **何时用**　适合看二阶散布。估计均值的联合置信椭圆需用均值估计量的协方差。
- **画法**　在等比例坐标中叠加散点与协方差特征向量构造的轮廓。
- **例图口径**　椭圆由样本协方差和二维卡方 95% 阈值计算，是高斯假设下的标称散布范围。
- **模型**　马氏距离等值椭圆
- **评分**　难度 3/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/ellipse.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/ellipse.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/ellipse.csv)

## 三元组成图

- **问题**　三种份额加起来固定时，配方偏向哪一成分？
- **何时用**　适合三成分组成。相关推断应考虑总和约束。
- **画法**　检验闭合与非负条件，把每个份额向量转为顶点的带权坐标。
- **例图口径**　各组分为非负比例，三项相加为 1。
- **模型**　重心坐标
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/ternary.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/ternary.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/ternary.csv)

## 偏相关热图

- **问题**　控制其他变量后，哪些成对关联仍明显？
- **何时用**　适合近似线性关系。高维或强共线时要评估矩阵稳定性。
- **画法**　对变量中心化或标准化，求精度矩阵并转为偏相关，再用以零为中心的热图。
- **例图口径**　对同一批 170 条完整观测，用相关矩阵的逆计算。
- **模型**　精度矩阵的偏相关
- **评分**　难度 3.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/partial-correlation.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/partial-correlation.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/partial-correlation.csv)

## 增量变量图

- **问题**　控制其他变量后，新增变量还有多少线性贡献？
- **何时用**　适合解释线性模型条件斜率。控制变量的选择关系到估计含义。
- **画法**　用同一控制矩阵分别残差化 X、Y，画配对散点与拟合线。
- **例图口径**　X、Y 分别对 Z、W 做 OLS，绘图单位为残差。
- **模型**　Frisch–Waugh–Lovell 残差回归
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/added-variable.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/added-variable.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/added-variable.csv)

## 相关网络图

- **问题**　哪些指标以成组方式相关？
- **何时用**　适合探索成组关系。阈值会改变结构，必要时配完整相关矩阵。
- **画法**　选定相关定义、方向与阈值，再加边并说明布局和颜色的含义。
- **例图口径**　12 个模拟指标以原先设定的三组着色，圆周位置固定。仅保留 r≥0.52 的正相关，相关越高，边越粗。
- **模型**　相关阈值邻接
- **评分**　难度 3.5/5，直观性 3/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/network.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/network.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/network.csv)

## 互信息排序图

- **问题**　哪些变量可能与响应有非线性关联？
- **何时用**　适合预筛查非线性关联。来回比较时注意样本量和近邻参数。
- **画法**　按变量类型固定近邻或其他估计方法，计算每列与响应的互信息并排序。
- **例图口径**　模拟数据，使用相同近邻口径逐列估计互信息。
- **模型**　相对独立分布的互信息
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/mutual-information.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/mutual-information.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/mutual-information.csv)
