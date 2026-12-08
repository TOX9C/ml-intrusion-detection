"""Turn the lessons in learn/*.md into a small website in learn/html/.

The .md files stay the source of truth: Q&A gets added there, then this script is re-run.

    ml-ids/.venv/bin/python learn/build_site.py      (needs: pip install markdown)

Then open learn/html/index.html in a browser. No server needed.
"""

from __future__ import annotations

import html
import re
import shutil
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

import markdown
from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor

LEARN = Path(__file__).resolve().parent
OUT = LEARN / "html"
ASSETS = LEARN / "site_assets"
FIGURES = LEARN.parent / "ml-ids" / "figures"
FIGURE_REF = re.compile(r"^(?:ml-ids/)?figures/([\w.-]+\.png)$")
LESSON_REF = re.compile(r"\[(\d+(?:,\s*\d+)*)\]\s*$")


@dataclass(frozen=True)
class Page:
    number: str  # "05", or "" for the glossary
    title: str
    source: str  # "05-the-models.md"
    outcome: str
    decisions: str
    time: str

    @property
    def href(self) -> str:
        return self.source.replace(".md", ".html")


def read_index() -> list[Page]:
    """The lesson list is the table in learn/README.md, so there is one place to edit it."""
    row = re.compile(r"^\|\s*([\d—-]+)\s*\|\s*\[(.+?)\]\((.+?\.md)\)\s*\|(.+?)\|(.+?)\|(.+?)\|\s*$")
    pages = []
    for line in (LEARN / "README.md").read_text().splitlines():
        m = row.match(line)
        if m:
            num, title, src, outcome, decisions, time = (s.strip() for s in m.groups())
            pages.append(Page(num.zfill(2) if num.isdigit() else "", title, src, outcome,
                              decisions if decisions != "—" else "", time))
    if not pages:
        raise SystemExit("No lessons found in the table in learn/README.md")
    return pages


class _Enhance(Treeprocessor):
    """Embed referenced charts, fix links, and give Q&A and check-yourself blocks their own look."""

    def __init__(self, md, page_hrefs: set[str]):
        super().__init__(md)
        self.page_hrefs = page_hrefs
        self.figures: list[str] = []

    def run(self, root: ET.Element) -> None:
        self.figures = []
        self._fix_links(root)
        self._embed_figures(root)
        self._style_sections(root)

    def _fix_links(self, root: ET.Element) -> None:
        for a in root.iter("a"):
            href = a.get("href", "")
            if href.startswith(("http", "#", "mailto:")):
                continue
            if href == "README.md":
                a.set("href", "index.html")
            elif href.endswith(".md") and href.replace(".md", ".html") in self.page_hrefs:
                a.set("href", href.replace(".md", ".html"))
            else:  # a file elsewhere in the project, one folder further up from html/
                a.set("href", "../" + href)

    def _embed_figures(self, root: ET.Element) -> None:
        for block in list(root):
            names = []
            for code in block.iter("code"):
                m = FIGURE_REF.match((code.text or "").strip())
                if m and (FIGURES / m.group(1)).exists() and m.group(1) not in self.figures:
                    names.append(m.group(1))
            if not names:
                continue
            at = list(root).index(block) + 1
            for name in names:
                self.figures.append(name)
                root.insert(at, _figure(name))
                at += 1

    def _style_sections(self, root: ET.Element) -> None:
        children = list(root)
        mode = None
        for el in children:
            if el.tag == "h2":
                title = "".join(el.itertext()).lower()
                mode = "qa" if title.startswith("questions") and "answers" in title else "check" if "check yourself" in title else None
                if mode:
                    el.set("class", f"section-{mode}")
                continue
            if mode == "check" and el.tag == "ol":
                el.set("class", "check-list")
            if mode == "qa" and el.tag == "p":
                text = "".join(el.itertext()).lstrip()
                if text.startswith(("Q (", "Q:")):
                    el.set("class", "qa-q")
                elif text.startswith("A:"):
                    el.set("class", "qa-a")


def _figure(name: str) -> ET.Element:
    fig = ET.Element("figure", {"class": "chart"})
    link = ET.SubElement(fig, "a", {"href": f"figures/{name}", "class": "zoom"})
    ET.SubElement(link, "img", {"src": f"figures/{name}", "alt": _caption(name), "loading": "lazy"})
    cap = ET.SubElement(fig, "figcaption")
    cap.text = f"{_caption(name)} · click to enlarge"
    return fig


def _caption(name: str) -> str:
    stem = Path(name).stem
    num, _, rest = stem.partition("_")
    return f"Chart {num}: {rest.replace('_', ' ')}"


class Enhance(Extension):
    def __init__(self, page_hrefs: set[str]):
        super().__init__()
        self.processor: _Enhance | None = None
        self.page_hrefs = page_hrefs

    def extendMarkdown(self, md):
        self.processor = _Enhance(md, self.page_hrefs)
        md.treeprocessors.register(self.processor, "enhance", 5)


def _split_qa(text: str) -> str:
    """'**Q ...**\\n**A:**' is one paragraph in markdown. Split it so Q and A can be styled apart."""
    return re.sub(r"\n(\*\*A:\*\*)", r"\n\n\1", text)


def _link_glossary_lessons(text: str, pages: list[Page]) -> str:
    """Glossary rows end in '[6]' or '[2, 4]'. Turn those into links to the lessons."""
    by_num = {int(p.number): p.href for p in pages if p.number}

    def fix(line: str) -> str:
        if not line.startswith("|"):
            return line
        cells = line.rstrip().rstrip("|").rsplit("|", 1)
        m = LESSON_REF.search(cells[-1]) if len(cells) == 2 else None
        if not m:
            return line
        links = ", ".join(f"[L{n.strip()}]({by_num[int(n)].replace('.html', '.md')})"
                          for n in m.group(1).split(",") if int(n) in by_num)
        return f"{cells[0]}|{cells[1][:m.start()]}{links} |"

    return "\n".join(fix(line) for line in text.splitlines())


def render(text: str, pages: list[Page]) -> tuple[str, list[tuple[str, str]], list[str]]:
    ext = Enhance({p.href for p in pages})
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc", ext],
                           extension_configs={"toc": {"toc_depth": "2"}})
    body = md.convert(text)
    toc = [(t["id"], t["name"]) for t in md.toc_tokens]
    return body, toc, ext.processor.figures if ext.processor else []


def strip_title(text: str) -> tuple[str, str]:
    lines = text.splitlines()
    first = next(i for i, line in enumerate(lines) if line.startswith("# "))
    title = re.sub(r"^Lesson \d+\s*[—-]\s*", "", lines[first][2:].strip())
    rest = lines[first + 1:]
    while rest and rest[0].strip() in ("", "---"):
        rest = rest[1:]
    return title, "\n".join(rest)


def nav_html(pages: list[Page], current: str) -> str:
    items = []
    for p in pages:
        cls = ' class="current" aria-current="page"' if p.href == current else ""
        num = p.number or "Aa"
        items.append(f'<li><a href="{p.href}"{cls} data-page="{p.href}"><span class="n">{num}</span>'
                     f'<span class="t">{html.escape(p.title)}</span><span class="dot" aria-hidden="true"></span></a></li>')
    return "\n".join(items)


def shell(*, title: str, pages: list[Page], current: str, main: str, description: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · Learn ML-IDS</title>
<meta name="description" content="{html.escape(description)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400&family=Fraunces:opsz,wght@9..144,500;9..144,700&family=IBM+Plex+Mono:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
</head>
<body>
<a class="skip" href="#content">Skip to the lesson</a>
<button class="menu" aria-controls="sidebar" aria-expanded="false">Lessons</button>
<aside id="sidebar" class="sidebar">
  <a class="brand" href="index.html"><span class="brand-mark">IDS</span><span>Learn the project<br><small>from zero</small></span></a>
  <div class="progress" aria-live="polite"><div class="bar"><i></i></div><span class="label">0 of 15 read</span></div>
  <ol class="lessons">
{nav_html(pages, current)}
  </ol>
  <button class="theme" type="button">Switch light / dark</button>
</aside>
<main id="content">
{main}
</main>
<dialog class="lightbox"><img alt=""><form method="dialog"><button>Close</button></form></dialog>
<script src="app.js"></script>
</body>
</html>
"""


def lesson_page(page: Page, pages: list[Page]) -> str:
    title, text = strip_title((LEARN / page.source).read_text())
    if page.source == "glossary.md":
        text = _link_glossary_lessons(text, pages)
    body, toc, _ = render(_split_qa(text), pages)
    i = pages.index(page)
    prev_p, next_p = (pages[i - 1] if i else None), (pages[i + 1] if i + 1 < len(pages) else None)
    meta = []
    if page.number:
        meta.append(f"Lesson {int(page.number)}")
    if page.time:
        meta.append(page.time)
    chips = "".join(f'<span class="chip">{html.escape(d.strip())}</span>'
                    for d in re.split(r",\s*", page.decisions) if d.strip())
    toc_html = "".join(f'<li><a href="#{i_}">{n}</a></li>' for i_, n in toc)  # names arrive escaped
    search = ('<label class="filter"><span>Find a word</span><input type="search" placeholder="e.g. recall" '
              'data-filter="table"></label>') if page.source == "glossary.md" else ""
    pager = '<nav class="pager" aria-label="Previous and next lesson">'
    pager += (f'<a class="prev" href="{prev_p.href}"><small>Previous</small>{html.escape(prev_p.title)}</a>'
              if prev_p else '<a class="prev" href="index.html"><small>Back to</small>All lessons</a>')
    pager += (f'<a class="next" href="{next_p.href}"><small>Next</small>{html.escape(next_p.title)}</a>'
              if next_p else "<span></span>")
    pager += "</nav>"
    read_btn = (f'<button class="mark-read" type="button" data-page="{page.href}">Mark this lesson as read</button>'
                if page.number else "")
    main = f"""<header class="lesson-head">
  <p class="kicker">{" · ".join(meta) or "Reference"}{chips}</p>
  <h1>{html.escape(title)}</h1>
  <p class="outcome">After this you can explain: {html.escape(page.outcome)}</p>
</header>
<div class="lesson-grid">
  <article class="prose">
{search}
{body}
{read_btn}
{pager}
  </article>
  <nav class="toc" aria-label="On this page"><p>On this page</p><ol>{toc_html}</ol></nav>
</div>"""
    return shell(title=title, pages=pages, current=page.href, main=main, description=page.outcome)


def index_page(pages: list[Page]) -> str:
    readme = (LEARN / "README.md").read_text()
    after_table = readme.split("## How to use these files", 1)[1]
    guide, _, _ = render(_split_qa("## How to use these files" + after_table), pages)
    cards = []
    for p in pages:
        chips = "".join(f'<span class="chip">{html.escape(d.strip())}</span>'
                        for d in re.split(r",\s*", p.decisions) if d.strip())
        cards.append(f"""<li><a class="card" href="{p.href}" data-page="{p.href}">
  <span class="card-n">{p.number or "Aa"}</span>
  <span class="card-body"><strong>{html.escape(p.title)}</strong><span>{html.escape(p.outcome)}</span>
  <span class="card-meta">{html.escape(p.time)}{chips}</span></span>
  <span class="card-done" aria-hidden="true">read</span>
</a></li>""")
    main = f"""<header class="hero">
  <p class="kicker">Graduation project · Machine Learning-Based Intrusion Detection</p>
  <h1>Learn the whole project, <em>from zero.</em></h1>
  <p class="outcome">15 short lessons, read in order. Each one builds on the one before it and ends with
  questions to check yourself, then the questions the team has actually asked.</p>
  <div class="hero-stats">
    <div><b>0.531</b><span>final macro-F1 on UNSW-NB15</span></div>
    <div><b>0.765</b><span>the best any model could reach</span></div>
    <div><b>99.2%</b><span>of attacks raise an alarm</span></div>
    <div><b>0.996</b><span>same recipe on CIC-IDS2017</span></div>
  </div>
  <a class="start" href="{pages[0].href}" data-continue>Start with lesson 1 →</a>
</header>
<ol class="cards">
{"".join(cards)}
</ol>
<article class="prose guide">
{guide}
</article>"""
    return shell(title="All lessons", pages=pages, current="index.html", main=main,
                 description="Lessons that teach the ML intrusion-detection project from zero.")


def main() -> None:
    pages = read_index()
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "figures").mkdir(parents=True)
    for asset in ("style.css", "app.js"):
        shutil.copy(ASSETS / asset, OUT / asset)
    (OUT / "index.html").write_text(index_page(pages))
    used = set()
    for page in pages:
        out = lesson_page(page, pages)
        used.update(re.findall(r'src="figures/([\w.-]+\.png)"', out))
        (OUT / page.href).write_text(out)
    for name in sorted(used):
        shutil.copy(FIGURES / name, OUT / "figures" / name)
    print(f"Built {len(pages) + 1} pages and {len(used)} charts into {OUT}")


if __name__ == "__main__":
    main()
