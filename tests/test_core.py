import pytest
from airsoftcompare.categories import categorize
from airsoftcompare.matching import cluster
from airsoftcompare.sources.common import clean_ean, parse_availability, parse_price
from airsoftcompare.sources.feed import parse_feed
from airsoftcompare.sources.sitemap import extract_product
from airsoftcompare.text import normalize


def test_parse_price():
    assert parse_price("1 299 Kč") == 1299
    assert parse_price("1\xa0299,00 Kč") == 1299
    assert parse_price("1.299,50 €") == 1299.5
    assert parse_price("1299.00 CZK") == 1299
    assert parse_price("1,299.00") == 1299
    assert parse_price("12.990") == 12990
    assert parse_price("49,9") == 49.9
    assert parse_price(349) == 349
    assert parse_price("zdarma") is None


def test_availability_and_ean():
    assert parse_availability("0") is True
    assert parse_availability("https://schema.org/InStock") is True
    assert parse_availability("out_of_stock") is False
    assert parse_availability("Není skladem") is False
    assert parse_availability("14") is False
    assert clean_ean("723758081501") == "0723758081501"
    assert clean_ean("0000000000000") is None


def test_categories():
    assert categorize("Valken Tango maska - černá") == "masks"
    assert categorize("Sumka na zásobník M4") == "pouches"
    assert categorize("Mid-cap zásobník M4 140 ran") == "magazines"
    assert categorize("Kolimátor T1 Red Dot") == "reddots"
    assert categorize("Pistole Glock 17 GBB green gas") == "pistols"
    assert categorize("Green gas Nimrod 500 ml") == "gas"
    assert categorize("Gearbox V2 pro M4") == "parts"
    assert categorize("Specna Arms SA-E05 EDGE", "Airsoftové zbraně | Útočné pušky") == "guns"
    assert categorize("Něco neznámého") == "other"


def _offers(*rows):
    return [dict(shop_id=s, ean=e, norm_title=normalize(t), category=categorize(t)) for s, t, e in rows]


def test_matching_merges_variants_of_same_name():
    groups = cluster(_offers(
        (1, "Valken Tango maska - černá", None),
        (2, "Maska Valken Tango Black", None),
        (3, "VALKEN Tango Mask black", None),
    ))
    assert len(set(groups)) == 1


def test_matching_respects_numbers_colors_and_shops():
    groups = cluster(_offers(
        (1, "M4 Mid-Cap zásobník 120 ran", None),
        (2, "M4 Mid-Cap magazine 140 rds", None),
        (3, "FAST helma - černá", None),
        (4, "FAST helmet - tan", None),
        (5, "Specna Arms SA-E05 EDGE", None),
        (5, "Specna Arms SA-E05 EDGE black", None),  # same shop twice → different variants
    ))
    assert len(set(groups)) == 6


def test_matching_by_ean():
    groups = cluster(_offers((1, "Something", "5902543178017"), (2, "Totally different name", "5902543178017")))
    assert groups[0] == groups[1]


def test_heureka_and_google_feeds():
    heureka = b"""<?xml version="1.0"?><SHOP><SHOPITEM><PRODUCTNAME>Maska X</PRODUCTNAME>
      <URL>https://a.cz/x</URL><PRICE_VAT>690</PRICE_VAT><EAN>723758081501</EAN><DELIVERY_DATE>0</DELIVERY_DATE>
      </SHOPITEM></SHOP>"""
    (o,) = parse_feed(heureka)
    assert (o.title, o.price, o.in_stock, o.ean) == ("Maska X", 690, True, "0723758081501")

    google = b"""<rss xmlns:g="http://base.google.com/ns/1.0"><channel><item>
      <g:title>Mask Y</g:title><g:link>https://b.sk/y</g:link><g:price>27.60 EUR</g:price>
      <g:availability>out of stock</g:availability></item></channel></rss>"""
    (o,) = parse_feed(google)
    assert (o.title, o.price, o.currency, o.in_stock) == ("Mask Y", 27.6, "EUR", False)


def test_jsonld_product_page():
    page = """<html><head><script type="application/ld+json">
      {"@context":"https://schema.org","@graph":[{"@type":"WebPage"},{"@type":"Product","name":"T1 Red Dot",
       "gtin13":"5902543178017","brand":{"@type":"Brand","name":"Specna"},"image":["/img/t1.jpg"],
       "offers":{"@type":"Offer","price":"1290.00","priceCurrency":"CZK","availability":"https://schema.org/InStock"}}]}
      </script></head><body></body></html>"""
    o = extract_product(page, "https://shop.cz/t1")
    assert o.title == "T1 Red Dot" and o.price == 1290 and o.in_stock and o.brand == "Specna"
    assert o.image == "https://shop.cz/img/t1.jpg"
    assert extract_product("<html><title>Blog</title></html>", "https://shop.cz/blog") is None


def test_opengraph_fallback():
    page = """<html><head><meta property="og:title" content="Gloves">
      <meta property="product:price:amount" content="590"><meta property="product:price:currency" content="CZK">
      </head></html>"""
    o = extract_product(page, "https://shop.cz/g")
    assert o.title == "Gloves" and o.price == 590


def test_microdata_availability_link():
    from airsoftcompare.sources.sitemap import extract_product
    page = b"""<html><head><meta property="og:title" content="Hop-up rubber"></head><body>
    <span itemprop="offers" itemscope itemtype="https://schema.org/Offer">
    <meta itemprop="price" content="79"><meta itemprop="priceCurrency" content="CZK">
    <link itemprop="availability" href="https://schema.org/InStock" /></span></body></html>"""
    o = extract_product(page, "https://shop.example/p")
    assert o.price == 79 and o.in_stock is True


def test_microdata_ignores_related_products():
    from airsoftcompare.sources.sitemap import extract_product
    page = """<html><head><meta charset="utf-8"><meta property="og:title" content="Tlumič 32 × 150 mm – Černá"></head><body>
    <div itemscope itemtype="https://schema.org/Product"><h1 itemprop="name">Tlumič 32 × 150 mm</h1>
      <div itemprop="offers" itemscope itemtype="https://schema.org/Offer">
        <span itemprop="price" content="1190">1 190 Kč</span><meta itemprop="priceCurrency" content="CZK"></div>
      <span id="availability_value">Není skladem</span>
      <ul><li itemscope itemtype="https://schema.org/Product"><span itemprop="name">Related</span>
        <div itemprop="offers" itemscope itemtype="https://schema.org/Offer"><span itemprop="price" content="98"></span>
        <link itemprop="availability" href="https://schema.org/InStock"></div></li></ul>
    </div></body></html>""".encode()
    o = extract_product(page, "https://shop.example/p")
    assert (o.title, o.price, o.in_stock) == ("Tlumič 32 × 150 mm – Černá", 1190, False)


def test_export_sanitises_urls_and_hides_unlisted_shops(tmp_path):
    import json
    from airsoftcompare import db as dbmod
    from airsoftcompare.export import export_site
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.updater import _shop_id, save_offer
    dbfile = tmp_path / "t.db"
    conn = dbmod.connect(str(dbfile))
    rates = {"CZK": 1.0}
    for name in ("Kept", "Removed"):
        sid = _shop_id(conn, {"name": name, "url": "https://x.cz", "type": "feed"})
        save_offer(conn, sid, Offer(url=f"https://{name}.cz/m4", title="M4 mid-cap zásobník 120 ran",
                                    price=200, currency="CZK", in_stock=True, ean=None, brand=None, image=None), rates)
    conn.execute("UPDATE offers SET url = 'javascript:alert(1)' WHERE shop_id = 1")
    conn.commit()
    rebuild_products(conn)
    cfg = {"settings": {"database": str(dbfile), "base_currency": "CZK"},
           "shops": [{"name": "Kept"}]}
    export_site(cfg, tmp_path / "dist")
    meta = json.loads((tmp_path / "dist/data/meta.json").read_text())
    assert [s["name"] for s in meta["shops"]] == ["Kept"]
    shard = next((tmp_path / "dist/data/p").glob("*.json"))
    urls = {o["u"] for p in json.loads(shard.read_text()).values() for o in p["o"]}
    assert "javascript:alert(1)" not in urls and "#" in urls


def test_crawler_refuses_private_addresses():
    from airsoftcompare.sources.common import Fetcher, public_host
    for url in ("http://127.0.0.1/x", "http://169.254.169.254/latest/meta-data/", "http://10.0.0.5/", "http://[::1]/", "file:///etc/passwd"):
        assert not public_host(url), url
    assert Fetcher("t", 0, 5, False).get("http://169.254.169.254/latest/meta-data/") is None


def test_thumbnails_fit_450_and_flatten_transparency():
    import io
    from PIL import Image
    from airsoftcompare.images import BUCKETS, bucket, make_thumb, thumb_name
    src = io.BytesIO()
    Image.new("RGBA", (1600, 800), (255, 0, 0, 0)).save(src, "PNG")
    out = Image.open(io.BytesIO(make_thumb(src.getvalue())))
    assert out.format == "WEBP" and out.size == (450, 225) and out.mode == "RGB"
    assert out.getpixel((10, 10))[0] > 240  # transparent -> white, not black
    assert make_thumb(b"not an image") is None
    name = thumb_name("https://shop.cz/a.jpg")
    assert name.endswith(".webp") and 0 <= bucket(name) < BUCKETS


def test_parse_cnb_rates():
    from airsoftcompare.rates import parse_cnb
    day, rates = parse_cnb("26.11.2026 #227\nzemě|měna|množství|kód|kurz\nEMU|euro|1|EUR|24,455\nMaďarsko|forint|100|HUF|6,570\n")
    assert day == "26.11.2026" and rates["EUR"] == 24.455 and abs(rates["HUF"] - 0.0657) < 1e-9 and rates["CZK"] == 1.0


@pytest.mark.parametrize("title, expected", [
    # real names that used to land in the wrong category
    ("Skládací odhazovací vak na zásobníky - Amber, Novritsch", "pouches"),
    ("Zásobník AK, 150 BB, US Palm, černý, Cyma", "magazines"),
    ("Záchyt dna zásobníku pro WE R17, díl č.66 - WE", "parts"),
    ("Kompletní set nabíjecí trysky pro WE R17, 19, 33 - díl č.47", "parts"),
    ("Inteligentní Li-Pol nabíječka Compact B3AC, Turnigy", "chargers"),
    ("Krytka bateriového prostoru pažby LMT Crane - černá, E&C", "parts"),
    ("Airsoftová pistole CZ 75 SP-01 Shadow - CO2, GNB, ASG", "pistols"),
    ("Airsoft sniper MB4405D + optika a dvojnožka - černá - WELL", "snipers"),
    ("G&G Airsoftová zbraň CM16 SRL, Sportline, elektronická spoušť", "guns"),
    ("Fleece čepice Pískova - MFH Maskáče", "hats"),
    ("Zásobníková Molle sumka pro 2x pistole - VZ.95, MFH", "pouches"),
    ("Ocelová kuličková ložiska 7mm, AirsoftPro", "parts"),
    ("Pouzdro Blackhawk SERPA CQC pro Glock 17", "holsters"),
    ("Pouzdro na pušku Gamo 130cm černo-zelené", "pouches"),
    ("Boty Sniper Pro s YKK zipem - Coyote", "boots"),
    ("Taktické rukavice Fast Fit® - Coyote Brown, Mechanix", "gloves"),
    ("PMR M24-S, set, Midland", "comms"),
    ("SSG96 Trigger Box", "parts"),
    ("Glock 17 Gen 5 FS MOS, Black, GBB, Umarex", "pistols"),
    ("Magazine pouch M4", "pouches"),
    ("Odstřelovací puška VSR-10 Pro Sniper Version, Tokyo Marui", "snipers"),
    ("Univerzální Karabina Grmloc 5cm - písková DE, FMA", "pouches"),
    # food and radios have their own top-level groups
    ("Potravinová dávka Pro Ration FULL-DAY (celodenní) - Menu 1, Adventure Menu", "food"),
    ("Plátek sýrové pizzy (US MRE Menu 11)", "food"),
    ("Sušené hovězí maso Original - 25g, Indiana Jerky", "food"),
    ("Diabolo Gamo Magnum Energy 250ks cal.4,5mm", "airguns"),
    ("Handsfree A21M, Midland", "comms"),
    ("Baterie BL-5 pro rádiostanici Baofeng UV-5R - Baofeng", "comms"),
    ("Špunty do uší MaxDefense M02, EARMOR", "comms"),
    ("Set špuntů pro airsoftové granáty 40mm - 10ks, Specna Arms", "grenades"),
    ("Otevřená sumka MOLLE na vysílačku / radiostanici - černá, Mil-Tec", "pouches"),
])
def test_categorize_real_names(title, expected):
    assert categorize(title) == expected


def test_shop_path_beats_weak_hints():
    # "M4" alone in a name is a hint; the shop filing it under parts decides
    assert categorize("M4 tělo spodní", "Airsoft | Náhradní díly") == "parts"
    assert categorize("Ruger Super Hawk CO2", "Airsoftové zbraně | Pistole") == "pistols"


def test_translation_locker_keeps_english_words_and_splits_colours():
    from airsoftcompare.translate import _Locker
    lk = _Locker({"Tokyo Marui"})
    text, kept = lk.lock("Odstřelovací puška VSR-10 - desert, Tokyo Marui", use_glossary=True)
    assert "desert" in kept and "sniper rifle" in kept and "Tokyo Marui" in kept and "desert" not in text
    text, kept = lk.lock("Pistole M1911 - černá/stříbrná, S&T Armament", use_glossary=True)
    assert "black" in kept and "Armament" in kept and "S&T" in kept
    text, kept = lk.lock("Magazine pouch for M4/AR15 - tan, Emerson Gear", use_glossary=False, lang="sk")
    assert "zásobníková sumka" in kept and "M4/AR15" in kept and "Gear" in kept and "piesková" in kept
    text, kept = lk.lock("Tactical gear set", use_glossary=False, lang="de")
    assert "Tactical" not in kept and "Zahnradsatz" in kept


def test_every_subcategory_is_in_exactly_one_group():
    from airsoftcompare.categories import CATEGORIES, GROUPS
    subs = [c for _, _, cs in GROUPS.values() for c in cs]
    assert sorted(subs) == sorted(CATEGORIES) and len(subs) == len(set(subs))


@pytest.mark.parametrize("title, expected", [
    ("Airsoftový samopal CZ Scorpion EVO 3 A1 - černý, ASG", "smgs"),
    ("H&K MP5KA4 PDW, Tokyo Marui", "smgs"),
    ("CYMA Airsoftový samopal Thompson M1928A1 - celokov", "smgs"),
    ("Airsoftová zbraň AK-74M - celokov, sklápěcí pažba, ICS", "guns"),
    ("Airsoftový kulomet FN M249 - černý, ABS, CyberGun", "guns"),
    ("Granátomet M203 krátký na RIS lištu", "grenades"),
    ("G&G CM16 SRS (M)", "guns"),
])
def test_gun_types(title, expected):
    assert categorize(title) == expected


def test_gun_power_and_platform_tags():
    from airsoftcompare.export import _attrs
    tags = lambda t, c, p=5000: set(_attrs(t, c, p))
    assert {"pw:electric", "pl:ak"} <= tags("Airsoftová zbraň AK74M - LCT", "guns")      # AEG unless said otherwise
    assert {"pw:gas", "pl:m4"} <= tags("WE GBB M4 CQB", "guns")
    assert "pl:m4" not in tags("Odstřelovací puška SA-S02 CORE™ SAG M40", "snipers")
    assert {"pl:ww2", "pl:mp5"}.isdisjoint(tags("Glock 17", "pistols"))
    assert "pw:spring" in tags("Glock 25, kov, Galaxy", "pistols", 470)            # cheap pistol: spring
    assert "pw:gas" in tags("Hi-Capa 5.1, WE", "pistols", 2500)
    assert {"pl:ww2", "pl:mg"} <= tags("Airsoftový kulomet MG42 - celokov", "guns")


@pytest.mark.parametrize("title, expected", [
    ("Nůž Mora® 756T nerez ZELENÝ", "melee"),
    ("Obušek teleskopický EXB 16 nekalený ČERNÝ", "melee"),
    ("Kuše Beast Hunter Blade 175lb camo", "bows"),
    ("Toulec Avalon Classic 3T-2 pocket LH black", "bows"),
    ("Pryžové nesmeky s kovovými hroty YETTI, BENNON", "other"),
    ("Střelecký terč IPSC Hard Cover 1 - 50ks, Range Solutions", "targets"),
    ("Magnetka Umarex Germany", "magnets"),
    ("Magnetický opasek EDC Magnetic Belt - černý, Helikon-Tex", "pouches"),
    ("Sběratelská kniha nášivek - Coyote Brown, Emerson Gear", "books"),
    ("Redukce T-Dean, Large TAMIYA konektor, samice", "cables"),
    ("Redukce závitu tlumiče ze 14mm + na 14mm -, Specna Arms", "parts"),
    ("Vzduchovka Hatsan 105X Torpedo cal.5,5mm FP", "airguns"),
    ("Vzduchová pistole Glock 17 Gen5 BlowBack Coyote", "airguns"),
    ("CZ 75D Compact Dual tone - CO2, 4,5mm, GNB, ASG", "airguns"),
    ("Diabolo JSB Exact Jumbo RS 500ks cal.5,52mm", "airguns"),
    ("Zásobník pro CZ 75D cal. 4,5mm 15BB Co2 ASG", "magazines"),
])
def test_other_and_airgun_categories(title, expected):
    assert categorize(title) == expected


@pytest.mark.parametrize("title, price, expected", [
    ("Diabolo JSB Exact Jumbo RS 500ks cal.5,52mm", 385, {"ag:pellets", "cal:5.5"}),
    ("Diabolo H&N Field Target .177", 200, {"ag:pellets", "cal:4.5"}),
    ("Diabolo cal. 22 (5,5 mm)", 200, {"ag:pellets", "cal:5.5"}),
    ("Diabolky EXACT King Heavy 6,35mm (cal .25)", 474, {"ag:pellets", "cal:6.35"}),
    ("Vzduchová pistole Glock 17 Gen5 Diabolo BlowBack", 3890, {"ag:pistol"}),
    ("ASG Schofield 6\" 4,5mm Diabolky Stainless", 3840, {"ag:pistol", "cal:4.5"}),
    ("Vzduchovka Taipan Veteran II cal.6,35mm FP", 42900, {"ag:rifle", "cal:6.35"}),
    # shops call CO2 pistols "vzduchovka", or give only the model name
    ("Vzduchovka 1911 - stříbrná, CO2, GNB, CyberGun", 1900, {"ag:pistol"}),
    ("Vzduchovka CZ 75 Shadow 2 - celokov, GBB, CO2, ASG", 4780, {"ag:pistol"}),
    ("Bersa BP9CC - CO2, 4,5mm, GNB, ASG", 1807, {"ag:pistol", "cal:4.5"}),
    ("Sig Sauer P226 X-Five 4,5mm CO2 GBB", 3071, {"ag:pistol"}),
    ("Vzduchový samopal Cobray Ingram M11 - černý, CO2, GNB, cal 4.5mm (.177), ASG", 1740, {"ag:rifle"}),
    ("Swiss Arms Crow 4,5mm Black s puškohledem", 2900, {"ag:rifle"}),
    # parts and accessories
    ("Pumpa Hatsan pro větrovky Vzduchovky", 3990, {"ag:acc"}),
    ("Full Power průchodka SPA Artemis M25 cal.4,5mm", 149, {"ag:acc"}),
    ("ASG Moon clip set, 12 patron DW715 (4,5mm)", 909, {"ag:acc"}),
    ("Servis kit pro Glock 17 Gen5 Diabolo Blowback CO2", 249, {"ag:acc"}),
    ("Airgun BB kuličky 0,35g kal. 4,5mm 1500ks ASG", 156, {"ag:acc"}),
])
def test_airgun_kind_and_calibre(title, price, expected):
    from airsoftcompare.export import _attrs
    assert expected <= set(_attrs(title, "airguns", price))


def test_page_numbers_in_app_js():
    import re, shutil, subprocess
    from pathlib import Path
    if not shutil.which("node"):
        pytest.skip("node not installed")
    js = Path(__file__).resolve().parent.parent.joinpath("airsoftcompare/static/app.js").read_text(encoding="utf-8")
    fn = re.search(r"const pageNumbers = .*?\n  \};", js, re.S).group(0)
    out = subprocess.run(["node", "-e", fn + "\nconsole.log(JSON.stringify([[13,95],[1,95],[3,5],[95,95],[1,1]].map(([p,n]) => pageNumbers(p,n))))"],
                         capture_output=True, text=True, check=True).stdout
    assert __import__("json").loads(out) == [[1, 2, 0, 11, 12, 13, 14, 15, 0, 95], [1, 2, 3, 0, 95], [1, 2, 3, 4, 5],
                                             [1, 2, 0, 93, 94, 95], [1]]


def test_offers_without_a_price_are_not_shown(tmp_path):
    from airsoftcompare import db as dbmod
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.updater import _shop_id, save_offer
    conn = dbmod.connect(str(tmp_path / "t.db"))
    sid = _shop_id(conn, {"name": "Novritsch", "url": "https://x.eu", "type": "sitemap"})
    for title, price in (("SSR9 - Build your Setup!", 0), ("SSX10 Optionals", 0), ("SSG10 Sniper", 9990)):
        save_offer(conn, sid, Offer(url=f"https://x.eu/{price}{len(title)}", title=title, price=price, currency="CZK",
                                    in_stock=True, ean=None, brand=None, image=None), {"CZK": 1.0})
    assert rebuild_products(conn) == 1
    assert [r[0] for r in conn.execute("SELECT title FROM products")] == ["SSG10 Sniper"]


@pytest.mark.parametrize("title, category, tags, nums", [
    ("Li-Pol akumulátor Gens ACE 7,4V 1200mAh 25C - Mini Tamiya", "batteries", {"chem:lipo", "conn:tamiya-mini"}, {"volt": 7.4, "mah": 1200, "crate": 25}),
    ("TITAN Akumulátor Li-Ion 11,1V 3000mAh 16C - Mini CQB s Dean konektorem", "batteries", {"chem:liion", "conn:deans", "bshape:stick"}, {"volt": 11.1, "mah": 3000}),
    ("Puškohled Walther 3-9x44 Sniper", "optics", {"otype:scope"}, {"zoom": 9, "obj": 44}),
    ("Náhradní ochranné sklíčko kolimátorů - 50 x 55 mm", "optics", set(), {}),
    ("Sada pružin SHS M100", "parts", {"ptype:spring"}, {"spring": 100}),
    ("6,03mm AEG nerezová hlaveň SHS - 430 mm", "parts", {"ptype:barrel", "bdia:6.03"}, {"blen": 430}),
    ("Zásobník M4/M16 na 130 ran FROG, tlačný - pískový", "magazines", {"fits:m4"}, {"rounds": 130}),
    ("Airsoftové kuličky G&G BIO 0,28g, 2000bb", "bbs", {"bio:y", "bbdia:6"}, {"bbcount": 2000}),
    ("Taktické kalhoty Conquistador Gen. I Flex - Coyote Brown, M-Tac Varianta: XL", "clothing", {"ctype:pants", "size:xl"}, {}),
    ("Taktické boty Lowa ZEPHYR MK2 GTX® MID - černé, LOWA Varianta: 43", "clothing", {"ctype:boots"}, {"shoe": 43}),
    ("Stehenní pouzdro na pistoli Glock MOLLE - pravé", "holsters", {"fits:glock", "hand:right", "hmount:thigh", "hmount:molle"}, {}),
    ("Kuše Beast Hunter Fighter 185lbs camo", "bows", {"bowtype:crossbow"}, {"lbs": 185}),
    ("Ochranná maska DEATH, černá, ACM", "masks", {"masktype:full"}, {}),
])
def test_filter_parameters_from_names(title, category, tags, nums):
    from airsoftcompare.params import extract
    got_tags, got_nums = extract(title, category)
    assert tags <= set(got_tags), got_tags
    assert all(got_nums.get(k) == v for k, v in nums.items()), got_nums


def test_every_category_has_filter_definitions():
    from airsoftcompare.categories import CATEGORIES, GROUPS
    from airsoftcompare.params import CATEGORY_PARAMS, P, meta_defs
    assert set(CATEGORY_PARAMS) == set(CATEGORIES)
    assert all(p.rstrip("*") in P for ps in CATEGORY_PARAMS.values() for p in ps)
    m = meta_defs()
    assert set(GROUPS) <= set(m["catParams"]) and all(d["s"] in m["paramSections"] for d in m["params"].values())
    urls = [d.get("u", k) for k, d in m["params"].items()]
    reserved = {"q", "cat", "shop", "stock", "multi", "minshops", "save", "pmin", "pmax", "all", "page", "sort", "brand"}
    assert len(urls) == len(set(urls)) and not reserved & set(urls)


def test_html_pages_are_revalidated_and_compressible(tmp_path):
    """HTML is always revalidated, and no longer "no-transform": that also stopped Cloudflare compressing it
    (the script-inserting features it guarded against are switched off for the zone)."""
    from airsoftcompare import db as dbmod
    from airsoftcompare.export import export_site
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.updater import _shop_id, save_offer
    dbfile = tmp_path / "t.db"
    conn = dbmod.connect(str(dbfile))
    sid = _shop_id(conn, {"name": "Shop", "url": "https://x.cz", "type": "feed"})
    save_offer(conn, sid, Offer(url="https://x.cz/m4", title="M4 mid-cap zásobník 120 ran", price=200, currency="CZK",
                                in_stock=True, ean=None, brand=None, image=None), {"CZK": 1.0})
    rebuild_products(conn)
    export_site({"settings": {"database": str(dbfile), "base_currency": "CZK"}, "shops": [{"name": "Shop"}]}, tmp_path / "dist")
    rules = (tmp_path / "dist/_headers").read_text()
    for path in ("/", "/product/*", "/shops", "/privacy"):
        block = rules.split(f"\n{path}\n", 1)[1].split("\n/", 1)[0]
        assert "must-revalidate" in block and "no-transform" not in block, path
    assert "no-transform" not in rules


def test_pages_carry_what_search_engines_and_ai_crawlers_read(tmp_path):
    import json, re
    from airsoftcompare import db as dbmod
    from airsoftcompare.export import export_site
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.updater import _shop_id, save_offer
    dbfile = tmp_path / "t.db"
    conn = dbmod.connect(str(dbfile))
    sid = _shop_id(conn, {"name": "Shop", "url": "https://x.cz", "type": "feed"})
    save_offer(conn, sid, Offer(url="https://x.cz/m4", title="M4 mid-cap zásobník 120 ran", price=200, currency="CZK",
                                in_stock=True, ean=None, brand=None, image=None), {"CZK": 1.0})
    rebuild_products(conn)
    export_site({"settings": {"database": str(dbfile), "base_currency": "CZK", "site_url": "https://www.example.cz"},
                 "shops": [{"name": "Shop"}]}, tmp_path / "dist")
    d = tmp_path / "dist"
    home = (d / "index.html").read_text()
    text = re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style|svg)[\s\S]*?</\1>", "", home))
    assert "<h1>" in home and len(text.split()) > 150          # readable without JavaScript
    assert 'property="og:image" content="https://www.example.cz/og-image.png?v=3"' in home
    for page in ("index", "about"):
        html = (d / f"{page}.html").read_text()
        data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S).group(1))
        assert {"Organization"} <= {x["@type"] for x in data["@graph"]}
    assert '<link rel="canonical" href="https://www.example.cz/about">' in (d / "about.html").read_text()
    assert '<link rel="canonical" href="https://www.example.cz/shops">' in (d / "shops.html").read_text()
    assert 'rel="canonical"' not in home   # one file serves every category; the app sets it per page
    assert "https://www.example.cz/about" in (d / "sitemap-1.xml").read_text()
    assert (d / "og-image.png").exists() and (d / "favicon.ico").exists()


def test_robots_txt_keeps_crawlers_out_of_filter_combinations(tmp_path):
    import re
    from airsoftcompare import db as dbmod
    from airsoftcompare.export import export_site
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.updater import _shop_id, save_offer
    dbfile = tmp_path / "t.db"
    conn = dbmod.connect(str(dbfile))
    sid = _shop_id(conn, {"name": "Shop", "url": "https://x.cz", "type": "feed"})
    save_offer(conn, sid, Offer(url="https://x.cz/m4", title="M4 mid-cap zásobník 120 ran", price=200, currency="CZK",
                                in_stock=True, ean=None, brand=None, image=None), {"CZK": 1.0})
    rebuild_products(conn)
    export_site({"settings": {"database": str(dbfile), "base_currency": "CZK"}, "shops": [{"name": "Shop"}]}, tmp_path / "dist")
    rules = [l.split(":", 1)[1].strip() for l in (tmp_path / "dist/robots.txt").read_text().splitlines() if l.startswith("Disallow:")]
    # Google's matching: "*" is any characters, the rule is a prefix of the path plus query
    blocked = lambda url: any(re.match(re.escape(r).replace(r"\*", ".*"), url) for r in rules)
    for url in ("/?cat=guns&brand=ASG", "/?cat=pistols&power=gas&page=3", "/?q=glock", "/?all=1&sort=price_asc"):
        assert blocked(url), url
    for url in ("/", "/?cat=guns", "/?cat=airguns", "/product/1449ef11bd3d", "/shops", "/about",
                "/data/g/weapons.json", "/static/app.js?v=202611271657", "/sitemap.xml"):
        assert not blocked(url), url


def test_search_matches_whole_model_names():
    import json, re, shutil, subprocess
    from pathlib import Path
    if not shutil.which("node"):
        pytest.skip("node not installed")
    js = Path(__file__).resolve().parent.parent.joinpath("airsoftcompare/static/app.js").read_text(encoding="utf-8")
    fn = re.search(r"const wordRx = \(w\) => \{.*?\n  \};", js, re.S).group(0)
    cases = [  # search word, folded product name, should match
        ("m4", "airsoftova zbran m4 cqb - cerna", True), ("m4", "zasobnik m4/m16 na 130 ran", True),
        ("m4", "specna arms m4a1 sa-c01", True), ("m4", "airsoft pistol colt m45 - co2", False),
        ("m4", "odstrelovaci puska m40a3", False), ("m4", "co2 zasobnik pro viva mosin nagant m44", False),
        ("ak", "airsoftova zbran ak-47", True), ("ak", "lct aks-74u", True), ("ak", "cyma ak47 tactical", True),
        ("ak", "li-pol akumulator 7,4v", False), ("ak", "akce: kulicky 0,25g", False),
        ("sniper", "airsoft sniper l96", True), ("pistol", "airsoftova pistole glock 17", True),
        ("416", "airsoftova zbran hk416 a5", True), ("co2", "bombicka co2 12g", True), ("co2", "co22 test", False),
        ("bb", "fallens airsoft bbs 0.32g", True), ("mag", "pmag 30 rnd", False),
    ]
    script = fn + "\nconsole.log(JSON.stringify(%s.map(([w, s]) => wordRx(w).test(s))));" % json.dumps([c[:2] for c in cases])
    got = json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)
    for (w, s, want), g in zip(cases, got):
        assert g == want, f"{w!r} in {s!r}: {g}"


def test_airsoft_bbs_called_pellets_stay_bbs():
    assert categorize("Airsoftové kuličky G&G Perfect pellets 0,28g, 3300bb") == "bbs"
    assert categorize("Diabolo JSB Exact Jumbo RS 500ks cal.5,52mm") == "airguns"


def test_deals_price_drops_and_shop_gaps():
    from datetime import date
    from airsoftcompare.promo import find_deals
    off = lambda shop, v, k=1: {"shop_id": shop, "price_base": v, "in_stock": k, "active": 1}
    products = [{"id": "drop", "category": "guns"}, {"id": "gap", "category": "pistols"},
                {"id": "typo", "category": "guns"}, {"id": "nostock", "category": "guns"}]
    offers = {"drop": [off(1, 4000)], "gap": [off(1, 1000), off(2, 1500), off(3, 1600, 0)],
              "typo": [off(1, 500), off(2, 5000)], "nostock": [off(1, 100, 0), off(2, 900)]}
    history = {"drop": {"A": [["2026-11-01", 5000], ["2026-11-25", 4000]]}}
    d = find_deals(products, offers, history, {1: "A", 2: "B", 3: "C"}, today=date(2026, 11, 28))
    assert [(x["id"], x["was"], x["shop"]) for x in d["drops"]] == [("drop", 5000, "A")]
    # gap: 1000 against the next cheapest shop (1500), not the dearest; a 90 % "discount" is a wrong match
    assert [(x["id"], x["was"]) for x in d["gaps"]] == [("gap", 1500)]


def test_guides_skip_accessories_and_sort_bbs_per_1000():
    from airsoftcompare.promo import GUIDES, guide_items
    g = {x.slug: x for x in GUIDES}
    cards = [
        {"id": "1", "t": "Airsoftová zbraň M4 CM.507, CYMA", "c": "guns", "p": 2500, "s": 2, "k": 1, "a": ["pw:electric"]},
        {"id": "2", "t": "Trojnožka na pušku BBS", "c": "guns", "p": 1600, "s": 1, "k": 1, "a": ["pw:electric"]},
        {"id": "3", "t": "Airsoftová zbraň AK47, CYMA", "c": "guns", "p": 3000, "s": 1, "k": 0, "a": ["pw:electric"]},
        {"id": "4", "t": "Kuličky 0,25g 1000 ks", "c": "bbs", "p": 60, "s": 1, "k": 1, "a": ["bbw:0.25"], "n": {"bbcount": 1000}},
        {"id": "5", "t": "Kuličky 0,25g 4000 ks", "c": "bbs", "p": 160, "s": 1, "k": 1, "a": ["bbw:0.25"], "n": {"bbcount": 4000}},
    ]
    assert [c["id"] for c in guide_items(g["airsoftove-zbrane-pro-zacatecniky"], cards)] == ["1"]
    assert [(c["id"], c["unit"]) for c in guide_items(g["bb-kulicky-0-25g"], cards)] == [("5", 40), ("4", 60)]


def test_export_writes_promo_pages_and_pictures(tmp_path):
    from PIL import Image
    from airsoftcompare import db as dbmod
    from airsoftcompare.export import export_site
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.updater import _shop_id, save_offer
    dbfile = tmp_path / "t.db"
    conn = dbmod.connect(str(dbfile))
    a = _shop_id(conn, {"name": "Shop A", "url": "https://a.cz", "type": "feed"})
    b = _shop_id(conn, {"name": "Shop B", "url": "https://b.cz", "type": "feed"})
    for sid, price in ((a, 2000), (b, 2600)):
        save_offer(conn, sid, Offer(url=f"https://x{sid}.cz/p", title="Airsoftová pistole Glock 17 CO2, Umarex", price=price,
                                    currency="CZK", in_stock=True, ean="1234567890123", brand=None, image=None), {"CZK": 1.0})
    rebuild_products(conn)
    export_site({"settings": {"database": str(dbfile), "base_currency": "CZK", "site_url": "https://www.example.cz"},
                 "shops": [{"name": "Shop A"}, {"name": "Shop B"}]}, tmp_path / "dist")
    out = tmp_path / "dist"
    deals = (out / "slevy.html").read_text()
    assert 'lang="cs"' in deals and "Glock 17" in deals and "2 600 Kč" in deals and "slevy-og.png" in deals
    assert "Glock 17" in (out / "nejlevnejsi/airsoftove-pistole-co2.html").read_text()
    assert (out / "nejlevnejsi/index.html").exists()
    assert Image.open(out / "slevy.png").size == (1080, 1350) and Image.open(out / "slevy-og.png").size == (1200, 630)
    sitemap = (out / "sitemap-1.xml").read_text()
    assert "https://www.example.cz/slevy<" in sitemap and "https://www.example.cz/nejlevnejsi/bb-kulicky-0-25g<" in sitemap
    assert "must-revalidate" in (out / "_headers").read_text().split("\n/nejlevnejsi/*\n", 1)[1].split("\n/", 1)[0]


def test_seznam_ownership_tag_on_the_homepage(tmp_path):
    from airsoftcompare import db as dbmod
    from airsoftcompare.export import export_site
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.updater import _shop_id, save_offer
    dbfile = tmp_path / "t.db"
    conn = dbmod.connect(str(dbfile))
    sid = _shop_id(conn, {"name": "Shop", "url": "https://x.cz", "type": "feed"})
    save_offer(conn, sid, Offer(url="https://x.cz/m4", title="M4 zásobník", price=200, currency="CZK",
                                in_stock=True, ean=None, brand=None, image=None), {"CZK": 1.0})
    rebuild_products(conn)
    export_site({"settings": {"database": str(dbfile), "base_currency": "CZK"}, "shops": [{"name": "Shop"}]}, tmp_path / "dist")
    head = (tmp_path / "dist/index.html").read_text().split("</head>")[0]
    assert '<meta name="seznam-wmt" content="dJGgsrPJ3txSUBbKZbMPWaRdmJTFlQQL">' in head
    assert not list((tmp_path / "dist").glob("seznam-wmt-*"))


def test_llms_txt_and_no_cors_wildcard(tmp_path):
    from airsoftcompare import db as dbmod
    from airsoftcompare.export import export_site
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.updater import _shop_id, save_offer
    dbfile = tmp_path / "t.db"
    conn = dbmod.connect(str(dbfile))
    sid = _shop_id(conn, {"name": "Shop", "url": "https://x.cz", "type": "feed"})
    save_offer(conn, sid, Offer(url="https://x.cz/m4", title="M4 zásobník", price=200, currency="CZK",
                                in_stock=True, ean=None, brand=None, image=None), {"CZK": 1.0})
    rebuild_products(conn)
    export_site({"settings": {"database": str(dbfile), "base_currency": "CZK", "site_url": "https://www.example.cz"},
                 "shops": [{"name": "Shop"}]}, tmp_path / "dist")
    llms = (tmp_path / "dist/llms.txt").read_text()
    assert llms.startswith("# CompAirsoft\n\n> ") and "https://www.example.cz/slevy" in llms and "/?cat=weapons" in llms
    assert (tmp_path / "dist/_headers").read_text().startswith("/*\n  ! Access-Control-Allow-Origin\n")
    # Product pages go through the worker (only them), which has its settings filled in and the page headers.
    import json as _json
    assert _json.loads((tmp_path / "dist/_routes.json").read_text()) == {"version": 1, "include": ["/product/*"], "exclude": []}
    worker = (tmp_path / "dist/_worker.js").read_text()
    assert '/*SITE*/"https://www.example.cz"' in worker and '/*NAMES*/{"' in worker and '"bbs": "ammo"' in worker
    assert '"Content-Security-Policy": "' in worker and "/*HEADERS*/{}" not in worker


def test_export_writes_shop_lists_and_top_list(tmp_path):
    import json
    from airsoftcompare import db as dbmod
    from airsoftcompare.export import export_site
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.updater import _shop_id, save_offer
    dbfile = tmp_path / "t.db"
    conn = dbmod.connect(str(dbfile))
    a = _shop_id(conn, {"name": "Shop A", "url": "https://a.cz", "type": "feed"})
    b = _shop_id(conn, {"name": "Shop B", "url": "https://b.cz", "type": "feed"})
    for sid, title, price in ((a, "Airsoftová pistole Glock 17 CO2", 2000), (b, "Airsoftová pistole Glock 17 CO2", 2600),
                              (b, "M4 zásobník mid-cap 120 ran", 300)):
        save_offer(conn, sid, Offer(url=f"https://x{sid}.cz/{price}", title=title, price=price, currency="CZK",
                                    in_stock=True, ean="1234567890123" if "Glock" in title else None, brand=None, image=None), {"CZK": 1.0})
    rebuild_products(conn)
    export_site({"settings": {"database": str(dbfile), "base_currency": "CZK"}, "shops": [{"name": "Shop A"}, {"name": "Shop B"}]},
                tmp_path / "dist")
    data = tmp_path / "dist/data"
    assert len(json.loads((data / f"s/{a}.json").read_text())) == 1
    shop_b = json.loads((data / f"s/{b}.json").read_text())
    assert len(shop_b) == 2 and shop_b[0]["s"] == 2  # most shops first, like the listing
    top = json.loads((data / "top.json").read_text())
    assert top["n"] == 2 and len(top["items"]) == 2 and (data / "top.en.json").exists()
    assert json.loads((data / f"s/{b}.top.json").read_text())["n"] == 2


def test_translation_locks_new_words_and_long_dashes():
    from airsoftcompare.translate import _Locker
    lock = lambda t: _Locker(set()).lock(t, use_glossary=True)
    text, kept = lock("Luk REX 20-65lb pravý camo - Beast Hunter Luky")
    assert kept[:2] == ["bow", "bows"]
    assert lock("Bombička CO2 12g Borner 100ks")[1] == ["cartridge"]
    assert "tappet plate" in lock("SHS ramínko podavače Ver.2")[1]
    assert lock("Celta s úchyty PE RipStop 3x3m")[1] == ["tarp"]
    text, kept = lock("LCT tlačný zásobník AS VAL / VSS, 50 BBs – Černá")
    assert "–" not in text and kept[-1] == "black"
    text, kept = lock("Mikina Colosus Cape Woman černá vel.M")
    assert "hoodie" in kept and "Colosus" in kept and "size" in kept and "vel" not in text


def test_matching_keeps_pack_sizes_brands_and_reused_eans_apart():
    from airsoftcompare.matching import cluster
    from airsoftcompare.text import normalize

    def offer(shop, title, price, ean=None, brand=None, cat="bbs"):
        return {"shop_id": shop, "title": title, "norm_title": normalize(title), "ean": ean, "brand": brand,
                "category": cat, "price_base": price}
    brands = [offer(9, f"x{i}", 1, brand=b) for i, b in enumerate(["UHC"] * 3 + ["G&G"] * 3)]  # brands known from feeds
    offers = [
        offer(1, "Bombička CO2 12g se silikonem 1ks - ASG", 50, ean="111", cat="gas"),
        offer(2, "ASG CO2 bombička 12g set 5ks se silikonem", 196, ean="111", cat="gas"),
        offer(3, "CO2 bombička 12g se silikonem - 5ks, ASG", 243, ean="111", cat="gas"),
        offer(1, "UHC 0,20g 1000ks", 44),
        offer(2, "Airsoftové kuličky G&G 0,20g 1000 ks", 118),
        offer(1, "Zásobník Legends Cowboy M29", 69, ean="222", cat="magazines"),
        offer(2, "Patrony pro zbraň Legends, Umarex", 633, ean="222", cat="magazines"),
    ] + brands
    g = cluster(offers)
    assert g[1] == g[2] and g[0] != g[1]   # the 5-packs together, the single cartridge apart
    assert g[3] != g[4]                    # UHC and G&G BBs are different products
    assert g[5] != g[6]                    # one EAN, a magazine and cartridges 9x the price


def test_shipping_from_feed_and_from_shop_rules(tmp_path):
    import json
    from airsoftcompare import db as dbmod
    from airsoftcompare.export import export_site
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.sources.feed import parse_feed
    from airsoftcompare.updater import _shop_id, save_offer
    feed = b"""<SHOP><SHOPITEM><PRODUCTNAME>Glock 17 CO2</PRODUCTNAME><URL>https://a.cz/g</URL><PRICE_VAT>2000</PRICE_VAT>
      <DELIVERY><DELIVERY_ID>PPL</DELIVERY_ID><DELIVERY_PRICE>79</DELIVERY_PRICE></DELIVERY>
      <DELIVERY><DELIVERY_ID>BALIKOVNA</DELIVERY_ID><DELIVERY_PRICE>59</DELIVERY_PRICE><DELIVERY_PRICE_COD>99</DELIVERY_PRICE_COD></DELIVERY>
      </SHOPITEM></SHOP>"""
    (fo,) = list(parse_feed(feed))
    assert fo.shipping == 59
    dbfile = tmp_path / "t.db"
    conn = dbmod.connect(str(dbfile))
    a = _shop_id(conn, {"name": "Feed shop", "url": "https://a.cz", "type": "feed"})
    b = _shop_id(conn, {"name": "Rule shop", "url": "https://b.cz", "type": "sitemap"})
    c = _shop_id(conn, {"name": "Unknown shop", "url": "https://c.cz", "type": "sitemap"})
    fo.ean = "1234567890123"
    save_offer(conn, a, fo, {"CZK": 1.0})
    for sid, price in ((b, 2100), (c, 1990)):
        save_offer(conn, sid, Offer(url=f"https://x{sid}.cz/g", title="Glock 17 CO2", price=price, currency="CZK",
                                    in_stock=True, ean="1234567890123"), {"CZK": 1.0})
    rebuild_products(conn)
    export_site({"settings": {"database": str(dbfile), "base_currency": "CZK"},
                 "shops": [{"name": "Feed shop"}, {"name": "Rule shop", "shipping": {"from": 55, "free_over": 2000}},
                           {"name": "Unknown shop"}]}, tmp_path / "dist")
    shard = next(v for f in (tmp_path / "dist/data/p").glob("*.json") for v in json.loads(f.read_text()).values())
    ship = {o["s"]: o.get("d") for o in shard["o"]}
    assert ship == {"Feed shop": 59, "Rule shop": 0, "Unknown shop": None}   # 2100 >= free_over: free


def test_crawl_adds_language_query_and_cleans_names():
    from airsoftcompare.sources.sitemap import crawl, extract_product

    class F:
        def __init__(self): self.got = []
        def get(self, url):
            self.got.append(url)
            class R: pass
            r = R(); r.url = url
            r.content = (b'<html><head><link rel="canonical" href="https://shop.de/p.html">'
                         b'<script type="application/ld+json">{"@type":"Product","name":"E&amp;L M4 Magazine [P417M] | Shop",'
                         b'"brand":{"name":"CYMA FB4062G2SP | Available"},"offers":{"price":"23.9","priceCurrency":"EUR"}}'
                         b'</script></head></html>')
            return r
    f = F()
    shop = {"name": "Shop", "url": "https://shop.de", "sitemap_url": "x", "url_query": "___store=en"}
    import airsoftcompare.sources.sitemap as sm
    orig = sm.iter_sitemap
    sm.iter_sitemap = lambda fetcher, u: iter(["https://shop.de/p.html"])
    try:
        (o,) = list(crawl(f, shop, "EUR"))
    finally:
        sm.iter_sitemap = orig
    assert f.got == ["https://shop.de/p.html?___store=en"] and o.url == "https://shop.de/p.html?___store=en"
    assert o.title == "E&L M4 Magazine [P417M]" and o.brand == "CYMA" and o.currency == "EUR"


@pytest.mark.parametrize("title,expected", [
    ("LCT AK 105 Semi AEG with Begadi CORE EFCS / Mosfet", "guns"),
    ('ICS Pro Arms PAR MK3 16" S-AEG mit Begadi CORE EFCS / Mosfet', "guns"),
    ('Cyma CM.127A "Gen 5.5" AEP with Begadi CORE EFCS/Mosfet, CNC HopUp', "pistols"),
    ("Mosfet for S-AEG V2 gearbox", "parts"),
    ("Zásobník pro AEP Glock 18C", "magazines"),
])
def test_foreign_whole_gun_names(title, expected):
    from airsoftcompare.categories import categorize
    assert categorize(title) == expected


def test_offers_in_stock_first_then_unknown_then_sold_out(tmp_path):
    import json
    from airsoftcompare import db as dbmod
    from airsoftcompare.export import export_site
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.updater import _shop_id, save_offer
    dbfile = tmp_path / "t.db"
    conn = dbmod.connect(str(dbfile))
    shops = []
    for name, price, stock in (("Unknown", 80, None), ("Sold out", 70, False), ("In stock dear", 140, True), ("In stock", 90, True)):
        sid = _shop_id(conn, {"name": name, "url": f"https://{price}.cz", "type": "feed"})
        shops.append({"name": name})
        save_offer(conn, sid, Offer(url=f"https://{price}.cz/t", title="Maskovací páska Woodland", price=price, currency="CZK",
                                    in_stock=stock, ean="4046872258961"), {"CZK": 1.0})
    rebuild_products(conn)
    export_site({"settings": {"database": str(dbfile), "base_currency": "CZK"}, "shops": shops}, tmp_path / "dist")
    shard = next(v for f in (tmp_path / "dist/data/p").glob("*.json") for v in json.loads(f.read_text()).values())
    assert [o["s"] for o in shard["o"]] == ["In stock", "In stock dear", "Unknown", "Sold out"]


def test_page_shell_is_czech_for_search_engines():
    """Seznam rated the homepage "not in Czech": the pre-rendered shell must carry the app's Czech texts."""
    from jinja2 import Environment, FileSystemLoader
    from airsoftcompare import export
    from airsoftcompare.categories import CATEGORIES, GROUP_OF, GROUPS
    words, names = export.app_czech()
    assert words["search.btn"] == "Hledat" and words["nav.shops"] == "Obchody"
    assert names["ammo"] == "Zásobníky, kuličky a plyn" and len(names) >= len(GROUPS)
    env = Environment(loader=FileSystemLoader(export.HERE / "site"), autoescape=True)
    html = env.get_template("index.html").render(
        page="index", site_url="https://x", image_hosts=[], shop_names=["A"], jsonld_home="{}", jsonld_org="{}",
        CATEGORIES=CATEGORIES, GROUPS=GROUPS, GROUP_OF=GROUP_OF, version="1", ICONS=export.GROUP_ICONS, config="{}", CS_NAMES=names)
    html = export.czech_shell(html, words, names)
    assert '<html lang="cs"' in html and 'placeholder="Hledat zbraně' in html
    assert ">Zásobníky, kuličky a plyn</span>" in html and ">Hledat</button>" in html
    for english in ("Search guns", ">Shops<", "Find the cheapest", "Good to know", "Categories<"):
        assert english not in html, english


def test_crawler_obeys_robots_crawl_delay():
    """Colosus and Catus ask for Crawl-delay: 5; the crawler must wait that long between their pages."""
    from urllib import robotparser
    from airsoftcompare.sources.common import Fetcher
    f = Fetcher("AirsoftCompare/0.1", delay=1.5)
    rp = robotparser.RobotFileParser(); rp.parse(["User-agent: *", "Crawl-delay: 5", "Disallow: /cart"])
    f._robots["https://shop.example"] = rp
    assert f.crawl_delay("https://shop.example/p/1") == 5
    assert f.crawl_delay("https://other.example/p/1") == 1.5          # no robots.txt read yet: our default
    rp2 = robotparser.RobotFileParser(); rp2.parse(["User-agent: *", "Crawl-delay: 3600"])
    f._robots["https://slow.example"] = rp2
    assert f.crawl_delay("https://slow.example/") == 60               # capped
    assert Fetcher("x", delay=1.5, respect_robots=False).crawl_delay("https://shop.example/") == 1.5


def test_shops_without_photo_permission_lose_their_photos(tmp_path):
    """photos: false (Army Airsoft, Colosus, Novritsch): a product shows another shop's photo or none,
    and the cached copy of the hidden shop's photo is deleted so it is no longer published."""
    from airsoftcompare import db as dbmod, updater
    from airsoftcompare.images import thumb_name
    from airsoftcompare.matching import rebuild_products
    settings = {"database": str(tmp_path / "a.db")}
    conn = dbmod.connect(settings["database"])
    for name in ("Allowed", "NoPhotos"):
        conn.execute("INSERT INTO shops(name) VALUES (?)", (name,))
    ids = {r["name"]: r["id"] for r in conn.execute("SELECT id, name FROM shops")}
    rows = [(ids["NoPhotos"], "https://n/1", "Glock 17 Gen5 GBB", "https://n/img1.jpg"),
            (ids["Allowed"], "https://a/1", "Glock 17 Gen5 GBB", "https://a/img1.jpg"),
            (ids["NoPhotos"], "https://n/2", "Hi-Capa 5.1 Gold Match", "https://n/img2.jpg")]
    for shop_id, url, title, img in rows:
        conn.execute("INSERT INTO offers(shop_id, url, title, norm_title, price, currency, price_base, in_stock, image, category, active)"
                     " VALUES (?,?,?,?,1000,'CZK',1000,1,?,'pistols',1)", (shop_id, url, title, title.lower(), img))
    conn.commit()
    thumbs = tmp_path / "thumbs"; thumbs.mkdir()
    for img in ("https://n/img1.jpg", "https://n/img2.jpg", "https://a/img1.jpg"):
        (thumbs / thumb_name(img)).write_bytes(b"x")
    updater._drop_unlicensed_photos(conn, [{"name": "Allowed"}, {"name": "NoPhotos", "photos": False}], settings)
    rebuild_products(conn, 90)
    images = {r["title"]: r["image"] for r in conn.execute("SELECT title, image FROM products")}
    assert images["Glock 17 Gen5 GBB"] == "https://a/img1.jpg"
    assert images["Hi-Capa 5.1 Gold Match"] is None
    assert not (thumbs / thumb_name("https://n/img1.jpg")).exists() and not (thumbs / thumb_name("https://n/img2.jpg")).exists()
    assert (thumbs / thumb_name("https://a/img1.jpg")).exists()


def test_published_css_is_minified_and_versions_the_camo():
    from airsoftcompare.export import site_css
    css = site_css("/* note */\n.top { background: url(camo-light.svg) 0 0 / 640px 400px; }\n"
                   ".top-nav :is(a, b) > i { width: calc(100% - 2px); }\n.x::before { content: \"● \"; }\n", "202611291200")
    assert "url(camo-light.svg?v=202611291200)" in css and "note" not in css
    assert ".top-nav :is(a,b)>i{width: calc(100% - 2px)}" in css     # the space before :is() keeps its meaning
    assert 'content: "● "' in css
    css2 = site_css('@font-face { src: url("/static/fonts/barlow-400.woff2") format("woff2"); }', "7")
    assert 'url("/static/fonts/barlow-400.woff2?v=7")' in css2


def test_sitemap_lists_pages_not_photos_and_reports_misses():
    """Shoptet sitemaps list every product photo as <image:loc>; those (and CDN or other-site links) are
    not pages. Pages without a product are reported, and the number of candidate pages comes first."""
    import airsoftcompare.sources.sitemap as sm
    xml = (b'<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           b'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">'
           b'<url><loc>https://www.shop.cz/glock-17/</loc><image:image><image:loc>https://cdn.myshoptet.com/x/1.jpg</image:loc></image:image></url>'
           b'<url><loc>https://www.shop.cz/pistole/</loc></url>'
           b'<url><loc>https://shop.cz/manual.pdf</loc></url>'
           b'<url><loc>https://cdn.other.cz/p/</loc></url></urlset>')
    class F:
        def __init__(self): self.got = []
        def get_bytes(self, url, check_robots=True): return xml
        def get(self, url):
            self.got.append(url)
            class R: pass
            r = R(); r.url = url
            r.content = (b'<html><head><script type="application/ld+json">{"@type":"Product","name":"Glock 17",'
                         b'"offers":{"price":"2500","priceCurrency":"CZK"}}</script></head></html>') if "glock" in url else b"<html>category</html>"
            return r
    assert list(sm.iter_sitemap(F(), "x")) == ["https://www.shop.cz/glock-17/", "https://www.shop.cz/pistole/",
                                               "https://shop.cz/manual.pdf", "https://cdn.other.cz/p/"]
    f, misses, totals = F(), [], []
    offers = list(sm.crawl(f, {"name": "S", "url": "https://www.shop.cz", "sitemap_url": "x"}, "CZK",
                           on_miss=misses.append, on_total=totals.append))
    assert [o.title for o in offers] == ["Glock 17"] and misses == ["https://www.shop.cz/pistole/"] and totals == [2]
    assert f.got == ["https://www.shop.cz/glock-17/", "https://www.shop.cz/pistole/"]


def test_crawled_shop_remembers_nonproduct_pages_and_catalog_size(tmp_path, monkeypatch):
    from airsoftcompare import db as dbmod, updater
    from airsoftcompare.sources.common import Offer
    pages = {"https://s.cz/a/": True, "https://s.cz/b/": True, "https://s.cz/kategorie/": False}
    calls = []
    def fake_crawl(fetcher, shop, currency, skip, on_miss, on_total, order=None):
        on_total(len(pages))
        for u, is_product in pages.items():
            if skip(u):
                continue
            calls.append(u)
            if is_product:
                yield Offer(url=u, title="Item " + u[-3], price=100, currency="CZK", in_stock=True, ean=None, brand=None, image=None)
            else:
                on_miss(u)
    monkeypatch.setattr(updater.sitemap, "crawl", fake_crawl)
    conn = dbmod.connect(str(tmp_path / "a.db"))
    settings = {"user_agent": "t", "request_delay": 0, "timeout": 5, "respect_robots": False, "base_currency": "CZK",
                "recrawl_hours": 20, "exchange_rates": {"CZK": 1.0}, "live_rematch": False}
    shop = {"name": "S", "url": "https://s.cz", "type": "sitemap"}
    updater.update_shop(conn, shop, settings)
    assert conn.execute("SELECT offer_count, catalog FROM shops").fetchone()[:] == (2, 2)
    calls.clear()
    updater.update_shop(conn, shop, settings)
    assert calls == []          # products fresh, the category page remembered: nothing read again


def test_unique_slug_reads_a_product_listed_under_several_paths_once():
    """AirsoftPro lists each product under ~4 category paths (and in 3 languages)."""
    import airsoftcompare.sources.sitemap as sm
    urls = ["https://airsoftpro.cz/cz/zbrane/m4-detail", "https://airsoftpro.cz/cz/zbrane/aeg/m4-detail",
            "https://airsoftpro.cz/en/guns/m4-detail", "https://airsoftpro.cz/cz/dily/hop-up-detail"]
    totals = []
    orig = sm.iter_sitemap
    sm.iter_sitemap = lambda fetcher, u: iter(urls)
    try:
        list(sm.crawl(None, {"name": "AP", "url": "https://www.airsoftpro.cz", "sitemap_url": "x", "unique_slug": True,
                             "include": r"^https://(www\.)?airsoftpro\.cz/cz/.+-detail$"}, "CZK",
                      skip=lambda u: True, on_total=totals.append))
    finally:
        sm.iter_sitemap = orig
    assert totals == [2]


def test_unique_slug_first_reads_one_variant_per_product():
    import airsoftcompare.sources.sitemap as sm
    urls = ["https://www.catus-airsoft.cz/kalhoty-raider/vel-30", "https://www.catus-airsoft.cz/kalhoty-raider/vel-32",
            "https://www.catus-airsoft.cz/zasobnik-m4"]
    totals = []
    orig = sm.iter_sitemap
    sm.iter_sitemap = lambda fetcher, u: iter(urls)
    try:
        list(sm.crawl(None, {"name": "C", "url": "https://www.catus-airsoft.cz", "sitemap_url": "x", "unique_slug": "first"},
                      "CZK", skip=lambda u: True, on_total=totals.append))
    finally:
        sm.iter_sitemap = orig
    assert totals == [2]


def test_adsense_strict_csp_matches_the_inline_scripts(tmp_path):
    """With AdSense the CSP allows exactly the page's two inline boot scripts by hash ('strict-dynamic'
    then trusts what they load), ads.txt names the publisher, and pages carry the consent link."""
    import base64, hashlib, re
    from airsoftcompare import db as dbmod
    from airsoftcompare.export import export_site
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.updater import _shop_id, save_offer
    dbfile = tmp_path / "t.db"
    conn = dbmod.connect(str(dbfile))
    sid = _shop_id(conn, {"name": "Shop", "url": "https://x.cz", "type": "feed"})
    save_offer(conn, sid, Offer(url="https://x.cz/m4", title="M4 zásobník", price=200, currency="CZK",
                                in_stock=True, ean=None, brand=None, image=None), {"CZK": 1.0})
    rebuild_products(conn)
    export_site({"settings": {"database": str(dbfile), "base_currency": "CZK", "adsense_client": "ca-pub-5311099292465392"},
                 "shops": [{"name": "Shop"}]}, tmp_path / "dist")
    out = tmp_path / "dist"
    assert (out / "ads.txt").read_text() == "google.com, pub-5311099292465392, DIRECT, f08c47fec0942fa0\n"
    csp = re.search(r"Content-Security-Policy: (.*)", (out / "_headers").read_text()).group(1)
    for page in ("index.html", "product.html", "about.html"):
        html = (out / page).read_text()
        inline = re.findall(r"<script>(.*?)</script>", html, re.S)
        assert len(inline) == 2 and "adsbygoogle.js?client=ca-pub-5311099292465392" in inline[0] and "/static/app.js" in inline[1]
        for code in inline:
            assert "'sha256-%s'" % base64.b64encode(hashlib.sha256(code.encode()).digest()).decode() in csp, page
        assert "data-consent" in html
    assert "'strict-dynamic'" in csp and "script-src 'self'" not in csp


@pytest.mark.parametrize("title,expected", [
    ("Čepice BDU ripstop Černá - Mil-tec", "hats"), ("Boonie hat with velcro", "hats"),
    ("Kukla Balaclava - černá", "balaclavas"), ("Šátek SHEMAG palestina černo/bílá", "scarves"), ("Nákrčník termo", "scarves"),
    ("Tričko Tactical TopCool Lite - olivové", "shirts"), ("Combat shirt Gen3 Multicam", "shirts"),
    ("Nášivka na suchý zip 3D Zombie", "patches"), ("Odznak Český lev - zlatý", "patches"),
    ("Mikina s kapucí - černá", "hoodies"), ("Fleece bunda Combat - VZ.95", "jackets"), ("MFH US NAVY Pea Coat", "jackets"),
    ("Hejkal Ghillie oblek - woodland", "ghillie"), ("Taktické boty Lowa ZEPHYR MK2 GTX", "boots"), ("Tenisky NEXO Low", "boots"),
    ("Kalhoty s nášivkami", "trousers"), ("Kraťasy Urban Tactical Shorts", "shorts"),
    ("Ponožky bavlněné do kanad", "clothing"), ("Nákoleníky Černé - Mil-tec", "clothing"), ("Bojová uniforma Multicam", "clothing"),
    ("Begadi Picatinny Rear & Front Sight Bundle", "other"), ("Replacement cap for Begadi ECO grenade dummy", "grenades"),
])
def test_clothing_subcategories(title, expected):
    from airsoftcompare.categories import categorize
    assert categorize(title) == expected


@pytest.mark.parametrize("title,expected", [
    ("Puškohled 4x32, Strike", "optics"), ("Begadi Sniper Scope / Riflescope CROW50 4-16 x 50", "optics"),
    ("Kolimátor D2 Mini 1x21RUGGED - černý, Theta Optics", "reddots"), ("Micro Red-dot Frenzy Plus 1x18x20 [Vector Optics]", "reddots"),
    ("Taktická svítilna M961, Element", "lights"), ("MIL-TEC lightstick (chemické světlo) - Žlutá", "lights"),
    ("Laser Umarex Nano Laser I", "lasers"), ("L3-NGAL s červeným laserem na RIS", "lasers"),
    ("Čelovka Vision 200 lumens - Energizer", "headlamps"), ("Hadřík na brýle - mikrovlákno, WileyX", "cleaning"),
    ("Wiley X Antifog Cleaning Kit", "cleaning"), ("Killflash pro ACOG - Dark Earth, Aim-O", "sightsother"),
    ("Low Profile 30mm Scope Rings - Black", "sightsother"),
    # not optics at all
    ("Laser Cut Foldable Mesh Dump Pouch - MC", "pouches"), ("FN 5-7 se svítilnou, Foliage Green, GBB, Tokyo Marui", "pistols"),
    ("AntiFog Safety Goggles - Low Profile", "eyewear"), ("Čisticí sada na zbraň", "parts"),
])
def test_optics_subcategories(title, expected):
    from airsoftcompare.categories import categorize
    assert categorize(title) == expected


@pytest.mark.parametrize("title,system,ptype", [
    ("Mechabox V2 kompletní - Specna Arms", "aeg", "gearbox"), ("Hop-up tracer chamber for M4 [CYMA]", "aeg", "hopup"),
    ("Element Pažbička stylu SNIPER pro M4 - DE", "aeg", "stock"), ("APS ramínko podavače Ver 3 Hybrid", "aeg", "gbparts"),
    ("Sada podložek (shimů) do mechaboxu", "aeg", "gbparts"), ("6,05mm GBB niklovaná hlaveň Poseidon", "gbb", "barrel"),
    ("Hliníkové střenky pro ASG Shadow 2", "gbb", "grip"), ("ZERO upgrade set pro VSR a CYMA CM.700", "manual", "kit"),
    ("SHS set válce VSR", "manual", "cylinder"), ("Tlumič 145 x 32 mm TAN - ACM", "other", "suppressor"),
    ("Pružina M120 pro AEG i GBB", "other", "spring"),
])
def test_parts_system_and_kind(title, system, ptype):
    from airsoftcompare.params import extract
    tags, _ = extract(title, "parts")
    assert f"psys:{system}" in tags and f"ptype:{ptype}" in tags, tags


@pytest.mark.parametrize("title,expected", [
    ("Rychloplnička Combat Zone na airsoft", "speedloaders"), ("BEGADI Loading Stick / Tube Speedloader", "speedloaders"),
    ("Plnička Warrior 200bb", "speedloaders"), ("500rd M4 Mag Size BB Speed Loader [PJ]", "speedloaders"),
    ("Unicorn Speedloader Adapter", "speedloaders"), ("Nabíječ kuliček pro pušky TM AWS", "speedloaders"),
    ("5x 70rd M4/M16 Mid-Cap Magazine with BB Speed Loader - Black [SRC]", "magazines"),
    ("Plnička Co2 s manometrem a regulací SHS", "gas"),
])
def test_speedloaders(title, expected):
    from airsoftcompare.categories import categorize
    assert categorize(title) == expected


def test_cards_name_the_cheapest_shop(tmp_path):
    """Products sold in several shops carry "cs" (the cheapest shop ids): "Cheapest here" in a shop's list."""
    import json
    from airsoftcompare import db as dbmod
    from airsoftcompare.export import export_site
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.updater import _shop_id, save_offer
    f = tmp_path / "t.db"; conn = dbmod.connect(str(f))
    a = _shop_id(conn, {"name": "A", "url": "https://a.cz", "type": "feed"}); b = _shop_id(conn, {"name": "B", "url": "https://b.cz", "type": "feed"})
    for sid, price in ((a, 500), (b, 450)):
        save_offer(conn, sid, Offer(url=f"https://x.cz/{sid}", title="Glock 17 Gen5 GBB", price=price, currency="CZK",
                                    in_stock=True, ean=None, brand=None, image=None), {"CZK": 1.0})
    save_offer(conn, a, Offer(url="https://a.cz/2", title="M4 mid-cap zásobník", price=200, currency="CZK", in_stock=True,
                              ean=None, brand=None, image=None), {"CZK": 1.0})
    rebuild_products(conn)
    export_site({"settings": {"database": str(f), "base_currency": "CZK"}, "shops": [{"name": "A"}, {"name": "B"}]}, tmp_path / "d")
    items = json.loads((tmp_path / ("d/data/s/%d.json" % a)).read_text())
    glock = next(x for x in items if "Glock" in x["t"]); mag = next(x for x in items if "M4" in x["t"])
    assert glock["cs"] == [b] and "cs" not in mag
    meta = json.loads((tmp_path / "d/data/meta.json").read_text())
    assert {s["name"]: s["cheapest"] for s in meta["shops"]} == {"A": 0, "B": 1}


def test_list_files_are_slim_and_split(tmp_path):
    """Lists carry our photo as "<bucket><hash>", each subcategory has its own list, product files are
    split by 3 hex characters, and whole prices have no ".0"."""
    import json
    import re
    from airsoftcompare import db as dbmod
    from airsoftcompare.export import export_site
    from airsoftcompare.images import thumb_name
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.updater import _shop_id, save_offer
    f = tmp_path / "t.db"; conn = dbmod.connect(str(f)); (tmp_path / "thumbs").mkdir()
    sid = _shop_id(conn, {"name": "A", "url": "https://a.cz", "type": "feed"})
    for i, n in enumerate(["Glock 17 Gen5 GBB pistole", "AK-74 AEG puška"]):
        (tmp_path / "thumbs" / thumb_name(f"https://a.cz/{i}.jpg")).write_bytes(b"x")
        save_offer(conn, sid, Offer(url=f"https://a.cz/{i}", title=n, price=1000, currency="CZK", in_stock=True,
                                    ean=None, brand=None, image=f"https://a.cz/{i}.jpg"), {"CZK": 1.0})
    rebuild_products(conn)
    export_site({"settings": {"database": str(f), "base_currency": "CZK", "image_hosts": ["https://i0.x", "https://i1.x", "https://i2.x"]},
                 "shops": [{"name": "A"}]}, tmp_path / "d")
    d = tmp_path / "d/data"
    pistols = json.loads((d / "c/pistols.json").read_text())
    assert len(pistols) == 1 and re.fullmatch(r"\d[0-9a-f]{20}", pistols[0]["i"]) and pistols[0]["p"] == 1000
    assert all(len(x.stem) == 3 for x in (d / "p").glob("*.json"))
    pid = pistols[0]["id"]
    full = json.loads((d / "p" / f"{pid[:3]}.json").read_text())[pid]["p"]["i"]
    assert full.startswith("https://i") and full.endswith(pistols[0]["i"][1:] + ".webp")


def test_cloudflare_analytics_loads_from_the_boot_script():
    from airsoftcompare.export import boot_scripts
    head, _ = boot_scripts("/*init*/", "1", "ca-pub-1234567890", "e474e7a9ee6043febb95372dfc016a75")
    assert "static.cloudflareinsights.com/beacon.min.js" in head and '"token": "e474e7a9ee6043febb95372dfc016a75"' in head
    assert "cloudflareinsights" not in boot_scripts("/*init*/", "1", "ca-pub-1234567890")[0]


def test_ad_script_waits_for_page_load():
    from airsoftcompare.export import boot_scripts
    head, _ = boot_scripts("/*init*/", "1", "ca-pub-1234567890")
    load_at = head.index("addEventListener('load'")
    assert head.index("function ads()") < head.index("adsbygoogle.js") < load_at


def test_minify_js_keeps_templates_and_code_lines():
    from airsoftcompare.export import minify_js
    js = "  // note\n\n  const a = 1;  // stays\n  const h = `<div>\n    // not a comment\n\n  </div>`;\n    f(a);\n"
    assert minify_js(js) == "const a = 1;  // stays\nconst h = `<div>\n    // not a comment\n\n  </div>`;\nf(a);\n"
    assert minify_js("const s = `open\n  x\n") == "const s = `open\n  x\n"   # unpaired backtick: left as is


def test_product_from_analytics_data_layer():
    """Actionshop has no schema.org data; its analytics data layer describes the page's product.
    Related products listed next to it must not be taken for it."""
    from airsoftcompare.sources.sitemap import extract_product
    page = """<html><head><meta property="og:image" content="https://www.shop.cz/img/1.jpg">
    <link rel="canonical" href="https://www.shop.cz/cnc-set/"></head><body><h1>CNC Set</h1>
    <script>window.dataLayer.push({"ecommerce":{"currencyCode":"CZK","impressions":[{"id":"9","name":"Other","price":5}]}});
    window.dataLayer.push({"page":{"type":"detail","detail":{"products":[{"id":"M-1","name":"CNC Set  ozubených kol","brand":"RetroArms",
      "category":"Náhradní díly \\/ upgrade\\/Ozubená kola","originalPrice":1790,"priceWithVat":1101,"priceWithnoutVat":909.92,
      "availability":"acs: skladem;store.2;web.3"}]}}});</script>
    <script type="application/json" data-analytics-event-onload>{"event":"product_view","products":[{"id":"1","ean":"8596308089127"},{"id":"2","ean":""}]}</script>
    </body></html>"""
    o = extract_product(page, "https://www.shop.cz/cnc-set/?x=1")
    assert (o.title, o.price, o.currency, o.in_stock, o.ean, o.brand) == ("CNC Set ozubených kol", 1101.0, "CZK", True, "8596308089127", "RetroArms")
    assert o.url == "https://www.shop.cz/cnc-set/" and o.image == "https://www.shop.cz/img/1.jpg"
    assert o.shop_category == "Náhradní díly / upgrade/Ozubená kola"
    out = extract_product(page.replace("acs: skladem", "acs: není skladem").replace('"RetroArms"', '"Neuvedeno"'), "https://www.shop.cz/cnc-set/")
    assert out.in_stock is False and out.brand is None
    assert extract_product("<html><body><h1>Kategorie</h1></body></html>", "https://www.shop.cz/a-k/") is None


def test_crawl_reads_oldest_first_and_stops_when_refused():
    """A run that can't read the whole sitemap moves on through it (never-read and longest-ago pages first),
    and a shop that keeps refusing pages (a rate limit) is left alone until the next run."""
    import airsoftcompare.sources.sitemap as sm
    urls = [f"https://s.cz/p{i}" for i in range(5)]

    class F:
        last_status = None
        def __init__(self, refuse=()):
            self.refuse, self.asked = set(refuse), []
        def get(self, url, check_robots=True):
            self.asked.append(url)
            if url in self.refuse:
                self.last_status = 429
                return None
            class R: pass
            r = R(); r.url = url
            r.content = f'<html><head><meta property="og:title" content="{url}"><meta property="product:price:amount" content="10"></head></html>'.encode()
            return r

    orig = sm.iter_sitemap
    sm.iter_sitemap = lambda fetcher, u, depth=0: iter(urls)
    try:
        shop = {"name": "S", "url": "https://s.cz", "sitemap_url": "https://s.cz/sm.xml"}
        last = {"https://s.cz/p0": "2026-12-01T05:00", "https://s.cz/p1": "2026-11-30T05:00", "https://s.cz/p3": "2026-11-29T05:00"}
        f = F()
        list(sm.crawl(f, {**shop, "max_pages": 3}, order=lambda u: last.get(u, "")))
        assert f.asked == ["https://s.cz/p2", "https://s.cz/p4", "https://s.cz/p3"]   # never read, then oldest
        old, sm.BLOCKED_AFTER = sm.BLOCKED_AFTER, 2
        try:
            f = F(refuse=urls[1:])
            got = list(sm.crawl(f, shop))
            assert len(got) == 1 and len(f.asked) == 3   # p0 read, p1 + p2 refused -> stop; p3, p4 untouched
        finally:
            sm.BLOCKED_AFTER = old
    finally:
        sm.iter_sitemap = orig


def test_photo_link_shop_photos_link_to_its_product_page(tmp_path):
    """Novritsch allow their photos only with a link to their product page (photo_link): a product
    showing their photo carries that link; another shop's photo does not."""
    import json
    from airsoftcompare import db as dbmod
    from airsoftcompare.export import export_site
    from airsoftcompare.matching import rebuild_products
    from airsoftcompare.sources.common import Offer
    from airsoftcompare.updater import _shop_id, save_offer
    dbfile = tmp_path / "t.db"
    conn = dbmod.connect(str(dbfile))
    for name, title, img in (("Novritsch", "SSG10 A3 sniper rifle", "https://n.example/ssg.jpg"),
                             ("Other", "Glock 17 Gen5 GBB pistol", "https://o.example/g17.jpg")):
        sid = _shop_id(conn, {"name": name, "url": f"https://{name.lower()}.example", "type": "feed"})
        save_offer(conn, sid, Offer(url=f"https://{name.lower()}.example/p/1", title=title, price=5000, currency="CZK",
                                    in_stock=True, ean=None, brand=None, image=img), {"CZK": 1.0})
    conn.commit()
    rebuild_products(conn)
    export_site({"settings": {"database": str(dbfile), "base_currency": "CZK"},
                 "shops": [{"name": "Novritsch", "photo_link": True}, {"name": "Other"}]}, tmp_path / "dist")
    cards = {p["p"]["t"]: p["p"] for f in (tmp_path / "dist/data/p").glob("*.json") for p in json.loads(f.read_text()).values()}
    assert cards["SSG10 A3 sniper rifle"]["il"] == "https://novritsch.example/p/1" and cards["SSG10 A3 sniper rifle"]["iw"] == "Novritsch"
    assert "il" not in cards["Glock 17 Gen5 GBB pistol"]


def test_gun_spare_parts_and_named_magazines_leave_the_gun_lists():
    from airsoftcompare.categories import categorize
    for t in ["RA NPAS KIT pro GBB Marui M4", "WE-4168 GBBR guide rod [WE]", "WE-4168 GBBR complet nozzel [WE]",
              "WE-4168 GBBR Bolt Carrier Assembly Set [WE]", "KJW M4 GBB Part No. 57 - Hammer Lock",
              "HPA Konverzní kit Kythera SA, V2 pro M4/M16", "M1A1 Wood Conversion Kit [BattleAxe]"]:
        assert categorize(t) == "parts", t
    assert categorize("M4A1 MWS GBB, Magazine 35 BB [Tokyo Marui]") == "magazines"
    for t in ["M4A1 Carbine, GBB, AGM", "AK-105 RAS Tactical, pažba MOE, ocel, Black, Cyma, CM.040I-A",
              "M16 DMR, tlumič KAC, Black, Cyma Sport, CM.072", "Airsoftová zbraň M4A1 V3 - černá, celokov, GBBR, WE"]:
        assert categorize(t) in ("guns", "smgs"), t   # gun names list their parts after commas
    assert categorize("Z-Parts airsoftový ruční granát Typhoon GZ") == "grenades"   # a brand, not "parts"


def test_hpa_guns_get_the_hpa_tile():
    from airsoftcompare.export import _attrs
    assert "pw:hpa" in _attrs("Airsoftová pistole HPA Sig SP2022, CyberGun", "pistols", 3000)
    assert "pw:hpa" in _attrs("M4 SBR s Polarstar F2", "guns", 15000)
    assert "pw:hpa" not in _attrs("Vzduchovka Crosman Inferno cal.4,5mm", "airguns", 3000)


def test_articles_render_safely_and_link_only_to_real_pages():
    import re
    from airsoftcompare.articles import render
    from airsoftcompare.categories import GROUP_OF, GROUPS
    from airsoftcompare.promo import GUIDES
    body, heads = render("## Nadpis\n\nText <script>x</script> **tučně** [ok](/?cat=bbs) [zlé](javascript:alert(1))\n\n- a\n- b\n\n> tip\n\n| A | B |\n|---|---|\n| 1 | 2 |")
    assert "<script>" not in body and "&lt;script&gt;" in body and "javascript:" not in body
    assert '<a href="/?cat=bbs">ok</a>' in body and "<strong>tučně</strong>" in body and heads == ["Nadpis"]
    assert "<ul><li>a</li><li>b</li></ul>" in body and '<aside class="tip">tip</aside>' in body and "<td>1</td>" in body
    from airsoftcompare.articles import LANGS, load_all
    by_lang = load_all()
    assert set(by_lang) == set(LANGS) and len(by_lang["cs"]) >= 5
    keys = {a.key for a in by_lang["cs"]}
    cats = set(GROUP_OF) | set(GROUPS)
    for lang, articles in by_lang.items():
        assert {a.key for a in articles} == keys, lang  # every article in every language
        paths = {a.path for a in articles}
        for a in articles:
            assert a.title and 50 <= len(a.description) <= 300 and a.words > 400, (lang, a.slug)
            assert set(a.translations) == set(LANGS), (lang, a.slug)
            for href in re.findall(r'href="([^"]+)"', a.body):
                if href.startswith(LANGS[lang][1]):
                    assert href in paths, (lang, a.slug, href)  # links to an article in the same language
                elif href.startswith("/nejlevnejsi/"):
                    assert lang in ("cs", "sk") and href.removeprefix("/nejlevnejsi/") in {g.slug for g in GUIDES}, (a.slug, href)
                elif href.startswith("/?"):
                    assert re.search(r"cat=([a-z]+)", href).group(1) in cats, (a.slug, href)
                else:
                    raise AssertionError((lang, a.slug, href))
