"""Build a static HTML reading site for the supply-chain ontology notes."""

from __future__ import annotations

import html
import os
import re
import shutil
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import markdown


ROOT = Path(__file__).resolve().parents[1]
NOTES = ROOT / "notes"
OUT = ROOT / "notes-html"
TITLE = "怎样构建本体：供应链笔记"
AUTHORS = "袁梦伟、马金龙 · 广州启明致远"

NAV = [
    ("开篇", [("目录", "目录.html"), ("怎么用这些笔记", "00-怎么用这些笔记.html")]),
    (
        "第一组　先决定建什么",
        [
            ("1　这个月销量多少", "01-这个月销量多少.html"),
            ("2　先写下必须能回答的问题", "02-先写下必须能回答的问题.html"),
            ("3　什么时候值得建本体", "03-什么时候值得建本体.html"),
        ],
    ),
    (
        "第二组　找出领域里的东西",
        [
            ("4　业务对象", "04-业务对象.html"),
            ("5　业务过程", "05-业务过程.html"),
            ("6　度量不能合成一个销量", "06-度量不能合成一个销量.html"),
            ("7　名称和身份", "07-名称和身份.html"),
        ],
    ),
    (
        "第三组　把约定写下来",
        [
            ("8　类和个体", "08-类和个体.html"),
            ("9　关系与分组", "09-关系与分组.html"),
            ("10　三口径", "10-三口径.html"),
            ("11　分开查", "11-分开查.html"),
            ("22　层级关系", "22-层级关系.html"),
        ],
    ),
    (
        "第四组　写成能检查的文件",
        [
            ("12　三元组", "12-三元组.html"),
            ("13　用 Turtle 写本体", "13-用Turtle写本体.html"),
            ("14　定义、标准名和别名", "14-定义标准名和别名.html"),
            ("15　形状约束", "15-形状约束.html"),
        ],
    ),
    (
        "第五组　接到数据上",
        [
            ("16　标准名对到取数成员", "16-标准名对到取数成员.html"),
            ("17　别名收成标准名", "17-别名收成标准名.html"),
            ("18　三层对不上先查哪一层", "18-三层对不上先查哪一层.html"),
        ],
    ),
    (
        "第六组　验收与交接",
        [
            ("19　用问题检验本体", "19-用问题检验本体.html"),
            ("20　新增一个度量", "20-新增一个度量.html"),
            ("21　改口径与交接", "21-改口径与交接.html"),
        ],
    ),
    (
        "附录",
        [
            ("练习参考", "附录-练习参考.html"),
            ("构建检查清单", "附录-构建检查清单.html"),
            ("教学例子", "例子/说明.html"),
        ],
    ),
]

EXAMPLE_FILES = [
    "三月交付记录.md",
    "说明.md",
    "ontology.ttl",
    "ontology.shapes.ttl",
    "cube_exchange.yaml",
    "entity_kb.yaml",
    "cube_hierarchies.yml",
]


class Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.hrefs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "a":
            self.hrefs.extend(value for key, value in attrs if key == "href" and value)
        elif tag in {"iframe", "img", "link"}:
            key = "href" if tag == "link" else "src"
            self.hrefs.extend(value for name, value in attrs if name == key and value)


def title_of(source: Path) -> str:
    for line in source.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return source.stem


def rel(current: Path, target: Path) -> str:
    return Path(os.path.relpath(target, current.parent)).as_posix()


def rewrite_href(href: str) -> str:
    if href.startswith(("http://", "https://", "mailto:", "#")):
        return href
    path, frag = (href.split("#", 1) + [""])[:2]
    suffix = f"#{frag}" if frag else ""
    if path.endswith(".md"):
        return path[:-3] + ".html" + suffix
    if path.endswith((".ttl", ".yaml", ".yml")):
        return path + ".html" + suffix
    return href


def rewrite_html_links(body: str) -> str:
    def replace(match: re.Match[str]) -> str:
        return f'href="{html.escape(rewrite_href(html.unescape(match.group(1))), quote=True)}"'

    return re.sub(r'href="([^"]+)"', replace, body)


def md_to_html(text: str) -> str:
    text = re.sub(r"^- \[ \] ", "- ☐ ", text, flags=re.M)
    text = re.sub(r"^- \[[xX]\] ", "- ☑ ", text, flags=re.M)
    body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "sane_lists", "toc"],
        output_format="html5",
    )
    return rewrite_html_links(body)


def navigation(current: Path) -> str:
    parts = [
        f'<a class="nav-home" href="{html.escape(rel(current, OUT / "index.html"), quote=True)}">'
        f"{html.escape(TITLE)}<span>供应链教学笔记</span></a>"
    ]
    current_name = current.relative_to(OUT).as_posix()
    for group, items in NAV:
        parts.append(f'<div class="nav-group">{html.escape(group)}</div>')
        for label, href in items:
            target = OUT / href
            current_attr = ' aria-current="page"' if current_name == href else ""
            parts.append(
                f'<a href="{html.escape(rel(current, target), quote=True)}"{current_attr}>'
                f"{html.escape(label)}</a>"
            )
    return "\n".join(parts)


def page(destination: Path, title: str, body: str) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    css = rel(destination, OUT / "style.css")
    nav = navigation(destination)
    home = rel(destination, OUT / "index.html")
    document = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="icon" href="data:,">
  <meta name="description" content="{html.escape(TITLE)} · 供应链教学笔记">
  <title>{html.escape(title)} · {html.escape(TITLE)}</title>
  <link rel="stylesheet" href="{html.escape(css, quote=True)}">
</head>
<body>
  <a class="skip" href="#content">跳到正文</a>
  <div class="layout">
    <nav aria-label="笔记目录" class="sidebar">{nav}</nav>
    <div class="mobile-tools">
      <details>
        <summary>目录</summary>
        <nav class="sidebar" aria-label="笔记目录">{nav}</nav>
      </details>
      <a href="{html.escape(home, quote=True)}">笔记首页</a>
    </div>
    <main id="content"><article>{body}</article>
      <footer>{html.escape(AUTHORS)} · 教学设定，不代表真实经营数据</footer>
    </main>
  </div>
  <script>
    const menu = document.querySelector(".mobile-tools details");
    menu.addEventListener("click", e => {{
      if (e.target.closest("a")) menu.open = false;
    }});
    menu.addEventListener("keydown", e => {{
      if (e.key === "Escape") {{
        menu.open = false;
        menu.querySelector("summary").focus();
      }}
    }});
  </script>
</body>
</html>
"""
    destination.write_text(document, encoding="utf-8")


def render_markdown(source: Path, destination: Path) -> None:
    page(destination, title_of(source), md_to_html(source.read_text(encoding="utf-8")))


def render_source(source: Path, destination: Path) -> None:
    raw = source.read_text(encoding="utf-8")
    body = (
        f"<h1>{html.escape(source.name)}</h1>"
        f"<p>这是教学例子的源文件。构建本体时按笔记对照阅读即可。</p>"
        f"<pre><code>{html.escape(raw)}</code></pre>"
        f'<p><a href="{html.escape(source.name, quote=True)}">下载原文件</a> · '
        f'<a href="说明.html">返回教学例子</a></p>'
    )
    page(destination, source.name, body)
    shutil.copy2(source, destination.with_suffix(""))


def validate(html_files: list[Path]) -> None:
    broken: list[str] = []
    for page_path in html_files:
        parser = Links()
        parser.feed(page_path.read_text(encoding="utf-8"))
        for href in parser.hrefs:
            parts = urlsplit(href)
            if parts.scheme or href.startswith("#"):
                continue
            target = (page_path.parent / unquote(parts.path)).resolve()
            if not target.exists():
                broken.append(f"{page_path.relative_to(OUT)} -> {href}")
    if broken:
        raise SystemExit("Broken links:\n" + "\n".join(broken))


def main() -> None:
    if OUT.exists():
        try:
            shutil.rmtree(OUT)
        except PermissionError:
            for path in OUT.rglob("*"):
                if path.is_file():
                    path.unlink()
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "scripts" / "style.css", OUT / "style.css")
    extra = """
article h2 { margin-top: 2.2rem; }
article p, article li { text-indent: 0; }
.checkbox { font-variant-numeric: tabular-nums; }
"""
    (OUT / "style.css").write_text(
        (OUT / "style.css").read_text(encoding="utf-8") + extra, encoding="utf-8"
    )

    html_files: list[Path] = []
    for source in sorted(NOTES.glob("*.md")):
        destination = OUT / (source.stem + ".html")
        render_markdown(source, destination)
        html_files.append(destination)

    example_dir = OUT / "例子"
    example_dir.mkdir()
    for name in EXAMPLE_FILES:
        source = NOTES / "例子" / name
        if name.endswith(".md"):
            destination = example_dir / (Path(name).stem + ".html")
            render_markdown(source, destination)
        else:
            destination = example_dir / (name + ".html")
            render_source(source, destination)
        html_files.append(destination)

    index_body = md_to_html((NOTES / "目录.md").read_text(encoding="utf-8"))
    page(OUT / "index.html", TITLE, index_body)
    html_files.append(OUT / "index.html")
    # 目录.html already rendered from 目录.md
    validate(html_files)
    print(f"Wrote {len(html_files)} pages to {OUT}")


if __name__ == "__main__":
    main()
