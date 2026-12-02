"""Keep the skill's offline chart sheets in sync with the website."""

from pathlib import Path

from catalog import GROUPS, VERSION


ROOT = Path(__file__).resolve().parent
SKILL = ROOT / "skills" / "research-chart-guide"


def write_skill_catalog():
    references = SKILL / "references"
    references.mkdir(parents=True, exist_ok=True)
    for group in GROUPS:
        lines = [f"# {group.name}", "", f"图表目录 v{VERSION}。{group.description}", ""]
        for chart in group.charts:
            lines.extend([
                f"## {chart.name}",
                "",
                f"- **问题**　{chart.question}",
                f"- **何时用**　{chart.when}",
                f"- **画法**　{chart.recipe}",
                f"- **例图口径**　{chart.caption}",
                f"- **模型**　{chart.model}，绘制难度 {chart.difficulty:g}/5。",
                "",
                f"[例图和公式](https://strider002.github.io/data-chart-guide/charts/{chart.slug}.html)",
                "",
            ])
        (references / f"{group.slug}.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
