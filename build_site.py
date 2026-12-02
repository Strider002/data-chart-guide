"""Build the static home page and chart pages from the Python catalogue."""

from html import escape
from pathlib import Path

from latex2mathml.converter import convert

from guide import GROUPS


ROOT = Path(__file__).resolve().parent
SITE_NAME = "数据分析方法与图表指南"
REPOSITORY = "https://github.com/Strider002/data-chart-guide"
CHARTS = [chart for group in GROUPS for chart in group.charts]


def chart_href(prefix, chart):
    return f"{prefix}charts/{chart.slug}.html"


def search_text(chart):
    return escape(f"{chart.name} {chart.english} {chart.model}", quote=True)


def directory(prefix, active):
    sections = []
    for group in GROUPS:
        links = []
        group_open = ""
        for chart in group.charts:
            current = ' aria-current="page"' if active == chart.slug else ""
            if current:
                group_open = " open"
            links.append(
                f'<li><a class="nav-link" data-search="{search_text(chart)}" '
                f'href="{chart_href(prefix, chart)}"{current}>{escape(chart.name)}</a></li>'
            )
        sections.append(
            f'<details class="nav-group"{group_open}><summary>{escape(group.name)}</summary>'
            f'<ul>{"".join(links)}</ul></details>'
        )
    return "".join(sections)


def page(title, description, content, *, prefix="", active=None):
    body_class = "home" if active is None else "detail"
    overview_current = ' aria-current="page"' if active is None else ""
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(description, quote=True)}">
  <meta name="theme-color" content="#ffffff">
  <title>{escape(title)}</title>
  <link rel="stylesheet" href="{prefix}styles.css">
  <script defer src="{prefix}app.js"></script>
</head>
<body class="{body_class}">
  <a class="skip-link" href="#main">跳到主要内容</a>
  <header class="site-header">
    <a class="brand" href="{prefix}index.html">
      <span class="brand-mark" aria-hidden="true"><i></i><i></i><i></i></span>
      <span>{SITE_NAME}</span>
    </a>
    <div class="header-actions">
      <a class="repository" href="{REPOSITORY}">GitHub 源码</a>
      <button type="button" class="menu-toggle" aria-controls="sidebar" aria-expanded="false">图表目录</button>
    </div>
  </header>
  <div class="workspace">
    <aside class="sidebar" id="sidebar" aria-labelledby="directory-title">
      <div class="sidebar-heading">
        <h2 id="directory-title">图表目录</h2>
        <span class="chart-count" id="chart-count" role="status">{len(CHARTS)} 张</span>
      </div>
      <div class="search" hidden>
        <label class="visually-hidden" for="chart-search">搜索图表或方法</label>
        <input id="chart-search" type="search" placeholder="搜索图表或方法" autocomplete="off">
      </div>
      <nav aria-label="图表目录">
        <a href="{prefix}index.html" class="overview-link"{overview_current}>全部图表</a>
        {directory(prefix, active)}
      </nav>
      <p class="empty" id="empty-directory" hidden>没有找到匹配的图表。</p>
    </aside>
    <main class="main" id="main" tabindex="-1">
{content.rstrip()}
    </main>
  </div>
</body>
</html>
"""


def home():
    categories = "".join(f'<a href="#{group.slug}">{escape(group.name)}</a>' for group in GROUPS)
    sections = []
    for group in GROUPS:
        cards = []
        for chart in group.charts:
            cards.append(f"""
            <a class="chart-tile" id="entry-{chart.slug}" data-search="{search_text(chart)}"
               href="{chart_href('', chart)}">
              <span class="tile-visual">
                <img src="assets/charts/{chart.slug}.png" alt="" loading="lazy" width="1120" height="716">
              </span>
              <span class="tile-name">{escape(chart.name)}</span>
              <span class="tile-question">{escape(chart.question)}</span>
            </a>""")
        sections.append(f"""
        <section class="chart-group" id="{group.slug}" aria-labelledby="heading-{group.slug}">
          <header class="group-heading">
            <h2 id="heading-{group.slug}">{escape(group.name)}</h2>
            <p>{escape(group.description)}</p>
          </header>
          <div class="chart-grid">{"".join(cards)}
          </div>
        </section>""")

    return page(
        SITE_NAME,
        f"浏览 {len(CHARTS)} 种统计、回归、预测与优化图表，查看配套模型、公式和模拟数据。",
        f"""
      <section class="home-hero" aria-labelledby="home-title">
        <div class="hero-text">
          <h1 id="home-title"><span>数据分析方法</span><span>与图表指南</span></h1>
          <p>{len(CHARTS)} 种图表按入门到进阶排列。每张图都有例图、模型与公式。</p>
          <nav class="group-nav" aria-label="按类别浏览">{categories}</nav>
        </div>
        <a href="charts/histogram.html" class="hero-figure" aria-label="查看平面直方图">
          <img src="assets/charts/histogram.png" alt="" width="1120" height="716" fetchpriority="high">
          <span>平面直方图 <small>单变量分布</small></span>
        </a>
      </section>
      <p class="empty home-empty" id="empty-results" hidden>没有找到匹配的图表。试试「回归」「PCA」或其他图名。</p>
      <div class="gallery">{"".join(sections)}
      </div>""",
    )


def adjacent_chart(chart, caption, position):
    if chart is None:
        return ""
    return (f'<a class="{position}" href="{chart.slug}.html"><small>{caption}</small>'
            f'<span>{escape(chart.name)}</span></a>')


def detail(group, chart, position):
    before = CHARTS[position - 1] if position else None
    after = CHARTS[position + 1] if position < len(CHARTS) - 1 else None
    back = adjacent_chart(before, "上一张图", "previous")
    next_link = adjacent_chart(after, "下一张图", "next")
    math = convert(chart.formula, display="block")
    ref_label, ref_url = chart.reference
    return page(
        f"{chart.name} · {SITE_NAME}",
        chart.question,
        f"""
      <article class="chart-detail" aria-labelledby="chart-title">
        <nav class="breadcrumb" aria-label="当前位置">
          <a href="../index.html">全部图表</a>
          <span aria-hidden="true">/</span>
          <a href="../index.html#{group.slug}">{escape(group.name)}</a>
        </nav>
        <header class="detail-heading">
          <p class="english" lang="en">{escape(chart.english)}</p>
          <h1 id="chart-title">{escape(chart.name)}</h1>
          <p class="question">{escape(chart.question)}</p>
        </header>
        <div class="detail-grid">
          <figure class="example">
            <div class="example-heading">
              <h2>{escape(chart.example)}</h2><span>模拟数据</span>
            </div>
            <img src="../assets/charts/{chart.slug}.png" width="1120" height="716"
                 alt="{escape(chart.example, quote=True)}" aria-describedby="example-caption example-reading">
            <figcaption id="example-caption">{escape(chart.caption)}</figcaption>
            <div class="downloads">
              <a href="../assets/charts/{chart.slug}.png" download>下载例图</a>
              <a href="../assets/data/{chart.slug}.csv" download>下载数据 CSV</a>
            </div>
          </figure>
          <div class="reading">
            <section>
              <h2>例图怎么读</h2>
              <p id="example-reading">{escape(chart.read)}</p>
            </section>
            <section>
              <h2>什么时候用</h2>
              <p>{escape(chart.when)}</p>
            </section>
            <a class="method-link" href="#method">查看模型与公式</a>
          </div>
        </div>
        <section class="method" id="method" aria-labelledby="method-title">
          <div class="method-description">
            <h2 id="method-title">模型与公式</h2>
            <h3>{escape(chart.model)}</h3>
            <p>{escape(chart.method)}</p>
            <a class="source" href="{escape(ref_url, quote=True)}">{escape(ref_label)}</a>
          </div>
          <div class="equation-card">
            <div class="equation" role="region" aria-label="核心公式" tabindex="0">{math}</div>
            <p>{escape(chart.symbols)}</p>
          </div>
        </section>
        <nav class="pagination" aria-label="相邻图表">{back}{next_link}</nav>
      </article>""",
        prefix="../",
        active=chart.slug,
    )


def main():
    ids = {chart.slug for chart in CHARTS}
    if len(ids) != len(CHARTS):
        raise ValueError("Chart slugs must be unique.")
    for folder, suffix in (("charts", "png"), ("data", "csv")):
        available = {path.stem for path in (ROOT / "assets" / folder).glob(f"*.{suffix}")}
        if ids != available:
            raise ValueError(f"{folder}: missing {ids - available}, unexpected {available - ids}")

    outputs = {ROOT / "index.html": home()}
    for group in GROUPS:
        for chart in group.charts:
            outputs[ROOT / "charts" / f"{chart.slug}.html"] = detail(group, chart, CHARTS.index(chart))
    (ROOT / "charts").mkdir(exist_ok=True)
    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8", newline="\n")
    print(f"Built 1 index and {len(CHARTS)} chart pages.")


if __name__ == "__main__":
    main()
