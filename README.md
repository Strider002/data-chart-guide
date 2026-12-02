# 数据分析方法与图表指南

在首页直接浏览 [25 种图表](https://strider002.github.io/data-chart-guide/)。每个详情页包含例图、解读、使用条件、模型说明、公式及符号解释。所有例图使用模拟数据，页面提供例图与 CSV 下载。

## 本地查看

浏览器打开 `index.html` 即可。也可在项目目录运行 `python -m http.server 8000`，然后打开本机 8000 端口。提交到仓库中的网页由 Python 预先生成，可直接部署到 GitHub Pages。

## 更新图表

目录、模型说明和公式放在 `guide.py`。`build_site.py` 将内容生成首页和各图表详情页，并把 LaTeX 公式转成浏览器原生 MathML。使用 Matplotlib 生成科研配色的例图，图像和对应示例数据分别放在 `assets/charts/` 和 `assets/data/`。

修改内容或例图后，运行下面的命令并提交更新后的网页和资源。只修改文字或公式时，可以跳过图表生成。图表脚本会尝试使用已安装的中文字体，也可通过 `--font` 传入字体文件路径。

```sh
python -m pip install -r requirements.txt
python scripts/generate_charts.py
python build_site.py
```

## 图表设计参考

Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026). *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents*. [arXiv:2609.00065](https://doi.org/10.48550/arXiv.2609.00065)
