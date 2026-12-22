"""Build the lesson website: learn/lessons/*.html -> learn/html/*.html

Each file in learn/lessons/ holds only the words and pictures of one lesson. This script adds
the page around it. Every finished page is ONE self-contained file (style, script and font are
inside it), so a single lesson can be sent to a teammate and opened offline.

    ml-ids/.venv/bin/python learn/build_site.py

Shortcuts a lesson can use:
    <bars max="1"> Label | value | kind | limit </bars>   kind: best, normal, attack, or empty.
                                                          Write value=text to show other text.
    <dots on="99" kind="attack"></dots>                   100 dots, some filled in
    <say>...</say>                                        a sentence to say in the meeting
    <ask> Question | Answer </ask>                        questions with hidden answers, one per line
"""

from __future__ import annotations

import base64
import html
import math
import re
import shutil
from dataclasses import dataclass
from pathlib import Path

import markdown

LEARN = Path(__file__).resolve().parent
LESSONS = LEARN / "lessons"
ASSETS = LEARN / "site_assets"
OUT = LEARN / "html"
WORDS_PER_MINUTE = 130  # slow on purpose: this is study, not skimming


@dataclass(frozen=True)
class Page:
    name: str      # "05-the-models"
    title: str
    summary: str   # the .lead paragraph
    body: str      # finished html, without the title and summary

    @property
    def number(self) -> int | None:
        return int(self.name[:2]) if self.name[:2].isdigit() else None

    @property
    def href(self) -> str:
        return f"{self.name}.html"

    @property
    def minutes(self) -> int:
        return max(1, math.ceil(len(re.sub(r"<[^>]+>", " ", self.body).split()) / WORDS_PER_MINUTE))


def _rows(block: str) -> list[list[str]]:
    return [[cell.strip() for cell in line.split("|")] for line in block.strip().splitlines() if line.strip()]


def _bars(match: re.Match) -> str:
    top = float(match[1])
    items = []
    for row in _rows(match[2]):
        label, value, kind, limit = (row + ["", ""])[:4]
        number, _, shown = value.partition("=")
        width = 100 * float(number) / top
        mark = f'<span class="limit" style="left:{100 * float(limit) / top:.1f}%" title="Best possible {limit}"></span>' if limit else ""
        items.append(f'<li class="{kind}"><span class="label">{label}</span><span class="track">'
                     f'<span class="fill" style="width:{width:.1f}%"></span>{mark}</span>'
                     f'<span class="value">{shown or number}</span></li>')
    return f'<ul class="bars">{"".join(items)}</ul>'


def _dots(match: re.Match) -> str:
    on = int(match[1])
    dots = '<i class="on"></i>' * on + "<i></i>" * (100 - on)
    return f'<div class="dots" style="--c:var(--{match[2]})" role="img" aria-label="{on} of 100 dots filled">{dots}</div>'


def _ask(match: re.Match) -> str:
    return "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in _rows(match[1]))


def expand(text: str) -> str:
    text = re.sub(r'<bars max="([\d.]+)">(.*?)</bars>', _bars, text, flags=re.S)
    text = re.sub(r'<dots on="(\d+)" kind="(\w+)"></dots>', _dots, text)
    text = re.sub(r"<ask>(.*?)</ask>", _ask, text, flags=re.S)
    return re.sub(r"<say>(.*?)</say>", r"<blockquote><b>Say it like this</b>\1</blockquote>", text, flags=re.S)


def read_page(path: Path) -> Page:
    text = path.read_text()
    title = re.search(r"<h1>(.*?)</h1>", text, re.S)
    lead = re.search(r'<p class="lead">(.*?)</p>', text, re.S)
    if not title or not lead:
        raise SystemExit(f"{path.name} needs an <h1> and a <p class=\"lead\">")
    return Page(path.stem, title[1].strip(), lead[1].strip(), expand(text[lead.end():]))


def shell(title: str, main: str) -> str:
    font = base64.b64encode((ASSETS / "atkinson-hyperlegible-next.woff2").read_bytes()).decode()
    face = ('@font-face{font-family:"Atkinson Hyperlegible Next";font-weight:400 800;'
            f"src:url(data:font/woff2;base64,{font}) format('woff2')}}")
    plain = html.escape(html.unescape(re.sub(r"<[^>]+>", "", title)))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{plain}</title>
<style>{face}
{(ASSETS / "style.css").read_text()}</style>
</head>
<body>
<main>
{main}
</main>
<script>{(ASSETS / "app.js").read_text()}</script>
</body>
</html>
"""


def page_html(page: Page, following: Page | None, count: int) -> str:
    where = f"Lesson {page.number} of {count}" if page.number else f"{page.minutes} min"
    onward = (f'<a class="next" href="{following.href}"><span>Next lesson, {following.minutes} min</span>'
              f"<b>{following.title}</b></a>" if following else "")
    return shell(page.title, f"""<nav class="top"><a href="index.html">All lessons</a><span>{where}</span></nav>
<h1>{page.title}</h1>
<p class="lead">{page.summary}</p>
{page.body}
{onward}
<a class="back" href="index.html">All lessons</a>""")


def glossary_html() -> str:
    text = (LEARN / "glossary.md").read_text()
    table = markdown.markdown(text[text.index("| Word"):], extensions=["tables"])
    table = re.sub(r"\s*\[(\d+(?:, \d+)*)\]</td>", r' <span class="note">Lesson \1</span></td>', table)
    return shell("Glossary", f"""<nav class="top"><a href="index.html">All lessons</a><span>Glossary</span></nav>
<h1>Glossary</h1>
<p class="lead">Every word we use, in one line.</p>
<input type="search" placeholder="Find a word" aria-label="Find a word">
{table}""")


def index_html(lessons: list[Page]) -> str:
    items = "".join(f'<li><a href="{p.href}"><span class="num">{p.number}</span><span><b>{p.title}</b>'
                    f'<small>{p.summary}</small></span><span class="time">{p.minutes} min</span></a></li>'
                    for p in lessons)
    total = sum(p.minutes for p in lessons)
    return shell("Our project, explained", f"""<h1>Catching network attacks with machine learning</h1>
<p class="lead">Our graduation project in {len(lessons)} short lessons. All of them together take about {total} minutes.</p>
<h2>Lessons</h2>
<ol class="index">{items}</ol>
<p><a href="glossary.html">Glossary: every word in one line</a></p>""")


def main() -> None:
    lessons = [read_page(p) for p in sorted(LESSONS.glob("[0-9][0-9]-*.html"))]
    extras = [read_page(p) for p in sorted(LESSONS.glob("[!0-9]*.html"))]  # built, but not in the index
    if not lessons:
        raise SystemExit(f"No lessons found in {LESSONS}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for page, following in zip(lessons, [*lessons[1:], None]):
        (OUT / page.href).write_text(page_html(page, following, len(lessons)))
    for page in extras:
        (OUT / page.href).write_text(page_html(page, None, len(lessons)))
    (OUT / "glossary.html").write_text(glossary_html())
    (OUT / "index.html").write_text(index_html(lessons))
    print(f"Built {len(lessons)} lessons, {len(extras)} extra pages, the glossary and the index into {OUT}")


if __name__ == "__main__":
    main()
