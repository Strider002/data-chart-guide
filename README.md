# 数据分析方法与图表指南

按图表名称浏览例图，了解它能看出什么、常搭配哪些方法，以及如何读图。首版包含 9 张图，覆盖统计分布、回归诊断、预测评估、降维和空间矢量。

## 本地查看

浏览器打开 `index.html` 即可。也可在项目目录运行 `python -m http.server 8000`，然后访问 `http://localhost:8000/`。网站使用原生 HTML、CSS 和 JavaScript，可直接由 GitHub Pages 从仓库根目录提供。

## 更新图表

目录和说明在 `catalog.js`。示例均使用模拟数据，图像和对应 CSV 分别放在 `assets/charts/` 和 `assets/data/`。固定随机种子、数据生成和分析步骤见 `scripts/generate_charts.py`。

如需重生成图表，先安装 `matplotlib>=3.10`、`numpy`、`scipy`，再运行 `python scripts/generate_charts.py`。如需指定中文字体，使用 `--font` 参数传入字体文件路径。

## 图表设计参考

Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026). *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents*. [arXiv:2609.00065](https://doi.org/10.48550/arXiv.2609.00065)
