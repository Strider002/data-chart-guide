# 数据分析方法与图表指南

**v1.0.0** 收录 **100 种科研与数学建模常用图表**。先按要解决的问题找图，再按难度浏览，也可以单独筛选三维图。每张图都有例图、绘制步骤、适用条件、模型和公式。

## 🔗 在线网站

**[strider002.github.io/data-chart-guide](https://strider002.github.io/data-chart-guide/)**

## 📊 例图速览

- 看一组数据的分布 · [平面直方图](https://strider002.github.io/data-chart-guide/charts/histogram.html)
- 找出回归误差的规律 · [残差图](https://strider002.github.io/data-chart-guide/charts/residual.html)
- 展示预测的不确定性 · [预测区间图](https://strider002.github.io/data-chart-guide/charts/forecast.html)
- 选择主成分数量 · [碎石图](https://strider002.github.io/data-chart-guide/charts/scree.html)
- 比较多目标方案 · [帕累托前沿图](https://strider002.github.io/data-chart-guide/charts/pareto-front.html)
- 看两个因素的交互响应 · [三维响应曲面](https://strider002.github.io/data-chart-guide/charts/response-surface.html)

100 张例图均使用模拟数据，详情页提供 PNG 和 CSV 下载。10 种三维图支持默认、侧视和俯视切换。星级表示读图与绘制难度，满分 5 星，可用半星。

## 🧭 科研选图 Skill

[查看 Skill](skills/research-chart-guide/SKILL.md) · [下载 v1.0.0 Skill 包](https://github.com/Strider002/data-chart-guide/releases/download/v1.0.0/research-chart-guide-v1.0.0.zip) · [版本发布页](https://github.com/Strider002/data-chart-guide/releases/tag/v1.0.0)

Skill 提供按研究问题选图的入口、100 张图的离线画法索引，以及可运行的配对比较、校准曲线和三维曲面模板。解压后，把整个 `research-chart-guide` 目录放入 Codex 的 `skills` 目录即可使用。

## 🐍 Python 项目

Python 负责维护[任务目录](catalog.py)与[图表条目](v1_catalog.py)、[生成例图](scripts/generate_charts.py)，以及[构建静态页面与 Skill 索引](build_site.py)。原有图表的说明见 [guide.py](guide.py)。

<details>
<summary>本地查看与重新生成</summary>

直接用浏览器打开 `index.html` 即可查看。也可以在项目目录运行 `python -m http.server 8000`，再访问 [localhost:8000](http://localhost:8000/)。

修改图表或说明后，可以运行以下命令重新生成网站。只修改说明或公式时，运行最后一条即可。若要指定制图字体，可给制图命令加上 `--font` 和中文字体文件路径。

```sh
python -m pip install -r requirements.txt
python scripts/generate_charts.py
python build_site.py
```

</details>

## 图表设计参考

Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026). *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents*. [arXiv:2609.00065](https://doi.org/10.48550/arXiv.2609.00065)
