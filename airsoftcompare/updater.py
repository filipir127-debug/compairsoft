"""Download every configured shop and store its offers."""
from __future__ import annotations

import logging
import re
import sqlite3
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta

from . import db as dbmod
from .categories import categorize
from .matching import rebuild_products
from .sources import feed, sitemap
from .sources.common import Fetcher, Offer
from .text import normalize

log = logging.getLogger(__name__)
_write_lock = threading.Lock()
_warned_currencies: set[str] = set()


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _shop_id(conn: sqlite3.Connection, shop: dict) -> int:
    with _write_lock, conn:
        conn.execute("INSERT INTO shops(name, url, type) VALUES (?,?,?) "
                     "ON CONFLICT(name) DO UPDATE SET url = excluded.url, type = excluded.type",
                     (shop["name"], shop.get("url"), shop.get("type")))
        return conn.execute("SELECT id FROM shops WHERE name = ?", (shop["name"],)).fetchone()[0]


def save_offer(conn: sqlite3.Connection, shop_id: int, o: Offer, rates: dict, day: str | None = None) -> None:
    rate = rates.get(o.currency.upper())
    cur = o.currency.upper()
    if o.price is not None and not rate and cur not in _warned_currencies and len(_warned_currencies) < 50:
        _warned_currencies.add(cur)
        if re.fullmatch(r"[A-Z]{3}", cur):  # the value comes from the shop: don't echo junk into the log
            log.warning("No exchange rate for %s in settings.exchange_rates; such offers are not compared.", cur)
        else:
            log.warning("Offer with an invalid currency code %r ignored in comparisons.", cur[:10])
    price_base = round(o.price * rate, 2) if (o.price is not None and rate) else None
    shipping = round(o.shipping * rate, 2) if (o.shipping is not None and rate) else None
    now = _now()
    with _write_lock, conn:
        conn.execute("""
            INSERT INTO offers (shop_id, url, title, norm_title, price, currency, price_base, in_stock,
                                ean, brand, image, shop_category, category, active, first_seen, updated_at, shipping)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,1,?,?,?)
            ON CONFLICT(shop_id, url) DO UPDATE SET
                title=excluded.title, norm_title=excluded.norm_title, price=excluded.price,
                currency=excluded.currency, price_base=excluded.price_base, in_stock=excluded.in_stock,
                ean=COALESCE(excluded.ean, offers.ean), brand=COALESCE(excluded.brand, offers.brand),
                image=COALESCE(excluded.image, offers.image), shop_category=excluded.shop_category,
                category=excluded.category, active=1, updated_at=excluded.updated_at, shipping=excluded.shipping
        """, (shop_id, o.url, o.title, normalize(o.title), o.price, o.currency, price_base,
              None if o.in_stock is None else int(o.in_stock), o.ean, o.brand, o.image,
              o.shop_category, categorize(o.title, o.shop_category), now, now, shipping))
        if price_base is not None:
            oid = conn.execute("SELECT id FROM offers WHERE shop_id=? AND url=?", (shop_id, o.url)).fetchone()[0]
            conn.execute("INSERT OR REPLACE INTO price_history VALUES (?,?,?)",
                         (oid, day or date.today().isoformat(), price_base))


NONPRODUCT_DAYS = 14   # a page without a product is read again after this long (it may have become one)


def update_shop(conn: sqlite3.Connection, shop: dict, settings: dict) -> tuple[int, str]:
    shop_id = _shop_id(conn, shop)
    fetcher = Fetcher(settings["user_agent"], float(shop.get("request_delay", settings["request_delay"])),
                      float(shop.get("timeout", settings["timeout"])), settings["respect_robots"])
    currency = shop.get("currency", settings["base_currency"])
    started = _now()
    count = 0
    misses: list[str] = []
    listed: list[int] = []
    try:
        if shop.get("type") == "feed":
            offers = feed.read_feed(fetcher, shop["feed_url"], currency)
        elif shop.get("type") == "sitemap":
            cutoff = (datetime.now() - timedelta(hours=settings["recrawl_hours"])).isoformat(timespec="seconds")
            fresh = {r[0] for r in conn.execute(
                "SELECT url FROM offers WHERE shop_id = ? AND active = 1 AND updated_at > ? AND in_stock IS NOT NULL", (shop_id, cutoff))}
            since = (datetime.now() - timedelta(days=NONPRODUCT_DAYS)).isoformat(timespec="seconds")
            fresh |= {r[0] for r in conn.execute(
                "SELECT url FROM nonproduct_pages WHERE shop_id = ? AND seen > ?", (shop_id, since))}
            # Never-read pages first, then the ones read longest ago: a run that can't get through the whole
            # sitemap (a big shop, or one that limits how many pages we may read) moves on through it
            # instead of re-reading its first part every time.
            last_read = dict(conn.execute("SELECT url, updated_at FROM offers WHERE shop_id = ?", (shop_id,)).fetchall())
            last_read.update(conn.execute("SELECT url, seen FROM nonproduct_pages WHERE shop_id = ?", (shop_id,)).fetchall())
            offers = sitemap.crawl(fetcher, shop, currency, skip=fresh.__contains__,
                                   on_miss=misses.append, on_total=listed.append, order=lambda u: last_read.get(u, ""))
        else:
            raise ValueError(f"unknown shop type {shop.get('type')!r} (use 'feed' or 'sitemap')")

        suffix = _suffix(shop)
        for o in offers:
            o.title = suffix.sub("", o.title)
            save_offer(conn, shop_id, o, settings["exchange_rates"])
            count += 1
            if count % 500 == 0:
                log.info("%s: %d offers…", shop["name"], count)
            if settings.get("live_rematch", True) and time.monotonic() - _last_match[0] > REMATCH_EVERY:
                _rematch(conn, settings)

        with _write_lock, conn:
            if shop.get("type") == "feed" and count:
                # A feed is the complete catalogue: anything missing from it is gone.
                conn.execute("UPDATE offers SET active = 0 WHERE shop_id = ? AND updated_at < ?", (shop_id, started))
            elif shop.get("type") == "sitemap":
                # Pages not seen for a week are treated as removed.
                week = (datetime.now() - timedelta(days=7)).isoformat(timespec="seconds")
                conn.execute("UPDATE offers SET active = 0 WHERE shop_id = ? AND updated_at < ?", (shop_id, week))
        if misses and (count or len(misses) < 50):  # no product at all: more likely a block page than a catalogue
            with _write_lock, conn:
                conn.executemany("INSERT OR REPLACE INTO nonproduct_pages (shop_id, url, seen) VALUES (?,?,?)",
                                 [(shop_id, m, started) for m in misses])
        status = f"ok: {count} offers read"
        if shop.get("type") == "feed":
            _last_match[0] = 0.0  # a whole catalogue just arrived: match it on the next chance
    except Exception as e:  # keep other shops running
        log.exception("%s failed", shop["name"])
        status = f"error: {e}"

    with _write_lock, conn:
        total = conn.execute("SELECT COUNT(*) FROM offers WHERE shop_id = ? AND active = 1", (shop_id,)).fetchone()[0]
        conn.execute("UPDATE shops SET last_update = ?, last_status = ?, offer_count = ? WHERE id = ?",
                     (_now(), status, total, shop_id))
        # Catalogue size: a feed is the whole catalogue; a crawled shop lists its pages in the sitemap,
        # minus pages known to hold no product (until the first full pass, a few of those still count).
        if shop.get("type") == "feed" and status.startswith("ok"):
            conn.execute("UPDATE shops SET catalog = ? WHERE id = ?", (total, shop_id))
        elif listed:
            since = (datetime.now() - timedelta(days=NONPRODUCT_DAYS)).isoformat(timespec="seconds")
            known = conn.execute("SELECT COUNT(*) FROM nonproduct_pages WHERE shop_id = ? AND seen > ?", (shop_id, since)).fetchone()[0]
            conn.execute("UPDATE shops SET catalog = ? WHERE id = ?", (max(total, listed[-1] - known), shop_id))
    log.info("%s: %s", shop["name"], status)
    return count, status


def _suffix(shop: dict) -> re.Pattern:
    """Site clutter to cut from titles: " - ShopName.cz" plus the shop's own `title_strip` regex."""
    parts = [rf"\s*[-|–]\s*{re.escape(shop['name'])}(\.[a-z]{{2,3}})?\s*$"]
    if shop.get("title_strip"):
        parts.insert(0, shop["title_strip"])
    return re.compile("|".join(f"(?:{p})" for p in parts), re.I)


def _refresh_titles(conn: sqlite3.Connection, shops: list[dict]) -> None:
    """Re-apply title cleanup and categories to stored offers (rules may have changed)."""
    suffixes = {s["name"]: _suffix(s) for s in shops}
    rows = conn.execute("SELECT o.id, o.title, o.shop_category, s.name FROM offers o JOIN shops s ON s.id = o.shop_id").fetchall()
    updates = []
    for r in rows:
        title = suffixes[r["name"]].sub("", r["title"]) if r["name"] in suffixes else r["title"]
        updates.append((title, normalize(title), categorize(title, r["shop_category"]), r["id"]))
    with _write_lock, conn:
        conn.executemany("UPDATE offers SET title = ?, norm_title = ?, category = ? WHERE id = ?", updates)


REMATCH_EVERY = 15 * 60  # seconds; matching tens of thousands of offers takes a while
_last_match = [0.0]


def _rematch(conn: sqlite3.Connection, settings: dict) -> None:
    with _write_lock:
        _last_match[0] = time.monotonic()
        n = rebuild_products(conn, settings["match_threshold"])
    log.info("Matched offers into %d products.", n)


def _hide_unlisted_shops(conn: sqlite3.Connection, shops: list[dict]) -> None:
    """Offers of shops removed from shops.yaml (or set `enabled: false`) leave the comparison.
    Nothing is deleted: re-enabling the shop brings them back on its next update."""
    names = [s["name"] for s in shops]
    if not names:  # most likely a broken shops.yaml; hiding everything would blank the site
        log.warning("No enabled shops in config; not hiding any offers.")
        return
    with _write_lock, conn:
        n = conn.execute(
            f"UPDATE offers SET active = 0 WHERE active = 1 AND shop_id NOT IN "
            f"(SELECT id FROM shops WHERE name IN ({','.join('?' * len(names))}))", names).rowcount
    if n:
        log.info("Hid %d offers of shops no longer in the config.", n)


def _drop_unlicensed_photos(conn: sqlite3.Connection, shops: list[dict], settings: dict) -> None:
    """Shops with `photos: false` (their terms forbid using their pictures without written permission):
    their offers keep no photo, so a product shows another shop's photo or the category picture, and
    cached copies of their photos are deleted so they are no longer published."""
    names = [s["name"] for s in shops if s.get("photos") is False]
    if not names:
        return
    from .images import thumb_name, thumbs_dir
    marks = ",".join("?" * len(names))
    with _write_lock, conn:
        urls = [r[0] for r in conn.execute(
            f"SELECT DISTINCT image FROM offers WHERE image IS NOT NULL AND shop_id IN (SELECT id FROM shops WHERE name IN ({marks}))", names)]
        conn.execute(f"UPDATE offers SET image = NULL WHERE shop_id IN (SELECT id FROM shops WHERE name IN ({marks}))", names)
    if not urls:
        return
    still = {r[0] for r in conn.execute("SELECT DISTINCT image FROM offers WHERE image IS NOT NULL")}
    folder, gone = thumbs_dir(settings), 0
    for url in urls:
        if url in still:
            continue
        f = folder / thumb_name(url)
        if f.exists():
            f.unlink()
            gone += 1
    log.info("Photos of %s not used (photos: false); %d offers cleared, %d cached copies deleted.", ", ".join(names), len(urls), gone)


def update_all(cfg: dict, only: list[str] | None = None, max_minutes: float | None = None,
               batch: bool = False) -> None:
    """batch=True (scheduled jobs): match products once at the end instead of while crawling."""
    settings = {**cfg["settings"], "live_rematch": not batch}
    from .rates import current_rates
    _, settings["exchange_rates"] = current_rates(settings)  # today's ČNB rates for foreign-currency shops
    conn = dbmod.connect(settings["database"])
    shops = [s for s in cfg["shops"] if not only or s["name"] in only]
    if not shops:
        log.warning("No enabled shops in config.")
    _hide_unlisted_shops(conn, cfg["shops"])
    _drop_unlicensed_photos(conn, cfg["shops"], settings)
    if max_minutes is not None:
        deadline = time.time() + max_minutes * 60
        shops = [{**s, "deadline": deadline} for s in shops]
    _refresh_titles(conn, cfg["shops"])
    if not batch:
        _rematch(conn, settings)
    with ThreadPoolExecutor(max_workers=max(1, int(settings["parallel_shops"]))) as pool:
        list(pool.map(lambda s: update_shop(conn, s, settings), shops))
    _drop_unlicensed_photos(conn, cfg["shops"], settings)   # the crawl just stored their photos again
    _rematch(conn, settings)
