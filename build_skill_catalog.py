"""Keep the skill's offline chart sheets in sync with the website."""

from pathlib import Path

from catalog import CHARTS, GROUPS, VERSION
from selection import ROUTES


ROOT = Path(__file__).resolve().parent
SKILL = ROOT / "skills" / "research-chart-guide"
SITE = "https://strider002.github.io/data-chart-guide"


def write_skill_catalog():
    references = SKILL / "references"
    references.mkdir(parents=True, exist_ok=True)
    known_charts = {chart.slug: chart for chart in CHARTS}
    selection = [
        "# 什么时候用哪些图",
        "",
        "从目标量和数据结构找到对应的问题。用候选图中的主图回答问题，用补图检查关键假设或交代不确定性。",
        "",
    ]
    for group in GROUPS:
        selection.extend([f"## {group.name}", ""])
        for route in ROUTES[group.slug]:
            links = " · ".join(
                f"[{known_charts[slug].name}]({SITE}/charts/{slug}.html)" for slug in route.charts
            )
            selection.extend([
                f"### {route.question}", "",
                route.starting_point, "",
                f"候选图表　{links}", "",
                f"检查事项　{route.checks}", "",
            ])
        lines = [f"# {group.name}", "", f"图表目录 v{VERSION}。{group.description}", ""]
        for chart in group.charts:
            lines.extend([
                f"## {chart.name}",
                "",
                f"- **问题**　{chart.question}",
                f"- **何时用**　{chart.when}",
                f"- **画法**　{chart.recipe}",
                f"- **例图口径**　{chart.caption}",
                f"- **模型**　{chart.model}",
                f"- **评分**　难度 {chart.difficulty:g}/5，直观性 {chart.clarity:g}/5。",
                "",
                f"[例图和公式]({SITE}/charts/{chart.slug}.html) · "
                f"[Python]({SITE}/assets/python/{chart.slug}.py) · [CSV]({SITE}/assets/data/{chart.slug}.csv)",
                "",
            ])
        (references / f"{group.slug}.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (references / "selection.md").write_text("\n".join(selection), encoding="utf-8", newline="\n")
