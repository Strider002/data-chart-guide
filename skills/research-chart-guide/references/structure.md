# 做降维与聚类

图表目录 v1.1.0。比较成分、样本距离、簇数和组内分离程度。

## 碎石图

- **问题**　保留几个主成分能覆盖主要变异？
- **何时用**　适合为 PCA 降维选维数。计量单位差异较大时先决定是否标准化；解释方差高低与后续预测有用性需要各自验证。
- **画法**　按从大到小排列 PCA 特征值，换成解释比例。以成分序号为横轴标出变化。
- **例图口径**　对 120 个模拟样本的协方差矩阵做 PCA。前三个主成分分别解释约 44%、25% 和 14% 的方差。
- **模型**　主成分分析（PCA）
- **评分**　难度 2.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/scree.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/scree.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/scree.csv)

## 聚类肘部图

- **问题**　簇数增加到哪里后，误差改善开始放缓？
- **何时用**　适合为 K-means 选候选簇数。结合轮廓系数、稳定性和业务意义判断。
- **画法**　分别拟合不同 k，按 k 连起最小簇内平方和，检查边际改善。
- **例图口径**　对同一批标准化数据，在各簇数上以相同初始化次数拟合。
- **模型**　簇内平方和
- **评分**　难度 2.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/cluster-elbow.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/cluster-elbow.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/cluster-elbow.csv)

## 层次聚类树状图

- **问题**　样本是按怎样的顺序合并成簇的？在哪个距离切比较合适？
- **何时用**　适合探索数据的层次结构。标准化、距离度量和连接准则都会改变分群；可用业务解释或稳定性检查候选簇。
- **画法**　按选定距离与 Ward 连接准则生成合并树，展示样本叶节点和一个候选切割高度。
- **例图口径**　两个标准化特征用于欧氏距离和 Ward 聚类。红虚线标出示例切割高度。
- **模型**　Ward 凝聚层次聚类
- **评分**　难度 3/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/dendrogram.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/dendrogram.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/dendrogram.csv)

## 簇剖面热图

- **问题**　每个簇的典型指标组合是什么？
- **何时用**　适合给聚类命名。组内异质性可以再用箱线图或样本散点检查。
- **画法**　对各簇逐列汇总均值，使用共用的发散色标并标出数值。
- **例图口径**　颜色以 0 为中心，单元格显示标准化变量在各簇内的均值。
- **模型**　标准化均值剖面
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/cluster-profile.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/cluster-profile.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/cluster-profile.csv)

## 样本距离热图

- **问题**　哪些样本之间相似，矩阵有没有成块结构？
- **何时用**　适合少量或抽样的样本。结果依赖距离、标准化和行列排序。
- **画法**　计算并以相同叶序重排行列，保持对称矩阵与共用色标。
- **例图口径**　标准化特征计算欧氏距离，行列按平均连接层次聚类的叶序一致排列。
- **模型**　欧氏距离
- **评分**　难度 3/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/distance-heatmap.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/distance-heatmap.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/distance-heatmap.csv)

## 聚类凸包散点图

- **问题**　各簇的二维分布范围重叠在哪？
- **何时用**　适合突出分组占据的范围。凸包没有概率覆盖或置信含义。
- **画法**　在固定二维坐标上以组区分散点，并在有三个非共线点时画凸包边界。
- **例图口径**　在二维得分上分簇并绘制每个簇的最小凸包。
- **模型**　簇点集的凸组合
- **评分**　难度 3/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/cluster-envelopes.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/cluster-envelopes.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/cluster-envelopes.csv)

## PCA 双标图

- **问题**　样本如何在主成分空间分开？哪些变量朝相似方向变化？
- **何时用**　适合观察成组变化和高维样本。先看两轴解释率，箭头夹角只表达保留平面里的近似关系；成分整体翻转符号等价。
- **画法**　以样本的前两维得分为点，叠加明确缩放的变量相关载荷箭头并注明轴解释率。
- **例图口径**　108 条模拟观测。点为样本得分，箭头表示四个标准化变量在前两个成分的投影方向，绘图时统一放大。
- **模型**　主成分得分与变量载荷
- **评分**　难度 3.5/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/pca-biplot.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/pca-biplot.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/pca-biplot.csv)

## 轮廓系数图

- **问题**　每个样本在自己的簇里有多合适？哪些点靠近其他簇？
- **何时用**　适合检查聚类结果，或比较同一数据在不同簇数下的表现。距离度量、特征缩放和簇的形状都会影响系数，评价时也要看分组能否得到解释。
- **画法**　以簇为单位排序单样本轮廓系数，绘制水平带并标出零和全体平均值。
- **例图口径**　109 条模拟样本以两个标准化特征聚成三簇。组内按轮廓系数排序，红色虚线标出全体均值。
- **模型**　K-means 与样本轮廓系数
- **评分**　难度 3.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/silhouette.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/silhouette.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/silhouette.csv)

## PCA 载荷热图

- **问题**　哪些变量与某个主成分关系更强？
- **何时用**　适合同时阅读多个成分。结合解释率和原始变量含义为成分命名。
- **画法**　从标准化数据得到相关矩阵的特征向量，按列乘特征值平方根，再画发散热图。
- **例图口径**　用相关矩阵做 PCA，以变量与成分的相关载荷作图，色标中心为 0。
- **模型**　相关载荷
- **评分**　难度 3.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/pca-loading.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/pca-loading.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/pca-loading.csv)

## PCA 重构误差图

- **问题**　哪些测试样本难以用低维结构重建？
- **何时用**　适合异常筛查和降维诊断。若目标是报警，阈值应按独立验证和成本选。
- **画法**　只用训练数据确定中心和降维变换，逆变换测试成分得分，并原序画每条误差。
- **例图口径**　用独立训练数据拟合 PCA，虚线为训练重构误差 P98。
- **模型**　样本的重构均方误差
- **评分**　难度 3.5/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/pca-reconstruction.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/pca-reconstruction.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/pca-reconstruction.csv)

## 多维尺度分析图

- **问题**　怎样把距离矩阵压缩成直观坐标？
- **何时用**　适合以距离或相异度为输入的探索。检查二维保留程度，非欧氏距离可能有负特征值。
- **画法**　计算距离，做双中心化及特征分解，用前两正特征值构造坐标后画散点。
- **例图口径**　由欧氏距离经经典双中心化及特征分解得到二维坐标。
- **模型**　经典 MDS 双中心化
- **评分**　难度 3.5/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/mds.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/mds.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/mds.csv)

## t-SNE 嵌入图

- **问题**　高维样本的近邻关系投影后怎样？
- **何时用**　适合探索局部邻域。检查不同种子和困惑度，不用投影形状直接证明存在聚类。
- **画法**　标准化合适的输入，固定困惑度与随机种子，再绘二维得分并保留分组信息。
- **例图口径**　105 条标准化样本，困惑度 23，颜色与形状对应原模拟分组。
- **模型**　近邻分布的 KL 散度
- **评分**　难度 4/5，直观性 3.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/tsne.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/tsne.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/tsne.csv)

## 聚类稳定性图

- **问题**　候选簇数在不同抽样下能否复现？
- **何时用**　适合考察聚类稳定程度。还要结合分组意义、距离和类别规模。
- **画法**　对每个 k 独立做多次子抽样拟合，并在同一参照集比较聚类结果。
- **例图口径**　反复对 77 条子样本拟合 K-means，再对同一参照数据预测标签，绘制成对 ARI。
- **模型**　调整兰德指数
- **评分**　难度 4/5，直观性 4.5/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/cluster-stability.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/cluster-stability.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/cluster-stability.csv)

## 共识聚类矩阵

- **问题**　哪些样本在多次拟合中持续分到一起？
- **何时用**　适合检查稳定成组结构。若只比较共抽中的样本，应改变分母口径。
- **画法**　收集多次拟合的标签矩阵，逐次比较两两是否同簇，再将频率画成对称热图。
- **例图口径**　14 个子样本模型均给同一参照集分簇，行列按模拟分组重排。
- **模型**　样本对的共识比例
- **评分**　难度 4/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/consensus-matrix.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/consensus-matrix.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/consensus-matrix.csv)

## 树上距离对比图

- **问题**　层次聚类的合并树保留了多少原始距离关系？
- **何时用**　适合比较树对距离的保留。该指标本身不确定应切出几个簇。
- **画法**　按与聚类一致的测度取距离，并提取成对合并高度，画配对散点及相关。
- **例图口径**　使用平均连接法，点为同一对样本的原始距离及首次合并高度。
- **模型**　树上共生距离
- **评分**　难度 4/5，直观性 4/5。

[例图和公式](https://strider002.github.io/data-chart-guide/charts/cophenetic.html) · [Python](https://strider002.github.io/data-chart-guide/assets/python/cophenetic.py) · [CSV](https://strider002.github.io/data-chart-guide/assets/data/cophenetic.csv)
