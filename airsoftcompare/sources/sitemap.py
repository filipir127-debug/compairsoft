"""Crawl a shop through its sitemap and read schema.org Product data from each page.

Nearly every modern e-shop (Shoptet, Shopify, WooCommerce, PrestaShop, Magento,
Upgates…) embeds JSON-LD `Product` data for Google, so one generic parser covers
most shops without any per-shop code.
"""
from __future__ import annotations

import json
import logging
import re
import time
from html import unescape
from typing import Callable, Iterable, Iterator
from urllib.parse import urljoin, urlsplit

from lxml import etree, html

from .common import Fetcher, Offer, clean_ean, parse_availability, parse_currency, parse_price, safe_url

log = logging.getLogger(__name__)


# ---------------------------------------------------------------- sitemaps

def find_sitemaps(fetcher: Fetcher, base_url: str) -> list[str]:
    r = fetcher.get(urljoin(base_url, "/robots.txt"), check_robots=False)
    found = []
    if r is not None:
        found = [line.split(":", 1)[1].strip() for line in r.text.splitlines()
                 if line.lower().startswith("sitemap:")]
    return found or [urljoin(base_url, "/sitemap.xml")]


# See feed.parse_feed: huge_tree needs entity expansion switched off.
_XML_PARSER = etree.XMLParser(recover=True, huge_tree=True, resolve_entities=False, no_network=True, load_dtd=False)


def iter_sitemap(fetcher: Fetcher, url: str, depth: int = 0) -> Iterator[str]:
    data = fetcher.get_bytes(url, check_robots=False)
    if not data or depth > 4:
        return
    try:
        root = etree.fromstring(data, parser=_XML_PARSER)
    except etree.XMLSyntaxError:
        return
    if root is None:
        return
    is_index = etree.QName(root).localname == "sitemapindex"
    # Only <url><loc> (or <sitemap><loc>): Shoptet and others also list every product photo as
    # <image:image><image:loc>, which are not pages.
    parent = "sitemap" if is_index else "url"
    locs = [el.text.strip() for el in root.iter(etree.Element)  # elements only: skips entity refs, comments
            if etree.QName(el).localname == "loc" and el.text
            and el.getparent() is not None and etree.QName(el.getparent()).localname == parent]
    for loc in locs:
        if is_index:
            yield from iter_sitemap(fetcher, loc, depth + 1)
        else:
            yield loc


# ---------------------------------------------------------------- product pages

def _walk(obj) -> Iterator[dict]:
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            yield from _walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk(v)


def _is_type(node: dict, name: str) -> bool:
    t = node.get("@type")
    return t == name or (isinstance(t, list) and name in t)


def _first(v):
    if isinstance(v, list):
        return v[0] if v else None
    return v


def _text(v):
    v = _first(v)
    if isinstance(v, dict):
        return v.get("name") or v.get("url") or v.get("@id")
    return v


def _offer_from_jsonld(node: dict, page_url: str, default_currency: str) -> Offer | None:
    name = node.get("name")
    offers = [o for o in _walk(node.get("offers") or []) if _is_type(o, "Offer") or _is_type(o, "AggregateOffer") or "price" in o]
    price = currency = avail = None
    for o in offers:
        spec = _first(o.get("priceSpecification"))
        p = parse_price(o.get("price") or o.get("lowPrice") or (spec.get("price") if isinstance(spec, dict) else None))
        if p is not None and (price is None or p < price):
            price, currency, avail = p, o.get("priceCurrency"), o.get("availability")
    if not name or price is None:
        return None
    ean = next((node.get(k) for k in ("gtin13", "gtin", "ean", "gtin14", "gtin12", "gtin8") if node.get(k)), None)
    return Offer(
        url=page_url,
        title=str(name).strip(),
        price=price,
        currency=(currency or default_currency).upper(),
        in_stock=parse_availability(avail),
        ean=clean_ean(ean),
        brand=_text(node.get("brand")),
        image=safe_url(_text(node.get("image")), page_url),
        shop_category=_text(node.get("category")),
    )


def _availability(doc, declared) -> bool | None:
    found = parse_availability(declared)
    if found is None:
        # PrestaShop shows the main product's stock as text in #availability_value.
        text = doc.xpath('normalize-space(//*[@id="availability_value"])')
        found = parse_availability(text) if text else None
    return found


def _microdata_props(scope) -> dict[str, str]:
    """itemprop values of one itemscope, skipping nested products (related-item carousels)."""
    props: dict[str, str] = {}
    for el in scope.iter():
        if el is scope or not isinstance(el.tag, str) or not el.get("itemprop"):
            continue
        owner = el.getparent()
        while owner is not None and owner is not scope and "Product" not in (owner.get("itemtype") or ""):
            owner = owner.getparent()
        if owner is not scope:
            continue
        value = el.get("content") or el.get("href") or el.get("src") or el.text_content()
        for name in el.get("itemprop").split():
            props.setdefault(name, " ".join(value.split()))
    return props


def _offer_from_microdata(doc, page_url: str, default_currency: str) -> Offer | None:
    products = doc.xpath('//*[@itemscope][contains(@itemtype, "schema.org/Product")]')
    if not products:
        return None
    # The page's own product holds the <h1>; others are related items.
    main = next((p for p in products if p.xpath('.//h1')), products[0])
    props = _microdata_props(main)
    if not props.get("name") or "price" not in props:
        return None
    title = props["name"]
    og = (doc.xpath('normalize-space(//meta[@property="og:title"]/@content)')
          or " ".join((doc.findtext(".//title") or "").split()))
    if og and title.lower() in og.lower():  # og:title often keeps brand / colour the name drops
        title = og
    return Offer(
        url=page_url,
        title=title,
        price=parse_price(props["price"]),
        currency=(props.get("priceCurrency") or parse_currency(props["price"], default_currency)).upper(),
        in_stock=_availability(doc, props.get("availability")),
        ean=clean_ean(props.get("gtin13") or props.get("gtin")),
        brand=props.get("brand") or None,
        image=safe_url(props.get("image"), page_url),
    )


_DETAIL = re.compile(r'"detail"\s*:\s*\{\s*"products"\s*:\s*(?=\[)')
_VIEW = re.compile(r'"event"\s*:\s*"product_view"')


def _offer_from_datalayer(doc, page_url: str, default_currency: str) -> Offer | None:
    """Shops with no schema.org data but a web-analytics data layer that describes the page's product
    (Actionshop): {"detail": {"products": [{"name", "brand", "priceWithVat", "availability", ...}]}}.
    Only the "detail" product counts; the lists of related products next to it are ignored."""
    decoder = json.JSONDecoder(strict=False)
    product = None
    for script in doc.xpath("//script[not(@src)]"):
        text = script.text or ""
        for m in _DETAIL.finditer(text):
            try:
                items, _ = decoder.raw_decode(text, m.end())
            except json.JSONDecodeError:
                continue
            first = items[0] if isinstance(items, list) and items and isinstance(items[0], dict) else None
            if first and first.get("name") and first.get("priceWithVat") is not None:
                product = first
                break
        if product:
            break
    if not product:
        return None
    price = parse_price(product["priceWithVat"])
    if price is None or price <= 0:
        return None
    # The product-view event lists the product's variants with their EANs; one EAN only when they agree.
    eans = set()
    for script in doc.xpath('//script[@type="application/json"]'):
        text = script.text or ""
        if _VIEW.search(text):
            try:
                eans = {str(p.get("ean") or "").strip() for p in json.loads(text, strict=False).get("products", [])} - {""}
            except (json.JSONDecodeError, AttributeError):
                eans = set()
            break
    image = doc.xpath('//meta[@property="og:image"]/@content')
    return Offer(
        url=page_url,
        title=" ".join(str(product["name"]).split()),
        price=price,
        currency=default_currency.upper(),
        in_stock=parse_availability(str(product.get("availability") or "").split(";")[0].split(":")[-1]),
        ean=clean_ean(eans.pop()) if len(eans) == 1 else None,
        brand=None if str(product.get("brand") or "").strip().lower() in ("", "neuvedeno", "nezadano", "n/a") else str(product["brand"]).strip(),
        image=safe_url(image[0].strip(), page_url) if image else None,
        shop_category=str(product.get("category") or "").replace("\\/", "/") or None,
    )


def extract_product(page: str | bytes, page_url: str, default_currency: str = "CZK") -> Offer | None:
    """Return the product on a page, or None when the page isn't a product page."""
    offer = _extract(page, page_url, default_currency)
    if offer:
        # "CM.513 Sport Line [CYMA] | Taiwangun": the shop's name after a bar is not part of the product's
        offer.title = unescape(offer.title)  # "E&amp;L" in some shops' JSON-LD
        offer.title = re.sub(r"\s+\|\s+[^|]{2,40}$", "", offer.title).strip() or offer.title
        if offer.brand:  # "CYMA FB4062G2SP | Available" -> "CYMA"
            words = offer.brand.split("|")[0].split()
            while len(words) > 1 and re.search(r"\d", words[-1]):
                words.pop()
            offer.brand = " ".join(words) or None
    return offer


def _extract(page: str | bytes, page_url: str, default_currency: str = "CZK") -> Offer | None:
    try:
        doc = html.fromstring(page)
    except (etree.ParserError, ValueError):
        return None

    # The same product is often reachable from several category paths; use the shop's canonical URL.
    canonical = doc.xpath('//link[@rel="canonical"]/@href')
    if canonical and urlsplit(canonical[0]).netloc == urlsplit(page_url).netloc:
        page_url = canonical[0].strip()

    for script in doc.xpath('//script[@type="application/ld+json"]'):
        raw = (script.text or "").strip()
        if not raw:
            continue
        try:
            data = json.loads(raw, strict=False)
        except json.JSONDecodeError:
            continue
        for node in _walk(data):
            if _is_type(node, "Product"):
                offer = _offer_from_jsonld(node, page_url, default_currency)
                if offer:
                    return offer

    offer = _offer_from_microdata(doc, page_url, default_currency)
    if offer:
        return offer

    offer = _offer_from_datalayer(doc, page_url, default_currency)
    if offer:
        return offer

    # Fallback: OpenGraph / microdata meta tags.
    def meta(*names):
        for n in names:
            v = doc.xpath(f'//meta[@property="{n}" or @name="{n}" or @itemprop="{n}"]/@content'
                          f' | //link[@itemprop="{n}"]/@href')
            if v:
                return v[0].strip()
        return None

    price_raw = meta("product:price:amount", "og:price:amount", "price")
    title = meta("og:title") or (doc.findtext(".//title") or "").strip()
    if price_raw is None or not title:
        return None
    return Offer(
        url=page_url,
        title=title,
        price=parse_price(price_raw),
        currency=(meta("product:price:currency", "og:price:currency", "priceCurrency")
                  or parse_currency(price_raw, default_currency)).upper(),
        in_stock=_availability(doc, meta("product:availability", "og:availability", "availability")),
        ean=clean_ean(meta("product:ean", "gtin13", "gtin")),
        brand=meta("product:brand", "og:brand", "brand"),
        image=safe_url(meta("og:image"), page_url),
    )


_MEDIA = re.compile(r"\.(jpe?g|png|webp|gif|svg|avif|pdf|mp4|zip)(\?|$)", re.I)


def _is_page(url: str, host: str) -> bool:
    """A page of the shop itself, not a photo, a document or another site (a CDN)."""
    parts = urlsplit(url)
    return parts.netloc.lower().removeprefix("www.") == host and not _MEDIA.search(parts.path)


BLOCKED_AFTER = 30   # this many pages in a row refused: the shop is limiting us; stop until the next run


def crawl(fetcher: Fetcher, shop: dict, default_currency: str = "CZK",
          skip: Callable[[str], bool] = lambda u: False, on_miss: Callable[[str], None] = lambda u: None,
          on_total: Callable[[int], None] = lambda n: None, order: Callable[[str], str] | None = None) -> Iterator[Offer]:
    """Yield offers found by walking the shop's sitemap(s). on_total gets the number of candidate pages
    (the whole list is read first); on_miss gets each page that was read but holds no product.
    order: sort key for the pages (e.g. when each was last read), so a run that can't read them all
    starts with the ones read longest ago instead of always the top of the sitemap."""
    sitemaps = shop.get("sitemap_urls") or ([shop["sitemap_url"]] if shop.get("sitemap_url") else None)
    sitemaps = sitemaps or find_sitemaps(fetcher, shop["url"])
    include = re.compile(shop["include"]) if shop.get("include") else None
    exclude = re.compile(shop["exclude"]) if shop.get("exclude") else None
    max_pages = int(shop.get("max_pages", 3000))

    host = urlsplit(shop["url"]).netloc.lower().removeprefix("www.")
    # unique_slug: read each product once when the shop lists it at several addresses. true / "last": the
    # same product under several category paths (key: last path part); "first": one page per size or
    # colour below the product's own address (key: first path part).
    mode = shop.get("unique_slug")
    if mode == "first":
        key = lambda u: urlsplit(u).path.strip("/").split("/", 1)[0]
    elif mode:
        key = lambda u: u.rstrip("/").rsplit("/", 1)[-1]
    else:
        key = lambda u: u
    seen: set[str] = set()
    urls: list[str] = []
    for sm in sitemaps:
        for url in iter_sitemap(fetcher, sm):
            if key(url) in seen or not _is_page(url, host) or (include and not include.search(url)) or (exclude and exclude.search(url)):
                continue
            seen.add(key(url))
            if shop.get("url_query"):  # e.g. "___store=en": the shop's English version of the page
                url += ("&" if "?" in url else "?") + shop["url_query"]
            urls.append(url)
    if order:
        urls.sort(key=order)   # stable: sitemap order among equals
    on_total(len(urls))
    fetched = refused = 0
    for url in urls:
        if skip(url):
            continue
        if fetched >= max_pages:
            log.info("%s: reached max_pages=%d", shop["name"], max_pages)
            return
        if shop.get("deadline") and time.time() > shop["deadline"]:
            log.info("%s: time budget used up after %d pages; continuing next run", shop["name"], fetched)
            return
        fetched += 1
        r = fetcher.get(url)
        if r is None:
            refused += 1
            if refused == 1:
                log.info("%s: %s answered %s", shop["name"], url, fetcher.last_status)
            if refused >= BLOCKED_AFTER:
                log.warning("%s: %d pages in a row refused (last: %s) after %d pages; stopping until the next run",
                            shop["name"], refused, fetcher.last_status, fetched)
                return
            continue
        refused = 0
        offer = extract_product(r.content, r.url, default_currency)
        if offer:
            if shop.get("url_query"):
                offer.url = url  # keep the language: the canonical address drops it
            yield offer
        else:
            on_miss(url)


def probe_feed_urls(base_url: str) -> Iterable[str]:
    for path in ("/heureka.xml", "/heureka/export/products.xml", "/export/heureka.xml",
                 "/zbozi.xml", "/feed/heureka.xml", "/google.xml", "/export/products.xml",
                 "/feeds/heureka.xml", "/xml/heureka.xml"):
        yield urljoin(base_url, path)
