"""Build the static home page and chart pages from the Python catalogue."""

from html import escape
from pathlib import Path

from latex2mathml.converter import convert
from PIL import Image

from catalog import CHARTS, GROUPS, VERSION
from build_skill_catalog import write_skill_catalog
from selection import ROUTES


ROOT = Path(__file__).resolve().parent
SITE_NAME = "数据分析方法与图表指南"
REPOSITORY = "https://github.com/Strider002/data-chart-guide"
RELEASE = f"{REPOSITORY}/releases/tag/v{VERSION}"
SKILL_DOWNLOAD = f"{REPOSITORY}/releases/download/v{VERSION}/research-chart-guide-v{VERSION}.zip"
EXAMPLES = {chart.slug: chart for chart in CHARTS}


def chart_href(prefix, chart):
    return f"{prefix}charts/{chart.slug}.html"


def search_text(chart):
    return escape(f"{chart.name} {chart.english} {chart.model} {chart.question} {chart.slug}", quote=True)


def chart_attrs(chart):
    dimension = "3d" if chart.is_3d else "2d"
    return (f'data-search="{search_text(chart)}" data-stars="{chart.difficulty:g}" '
            f'data-clarity="{chart.clarity:g}" data-dimension="{dimension}"')


def star_rating(score, label, kind):
    amount = f"{score:g}"
    return (
        f'<span class="rating {kind}" role="img" aria-label="{label} {amount} 星，满分 5 星">'
        f'<span class="rating-label" aria-hidden="true">{label}</span>'
        f'<span class="stars" aria-hidden="true"><span>★★★★★</span>'
        f'<span class="stars-filled" style="width:{score * 20:g}%">★★★★★</span></span>'
        f'<span class="rating-number" aria-hidden="true">{amount}</span></span>'
    )


def ratings(chart):
    return star_rating(chart.difficulty, "难度", "difficulty") + star_rating(chart.clarity, "直观性", "clarity")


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


def page(title, description, content, *, prefix="", active=None, body_class="home"):
    current = ' aria-current="page"'
    overview_current = current if body_class == "home" else ""
    guide_current = current if body_class == "choose" else ""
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
      <a class="version-link" href="{RELEASE}">v{VERSION}</a>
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
        <div class="nav-entrypoints">
          <a href="{prefix}index.html" class="overview-link"{overview_current}>图表首页</a>
          <a href="{prefix}choose.html" class="overview-link"{guide_current}>什么时候用哪些图</a>
          <a class="overview-link skill-nav" href="{SKILL_DOWNLOAD}">下载选图 Skill</a>
        </div>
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
                <img src="assets/thumbs/{chart.slug}.webp" alt="" loading="lazy" decoding="async" width="560" height="358">
              </span>
              <span class="tile-name">{escape(chart.name)}</span>
              <span class="tile-meta">{ratings(chart)}{('<span class="dimension">三维</span>' if chart.is_3d else '')}</span>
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

    limits = "".join(f'<option value="{half / 2:g}">{half / 2:g} 星以内</option>' for half in range(2, 10))
    minimums = "".join(f'<option value="{half / 2:g}">至少 {half / 2:g} 星</option>' for half in range(4, 11))

    return page(
        SITE_NAME,
        f"浏览 {len(CHARTS)} 种统计、回归、预测与优化图表，查看配套模型、公式和模拟数据。",
        f"""
      <section class="home-hero" aria-labelledby="home-title">
        <div class="hero-text">
          <h1 id="home-title"><span>数据分析方法</span><span>与图表指南</span></h1>
          <p>从研究问题出发，查找 {len(CHARTS)} 种科研图表。每张图均配有可运行的 Python、数据和公式。</p>
          <div class="hero-actions">
            <a class="primary-link" href="choose.html">什么时候用哪些图</a>
            <a class="plain-link" href="{SKILL_DOWNLOAD}">下载 Skill ZIP</a>
          </div>
        </div>
        <a href="charts/orthogonal-slices.html" class="hero-figure" aria-label="查看三维正交切片图">
          <img src="assets/thumbs/orthogonal-slices.webp" alt="" width="560" height="358" fetchpriority="high">
          <span>三维正交切片 <small>{sum(chart.is_3d for chart in CHARTS)} 种三维图表</small></span>
        </a>
      </section>
      <section class="browse" aria-labelledby="browse-title">
        <h2 id="browse-title">按任务浏览</h2>
        <nav class="group-nav" aria-label="按类别浏览">{categories}</nav>
      </section>
      <details class="rating-help">
        <summary>两种星级怎么读</summary>
        <p><strong>难度</strong>衡量计算、绘制与解释所需的统计前提。<strong>直观性</strong>衡量本页例图能多直接地回答标题中的问题。两项均为五星制，可用半星。</p>
      </details>
      <section class="catalog-tools" aria-label="筛选图表" id="catalog-tools" hidden>
        <div class="filter-control"><label for="home-search">查找图表</label>
          <input id="home-search" type="search" placeholder="图名、模型或研究问题" autocomplete="off"></div>
        <div class="filter-control"><label for="filter-stars">难度上限</label>
          <select id="filter-stars">
            <option value="5">不限</option>{limits}
          </select></div>
        <div class="filter-control"><label for="filter-dimension">图形维度</label>
          <select id="filter-dimension"><option value="">全部</option>
            <option value="2d">二维</option><option value="3d">三维</option></select></div>
        <div class="filter-control"><label for="filter-clarity">直观性</label>
          <select id="filter-clarity"><option value="0">不限</option>{minimums}</select></div>
        <button type="button" id="clear-filters" hidden>清除筛选</button>
        <span class="filter-count" id="filter-count" role="status">{len(CHARTS)} 张</span>
      </section>
      <p class="empty home-empty" id="empty-results" hidden>没有找到匹配的图表。试试「回归」「PCA」或其他图名。</p>
      <div class="gallery">{"".join(sections)}
      </div>""",
    )


def choose():
    sections = []
    for group in GROUPS:
        cards = []
        for route in ROUTES[group.slug]:
            links = "".join(
                f'<li><a href="{chart_href("", EXAMPLES[slug])}">{escape(EXAMPLES[slug].name)}</a></li>'
                for slug in route.charts
            )
            cards.append(f"""
            <article class="decision-card">
              <h3>{escape(route.question)}</h3>
              <p>{escape(route.starting_point)}</p>
              <ul>{links}</ul>
              <p class="decision-check">{escape(route.checks)}</p>
            </article>""")
        sections.append(f"""
        <section class="decision-list" id="choose-{group.slug}">
          <h2>{escape(group.name)}</h2>
          <div class="decision-grid">{"".join(cards)}
          </div>
        </section>""")
    navigation = "".join(
        f'<a href="#choose-{group.slug}">{escape(group.name)}</a>' for group in GROUPS
    )
    return page(
        f"什么时候用哪些图 · {SITE_NAME}",
        "按研究问题选图，检查数据结构、模型假设和图表口径。",
        f"""
      <header class="choose-intro">
        <h1>什么时候用哪些图</h1>
        <p>先明确要比较的量、观测单位和数据结构，再找能直接回答问题的图。图表链接可查看画法、公式、配套 Python 和数据。</p>
        <div class="hero-actions">
          <a class="primary-link" href="{SKILL_DOWNLOAD}">下载选图 Skill ZIP</a>
          <a class="plain-link" href="#install">安装说明</a>
        </div>
      </header>
      <nav class="group-nav" aria-label="研究问题目录">{navigation}</nav>
{"".join(sections)}
      <section class="skill-install" id="install">
        <h2>安装选图 Skill</h2>
        <ol>
          <li><a href="{SKILL_DOWNLOAD}">下载并解压 ZIP</a>。</li>
          <li>将解压出的 <code>research-chart-guide</code> 文件夹放到 <code>~/.agents/skills/</code>。Windows 可在资源管理器输入 <code>%USERPROFILE%\\.agents\\skills</code>。仅在当前项目使用时，可放入项目的 <code>.agents/skills/</code>。</li>
          <li>确认 <code>SKILL.md</code> 位于 <code>research-chart-guide</code> 文件夹内。已有旧版时，在原安装位置更新，避免出现两个同名条目。</li>
          <li>在新的 Codex 对话中输入 <code>$research-chart-guide</code>，再描述研究问题、数据结构、模型和读者需要看到的结果。</li>
        </ol>
        <p><a href="{REPOSITORY}/tree/v{VERSION}/skills/research-chart-guide">查看 Skill 源码</a></p>
      </section>""",
        body_class="choose",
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
    link_to_code = f"../assets/python/{chart.slug}.py"
    link_to_data = f"../assets/data/{chart.slug}.csv"
    code_file = ROOT / "assets" / "python" / f"{chart.slug}.py"
    code_preview = escape(code_file.read_text(encoding="utf-8").rstrip())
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
          <div class="detail-meta">{ratings(chart)}{('<span class="dimension">三维 · 三个视角</span>' if chart.is_3d else '')}</div>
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
              <a href="{link_to_code}" download>下载 Python</a>
              <a href="{link_to_data}" download>下载数据 CSV</a>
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
        <details class="source-preview">
          <summary>查看绘图 Python 代码</summary>
          <p>脚本内含固定种子的模拟和绘制步骤，运行后可重建本图。CSV 保存这张图的模拟观测或绘图统计量。</p>
          <div class="source-links">
            <a href="{link_to_code}" download>下载 Python</a>
            <a href="{link_to_data}" download>下载数据 CSV</a>
          </div>
          <pre tabindex="0"><code>{code_preview}</code></pre>
        </details>
        <nav class="pagination" aria-label="相邻图表">{back}{next_link}</nav>
      </article>""",
        prefix="../",
        active=chart.slug,
        body_class="detail",
    )


def main():
    ids = {chart.slug for chart in CHARTS}
    if len(ids) != len(CHARTS) or len(CHARTS) != 176:
        raise ValueError("Expected 176 distinct chart slugs.")
    for chart in CHARTS:
        scores = (chart.difficulty, chart.clarity)
        if not chart.recipe or any(not 1 <= score <= 5 or score * 2 % 1 for score in scores):
            raise ValueError(f"Incomplete drawing instructions or ratings for {chart.slug}")
    for folder, suffix in (("charts", "png"), ("data", "csv"), ("python", "py")):
        available = {path.stem for path in (ROOT / "assets" / folder).glob(f"*.{suffix}")}
        if ids != available:
            raise ValueError(f"{folder}: missing {ids - available}, unexpected {available - ids}")
    expected_views = {f"{chart.slug}-{view}" for chart in CHARTS if chart.is_3d for view in ("reverse", "top")}
    available_views = {path.stem for path in (ROOT / "assets" / "views").glob("*.png")}
    if expected_views != available_views:
        raise ValueError(f"Missing views: {expected_views - available_views}; unexpected: {available_views - expected_views}")

    thumbs = ROOT / "assets" / "thumbs"
    thumbs.mkdir(exist_ok=True)
    for chart in CHARTS:
        image_path = ROOT / "assets" / "charts" / f"{chart.slug}.png"
        thumb_path = thumbs / f"{chart.slug}.webp"
        if not thumb_path.exists() or thumb_path.stat().st_mtime_ns < image_path.stat().st_mtime_ns:
            with Image.open(image_path) as image:
                image.thumbnail((560, 358), Image.Resampling.LANCZOS)
                image.save(thumb_path, quality=88, method=5)

    outputs = {ROOT / "index.html": home(), ROOT / "choose.html": choose()}
    positions = {chart.slug: index for index, chart in enumerate(CHARTS)}
    for group in GROUPS:
        for chart in group.charts:
            outputs[ROOT / "charts" / f"{chart.slug}.html"] = detail(group, chart, positions[chart.slug])
    (ROOT / "charts").mkdir(exist_ok=True)
    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8", newline="\n")
    write_skill_catalog()
    print(f"Built the index, selection guide, and {len(CHARTS)} chart pages.")


if __name__ == "__main__":
    main()
