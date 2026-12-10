# 数据分析方法与图表指南

**v1.2.0 · 176 种图表 · 17 种三维图**

面向科研数据分析、统计建模与结果汇报。可以按研究问题查找合适的图，也可以用图名、模型名、难度、直观性和维度筛选。每张图配有读图说明、适用条件、绘制步骤、模型与公式。

## 🔗 在线入口

**[浏览图表目录](https://strider002.github.io/data-chart-guide/)** · **[什么时候用哪些图](https://strider002.github.io/data-chart-guide/choose.html)** · **[下载选图 Skill](https://github.com/Strider002/data-chart-guide/releases/download/v1.2.0/research-chart-guide-v1.2.0.zip)** · [版本发布页](https://github.com/Strider002/data-chart-guide/releases/tag/v1.2.0)

## 🧭 如何使用

左侧目录可按一级分类展开，每类按难度由低到高排列。首页集中显示所有图表入口。点击图表可下载 PNG、Python 和 CSV，三维图还可切换默认、侧视和俯视。

| 星级 | 含义 |
| --- | --- |
| 难度 | 计算、绘制和正确解释所需的统计前提与操作复杂度。 |
| 直观性 | 这张图回答标题中研究问题的直接程度。 |

两项均为五星制。例图使用模拟数据。每个 Python 文件可独立运行并重建对应图表，CSV 保存相应模拟观测或用于制图的统计量。

## 📦 安装选图 Skill

1. [下载 v1.2.0 ZIP](https://github.com/Strider002/data-chart-guide/releases/download/v1.2.0/research-chart-guide-v1.2.0.zip) 并解压。
2. 将完整的 `research-chart-guide` 文件夹放入 `~/.agents/skills/`。在 Windows 上可通过资源管理器打开 `%USERPROFILE%\.agents\skills`。仅在当前项目使用时，可放入项目的 `.agents/skills/`。
3. 确认 `SKILL.md` 位于 `research-chart-guide` 文件夹内。已有旧版时，在原安装位置更新，避免出现两个同名条目。
4. 在新的 Codex 对话中输入 `$research-chart-guide` 并描述研究问题。

Skill 随附按研究问题组织的选图指南和 10 份分类分册。v1.2.0 新增制图与验收指南，涵盖数据核对、组合图设计和按成品尺寸检查。配对比较、概率校准和响应曲面模板也已更新。[查看 Skill 源码](skills/research-chart-guide/SKILL.md)

## 🐍 本地查看与维护

可直接打开 `index.html` 浏览。Python 负责维护目录、生成图表与下载素材、构建页面和 Skill 分册，网站通过 GitHub Pages 提供访问。

<details>
<summary>重新构建</summary>

在项目目录执行以下命令。修改图表说明或公式时，可直接运行最后一条命令。生成图表时，`--font` 可指定中文字体文件。

```sh
python -m pip install -r requirements.txt
python scripts/generate_charts.py
python build_site.py
```

</details>

## 参考

各条目的方法来源列在对应页面的「模型与公式」中。图表设计另参考 [Scientific Agent Skills](https://doi.org/10.48550/arXiv.2609.00065)。
