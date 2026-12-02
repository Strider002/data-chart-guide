"""Build the static home page and chart pages from the Python catalogue."""

from html import escape
from pathlib import Path

from latex2mathml.converter import convert

from catalog import CHARTS, GROUPS, VERSION
from build_skill_catalog import write_skill_catalog


ROOT = Path(__file__).resolve().parent
SITE_NAME = "数据分析方法与图表指南"
REPOSITORY = "https://github.com/Strider002/data-chart-guide"
EXAMPLES = {chart.slug: chart for chart in CHARTS}


def chart_href(prefix, chart):
    return f"{prefix}charts/{chart.slug}.html"


def search_text(chart):
    return escape(f"{chart.name} {chart.english} {chart.model} {chart.question} {chart.slug}", quote=True)


def chart_attrs(chart):
    dimension = "3d" if chart.is_3d else "2d"
    return f'data-search="{search_text(chart)}" data-stars="{chart.difficulty:g}" data-dimension="{dimension}"'


def rating(chart):
    amount = f"{chart.difficulty:g}"
    return (
        f'<span class="rating" role="img" aria-label="难度 {amount} 星，满分 5 星">'
        f'<span class="stars" aria-hidden="true"><span>★★★★★</span>'
        f'<span class="stars-filled" style="width:{chart.difficulty * 20:g}%">★★★★★</span></span>'
        f'<span class="rating-number" aria-hidden="true">{amount}</span></span>'
    )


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
                f'<li><a class="nav-link" {chart_attrs(chart)} '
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
      <a class="version-link" href="{REPOSITORY}/releases/tag/v{VERSION}">v{VERSION}</a>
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
            <a class="chart-tile" id="entry-{chart.slug}" {chart_attrs(chart)}
               href="{chart_href('', chart)}">
              <span class="tile-visual">
                <img src="assets/charts/{chart.slug}.png" alt="" loading="lazy" width="1120" height="716">
              </span>
              <span class="tile-name">{escape(chart.name)}</span>
              <span class="tile-meta">{rating(chart)}{('<span class="dimension">三维</span>' if chart.is_3d else '')}</span>
              <span class="tile-question">{escape(chart.question)}</span>
            </a>""")
        sections.append(f"""
        <section class="chart-group" id="{group.slug}" aria-labelledby="heading-{group.slug}">
          <header class="group-heading">
            <h2 id="heading-{group.slug}">{escape(group.name)} <small>{len(group.charts)} 张</small></h2>
            <p>{escape(group.description)}</p>
          </header>
          <div class="chart-grid">{"".join(cards)}
          </div>
        </section>""")

    paths = []
    for name, choices in (
        ("数据刚到手", (("histogram", "直方图"), ("missing-matrix", "缺失矩阵"))),
        ("比较两组数据", (("paired-lines", "配对变化"), ("effect-size", "均值差区间"))),
        ("验证模型", (("actual-predicted", "实际值对比"), ("calibration", "概率校准"))),
        ("读懂三维结构", (("scatter-3d", "三维散点"), ("response-surface", "响应曲面"))),
    ):
        links = "".join(f'<a href="{chart_href("", EXAMPLES[slug])}">{label}</a>' for slug, label in choices)
        paths.append(f'<div class="route-card"><h3>{name}</h3>{links}</div>')
    limits = "".join(f'<option value="{half / 2:g}">{half / 2:g} 星以内</option>' for half in range(2, 10))

    return page(
        SITE_NAME,
        f"浏览 {len(CHARTS)} 种统计、回归、预测与优化图表，查看配套模型、公式和模拟数据。",
        f"""
      <section class="home-hero" aria-labelledby="home-title">
        <div class="hero-text">
          <h1 id="home-title"><span>数据分析方法</span><span>与图表指南</span></h1>
          <p>先按研究问题找图，再按难度挑方法。{len(CHARTS)} 种图表均有例图、模型与绘制步骤。</p>
          <nav class="group-nav" aria-label="按类别浏览">{categories}</nav>
        </div>
        <a href="charts/response-surface.html" class="hero-figure" aria-label="查看三维响应曲面">
          <img src="assets/charts/response-surface.png" alt="" width="1120" height="716" fetchpriority="high">
          <span>三维响应曲面 <small>{sum(chart.is_3d for chart in CHARTS)} 种三维图表</small></span>
        </a>
      </section>
      <section class="reading-paths" aria-labelledby="paths-title">
        <div class="paths-heading"><h2 id="paths-title">按问题起步</h2>
          <a href="{REPOSITORY}/tree/v{VERSION}/skills/research-chart-guide">查看选图 Skill</a></div>
        <div class="path-grid">{"".join(paths)}</div>
      </section>
      <details class="rating-help">
        <summary>星级如何评</summary>
        <p>星级表示读图与实现难度，满分 5 星，可用半星。1–2 星通常用直接汇总，2.5–3.5 星涉及额外的统计估计、模型或验证，4–5 星需要多维变换、复杂模型或更多诊断。星级不代表图表质量。</p>
      </details>
      <section class="catalog-tools" aria-label="按难度和维度筛选图表" id="catalog-tools" hidden>
        <div class="filter-control"><label for="home-search">查找图表</label>
          <input id="home-search" type="search" placeholder="图名、模型或研究问题" autocomplete="off"></div>
        <div class="filter-control"><label for="filter-stars">难度上限</label>
          <select id="filter-stars">
            <option value="5">不限</option>{limits}
          </select></div>
        <div class="filter-control"><label for="filter-dimension">图形维度</label>
          <select id="filter-dimension"><option value="">全部</option>
            <option value="2d">二维</option><option value="3d">三维</option></select></div>
        <button type="button" id="clear-filters" hidden>清除筛选</button>
        <span class="filter-count" id="filter-count" role="status">{len(CHARTS)} 张</span>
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
    method_explanation = f"            <p>{escape(chart.method)}</p>\n" if chart.method != chart.recipe else ""
    link_to_image = f"../assets/charts/{chart.slug}.png"
    camera = ""
    extra_views = ""
    if chart.is_3d:
        camera = f"""
            <div class="camera" aria-label="示例视角" role="group" hidden>
              <button type="button" aria-pressed="true" data-image="{link_to_image}">默认</button>
              <button type="button" aria-pressed="false" data-image="../assets/views/{chart.slug}-reverse.png">侧视</button>
              <button type="button" aria-pressed="false" data-image="../assets/views/{chart.slug}-top.png">俯视</button>
            </div>"""
        extra_views = f"""
              <a href="../assets/views/{chart.slug}-reverse.png" download>下载侧视图</a>
              <a href="../assets/views/{chart.slug}-top.png" download>下载俯视图</a>"""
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
          <div class="detail-meta"><span>绘制难度</span>{rating(chart)}
            {('<span class="dimension">三维 · 三个视角</span>' if chart.is_3d else '')}</div>
          <p class="question">{escape(chart.question)}</p>
        </header>
        <div class="detail-grid">
          <figure class="example">
            <div class="example-heading">
              <h2>{escape(chart.example)}</h2><span>模拟数据</span>
            </div>
{camera.rstrip()}
            <img id="example-image" src="{link_to_image}" width="1120" height="716"
                 alt="{escape(chart.example, quote=True)}" aria-describedby="example-caption example-reading">
            <figcaption id="example-caption">{escape(chart.caption)}</figcaption>
            <div class="downloads">
              <a href="{link_to_image}" download>下载例图</a>{extra_views}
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
            <section>
              <h2>怎么画</h2>
              <p>{escape(chart.recipe)}</p>
            </section>
            <a class="method-link" href="#method">查看模型与公式</a>
          </div>
        </div>
        <section class="method" id="method" aria-labelledby="method-title">
          <div class="method-description">
            <h2 id="method-title">模型与公式</h2>
            <h3>{escape(chart.model)}</h3>
{method_explanation}            <a class="source" href="{escape(ref_url, quote=True)}">{escape(ref_label)}</a>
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
    if len(ids) != len(CHARTS) or len(CHARTS) != 100:
        raise ValueError("Version 1.0 requires 100 distinct chart slugs.")
    for chart in CHARTS:
        if not chart.recipe or not 1 <= chart.difficulty <= 5 or chart.difficulty * 2 % 1:
            raise ValueError(f"Incomplete drawing instructions or difficulty for {chart.slug}")
    for folder, suffix in (("charts", "png"), ("data", "csv")):
        available = {path.stem for path in (ROOT / "assets" / folder).glob(f"*.{suffix}")}
        if ids != available:
            raise ValueError(f"{folder}: missing {ids - available}, unexpected {available - ids}")
    expected_views = {f"{chart.slug}-{view}" for chart in CHARTS if chart.is_3d for view in ("reverse", "top")}
    available_views = {path.stem for path in (ROOT / "assets" / "views").glob("*.png")}
    if expected_views != available_views:
        raise ValueError(f"Missing views: {expected_views - available_views}; unexpected: {available_views - expected_views}")

    outputs = {ROOT / "index.html": home()}
    for group in GROUPS:
        for chart in group.charts:
            outputs[ROOT / "charts" / f"{chart.slug}.html"] = detail(group, chart, CHARTS.index(chart))
    (ROOT / "charts").mkdir(exist_ok=True)
    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8", newline="\n")
    write_skill_catalog()
    print(f"Built 1 index and {len(CHARTS)} chart pages.")


if __name__ == "__main__":
    main()
