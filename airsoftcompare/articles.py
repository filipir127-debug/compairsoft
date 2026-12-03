"""Our own articles: buying guides and explainers written for the site, in four languages.

Czech articles are files in ``articles/<key>.md`` and live at /clanky/<key>. Their translations are files of
the same name in ``articles/sk``, ``articles/en`` and ``articles/de``, live at /sk/clanky/, /en/articles/ and
/de/ratgeber/, and may give their own address with a ``slug:`` line. Files of the same name are the same
article: their pages link to each other (hreflang), and the language menu switches between them.

Each file has a few header lines, a line with ``---``, then the text in a small Markdown subset:

    title: Jak vybrat první airsoftovou zbraň
    slug: how-to-choose-your-first-airsoft-gun    (optional, translations only)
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


# language -> (folder under articles/, address of the article list)
LANGS = {"cs": ("", "/clanky/"), "sk": ("sk", "/sk/clanky/"), "en": ("en", "/en/articles/"), "de": ("de", "/de/ratgeber/")}

# The page's own words, per language.
UI = {
    "cs": {"articles": "Články", "updated": "aktualizováno", "read": "čtení na {n} min", "toc": "Obsah", "in": "V článku:",
           "more": "Další články", "also": "Článek v jiných jazycích:",
           "list_title": "Články o airsoftu – rady a návody", "list_h1": "Články o airsoftu",
           "list_desc": "Rady a návody pro airsoft: jak vybrat první zbraň, rozdíly mezi AEG, GBB, CO2 a HPA, jaké kuličky a baterie koupit a jak si chránit oči.",
           "list_lead": "Rady a návody, které píšeme pro hráče: co koupit, na co si dát pozor a jak vybrat výbavu, aby sloužila. U každého článku najdete odkazy na srovnání cen v českých obchodech."},
    "sk": {"articles": "Články", "updated": "aktualizované", "read": "čítanie na {n} min", "toc": "Obsah", "in": "V článku:",
           "more": "Ďalšie články", "also": "Článok v iných jazykoch:",
           "list_title": "Články o airsofte – rady a návody", "list_h1": "Články o airsofte",
           "list_desc": "Rady a návody pre airsoft: ako vybrať prvú zbraň, rozdiely medzi AEG, GBB, CO2 a HPA, aké guličky a batérie kúpiť a ako si chrániť oči.",
           "list_lead": "Rady a návody, ktoré píšeme pre hráčov: čo kúpiť, na čo si dať pozor a ako vybrať výstroj, aby slúžila. Pri každom článku nájdete odkazy na porovnanie cien v obchodoch."},
    "en": {"articles": "Articles", "updated": "updated", "read": "{n} min read", "toc": "Contents", "in": "In this article:",
           "more": "More articles", "also": "This article in other languages:",
           "list_title": "Airsoft articles – guides and advice", "list_h1": "Airsoft articles",
           "list_desc": "Airsoft guides: how to choose your first gun, AEG vs GBB vs CO2 vs HPA, which BBs and batteries to buy and how to protect your eyes.",
           "list_lead": "Guides we write for players: what to buy, what to watch out for and how to choose gear that lasts. Every article links to price comparisons across the shops we track."},
    "de": {"articles": "Ratgeber", "updated": "aktualisiert", "read": "{n} Min. Lesezeit", "toc": "Inhalt", "in": "In diesem Artikel:",
           "more": "Weitere Artikel", "also": "Dieser Artikel in anderen Sprachen:",
           "list_title": "Airsoft-Ratgeber – Tipps und Kaufberatung", "list_h1": "Airsoft-Ratgeber",
           "list_desc": "Airsoft-Ratgeber: die erste Airsoft-Waffe wählen, AEG, GBB, CO2 und HPA im Vergleich, welche BBs und Akkus man kauft und wie man die Augen schützt.",
           "list_lead": "Ratgeber, die wir für Spieler schreiben: was man kauft, worauf man achtet und wie man Ausrüstung wählt, die lange hält. Jeder Artikel verlinkt auf Preisvergleiche der Shops, die wir beobachten."},
}
LANG_NAMES = {"cs": "Čeština", "sk": "Slovenčina", "en": "English", "de": "Deutsch"}
_MONTHS_EN = "January February March April May June July August September October November December".split()


def fmt_date(d: date, lang: str) -> str:
    if lang == "en":
        return f"{d.day} {_MONTHS_EN[d.month - 1]} {d.year}"
    if lang == "de":
        return f"{d.day}.{d.month}.{d.year}"
    return f"{d.day}. {d.month}. {d.year}"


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
    lang: str = "cs"
    key: str = ""                  # file name: the same for an article and its translations
    translations: dict[str, str] = field(default_factory=dict)  # language -> address, this one included

    @property
    def path(self) -> str:
        return LANGS[self.lang][1] + self.slug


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


def load(folder: Path = ARTICLES, lang: str = "cs") -> list[Article]:
    """One language's articles, newest first."""
    found = []
    for f in sorted(folder.glob("*.md")):
        head, _, text = f.read_text(encoding="utf-8").partition("\n---\n")
        meta = dict(l.split(":", 1) for l in head.splitlines() if ":" in l)
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        body, heads = render(text)
        published = date.fromisoformat(meta["published"])
        found.append(Article(slug=meta.get("slug") or f.stem, title=meta["title"], description=meta["description"], published=published,
                             updated=date.fromisoformat(meta.get("updated") or meta["published"]),
                             body=body, words=len(re.findall(r"\w+", text)), headings=heads, lang=lang, key=f.stem))
    return sorted(found, key=lambda a: (a.published, a.slug), reverse=True)


def load_all(folder: Path = ARTICLES) -> dict[str, list[Article]]:
    """Every language's articles, each knowing the addresses of its translations."""
    by_lang = {lang: load(folder / sub if sub else folder, lang) for lang, (sub, _) in LANGS.items()}
    paths: dict[str, dict[str, str]] = {}
    for arts in by_lang.values():
        for a in arts:
            paths.setdefault(a.key, {})[a.lang] = a.path
    for arts in by_lang.values():
        for a in arts:
            a.translations = paths[a.key]
    return {lang: arts for lang, arts in by_lang.items() if arts}


def export_articles(env, out: Path, ctx: dict) -> list[str]:
    """Write each language's article list and one page per article. Returns their paths for the sitemap."""
    by_lang = load_all()
    lists = {lang: LANGS[lang][1] for lang in by_lang}
    paths = []
    for lang, articles in by_lang.items():
        folder = out / LANGS[lang][1].strip("/")
        folder.mkdir(parents=True, exist_ok=True)
        common = dict(page="article", T=UI[lang], art_lang=lang, fmt_date=fmt_date, lang_names=LANG_NAMES, **ctx)
        for a in articles:
            others = [o for o in articles if o.slug != a.slug]
            (folder / f"{a.slug}.html").write_text(
                env.get_template("article.html").render(a=a, others=others, alternates=a.translations, **common), encoding="utf-8")
        (folder / "index.html").write_text(
            env.get_template("articles.html").render(articles=articles, alternates=lists, list_path=lists[lang], **common), encoding="utf-8")
        paths += [lists[lang]] + [a.path for a in articles]
    return paths
