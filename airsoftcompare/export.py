"""Write the whole site as static files (for Cloudflare Pages).

HTML pages are thin shells; the browser renders them from JSON files:
  data/meta.json        stats, shops, category counts, homepage rows, search synonyms
  data/g/<group>.json   product cards of one top-level category (listing, filters, search)
  data/p/<xx>.json      product details sharded by id prefix: offers, price history, similar
"""
from __future__ import annotations

import bisect
import json
import logging
import re
import shutil
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from html import escape
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from . import db as dbmod
from .categories import CATEGORIES, GROUP_OF, GROUPS
from .images import export_buckets, published_thumbs, thumb_name, thumbs_dir
from .promo import _varied as varied, export_promo, find_deals
from .articles import export_articles
from .rates import SHOWN, current_rates
from .translate import LANGS, load_translations
from .params import extract as extract_params, meta_defs
from .sources.common import safe_url
from .text import SYNONYMS, colors, normalize, strip_accents

log = logging.getLogger(__name__)
HERE = Path(__file__).parent
HISTORY_DAYS = 180
TOP_ITEMS = 5 * 48  # the first pages of All products (app.js: TOP_PAGES x PAGE_SIZE)
GROUP_ICONS = {"weapons": "crosshair", "ammo": "layers", "sights": "telescope", "upgrades": "cog",
               "gear": "backpack", "protection": "shield", "apparel": "shirt", "radios": "radio",
               "food": "utensils", "misc": "layout-grid"}


def _num(v):
    """Rounded to hellers; whole numbers without ".0" (shorter JSON)."""
    if v is None:
        return None
    r = round(v, 2)
    return int(r) if r == int(r) else r


_POWER = [("hpa", r"\b(hpa|polar ?star|wolverine)\b"), ("co2", r"\bco2\b"),
          ("gas", r"\b(gbbr?|gnb|plyn\w*|green ?gas|gas ?blow\w*)\b"),
          ("electric", r"\b(aeg|aep|ebb|etu|bldc|mosfet|elektri\w*|electric\w*|aster\w*|titan|eye ?trace|ecu|gate)\b"),
          ("spring", r"\b(manual\w*|manualn\w*|pruzin\w*|spring\w*|bolt ?action)\b")]
# Gun platforms, shown as the last step of the Guns menu (Guns > Rifles > AEG > AK). A gun can have two
# (an RPK is an AK and a machine gun; an MP40 is an MP and WWII).
_PLATFORM = [
    ("ak", r"\b(ak|akm\w*|aks\w*|ak-?\d+\w*|rpk\w*|lck-?\d+\w*|kala[sš]h?nikov\w*|saiga\w*|vepr\w*|sa-j\d+\w*)\b"),
    ("m4", r"\b(m4(?!\d)\w*|m16\w*|ar-?15\w*|hk ?416\w*|416\w*|mk ?18\w*|cqbr|m733|m727|m933|sr-?16\w*|sr-?25\w*|ar-?10|"
           r"cm16\w*|gr16\w*|arp ?556|lt-?\d{2}\w*|sa-[abcefh]\d+\w*|urgi|m110\w*)\b"),
    ("mp5", r"\bmp-?5\w*"),
    ("ww2", r"\b(ww ?ii|ww ?2|thompson|m1a1|mp-?40|stg ?44|kar ?98\w*|garand|m1 carbine|ppsh\w*|pps-?43|sten|mosin\w*|"
            r"mg ?42|mg ?34|type ?(38|96|99|100)|lee[- ]enfield|enfield|svt-?40|dp-?28|m1903|springfield|m1918|"
            r"grease gun|m3a1|g43|mas ?36|carcano|tokarev|nagant|2\.? ?sv\w* val\w*)\b"),
    ("bullpup", r"\b(bullpup|aug\w*|famas|fa-mas|p90|ps90|l85\w*|sa ?80|tavor|tar-?21|x95|f2000|qbz\w*|groza|oc-?14|"
                r"a-?91|rdb|vhs|ksg|srs ?a\d|desert tech)\b"),
    ("mg", r"\b(kulomet\w*|machine ?gun\w*|lmg|m249|minimi|m60(?!\d)\w*|mk ?4[68]|m240\w*|pkm|pkp|rpk\w*|mg ?42|mg ?34|mg ?36|"
           r"negev|m134|minigun|vulcan|stoner|ultimax|maxim|zb ?26|dp-?28|type ?96|m1919|ameli)\b"),
]
GUN_TYPES = {"pistols", "guns", "smgs", "shotguns", "snipers"}
# Air guns: kind (Guns > Airguns > Rifles / Pistols / Diabolos) and calibre (Diabolos > 4.5mm …).
_AIRGUN_KIND = [("pellets", r"\b(diabol\w*|pellet\w*|broky|strelivo)\b"),
                # parts and accessories named first: "Pumpa Hatsan pro vzduchovky", "Moon clip set (4,5mm)"
                ("acc", r"\b(pump[ay]?|pruchodk\w*|moon ?clip\w*|servis\w*|kit|guide|katalog\w*|kulick\w*|bb kulic\w*|"
                        r"nahradni|tesneni|zasobnik\w*|magazin\w*|kufr\w*|pouzdr\w*|montaz\w*|tlumic\w*|terc\w*|"
                        r"lapac\w*|olej\w*|bombick\w*|nabojnic\w*|popruh\w*|remen\w*|dvojnoz\w*)\b"),
                ("rifle", r"\b(vzduchovk\w*|pusk[ayu]\w*|samopal\w*|karabin\w*|rifle\w*)\b"),
                ("pistol", r"\b(pistol\w*|revolver\w*|glock\w*|1911|sa ?1911\w*|beretta|cz ?75\w*|p-?0[79]|walther p\w*|"
                           r"makarov|schofield|dan wesson|python|peacemaker|saa|smith ?& ?wesson|s ?& ?w|m29|629|bersa|"
                           r"sti|duty one|m9(-?a1)?|p92|92 ?fs|px4|p226|p229|p320|usp|x9|cp88|cp99|ppk\w*|colt|tt-?33)\b")]
# Shops call any air gun "vzduchovka", pistols included ("Vzduchovka 1911 - CO2, GNB"): a pistol name
# wins over that word unless the title names a long gun.
_LONG_GUN = r"\b(pusk[ayu]\w*|samopal\w*|karabin\w*|rifle\w*|brokovnic\w*)\b"
_PISTOL_ACTION = r"\b(gnb|gbb|nbb|blow ?back)\b"
_INCH = {"177": "4.5", "20": "5.0", "22": "5.5", "25": "6.35", "30": "7.62", "357": "9"}
CALIBERS = ("4.5", "5.0", "5.5", "6.35", "7.62", "9")


def _caliber(t: str) -> str | None:
    """Calibre bucket of an air gun or its pellets: "cal.5,52mm" -> 5.5, ".177" / "cal. 22" -> inches."""
    for m in re.finditer(r"cal\.? ?(\d{1,3}(?:[.,]\d{1,2})?) ?(?:mm)?\b|(?<![\d.,])(\d{1,2}[.,]\d{1,2}) ?mm\b"
                         r"|(?<![\d\w])\.(177|20|22|25|30|357)\b", t):
        if m.group(3) or (m.group(1) and m.group(1) in _INCH):
            return _INCH[m.group(3) or m.group(1)]
        mm = float((m.group(1) or m.group(2)).replace(",", "."))
        if 4.3 <= mm <= 9.2:
            return min(CALIBERS, key=lambda c: abs(float(c) - mm))
    return None


_METAL = r"\b(kov\w*|celokov\w*|full ?metal|metal\w*|ocel\w*|steel|hlinik\w*|alu\w*|cnc)\b"
_PLASTIC = r"\b(abs|plast\w*|nylon\w*|polymer\w*)\b"
_CAP = r"\b(mid|hi|high|low|real)[ -]?cap\b"
_BB_WEIGHT = r"\b0[,.](\d{2})\d? ?g\b"


def _power(t: str, category: str, price: float | None) -> str | None:
    """Power source from the name; otherwise what that kind of gun almost always is (shops rarely
    write "AEG" on an AEG), so every gun shows up under one of the AEG / GBB / CO2 / Spring tiles."""
    found = next((name for name, rx in _POWER if re.search(rx, t)), None)
    if found or category not in GUN_TYPES:
        return found
    if category in ("guns", "smgs"):
        return "electric"
    if category == "pistols":
        return "spring" if price and price < 800 else "gas"
    return "spring"  # snipers, shotguns


def _attrs(title: str, category: str, price: float | None = None) -> list[str]:
    """Filterable tags derived from the title: colour, power source, material, capacity, BB weight."""
    t = strip_accents(title.lower())
    tags = [f"col:{c}" for c in sorted(colors(normalize(title)))]
    if GROUP_OF.get(category) == "weapons":
        power = _power(t, category, price)
        if power:
            tags.append(f"pw:{power}")
        if category in GUN_TYPES:
            tags += [f"pl:{name}" for name, rx in _PLATFORM if re.search(rx, t)]
        if re.search(_METAL, t):
            tags.append("mt:metal")
        elif re.search(_PLASTIC, t):
            tags.append("mt:plastic")
    if category == "airguns":
        # the first kind word decides: "Vzduchová pistole … Diabolo" is a pistol, "Diabolo … pistole" pellets
        hits = [(m.start(), k) for k, rx in _AIRGUN_KIND for m in [re.search(rx, t)] if m]
        named = {k for _, k in hits}
        kind = min(hits)[1] if hits else ("pistol" if re.search(_PISTOL_ACTION, t) else "rifle")
        if kind == "pellets" and price and price > 1500:  # a gun "for diabolos", not a tin of them
            kind = "pistol" if "pistol" in named else "rifle"
        if kind == "rifle" and not re.search(_LONG_GUN, t) and ("pistol" in named or re.search(_PISTOL_ACTION, t)):
            kind = "pistol"
        tags.append("ag:" + kind)
        if cal := _caliber(t):
            tags.append(f"cal:{cal}")
    if category == "magazines" and (m := re.search(_CAP, t)):
        tags.append("cap:" + {"high": "hi"}.get(m.group(1), m.group(1)))
    if category == "bbs" and (m := re.search(_BB_WEIGHT, t)):
        tags.append(f"bbw:0.{m.group(1)}")
    return tags


def _brand(p: dict, known: dict[str, str]) -> str | None:
    """The product's brand, or a known brand named at the end of the title ("…, Specna Arms")."""
    if p["brand"]:
        return known.get(p["brand"].strip().lower(), p["brand"].strip())
    for part in reversed(re.split(r"\s*[,\-–]\s*", p["title"])):
        if part.strip().lower() in known:
            return known[part.strip().lower()]
    return None


_THUMBS: dict[str, str] = {}  # filled by export_site: original image URL hash name -> thumbnail URL


def _image(url: str | None) -> str:
    """Our small cached copy when there is one, else the shop's original."""
    url = safe_url(url)
    if not url:
        return ""
    return _THUMBS.get(thumb_name(url), url)


_IMG_HOSTS: list[str] = []  # filled by export_site: our photo projects, in bucket order
_SLIM_IMG = re.compile(r"/([0-9a-f]{20})\.webp$")


def _slim(card: dict) -> dict:
    """A card for the big list files: our photo's address shortened to "<bucket><hash>" (the browser
    rebuilds it from SITE.img), about 40 bytes less per product."""
    i = card.get("i") or ""
    for b, host in enumerate(_IMG_HOSTS):
        if i.startswith(host + "/") and (m := _SLIM_IMG.search(i)) and i == f"{host}/{m.group(1)}.webp":
            return {**card, "i": f"{b}{m.group(1)}"}
    return card


def _card(p: dict, shops_of: dict, brand: str | None = None) -> dict:
    card = {"id": p["id"], "t": p["title"], "c": p["category"], "p": _num(p["min_price"]), "x": _num(p["max_price"]),
            "s": p["shop_count"], "k": p["in_stock_count"], "i": _image(p["image"]),
            "h": sorted(shops_of.get(p["id"], ()))}
    if brand:
        card["b"] = brand
    extra, nums = extract_params(p["title"], p["category"], p["min_price"])
    if tags := list(dict.fromkeys(_attrs(p["title"], p["category"], p["min_price"]) + extra)):
        card["a"] = tags
    if nums:
        card["n"] = nums
    return card


def _dump(path: Path, data) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    path.write_text(raw, encoding="utf-8")
    return len(raw)


def _similar(products: list[dict]) -> dict[str, list[str]]:
    """Up to 8 products of the same category with a similar price, most-compared first."""
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for p in products:
        by_cat[p["category"]].append(p)
    out = {}
    for items in by_cat.values():
        items.sort(key=lambda p: p["min_price"])
        prices = [p["min_price"] for p in items]
        for i, p in enumerate(items):
            lo = bisect.bisect_left(prices, p["min_price"] * 0.6)
            hi = bisect.bisect_right(prices, p["min_price"] * 1.6)
            window = items[max(lo, i - 40):min(hi, i + 41)]
            cands = sorted((q for q in window if q["id"] != p["id"]),
                           key=lambda q: (-q["shop_count"], abs(q["min_price"] - p["min_price"])))
            out[p["id"]] = [q["id"] for q in cands[:8]]
    return out


# No inline scripts anywhere: only our own files run. Product photos come from the shops (https only);
# Cloudflare Web Analytics is allowed in case it is switched on in the dashboard.
CSP = ("default-src 'self'; script-src 'self' https://static.cloudflareinsights.com; style-src 'self'; "
       "img-src 'self' https: data:; font-src 'self'; "
       "connect-src 'self' https://cloudflareinsights.com; object-src 'none'; base-uri 'none'; "
       "frame-ancestors 'none'; form-action 'self'; upgrade-insecure-requests")


def ads_csp(script_hashes: list[str]) -> str:
    """With Google AdSense: Google supports only a strict CSP for its ad code (the domains it loads from
    change over time). The page's own two inline scripts are allowed by hash and everything they load is
    trusted through 'strict-dynamic'; 'unsafe-inline' and https: are only fallbacks for old browsers
    (ignored when hashes are present). Ads also need inline styles and frames from Google's servers."""
    hashes = " ".join(f"'sha256-{h}'" for h in script_hashes)
    return (f"default-src 'self'; script-src {hashes} 'strict-dynamic' 'unsafe-inline' 'unsafe-eval' https:; "
            "style-src 'self' 'unsafe-inline'; img-src 'self' https: data:; font-src 'self' https://fonts.gstatic.com; "
            "connect-src 'self' https:; frame-src https:; object-src 'none'; base-uri 'none'; "
            "frame-ancestors 'none'; form-action 'self'; upgrade-insecure-requests")


def boot_scripts(init_js: str, version: str, adsense: str | None, analytics: str | None = None) -> tuple[str, str]:
    """The inline <head> and end-of-<body> scripts used with AdSense: the head one is static/init.js
    (theme and language before the first paint) plus the AdSense loader, the body one loads the app."""
    head = init_js.strip()
    if adsense:  # Google's ad script waits until the page has loaded, so it doesn't compete with our own
        #          files for the network and the main thread (app.js queues the ad slots until then)
        head += ("\n(function () { function ads() { var s = document.createElement('script'); s.async = true;\n"
                 f"  s.crossOrigin = 'anonymous'; s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={adsense}';\n"
                 "  document.head.appendChild(s); }\n"
                 "  addEventListener('load', function () { setTimeout(ads, 0); }, { once: true }); })();")
    if analytics:  # Cloudflare Web Analytics: under 'strict-dynamic' only a script our code loads may run
        head += ("\n(function () { var s = document.createElement('script'); s.defer = true;\n"
                 "  s.src = 'https://static.cloudflareinsights.com/beacon.min.js';\n"
                 f"  s.setAttribute('data-cf-beacon', '{{\"token\": \"{analytics}\"}}'); document.head.appendChild(s); }})();")
    body = (f"(function () {{ var s = document.createElement('script'); s.src = '/static/app.js?v={version}';\n"
            "  document.body.appendChild(s); })();")
    return head, body


def _sha256(text: str) -> str:
    import base64, hashlib
    return base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode()

TILE_SUBCATEGORY = {"weapons": "guns", "ammo": "magazines", "sights": "optics", "upgrades": "parts",
                    "gear": "vests", "protection": "helmets", "apparel": "jackets",
                    "radios": "comms", "food": "food", "misc": "grenades"}


def _group_images(products: list[dict], offers: dict) -> dict[str, str]:
    """A representative photo per top-level category: a typical item (a rifle for guns, a vest for
    gear) that is widely compared and pricier, which tends to be the flagship product."""
    out = {}
    for g, sub in TILE_SUBCATEGORY.items():
        cands = [p for p in products if p["category"] == sub and safe_url(p["image"])] or \
                [p for p in products if GROUP_OF.get(p["category"]) == g and safe_url(p["image"])]
        if cands:
            best = max(cands, key=lambda p: (min(p["shop_count"], 3), p["in_stock_count"] > 0, p["min_price"]))
            out[g] = safe_url(best["image"])
    return out


def _category_images(products: list[dict]) -> dict[str, str]:
    """One fixed photo per subcategory for its tile (same choice as _group_images: widely compared,
    in stock, pricier - for "Rifles" a rifle, not a spring), so tiles don't change with filters."""
    best: dict[str, dict] = {}
    key = lambda p: (min(p["shop_count"], 3), p["in_stock_count"] > 0, p["min_price"] or 0)
    for p in products:
        if safe_url(p["image"]) and (p["category"] not in best or key(p) > key(best[p["category"]])):
            best[p["category"]] = p
    return {c: _image(p["image"]) for c, p in best.items()}


def app_czech() -> tuple[dict[str, str], dict[str, str]]:
    """The app's own Czech texts (T.cs) and Czech category names (CAT_NAMES), read from static/app.js so
    the pre-rendered pages and the app never disagree."""
    js = (HERE / "static" / "app.js").read_text(encoding="utf-8")
    block = js[js.index("\n    cs: {"):js.index("\n    sk: {")]
    words = {k1 or k2: json.loads(f'"{v}"') for k1, k2, v in
             re.findall(r'(?:"([^"]+)"|\b([A-Za-z_]\w*))\s*:\s*"((?:[^"\\]|\\.)*)"', block)}
    names_block = js[js.index("const CAT_NAMES = {"):]
    names_block = names_block[:names_block.index("\n  };")]
    names = {k: json.loads(f"[{v}]")[1] for k, v in re.findall(r'\b(\w+): \[((?:"(?:[^"\\]|\\.)*",?\s*){4})\]', names_block)}
    return words, names


def czech_shell(html: str, words: dict[str, str], names: dict[str, str]) -> str:
    """Fill the page shell's data-i18n texts with Czech, the language search engines should see; the
    browser still switches to the visitor's own language (static/init.js)."""
    def text(m: re.Match) -> str:
        key = m.group(3)
        cs = names.get(key[2:]) if key.startswith("g.") else words.get(key)
        return m.group(1) + escape(cs, quote=False) + m.group(5) if cs and "<" not in cs else m.group(0)
    html = re.sub(r'(<(\w+)\b[^>]*\bdata-i18n="([^"]+)"[^>]*>)([^<]*)(</\2>)', text, html)
    def ph(m: re.Match) -> str:
        cs = words.get(m.group(2))
        return re.sub(r'placeholder="[^"]*"', f'placeholder="{escape(cs)}"', m.group(0)) if cs else m.group(0)
    return re.sub(r'(<input\b[^>]*\bdata-i18n-ph=")([^"]+)("[^>]*>)', ph, html)


def minify_js(js: str) -> str:
    """A cautious shrink of the app's script: indentation, blank lines and whole-line // comments go.
    Lines are never joined, and lines inside a multi-line `template` are kept as they are. If the
    backticks don't pair up (something this simple reader can't follow), the script is left unchanged."""
    out, inside = [], False
    for line in js.split("\n"):
        if inside:
            out.append(line)
        else:
            t = line.strip()
            if t and not t.startswith("//"):
                out.append(t)
        if line.replace("\\`", "").count("`") % 2:
            inside = not inside
    return js if inside else "\n".join(out) + "\n"


def site_css(css: str, version: str) -> str:
    """style.css as published: the camo pictures it names get the build version (they are cached for a
    year, so a new drawing needs a new address), and comments and spacing are dropped (only around
    { } ; , > where it never changes the meaning; spaces inside values and before :is() etc. stay)."""
    css = re.sub(r"url\((camo-(?:light|dark)\.svg)\)", rf"url(\1?v={version})", css)
    css = re.sub(r'url\("(/static/fonts/[\w.-]+\.woff2)"\)', rf'url("\1?v={version}")', css)  # fonts are cached for a year too
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css)
    return css.replace(";}", "}").strip() + "\n"


def _scramble(email: str) -> str:
    """Keep the address out of the page source in plain text, so address-harvesting bots miss it."""
    import base64
    return base64.b64encode(email[::-1].encode()).decode() if email else ""


def export_site(cfg: dict, out: str | Path) -> None:
    settings = cfg["settings"]
    conn = dbmod.connect(settings["database"])
    out = Path(out)
    if out.exists():
        shutil.rmtree(out)
    (out / "static").mkdir(parents=True)

    rates_day, rates = current_rates(settings)
    tr = load_translations(conn)
    _THUMBS.clear()
    _THUMBS.update(published_thumbs(settings))
    _IMG_HOSTS[:] = [h.rstrip("/") for h in (settings.get("image_hosts") or [])][:10]
    products = [dict(r) for r in conn.execute("SELECT * FROM products")]
    if not products:
        raise SystemExit("No products in the database – refusing to publish an empty site.")
    listed = {s["name"] for s in cfg["shops"]}  # shops removed from shops.yaml stay in the DB, hidden
    all_shops = [dict(r) for r in conn.execute("SELECT * FROM shops ORDER BY name")]
    shops = [s for s in all_shops if s["name"] in listed]
    shop_name = {s["id"]: s["name"] for s in all_shops}

    offers: dict[str, list[dict]] = defaultdict(list)
    shops_of: dict[str, set[int]] = defaultdict(set)
    for o in conn.execute("SELECT * FROM offers WHERE product_id IS NOT NULL ORDER BY CASE in_stock WHEN 1 THEN 0 WHEN 0 THEN 2 ELSE 1 END, price_base"):  # in stock, unknown, sold out
        offers[o["product_id"]].append(o)
        if o["active"]:
            shops_of[o["product_id"]].add(o["shop_id"])

    # Price history, kept only where the price changed (plus the latest point).
    cutoff = (date.today() - timedelta(days=HISTORY_DAYS)).isoformat()
    history: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    rows = conn.execute("""SELECT o.product_id, o.shop_id, h.day, h.price_base FROM price_history h
                           JOIN offers o ON o.id = h.offer_id
                           WHERE o.product_id IS NOT NULL AND h.day >= ? ORDER BY o.id, h.day""", (cutoff,))
    last: dict[tuple, list] = {}
    for pid, sid, day, price in rows:
        series = history[pid][shop_name[sid]]
        if not series or series[-1][1] != _num(price):
            series.append([day, _num(price)])
        last[(pid, shop_name[sid])] = [day, _num(price)]
    for (pid, shop), point in last.items():
        if history[pid][shop][-1] != point:
            history[pid][shop].append(point)

    # Brands as most shops spell them; a brand must be used by 3+ products to count.
    spellings: dict[str, Counter] = defaultdict(Counter)
    for p in products:
        if p["brand"] and 1 < len(p["brand"].strip()) <= 30:
            spellings[p["brand"].strip().lower()][p["brand"].strip()] += 1
    known = {k: c.most_common(1)[0][0] for k, c in spellings.items() if sum(c.values()) >= 3}
    cards = {p["id"]: _card(p, shops_of, _brand(p, known)) for p in products}
    # Shops that allow their photos only with a link back (photo_link: true): when the photo shown is
    # theirs, it links to their product page ("il") and names them ("iw").
    linked = {s["id"]: s["name"] for s in all_shops if any(c["name"] == s["name"] and c.get("photo_link") for c in cfg["shops"])}
    if linked:
        for p in products:
            owners = [o for o in offers.get(p["id"], ()) if p["image"] and o["image"] == p["image"]]
            if owners and all(o["shop_id"] in linked for o in owners) and safe_url(owners[0]["url"]) and cards[p["id"]]["i"]:
                cards[p["id"]].update(il=safe_url(owners[0]["url"]), iw=linked[owners[0]["shop_id"]])
    # "cs": the shop(s) with the lowest price, for products sold in more than one shop ("Cheapest here"
    # in a shop's list, and the shops page's "cheapest on" count)
    for p in products:
        if p["shop_count"] > 1:
            low = sorted({o["shop_id"] for o in offers.get(p["id"], []) if o["active"] and o["price_base"] == p["min_price"]})
            if low:
                cards[p["id"]]["cs"] = low
    similar = _similar(products)

    # Shipping: the cheapest delivery the shop's feed gives for the item, else the shop's rule in
    # shops.yaml (shipping: {from: 55, free_over: 2000}, amounts in the base currency unless the rule names
    # its currency: {from: 6.9, currency: EUR}); unknown -> not shown.
    rules = {s["name"]: s.get("shipping") or {} for s in cfg["shops"]}

    def shipping_of(o) -> float | None:
        if "shipping" in o.keys() and o["shipping"] is not None:
            return _num(o["shipping"])
        rule = rules.get(shop_name.get(o["shop_id"]), {})
        if "from" not in rule or o["price_base"] is None:
            return None
        rate = rates.get(str(rule.get("currency", settings["base_currency"])).upper(), 1 if "currency" not in rule else None)
        if not rate:
            return None
        if rule.get("free_over") and o["price_base"] >= rule["free_over"] * rate:
            return 0
        return _num(round(rule["from"] * rate))

    # Product detail shards
    shards: dict[str, dict] = defaultdict(dict)
    for p in products:
        pid = p["id"]
        shards[pid[:3]][pid] = {
            "p": {**cards[pid], "b": p["brand"], "e": p["ean"], "orig": safe_url(p["image"]) or ""},
            "o": [{"s": shop_name[o["shop_id"]], "t": o["title"], "u": safe_url(o["url"]) or "#", "v": _num(o["price_base"]),
                   "r": _num(o["price"]), "y": o["currency"], "k": o["in_stock"], "a": o["active"],
                   **({"d": d} if (d := shipping_of(o)) is not None else {})}
                  for o in offers.get(pid, [])],
            "hist": history.get(pid, {}),
            "sim": [{k: v for k, v in cards[q].items() if k != "h"} for q in similar.get(pid, [])[:6]],
            # Machine translations (en, de): product name, offer names, similar products' names.
            "tr": {lang: {"t": tr[lang].get(p["title"], ""),
                          "o": [tr[lang].get(o["title"], "") for o in offers.get(pid, [])],
                          "sim": [tr[lang].get(cards[q]["t"], "") for q in similar.get(pid, [])[:6]]}
                   for lang in LANGS if tr[lang].get(p["title"])},
        }
    size = sum(_dump(out / "data" / "p" / f"{k}.json", v) for k, v in shards.items())
    # For price alerts (scheduler/alerts.js): per shard, each product's cheapest in-stock price (null when
    # out of stock everywhere) and a short name. Small, so the Worker reads it within its CPU budget.
    alert_q: dict[str, dict] = defaultdict(dict)
    for p in products:
        live = [o for o in offers.get(p["id"], []) if o["active"] and o["price_base"]]
        stocked = [o["price_base"] for o in live if o["in_stock"]]
        alert_q[p["id"][:2]][p["id"]] = [_num(min(stocked)) if stocked else None, p["title"][:90]]
    for k, v in alert_q.items():
        _dump(out / "data" / "q" / f"{k}.json", v)
    log.info("Wrote %d product shards (%.1f MB)", len(shards), size / 1e6)

    # Listing files, one per top-level category and one per subcategory (a subcategory loads only its own)
    by_group: dict[str, list[dict]] = defaultdict(list)
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for p in sorted(products, key=lambda p: (-p["shop_count"], p["min_price"])):
        by_group[GROUP_OF.get(p["category"], "misc")].append(_slim(cards[p["id"]]))
        by_cat[p["category"]].append(by_group[GROUP_OF.get(p["category"], "misc")][-1])
    for cat, items in by_cat.items():
        if cat in GROUP_OF and len(GROUPS[GROUP_OF[cat]][2]) > 1:
            _dump(out / "data" / "c" / f"{cat}.json", items)
            for lang in LANGS:
                _dump(out / "data" / "c" / f"{cat}.{lang}.json", {c["id"]: tr[lang][c["t"]] for c in items if c["t"] in tr[lang]})
    for g in GROUPS:
        for lang in LANGS:  # translated names, loaded by the browser only for that language
            _dump(out / "data" / "g" / f"{g}.{lang}.json",
                  {c["id"]: tr[lang][c["t"]] for c in by_group.get(g, []) if c["t"] in tr[lang]})
        n = _dump(out / "data" / "g" / f"{g}.json", by_group.get(g, []))
        log.info("Group %s: %d products (%.1f MB)", g, len(by_group.get(g, [])), n / 1e6)

    # One file per shop ("Show products" on the shops page loads only that shop's products) and the
    # first pages of "All products" (shown at once while the browser loads the whole catalogue).
    ordered = [_slim(cards[p["id"]]) for p in sorted(products, key=lambda p: (-p["shop_count"], p["min_price"]))]
    by_shop: dict[int, list[dict]] = defaultdict(list)
    for c in ordered:
        for sid in c["h"]:
            by_shop[sid].append(c)
    lists: dict[str, list[dict] | dict] = {f"s/{sid}": items for sid, items in by_shop.items()}
    # first pages: {"n": number of products in the whole list, "items": the first TOP_ITEMS}
    lists["top"] = {"n": len(ordered), "items": ordered[:TOP_ITEMS]}
    lists.update({f"s/{sid}.top": {"n": len(items), "items": items[:TOP_ITEMS]} for sid, items in by_shop.items()})
    for name, data in lists.items():
        _dump(out / "data" / f"{name}.json", data)
        items = data["items"] if isinstance(data, dict) else data
        for lang in LANGS:
            _dump(out / "data" / f"{name}.{lang}.json", {c["id"]: tr[lang][c["t"]] for c in items if c["t"] in tr[lang]})
    log.info("Shop lists: %s", ", ".join(f"{shop_name[sid]} {len(v)}" for sid, v in sorted(by_shop.items())))

    # Metadata and homepage
    counts: dict[str, int] = defaultdict(int)
    for p in products:
        counts[p["category"]] += 1
    multi = [p for p in products if p["shop_count"] > 1 and p["in_stock_count"] > 0]
    # Deals of the week (the same as /slevy): price drops and shop gaps taking turns, two per category.
    deals = find_deals(products, offers, history, shop_name)
    cat_of = {p["id"]: p["category"] for p in products}
    turns = [d for pair in zip(deals["drops"] + [None] * 24, deals["gaps"] + [None] * 24) for d in pair if d]
    deal_cards = [{**cards[d["id"]], "p": _num(d["now"]), "w": _num(d["was"])} for d in varied(turns, cat_of, 2, 12)]
    sections = [
        *([{"title": "Deals of the week", "more": "/slevy", "items": deal_cards}] if deal_cards else []),
        {"title": "Compared in the most shops", "more": "/?multi=1&sort=shops",
         "items": [cards[p["id"]] for p in sorted(multi, key=lambda p: (-p["shop_count"], -(p["max_price"] - p["min_price"])))[:12]]},
        {"title": "Biggest price differences", "more": "/?multi=1&sort=savings",
         "items": [cards[p["id"]] for p in sorted(multi, key=lambda p: -(p["max_price"] - p["min_price"]))[:12]]},
    ]
    cheapest = defaultdict(int)
    for c in cards.values():
        for sid in c.get("cs", ()):
            cheapest[sid] += 1
    synonyms: dict[str, list[str]] = defaultdict(list)
    for local, english in SYNONYMS.items():
        if " " not in local:
            synonyms[english].append(local)
    meta = {
        "generated": datetime.now().isoformat(timespec="minutes"),
        "currency": settings["base_currency"],
        "stats": {"products": len(products), "compared": sum(p["shop_count"] > 1 for p in products),
                  "offers": sum(len(v) for v in shops_of.values()), "shops": len(shops)},
        "shops": [{"id": s["id"], "name": s["name"], "url": safe_url(s["url"]), "type": s["type"], "offers": s["offer_count"], "catalog": s.get("catalog"),
                   "cheapest": cheapest[s["id"]], "updated": s["last_update"], "status": s["last_status"]} for s in shops],
        "counts": counts,
        "tr": {lang: {i["id"]: tr[lang][i["t"]] for s in sections for i in s["items"] if i["t"] in tr[lang]} for lang in LANGS},
        "rates": {c: rates[c] for c in SHOWN if c in rates},
        "rates_date": rates_day,
        "images": _group_images(products, offers),
        "catImages": _category_images(products),
        "sections": sections,
        "syn": synonyms,
        **meta_defs(),  # filter parameters: definitions, tabs ("paramSections"), per-category lists
    }
    _dump(out / "data" / "meta.json", meta)

    # HTML shells and assets
    version = datetime.now().strftime("%Y%m%d%H%M")
    env = Environment(loader=FileSystemLoader(HERE / "site"), autoescape=True)
    site_url = settings.get("site_url", "https://www.compairsoft.eu").rstrip("/")
    org = {"@type": "Organization", "@id": f"{site_url}/#org", "name": "CompAirsoft", "url": f"{site_url}/",
           "logo": f"{site_url}/icon-512.png",
           "description": "Price comparison of airsoft guns, magazines, BBs, optics, clothing and more across Czech airsoft shops.",
           "contactPoint": {"@type": "ContactPoint", "contactType": "customer support", "url": f"{site_url}/about"}}
    website = {"@type": "WebSite", "@id": f"{site_url}/#site", "name": "CompAirsoft", "url": f"{site_url}/", "publisher": {"@id": f"{site_url}/#org"},
               "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint", "urlTemplate": f"{site_url}/?q={{search_term_string}}"},
                                   "query-input": "required name=search_term_string"}}
    about = {"@type": "AboutPage", "url": f"{site_url}/about", "name": "About CompAirsoft", "about": {"@id": f"{site_url}/#org"}}
    ld = lambda *items: json.dumps({"@context": "https://schema.org", "@graph": list(items)}, ensure_ascii=False).replace("</", "<\\/")
    site = {"site_url": site_url, "image_hosts": [h for h in (settings.get("image_hosts") or []) if safe_url(h)], "shop_names": sorted((s["name"] for s in shops), key=str.lower),
            "jsonld_home": ld(website, org), "jsonld_org": ld(about, org),
            "CATEGORIES": CATEGORIES, "GROUPS": GROUPS, "GROUP_OF": GROUP_OF, "version": version, "ICONS": GROUP_ICONS,
            # Embedded in a <script type="application/json">: "</" must not end that element early.
            "config": json.dumps({"cats": CATEGORIES, "groups": GROUPS, "groupOf": GROUP_OF, "icons": GROUP_ICONS,
                                  "currency": settings["base_currency"], "contact": _scramble(settings.get("contact_email") or ""),
                                  "site": site_url, "alerts": bool(settings.get("price_alerts")),
                                  "ads": bool(settings.get("adsense_client")), "img": _IMG_HOSTS, "adClient": settings.get("adsense_client") or "",
                                  "adSlots": {k: str(v) for k, v in (settings.get("adsense_slots") or {}).items()}},
                                 ensure_ascii=False).replace("</", "<\\/")}
    cs_words, cs_names = app_czech()
    site["CS_NAMES"] = cs_names
    adsense = settings.get("adsense_client")
    adsense = adsense if adsense and re.fullmatch(r"ca-pub-\d{10,20}", str(adsense)) else None
    if adsense:
        token = settings.get("cf_analytics_token")
        token = token if token and re.fullmatch(r"[0-9a-f]{32}", str(token)) else None
        site["boot_head"], site["boot_body"] = boot_scripts((HERE / "static" / "init.js").read_text(encoding="utf-8"), version, adsense, token)
        site["ads"] = True
        (out / "ads.txt").write_text(f"google.com, {adsense.removeprefix('ca-')}, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")
    page_csp = ads_csp([_sha256(site["boot_head"]), _sha256(site["boot_body"])]) if adsense else CSP
    for page in ("index", "product", "shops", "privacy", "about", "404"):
        html = env.get_template(f"{page}.html").render(page=page, **site)
        (out / f"{page}.html").write_text(czech_shell(html, cs_words, cs_names), encoding="utf-8")
    thumbs = thumbs_dir(settings)
    image_of = {p["id"]: p["image"] for p in products}
    def thumb_of(pid: str) -> Path | None:
        url = safe_url(image_of.get(pid))
        f = thumbs / thumb_name(url) if url else None
        return f if f and f.exists() else None
    promo_paths = export_promo(env, out, site, products, offers, history, shop_name, cards, thumb_of)
    promo_paths += export_articles(env, out, site)
    for asset in ("init.js", "LICENSE-Lucide.txt", "camo-light.svg", "camo-dark.svg"):
        shutil.copy(HERE / "static" / asset, out / "static" / asset)
    (out / "static" / "app.js").write_text(minify_js((HERE / "static" / "app.js").read_text(encoding="utf-8")), encoding="utf-8")
    (out / "static" / "style.css").write_text(site_css((HERE / "static" / "style.css").read_text(encoding="utf-8"), version), encoding="utf-8")
    for sprite in ("icons.svg", "illustrations.svg"):  # referenced as /static/<file>?v=…#id
        shutil.copy(HERE / "site" / sprite, out / "static" / sprite)
    shutil.copytree(HERE / "static" / "fonts", out / "static" / "fonts")
    for icon in (HERE / "static" / "icons").iterdir():  # at the root, where browsers and Google look for them
        shutil.copy(icon, out / icon.name)
    for f in (HERE / "static" / "root").iterdir():  # site-ownership files search engines ask for (Bing)
        shutil.copy(f, out / f.name)
    # Search engines: every category and product page, on the canonical host.
    site = settings.get("site_url", "https://www.compairsoft.eu").rstrip("/")
    today = date.today().isoformat()
    urls = [f"{site}/", f"{site}/shops", f"{site}/about", f"{site}/privacy"] + [site + p for p in promo_paths] + [f"{site}/?cat={c}" for c in list(GROUPS) + sorted(counts)]
    urls += [f"{site}/product/{p['id']}" for p in sorted(products, key=lambda p: -p["shop_count"])]
    chunks = [urls[i:i + 40000] for i in range(0, len(urls), 40000)]
    for n, chunk in enumerate(chunks, 1):
        (out / f"sitemap-{n}.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"<url><loc>{u.replace('&', '&amp;')}</loc><lastmod>{today}</lastmod></url>\n" for u in chunk)
            + "</urlset>\n", encoding="utf-8")
    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<sitemap><loc>{site}/sitemap-{n}.xml</loc><lastmod>{today}</lastmod></sitemap>\n" for n in range(1, len(chunks) + 1))
        + "</sitemapindex>\n", encoding="utf-8")
    # Crawlers (Google renders the app and follows every filter link) skip filter combinations
    # ("/?cat=guns&brand=…&page=3": an "&") and search results; categories and products stay open.
    (out / "robots.txt").write_text(
        "User-agent: *\n"
        "Disallow: /*&\n"
        "Disallow: /*?q=\n"
        "Allow: /\n"
        f"\nSitemap: {site}/sitemap.xml\n", encoding="utf-8")
    # For AI assistants (llmstxt.org): what the site is and where its main pages are.
    (out / "llms.txt").write_text(
        "# CompAirsoft\n\n"
        "> Price comparison of airsoft guns, magazines, BBs, optics, tactical gear and clothing across "
        f"{len(shops)} Czech airsoft shops. Prices are read from the shops' public feeds and product pages "
        "several times a day. CompAirsoft does not sell anything: each offer links to the shop.\n\n"
        f"- {len(products):,} products, {sum(p['shop_count'] > 1 for p in products):,} of them sold in 2+ shops\n"
        "- Prices in CZK (also shown in EUR, USD, GBP and PLN at the Czech National Bank rate)\n"
        "- Languages: Czech, Slovak, English, German\n\n"
        "## Main pages\n\n"
        f"- [Home]({site}/): search and categories\n"
        f"- [Deals of the week]({site}/slevy): price drops and products much cheaper in one shop (Czech)\n"
        f"- [Cheapest picks]({site}/nejlevnejsi/): cheapest beginner AEGs, 0.25 g BBs, CO2 and gas pistols and more (Czech)\n"
        f"- [Articles]({site}/en/articles/): buying guides – the first airsoft gun, AEG vs GBB vs CO2 vs HPA, BBs, LiPo batteries, eye protection "
        f"(also in [Czech]({site}/clanky/), [Slovak]({site}/sk/clanky/) and [German]({site}/de/ratgeber/))\n"
        f"- [Shops]({site}/shops): every compared shop and when its prices were last read\n"
        f"- [About & contact]({site}/about)\n\n"
        "## Categories\n\n"
        + "".join(f"- [{label}]({site}/?cat={g})\n" for g, (label, _icon, _subs) in GROUPS.items())
        + "\n## Product pages\n\n"
        f"Each product has a page at {site}/product/<id> with every shop's price, stock and price history. "
        f"All of them are listed in {site}/sitemap.xml.\n", encoding="utf-8")
    (out / "_redirects").write_text("/product/*  /product  200\n", encoding="utf-8")
    # /product/<id> through a small worker that gives the shell the product's own title, description and
    # a plain summary for search engines (static/product_worker.js); every other address stays static.
    # _headers may not reach responses a worker sends, so it sets the same page headers itself.
    page_headers = {"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY",
                    "Referrer-Policy": "strict-origin-when-cross-origin",
                    "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=()",
                    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
                    "Cross-Origin-Opener-Policy": "same-origin", "Content-Security-Policy": page_csp,
                    "Cache-Control": "public, max-age=0, must-revalidate"}
    worker = (HERE / "static" / "product_worker.js").read_text(encoding="utf-8")
    for key, value in (("NAMES", cs_names), ("GROUP_OF", GROUP_OF), ("SITE", site), ("HEADERS", page_headers)):
        worker = worker.replace(f"/*{key}*/" + ("{}" if key != "SITE" else '"https://www.compairsoft.eu"'), "/*" + key + "*/" + json.dumps(value, ensure_ascii=False), 1)
    (out / "_worker.js").write_text(worker, encoding="utf-8")
    (out / "_routes.json").write_text(json.dumps({"version": 1, "include": ["/product/*"], "exclude": []}), encoding="utf-8")
    hosts = [h for h in (settings.get("image_hosts") or []) if safe_url(h)][:3]
    preconnect = f"  Link: {', '.join(f'<{h.rstrip(chr(47))}>; rel=preconnect' for h in hosts)}\n" if hosts else ""
    (out / "_headers").write_text(
        # "!" drops Cloudflare's default "Access-Control-Allow-Origin: *": nothing here is meant to be
        # read by other sites' scripts (the photos come from our own image projects, loaded as <img>).
        "/*\n  ! Access-Control-Allow-Origin\n  X-Content-Type-Options: nosniff\n  X-Frame-Options: DENY\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()\n"
        "  Strict-Transport-Security: max-age=31536000; includeSubDomains\n"
        "  Cross-Origin-Opener-Policy: same-origin\n"
        f"  Content-Security-Policy: {page_csp}\n"
        # HTML pages: always revalidated. Cloudflare's JavaScript Detections, Rocket Loader and Email
        # Obfuscation are switched off for the zone (they insert inline scripts the CSP above blocks), so
        # HTML may be compressed; it used to carry "no-transform", which also stopped compression.
        # The photo servers are connected to early: one Link header (also sent as Early Hints) on pages only,
        # not <link> tags as well, which made browsers see each one twice. Not on /index.html: the home page
        # matches "/" too, and Pages would send the header once per matching rule.
        + "".join(f"{path}\n  Cache-Control: public, max-age=0, must-revalidate\n{'' if path == '/index.html' else preconnect}"
                  for path in ("/", "/index.html", "/product", "/product/*", "/shops", "/privacy", "/about", "/404.html",
                               "/slevy", "/nejlevnejsi", "/nejlevnejsi/", "/nejlevnejsi/*", "/clanky", "/clanky/", "/clanky/*",
                               "/sk/clanky/", "/sk/clanky/*", "/en/articles/", "/en/articles/*", "/de/ratgeber/", "/de/ratgeber/*"))
        + "/data/*\n  Cache-Control: public, max-age=600\n"
        "/static/*\n  Cache-Control: public, max-age=31536000, immutable\n", encoding="utf-8")
    if settings.get("image_hosts"):  # always written, so the photo deploy steps find their folders
        export_buckets(settings, out.parent / (out.name + "-images"))
    log.info("Photos: %d products use a cached copy", sum(1 for c in cards.values() if c["i"] in set(_THUMBS.values())))
    files = sum(1 for f in out.rglob("*") if f.is_file())
    log.info("Exported %d products as %d files to %s", len(products), files, out)
