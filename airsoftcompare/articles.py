"""Our own articles (/clanky/): buying guides and explainers written for the site, in Czech.

Each article is a file in ``articles/<slug>.md``: a few header lines, a line with ``---``, then the text
in a small Markdown subset:

    title: Jak vybrat první airsoftovou zbraň
    description: One or two sentences for search results and link previews.
    published: 2026-12-02
    updated: 2026-12-02          (optional)
    ---
    Paragraphs separated by a blank line. **bold**, [links](/?cat=guns) (our pages or https only).

    ## Heading            ### Smaller heading
    - list item
    > tip box
    | table | row |       (the first row is the header; a |---| line under it is skipped)

The text is escaped first, so an article can't put raw HTML on the page.
"""
from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
ARTICLES = HERE / "articles"


@dataclass
class Article:
    slug: str
    title: str
    description: str
    published: date
    updated: date
    body: str                      # rendered HTML
    words: int = 0
    headings: list[str] = field(default_factory=list)


def _inline(text: str) -> str:
    """Escape, then **bold** and [links](…). Links go only to our own pages or to https addresses."""
    s = html.escape(text, quote=True)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)

    def link(m: re.Match) -> str:
        label, url = m.group(1), html.unescape(m.group(2))
        if url.startswith("/") and not url.startswith("//"):
            return f'<a href="{html.escape(url, quote=True)}">{label}</a>'
        if url.startswith("https://"):
            return f'<a href="{html.escape(url, quote=True)}" rel="noopener noreferrer" target="_blank">{label}</a>'
        return label
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)


def render(text: str) -> tuple[str, list[str]]:
    """The article's Markdown subset as HTML, and its h2 headings."""
    out, heads = [], []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [l.rstrip() for l in block.strip().splitlines()]
        first = lines[0]
        if first.startswith("### "):
            out.append(f"<h3>{_inline(first[4:])}</h3>")
        elif first.startswith("## "):
            heads.append(first[3:])
            out.append(f"<h2>{_inline(first[3:])}</h2>")
        elif all(l.startswith("- ") for l in lines):
            out.append("<ul>" + "".join(f"<li>{_inline(l[2:])}</li>" for l in lines) + "</ul>")
        elif all(l.startswith(">") for l in lines):
            out.append('<aside class="tip">' + " ".join(_inline(l.lstrip("> ")) for l in lines) + "</aside>")
        elif all(l.startswith("|") for l in lines):
            rows = [[c.strip() for c in l.strip("|").split("|")] for l in lines if not re.fullmatch(r"\|[\s:|-]+\|?", l)]
            head, *body = rows
            out.append('<div class="table-wrap"><table><thead><tr>' + "".join(f"<th>{_inline(c)}</th>" for c in head)
                       + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>" for r in body)
                       + "</tbody></table></div>")
        else:
            out.append(f"<p>{_inline(' '.join(lines))}</p>")
    return "\n".join(out), heads


def load(folder: Path = ARTICLES) -> list[Article]:
    """All articles, newest first."""
    found = []
    for f in sorted(folder.glob("*.md")):
        head, _, text = f.read_text(encoding="utf-8").partition("\n---\n")
        meta = dict(l.split(":", 1) for l in head.splitlines() if ":" in l)
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        body, heads = render(text)
        published = date.fromisoformat(meta["published"])
        found.append(Article(slug=f.stem, title=meta["title"], description=meta["description"], published=published,
                             updated=date.fromisoformat(meta.get("updated") or meta["published"]),
                             body=body, words=len(re.findall(r"\w+", text)), headings=heads))
    return sorted(found, key=lambda a: (a.published, a.slug), reverse=True)


def export_articles(env, out: Path, ctx: dict) -> list[str]:
    """Write /clanky/ and one page per article. Returns their paths for the sitemap."""
    articles = load()
    if not articles:
        return []
    (out / "clanky").mkdir(exist_ok=True)
    for a in articles:
        others = [o for o in articles if o.slug != a.slug]
        (out / "clanky" / f"{a.slug}.html").write_text(
            env.get_template("article.html").render(page="article", a=a, others=others, **ctx), encoding="utf-8")
    (out / "clanky" / "index.html").write_text(
        env.get_template("articles.html").render(page="article", articles=articles, **ctx), encoding="utf-8")
    return ["/clanky/"] + [f"/clanky/{a.slug}" for a in articles]
