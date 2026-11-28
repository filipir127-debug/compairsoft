"""Group offers from different shops into products.

1. Offers with the same EAN are the same product.
2. Offers with an identical normalised title are the same product.
3. Remaining groups in the same category (or where one side is 'other') are fuzzy-matched by title, but only if
   - the similarity is >= threshold,
   - both titles contain exactly the same numbers (so "M4 120 rds" never merges
     with "M4 300 rds", or "SA-E05" with "SA-E07"),
   - they don't name different colours (black vs tan),
   - the two groups don't already contain an offer from the same shop
     (a shop listing two items means they are different variants).
4. Never merged, whatever the EAN or title says: different pack sizes ("1 ks" vs "set 5 ks"), two different
   brands named in the titles (UHC vs G&G BBs), or prices more than MAX_PRICE_RATIO apart (a shop reusing
   one EAN for a magazine and for cartridges).
"""
from __future__ import annotations

import hashlib
import re
import sqlite3
from collections import Counter, defaultdict

import numpy as np
from rapidfuzz import fuzz, process

from .text import colors, numbers, strip_accents


MAX_PRICE_RATIO = 3.0


class _UF:
    def __init__(self, n: int):
        self.p = list(range(n))

    def find(self, a: int) -> int:
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def union(self, a: int, b: int) -> int:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[max(ra, rb)] = min(ra, rb)
        return min(ra, rb)


# Pieces in a pack: "5ks", "set 4ks", "balení 10", "10x černá bombička", "…, 20x", "karton 20x1kg".
# Up to 200: larger counts are BBs in a bag ("4000ks"), not packs.
_PACK = re.compile(r"(?<![\d.,])(\d{1,3})\s*(?:ks|kus\w*|pcs|pack)\b|\b(?:set|balen\w*|sada|karton)\s*(?:po\s*)?(\d{1,3})\b"
                   r"|^\s*(\d{1,3})\s*x\s|\b(\d{1,3})\s*x\s*$|(?<![\d.,])(\d{1,3})\s*x\s*1\s*kg\b")
_NOT_BRANDS = {"airsoft", "army", "tactical", "military", "original", "ostatni", "ostatní", "nezadano", "no name", "noname",
               "unbranded", "generic", "ostatni znacky", "ruzne", "bez znacky", "made in china", "oem", "replika"}


def pack_size(title: str) -> int:
    t = strip_accents(title.lower())
    for m in _PACK.finditer(t):
        n = int(next(g for g in m.groups() if g))
        if 1 <= n <= 200:
            return n
    return 1


def _brand_finder(offers: list[dict]):
    """Brands named in titles: every brand a shop's feed gives for 3+ offers (G&G, UHC, Specna Arms…)."""
    seen = Counter(strip_accents((o.get("brand") or "").strip().lower()) for o in offers)
    names = sorted((b for b, n in seen.items() if n >= 3 and len(b) >= 2 and b not in _NOT_BRANDS), key=len, reverse=True)
    if not names:
        return lambda t: frozenset()
    rx = re.compile(r"(?<![a-z0-9&])(" + "|".join(map(re.escape, names)) + r")(?![a-z0-9&])")
    return lambda t: frozenset(rx.findall(strip_accents(t.lower())))


def _similarity(queries: list[str], choices: list[str], threshold: int) -> np.ndarray:
    """Word-order independent similarity that tolerates one shop adding a few extra words
    ("Specna Arms M4 mid-cap" vs "M4 mid-cap"). Uses two native rapidfuzz passes."""
    sort = process.cdist(queries, choices, scorer=fuzz.token_sort_ratio, workers=-1, dtype=np.uint8)
    subset = process.cdist(queries, choices, scorer=fuzz.token_set_ratio, workers=-1, dtype=np.uint8)
    # A short title being a subset of a long one ("AK-74" vs "AK-74 fire selector") is not a match.
    qn = np.array([len(t.split()) for t in queries])[:, None]
    cn = np.array([len(t.split()) for t in choices])[None, :]
    comparable = np.minimum(qn, cn) >= 0.6 * np.maximum(qn, cn)
    score = np.maximum(sort, np.where(comparable, subset.astype(np.int16) - 4, 0)).astype(np.uint8)
    score[score < threshold] = 0
    return score


def cluster(offers: list[dict], threshold: int = 90, chunk: int = 2000) -> list[int]:
    """Return a group index (root) for each offer."""
    n = len(offers)
    uf = _UF(n)
    packs = [pack_size(o.get("title") or o["norm_title"]) for o in offers]
    find_brands = _brand_finder(offers)
    brands = [find_brands(o.get("title") or o["norm_title"]) for o in offers]

    def compatible(a: int, b: int) -> bool:
        if packs[a] != packs[b] or (brands[a] and brands[b] and not brands[a] & brands[b]):
            return False
        pa, pb = offers[a].get("price_base") or 0, offers[b].get("price_base") or 0
        return not (pa > 0 and pb > 0 and max(pa, pb) > MAX_PRICE_RATIO * min(pa, pb))

    first_by: dict[tuple, list[int]] = {}
    for i, o in enumerate(offers):
        for key in (("ean", o["ean"]) if o["ean"] else None, ("t", o["category"], o["norm_title"])):
            if key is None:
                continue
            # join the first earlier offer with this key that fits (a reused EAN can stand for two products)
            for j in first_by.setdefault(key, []):
                if compatible(j, i):
                    uf.union(j, i)
                    break
            else:
                first_by[key].append(i)

    shops: dict[int, set] = defaultdict(set)
    for i, o in enumerate(offers):
        shops[uf.find(i)].add(o["shop_id"])

    by_cat: dict[str, list[int]] = defaultdict(list)
    for i in range(n):
        if uf.find(i) == i:
            by_cat[offers[i]["category"]].append(i)
    others = by_cat.pop("other", [])
    buckets = [roots + others for roots in by_cat.values()] + [others]

    pairs: dict[tuple[int, int], float] = {}
    for roots in buckets:
        if len(roots) < 2:
            continue
        titles = [offers[r]["norm_title"] for r in roots]
        nums = [numbers(t) for t in titles]
        cols = [colors(t) for t in titles]
        for start in range(0, len(roots), chunk):
            m = _similarity(titles[start:start + chunk], titles, threshold)
            for a, b in zip(*m.nonzero()):
                a += start
                if (a < b and nums[a] == nums[b] and (not cols[a] or not cols[b] or cols[a] == cols[b])
                        and compatible(roots[a], roots[b])):
                    pairs[(roots[a], roots[b])] = int(m[a - start, b])

    prices: dict[int, tuple[float, float]] = {}
    for i, o in enumerate(offers):
        r, p = uf.find(i), o.get("price_base") or 0
        lo, hi = prices.get(r, (p, p))
        prices[r] = (min(lo, p), max(hi, p))

    for (a, b), _ in sorted(pairs.items(), key=lambda kv: -kv[1]):
        ra, rb = uf.find(a), uf.find(b)
        if ra == rb or shops[ra] & shops[rb]:
            continue
        lo, hi = min(prices[ra][0], prices[rb][0]), max(prices[ra][1], prices[rb][1])
        if lo > 0 and hi > MAX_PRICE_RATIO * lo:  # a gun and its spare part are not the same product
            continue
        r = uf.union(ra, rb)
        shops[r] = shops[ra] | shops[rb]
        prices[r] = (lo, hi)

    return [uf.find(i) for i in range(n)]


PART_PRICE = {"guns": 400, "smgs": 400, "pistols": 250, "snipers": 700, "shotguns": 500}  # CZK


def _product_category(members: list[dict]) -> str:
    """Most common category among the shops; specific ones beat catch-alls ("pistols" over "guns")."""
    votes = Counter(m["category"] for m in members)
    for weak in ("other", "guns"):
        if len(votes) > 1:
            votes.pop(weak, None)
    found = votes.most_common(1)[0][0] if votes else "other"
    # No real gun costs this little: "M4", "Glock" or "VSR" in a part's name fooled the rules.
    if max(m["price_base"] for m in members) < PART_PRICE.get(found, 0):
        return "parts"
    return found


def rebuild_products(conn: sqlite3.Connection, threshold: int = 90) -> int:
    rows = [dict(r) for r in conn.execute(
        "SELECT id, shop_id, title, norm_title, ean, brand, image, category, price_base, in_stock "
        "FROM offers WHERE active = 1 AND price_base > 0")]  # 0 Kč: configurators ("Build your Setup!"), placeholders
    groups: dict[int, list[dict]] = defaultdict(list)
    for o, root in zip(rows, cluster(rows, threshold)):
        groups[root].append(o)

    products, assignments = [], []
    used: set[str] = set()
    # Process groups in a stable order so a colliding id is resolved the same way on every run.
    for members in sorted(groups.values(), key=lambda ms: min(m["id"] for m in ms)):
        # One offer per shop: a shop listing the same item twice shows its best one.
        best: dict[int, dict] = {}
        for m in sorted(members, key=lambda m: (not m["in_stock"], m["price_base"])):
            best.setdefault(m["shop_id"], m)
        members = list(best.values())
        eans = sorted({m["ean"] for m in members if m["ean"]})
        anchor = f"ean:{eans[0]}" if eans else "t:" + min(m["norm_title"] for m in members)
        pid = hashlib.sha1(anchor.encode()).hexdigest()[:12]
        if pid in used:
            # Two groups can share an anchor (same title, kept apart by category or by the
            # same-shop rule). Without this, one would overwrite the other in `products`
            # while both groups' offers pointed at the survivor.
            anchor += "|" + str(min(m["id"] for m in members))
            pid = hashlib.sha1(anchor.encode()).hexdigest()[:12]
        used.add(pid)
        cheapest = min(members, key=lambda m: m["price_base"])
        # The most common title wins; ties go to the longest (usually the most descriptive).
        title = max(Counter(m["title"] for m in members).items(), key=lambda kv: (kv[1], len(kv[0])))[0]
        prices = [m["price_base"] for m in members]
        products.append((
            pid, title, cheapest["norm_title"],
            _product_category(members),
            next((m["brand"] for m in members if m["brand"]), None),
            next((m["image"] for m in members if m["image"]), None),
            eans[0] if eans else None,
            min(prices), max(prices),
            len({m["shop_id"] for m in members}),
            len({m["shop_id"] for m in members if m["in_stock"]}),
        ))
        assignments.extend((pid, m["id"]) for m in members)

    with conn:
        conn.execute("DELETE FROM products")
        conn.executemany("INSERT OR REPLACE INTO products VALUES (?,?,?,?,?,?,?,?,?,?,?)", products)
        conn.execute("UPDATE offers SET product_id = NULL")
        conn.executemany("UPDATE offers SET product_id = ? WHERE id = ?", assignments)
    return len(products)
