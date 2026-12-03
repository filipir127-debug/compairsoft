"use strict";
(() => {
  const SITE = JSON.parse(document.getElementById("site-config").textContent);
  const { groups: GROUPS, groupOf: GROUP_OF, icons: ICONS, currency: BASE, cats: CATS } = SITE;
  const V = document.documentElement.dataset.v;
  const app = document.getElementById("app");
  const PAGE_SIZE = 48;
  const LANGS = ["cs", "sk", "en", "de"];
  const ARTICLE_LISTS = { cs: "/clanky/", sk: "/sk/clanky/", en: "/en/articles/", de: "/de/ratgeber/" };

  // ---------------------------------------------------------------- translations
  const T = {
    en: {
      "ad": "Advertisement", "cookies": "Cookie settings", "offersOf": "offers out of {total}", "offersOf.one": "offer out of {total}", "nav.saved": "Saved", "save.add": "Save", "save.remove": "Remove from saved", "save.saved": "Saved", "saved.title": "Saved products", "saved.empty": "Nothing saved yet. Click the bookmark on any product and you'll find it here with its current price.", "saved.note": "Saved only in this browser. Prices are updated several times a day.", "saved.gone": "Some saved products are no longer listed and were removed.", "search.ph": "Search guns, magazines, red dots…", "search.btn": "Search", "nav.shops": "Shops", loading: "Loading…",
      "foot.about": "Tired of going to each individual site to check where prices are better? Now you don't have to!\nEverything at one place.", "foot.browse": "Browse", "foot.know": "Good to know",
      "foot.photos": "Product photos © the shops listed.", "foot.disclaimer": "Prices are read from each shop's public feed or product pages and may be out of date. Always check the shop before buying.",
      updated: "Prices last updated {d}.", all: "All products", "sec.most": "Compared in the most shops", "sec.diff": "Biggest price differences",
      "nf.title": "Page not found", "nf.home": "Back to the homepage", home: "Home",
      "hero.title": "Find the cheapest airsoft gear", "desc.home": "Compare prices of airsoft guns, magazines, BBs, optics, clothing and gear across Czech airsoft shops in one place. The cheapest offer always comes first.", "desc.list": "{name}: {n} products from {shops} airsoft shops in one place. Compare prices and find the cheapest offer.", "desc.list.one": "{name}: 1 product from {shops} airsoft shops in one place. Compare prices and find the cheapest offer.", "desc.product": "{name}: price comparison across {shops} shops, from {price}. Price history, stock and the cheapest offer in one place.", "desc.product.one": "{name}: price comparison, from {price}. Price history, stock and the cheapest offer in one place.", "brief.h1": "<em>{shops} shops.</em> One place.", "brief.h1.one": "<em>1 shop.</em> One place.", quick: "Popular:", "strip.upd": "Updated {d}", "strip.shops": "{n} shops", "strip.shops.one": "1 shop", "strip.offers": "{n} offers", "sec.deals": "Deals of the week", "hero.text": "We compare <b>{offers}</b> offers from <b>{shops}</b> airsoft shops, so you don't have to open every one.", categories: "Categories",
      nprod: "{n} products", nprod1: "1 product", browseAll: "Browse all {n} products", showAll: "Show all ›",
      filters: "Filters", price: "Price", from: "from", to: "to", avail: "Availability", inStockOnly: "In stock only", clear: "Clear filters",
      showMore: "Show more", showLess: "Show less", any: "Any", allOf: "All", results: "Show {n} products",
      "sort.cheap_here": "Cheapest here", "sort.relevance": "Most compared", "sort.price_asc": "Cheapest", "sort.price_desc": "Most expensive", "sort.savings": "Biggest saving", "sort.name": "Name",
      prev: "‹ Previous", next: "Next ›", pageOf: "Page {p} of {n}", nothing: "Nothing matches these filters.",
      "watch.price": "Watch the price", "watch.stock": "Tell me when it's back in stock", "watch.target": "E-mail me when it costs at most", "watch.stockText": "We'll e-mail you once, when any shop has it in stock again.", "watch.email": "Your e-mail", "watch.consent": "I agree to my e-mail being used only for this alert (deleted after the e-mail is sent).", "watch.go": "Start watching", "watch.sent": "Almost done: confirm the alert with the link we just e-mailed you.", "watch.on": "This alert was already on; the target price is updated.", "watch.err": "That didn't work. Check the e-mail address and try again.", "watch.rate": "Too many alerts at once. Try again in an hour.", "watch.needConsent": "Please tick the consent box.", shipFree: "Free shipping", shipFrom: "+ shipping from {v}", cheapestShip: "Cheapest with shipping", inStock: "In stock", inStockOf: "In stock · {k} of {s} shops", outOfStock: "Out of stock", fromP: "from", compareN: "Compare {n} shops ›", oneShop: "1 shop",
      compareOffers: "Compare {n} offers", compareOffer: "Compare 1 offer", priceCmp: "Price comparison", priceHist: "Price history", similar: "Similar products",
      brand: "Brand", category: "Category", upTo: "up to {v}", save: "save", inStockAt: "In stock at {k} of {s} shops", outEverywhere: "Out of stock everywhere",
      removed: "Removed", unknown: "Availability unknown", goShop: "Go to shop", cheapest: "Cheapest",
      "pnf.title": "Product not found", "pnf.text": "It may have been merged with another listing after the last update.", "pnf.link": "Search for it on the homepage",
      "shops.title": "Shops we compare", nshops: "{n} shops", "nshops.one": "1 shop", offersLbl: "offers", cheapestOn: "cheapest on", updatedLbl: "Updated {d}", feed: "feed", crawled: "crawled",
      showProducts: "Show products", failed: "Update failed", upToDate: "Up to date", pending: "Loading…",
      cheapestNote: "“Cheapest on” counts products that this shop sells for the lowest price among the shops that carry it.",
      loadError: "Couldn't load the data. Please refresh the page.",
      "f.minshops": "Sold in", "f.save": "Saving at least", "f.brand": "Brand", "f.color": "Colour", "f.power": "Power source", "f.material": "Material",
      "f.cap": "Magazine type", "f.bbw": "BB weight", "f.shop": "Shop", shopsPlus: "{n}+ shops",
      "pw.electric": "Electric (AEG)", "pw.gas": "Gas (GBB)", "pw.co2": "CO2", "pw.hpa": "HPA", "pw.spring": "Spring / manual", "allResults": "All results", "allParams": "All parameters", "clearParams": "Clear selected parameters", "close": "Close", "showN": "Show {n}", "tile.electric": "AEG", "tile.gas": "GBB", "tile.co2": "CO₂", "tile.spring": "Spring", "tile.hpa": "HPA", "f.platform": "Platform", "pl.ak": "AK", "pl.m4": "M4 & M16", "pl.mp5": "MP5", "pl.ww2": "WWII", "pl.bullpup": "Bullpup", "pl.mg": "Machine guns", "ag.rifle": "Rifles", "ag.pistol": "Pistols", "ag.pellets": "Diabolos", "ag.acc": "Accessories & parts", "f.airgun": "Type", "f.caliber": "Calibre",
      "mt.metal": "Metal", "mt.plastic": "Plastic / ABS", "cap.low": "Low-cap", "cap.mid": "Mid-cap", "cap.hi": "Hi-cap", "cap.real": "Real-cap",
      "col.black": "Black", "col.green": "Green", "col.olive": "Olive", "col.tan": "Tan", "col.brown": "Brown", "col.grey": "Grey", "col.white": "White",
      "col.red": "Red", "col.blue": "Blue", "col.pink": "Pink", "col.orange": "Orange", "col.camo": "Camo",
      "theme": "Dark / light mode", lang: "Language", privacy: "Privacy", about: "About & contact", deals: "Deals of the week", cheapestPicks: "Cheapest picks", articles: "Articles", photoFrom: "Photo: {shop} – open in the shop", onlyDiscount: "Save at least 10 %", soldIn2: "Sold in 2+ shops", availAll: "All products", availStock: "In stock anywhere", moreN: "{n} more", lessBtn: "Show less", priceUpTo: "Up to {v}", removeAll: "Clear all", origName: "Original name", ratesNote: "Prices in {c} are converted from CZK at the Czech National Bank rate of {d}.", zoom: "Show the original photo", showEmail: "Show email address",
    },
    cs: {
      "ad": "Reklama", "cookies": "Nastavení cookies", "offersOf": "nabídek z {total}", "offersOf.one": "nabídka z {total}", "offersOf.few": "nabídky z {total}", "nav.saved": "Uložené", "save.add": "Uložit", "save.remove": "Odebrat z uložených", "save.saved": "Uloženo", "saved.title": "Uložené produkty", "saved.empty": "Zatím nemáte nic uloženo. U produktu klikněte na záložku a najdete ho tady i s aktuální cenou.", "saved.note": "Uloženo jen v tomto prohlížeči. Ceny se aktualizují několikrát denně.", "saved.gone": "Některé uložené produkty už nejsou v nabídce, a tak byly odebrány.", "search.ph": "Hledat zbraně, zásobníky, kolimátory…", "search.btn": "Hledat", "nav.shops": "Obchody", loading: "Načítání…",
      "foot.about": "Už vás nebaví procházet každý obchod zvlášť, abyste zjistili, kde je to levnější? Teď už nemusíte!\nVšechno na jednom místě.", "foot.browse": "Procházet", "foot.know": "Dobré vědět",
      "foot.photos": "Fotky produktů © uvedené obchody.", "foot.disclaimer": "Ceny čteme z veřejných feedů a stránek obchodů a nemusí být aktuální. Před nákupem vždy ověřte cenu v obchodě.",
      updated: "Ceny naposledy aktualizovány {d}.", all: "Všechny produkty", "sec.most": "Porovnáno v nejvíce obchodech", "sec.diff": "Největší rozdíly v cenách",
      "nf.title": "Stránka nenalezena", "nf.home": "Zpět na úvod", home: "Úvod",
      "hero.title": "Najděte nejlevnější airsoftové vybavení", "desc.home": "Porovnáváme ceny airsoftových zbraní, zásobníků, kuliček, optiky, oblečení a dalšího vybavení v českých airsoftových obchodech na jednom místě. Nejlevnější nabídka je vždy první.", "desc.list": "{name}: {n} produktů z {shops} airsoftových obchodů na jednom místě. Porovnejte ceny a najděte nejlevnější nabídku.", "desc.list.one": "{name}: 1 produkt z {shops} airsoftových obchodů na jednom místě. Porovnejte ceny a najděte nejlevnější nabídku.", "desc.list.few": "{name}: {n} produkty z {shops} airsoftových obchodů na jednom místě. Porovnejte ceny a najděte nejlevnější nabídku.", "desc.product": "{name}: porovnání cen – {shops} obchodů, od {price}. Historie cen, dostupnost a nejlevnější nabídka na jednom místě.", "desc.product.one": "{name}: porovnání cen, od {price}. Historie cen, dostupnost a nejlevnější nabídka na jednom místě.", "desc.product.few": "{name}: porovnání cen – {shops} obchody, od {price}. Historie cen, dostupnost a nejlevnější nabídka na jednom místě.", "brief.h1": "<em>{shops} obchodů.</em> Jedno místo.", "brief.h1.few": "<em>{shops} obchody.</em> Jedno místo.", quick: "Časté hledání:", "strip.upd": "Aktualizováno {d}", "strip.shops": "{n} obchodů", "strip.shops.one": "1 obchod", "strip.shops.few": "{n} obchody", "strip.offers": "{n} nabídek", "sec.deals": "Slevy týdne", "hero.text": "Porovnáváme <b>{offers}</b> nabídek z <b>{shops}</b> airsoftových obchodů, abyste nemuseli procházet každý zvlášť.", categories: "Kategorie",
      nprod: "{n} produktů", nprod1: "1 produkt", nprod2: "{n} produkty", browseAll: "Zobrazit všech {n} produktů", showAll: "Zobrazit vše ›",
      filters: "Filtry", price: "Cena", from: "od", to: "do", avail: "Dostupnost", inStockOnly: "Pouze skladem", clear: "Zrušit filtry",
      showMore: "Zobrazit více", showLess: "Zobrazit méně", any: "Libovolně", allOf: "Vše", results: "Zobrazit {n} produktů",
      "sort.cheap_here": "Nejlevnější u produktu", "sort.relevance": "Nejvíce porovnávané", "sort.price_asc": "Nejlevnější", "sort.price_desc": "Nejdražší", "sort.savings": "Největší úspora", "sort.name": "Název",
      prev: "‹ Předchozí", next: "Další ›", pageOf: "Strana {p} z {n}", nothing: "Těmto filtrům nic neodpovídá.",
      "watch.price": "Hlídat cenu", "watch.stock": "Dát vědět, až bude skladem", "watch.target": "Pošlete mi e-mail, až bude stát nejvýš", "watch.stockText": "Jednou vám napíšeme, až ho bude mít některý obchod znovu skladem.", "watch.email": "Váš e-mail", "watch.consent": "Souhlasím s použitím e-mailu jen pro toto hlídání (po odeslání upozornění se smaže).", "watch.go": "Začít hlídat", "watch.sent": "Skoro hotovo: potvrďte hlídání odkazem, který jsme vám právě poslali e-mailem.", "watch.on": "Toto hlídání už běží; cílová cena je upravená.", "watch.err": "Nepovedlo se. Zkontrolujte e-mail a zkuste to znovu.", "watch.rate": "Příliš mnoho hlídání najednou. Zkuste to za hodinu.", "watch.needConsent": "Zaškrtněte prosím souhlas.", shipFree: "Doprava zdarma", shipFrom: "+ doprava od {v}", cheapestShip: "Nejlevnější s dopravou", inStock: "Skladem", inStockOf: "Skladem · {k} z {s} obchodů", outOfStock: "Není skladem", fromP: "od", compareN: "Porovnat {n} obchodů ›", "compareN.few": "Porovnat {n} obchody ›", oneShop: "1 obchod",
      compareOffers: "Porovnat {n} nabídek", "compareOffers.few": "Porovnat {n} nabídky", compareOffer: "Zobrazit nabídku", priceCmp: "Porovnání cen", priceHist: "Vývoj ceny", similar: "Podobné produkty",
      brand: "Značka", category: "Kategorie", upTo: "až {v}", save: "ušetříte", inStockAt: "Skladem v {k} z {s} obchodů", outEverywhere: "Nikde skladem",
      removed: "Odstraněno", unknown: "Dostupnost neznámá", goShop: "Do obchodu", cheapest: "Nejlevnější",
      "pnf.title": "Produkt nenalezen", "pnf.text": "Po poslední aktualizaci mohl být sloučen s jinou nabídkou.", "pnf.link": "Vyhledejte ho na úvodní stránce",
      "shops.title": "Obchody, které porovnáváme", nshops: "{n} obchodů", "nshops.one": "1 obchod", "nshops.few": "{n} obchody", offersLbl: "nabídek", cheapestOn: "nejlevnější u", updatedLbl: "Aktualizováno {d}", feed: "feed", crawled: "procházeno",
      showProducts: "Zobrazit produkty", failed: "Aktualizace selhala", upToDate: "Aktuální", pending: "Načítá se…",
      cheapestNote: "„Nejlevnější u“ udává, u kolika produktů má obchod nejnižší cenu ze všech obchodů, které je prodávají.",
      loadError: "Data se nepodařilo načíst. Obnovte prosím stránku.",
      "f.minshops": "Prodává", "f.save": "Úspora alespoň", "f.brand": "Značka", "f.color": "Barva", "f.power": "Pohon", "f.material": "Materiál",
      "f.cap": "Typ zásobníku", "f.bbw": "Gramáž kuliček", "f.shop": "Obchod", shopsPlus: "{n}+ obchodů",
      "pw.electric": "Elektrický (AEG)", "pw.gas": "Plynový (GBB)", "pw.co2": "CO2", "pw.hpa": "HPA", "pw.spring": "Pružinový / manuální", "allResults": "Všechny výsledky", "allParams": "Všechny parametry", "clearParams": "Zrušit vybrané parametry", "close": "Zavřít", "showN": "Zobrazit {n}", "tile.electric": "AEG", "tile.gas": "GBB", "tile.co2": "CO₂", "tile.spring": "Pružinové", "tile.hpa": "HPA", "f.platform": "Platforma", "pl.ak": "AK", "pl.m4": "M4 a M16", "pl.mp5": "MP5", "pl.ww2": "2. světová válka", "pl.bullpup": "Bullpup", "pl.mg": "Kulomety", "ag.rifle": "Pušky", "ag.pistol": "Pistole", "ag.pellets": "Diabolky", "ag.acc": "Příslušenství a díly", "f.airgun": "Typ", "f.caliber": "Ráže",
      "mt.metal": "Kov", "mt.plastic": "Plast / ABS", "cap.low": "Low-cap", "cap.mid": "Mid-cap", "cap.hi": "Hi-cap", "cap.real": "Real-cap",
      "col.black": "Černá", "col.green": "Zelená", "col.olive": "Olivová", "col.tan": "Písková", "col.brown": "Hnědá", "col.grey": "Šedá", "col.white": "Bílá",
      "col.red": "Červená", "col.blue": "Modrá", "col.pink": "Růžová", "col.orange": "Oranžová", "col.camo": "Maskáčová",
      "theme": "Tmavý / světlý režim", lang: "Jazyk", privacy: "Ochrana soukromí", about: "O nás a kontakt", deals: "Slevy týdne", cheapestPicks: "Nejlevnější", articles: "Články", photoFrom: "Foto: {shop} – otevřít v obchodě", onlyDiscount: "Ušetřeno alespoň 10 %", soldIn2: "Prodáváno ve 2+ obchodech", availAll: "Všechno zboží", availStock: "Skladem kdekoliv", moreN: "Dalších {n}", lessBtn: "Zobrazit méně", priceUpTo: "Do {v}", removeAll: "Zrušit vše", origName: "Původní název", ratesNote: "Ceny v {c} jsou přepočtené z Kč kurzem ČNB ze dne {d}.", zoom: "Zobrazit původní fotku", showEmail: "Zobrazit e-mail",
    },
    sk: {
      "ad": "Reklama", "cookies": "Nastavenia cookies", "offersOf": "ponúk z {total}", "offersOf.one": "ponuka z {total}", "offersOf.few": "ponuky z {total}", "nav.saved": "Uložené", "save.add": "Uložiť", "save.remove": "Odobrať z uložených", "save.saved": "Uložené", "saved.title": "Uložené produkty", "saved.empty": "Zatiaľ nemáte nič uložené. Pri produkte kliknite na záložku a nájdete ho tu aj s aktuálnou cenou.", "saved.note": "Uložené len v tomto prehliadači. Ceny sa aktualizujú niekoľkokrát denne.", "saved.gone": "Niektoré uložené produkty už nie sú v ponuke, a tak boli odobrané.", "search.ph": "Hľadať zbrane, zásobníky, kolimátory…", "search.btn": "Hľadať", "nav.shops": "Obchody", loading: "Načítava sa…",
      "foot.about": "Už vás nebaví prechádzať každý obchod zvlášť, aby ste zistili, kde je to lacnejšie? Teraz už nemusíte!\nVšetko na jednom mieste.", "foot.browse": "Prehliadať", "foot.know": "Dobré vedieť",
      "foot.photos": "Fotky produktov © uvedené obchody.", "foot.disclaimer": "Ceny čítame z verejných feedov a stránok obchodov a nemusia byť aktuálne. Pred nákupom vždy overte cenu v obchode.",
      updated: "Ceny naposledy aktualizované {d}.", all: "Všetky produkty", "sec.most": "Porovnané v najviac obchodoch", "sec.diff": "Najväčšie rozdiely v cenách",
      "nf.title": "Stránka sa nenašla", "nf.home": "Späť na úvod", home: "Úvod",
      "hero.title": "Nájdite najlacnejšie airsoftové vybavenie", "desc.home": "Porovnávame ceny airsoftových zbraní, zásobníkov, guličiek, optiky, oblečenia a ďalšieho vybavenia v českých airsoftových obchodoch na jednom mieste. Najlacnejšia ponuka je vždy prvá.", "desc.list": "{name}: {n} produktov z {shops} airsoftových obchodov na jednom mieste. Porovnajte ceny a nájdite najlacnejšiu ponuku.", "desc.list.one": "{name}: 1 produkt z {shops} airsoftových obchodov na jednom mieste. Porovnajte ceny a nájdite najlacnejšiu ponuku.", "desc.list.few": "{name}: {n} produkty z {shops} airsoftových obchodov na jednom mieste. Porovnajte ceny a nájdite najlacnejšiu ponuku.", "desc.product": "{name}: porovnanie cien – {shops} obchodov, od {price}. História cien, dostupnosť a najlacnejšia ponuka na jednom mieste.", "desc.product.one": "{name}: porovnanie cien, od {price}. História cien, dostupnosť a najlacnejšia ponuka na jednom mieste.", "desc.product.few": "{name}: porovnanie cien – {shops} obchody, od {price}. História cien, dostupnosť a najlacnejšia ponuka na jednom mieste.", "brief.h1": "<em>{shops} obchodov.</em> Jedno miesto.", "brief.h1.few": "<em>{shops} obchody.</em> Jedno miesto.", quick: "Často vyhľadávané:", "strip.upd": "Aktualizované {d}", "strip.shops": "{n} obchodov", "strip.shops.one": "1 obchod", "strip.shops.few": "{n} obchody", "strip.offers": "{n} ponúk", "sec.deals": "Zľavy týždňa", "hero.text": "Porovnávame <b>{offers}</b> ponúk z <b>{shops}</b> airsoftových obchodov, aby ste nemuseli prechádzať každý zvlášť.", categories: "Kategórie",
      nprod: "{n} produktov", nprod1: "1 produkt", nprod2: "{n} produkty", browseAll: "Zobraziť všetkých {n} produktov", showAll: "Zobraziť všetko ›",
      filters: "Filtre", price: "Cena", from: "od", to: "do", avail: "Dostupnosť", inStockOnly: "Iba skladom", clear: "Zrušiť filtre",
      showMore: "Zobraziť viac", showLess: "Zobraziť menej", any: "Ľubovoľne", allOf: "Všetko", results: "Zobraziť {n} produktov",
      "sort.cheap_here": "Najlacnejšie pri produkte", "sort.relevance": "Najviac porovnávané", "sort.price_asc": "Najlacnejšie", "sort.price_desc": "Najdrahšie", "sort.savings": "Najväčšia úspora", "sort.name": "Názov",
      prev: "‹ Predchádzajúca", next: "Ďalšia ›", pageOf: "Strana {p} z {n}", nothing: "Týmto filtrom nič nezodpovedá.",
      "watch.price": "Strážiť cenu", "watch.stock": "Dať vedieť, keď bude skladom", "watch.target": "Pošlite mi e-mail, keď bude stáť najviac", "watch.stockText": "Raz vám napíšeme, keď ho bude mať niektorý obchod opäť skladom.", "watch.email": "Váš e-mail", "watch.consent": "Súhlasím s použitím e-mailu len pre toto stráženie (po odoslaní upozornenia sa zmaže).", "watch.go": "Začať strážiť", "watch.sent": "Takmer hotovo: potvrďte stráženie odkazom, ktorý sme vám práve poslali e-mailom.", "watch.on": "Toto stráženie už beží; cieľová cena je upravená.", "watch.err": "Nepodarilo sa. Skontrolujte e-mail a skúste to znova.", "watch.rate": "Príliš veľa stráženia naraz. Skúste to o hodinu.", "watch.needConsent": "Zaškrtnite prosím súhlas.", shipFree: "Doprava zadarmo", shipFrom: "+ doprava od {v}", cheapestShip: "Najlacnejšie s dopravou", inStock: "Skladom", inStockOf: "Skladom · {k} z {s} obchodov", outOfStock: "Nie je skladom", fromP: "od", compareN: "Porovnať {n} obchodov ›", "compareN.few": "Porovnať {n} obchody ›", oneShop: "1 obchod",
      compareOffers: "Porovnať {n} ponúk", "compareOffers.few": "Porovnať {n} ponuky", compareOffer: "Zobraziť ponuku", priceCmp: "Porovnanie cien", priceHist: "Vývoj ceny", similar: "Podobné produkty",
      brand: "Značka", category: "Kategória", upTo: "až {v}", save: "ušetríte", inStockAt: "Skladom v {k} z {s} obchodov", outEverywhere: "Nikde skladom",
      removed: "Odstránené", unknown: "Dostupnosť neznáma", goShop: "Do obchodu", cheapest: "Najlacnejšie",
      "pnf.title": "Produkt sa nenašiel", "pnf.text": "Po poslednej aktualizácii mohol byť zlúčený s inou ponukou.", "pnf.link": "Vyhľadajte ho na úvodnej stránke",
      "shops.title": "Obchody, ktoré porovnávame", nshops: "{n} obchodov", "nshops.one": "1 obchod", "nshops.few": "{n} obchody", offersLbl: "ponúk", cheapestOn: "najlacnejšie pri", updatedLbl: "Aktualizované {d}", feed: "feed", crawled: "prechádzané",
      showProducts: "Zobraziť produkty", failed: "Aktualizácia zlyhala", upToDate: "Aktuálne", pending: "Načítava sa…",
      cheapestNote: "„Najlacnejšie pri“ udáva, pri koľkých produktoch má obchod najnižšiu cenu zo všetkých obchodov, ktoré ich predávajú.",
      loadError: "Dáta sa nepodarilo načítať. Obnovte prosím stránku.",
      "f.minshops": "Predáva", "f.save": "Úspora aspoň", "f.brand": "Značka", "f.color": "Farba", "f.power": "Pohon", "f.material": "Materiál",
      "f.cap": "Typ zásobníka", "f.bbw": "Gramáž guličiek", "f.shop": "Obchod", shopsPlus: "{n}+ obchodov",
      "pw.electric": "Elektrický (AEG)", "pw.gas": "Plynový (GBB)", "pw.co2": "CO2", "pw.hpa": "HPA", "pw.spring": "Pružinový / manuálny", "allResults": "Všetky výsledky", "allParams": "Všetky parametre", "clearParams": "Zrušiť vybrané parametre", "close": "Zavrieť", "showN": "Zobraziť {n}", "tile.electric": "AEG", "tile.gas": "GBB", "tile.co2": "CO₂", "tile.spring": "Pružinové", "tile.hpa": "HPA", "f.platform": "Platforma", "pl.ak": "AK", "pl.m4": "M4 a M16", "pl.mp5": "MP5", "pl.ww2": "2. svetová vojna", "pl.bullpup": "Bullpup", "pl.mg": "Guľomety", "ag.rifle": "Pušky", "ag.pistol": "Pištole", "ag.pellets": "Diabolky", "ag.acc": "Príslušenstvo a diely", "f.airgun": "Typ", "f.caliber": "Kaliber",
      "mt.metal": "Kov", "mt.plastic": "Plast / ABS", "cap.low": "Low-cap", "cap.mid": "Mid-cap", "cap.hi": "Hi-cap", "cap.real": "Real-cap",
      "col.black": "Čierna", "col.green": "Zelená", "col.olive": "Olivová", "col.tan": "Piesková", "col.brown": "Hnedá", "col.grey": "Sivá", "col.white": "Biela",
      "col.red": "Červená", "col.blue": "Modrá", "col.pink": "Ružová", "col.orange": "Oranžová", "col.camo": "Maskáčová",
      "theme": "Tmavý / svetlý režim", lang: "Jazyk", privacy: "Ochrana súkromia", about: "O nás a kontakt", deals: "Zľavy týždňa", cheapestPicks: "Najlacnejšie", articles: "Články", photoFrom: "Foto: {shop} – otvoriť v obchode", onlyDiscount: "Ušetrené aspoň 10 %", soldIn2: "Predávané v 2+ obchodoch", availAll: "Všetok tovar", availStock: "Skladom kdekoľvek", moreN: "Ďalších {n}", lessBtn: "Zobraziť menej", priceUpTo: "Do {v}", removeAll: "Zrušiť všetko", origName: "Pôvodný názov", ratesNote: "Ceny v {c} sú prepočítané z Kč kurzom ČNB zo dňa {d}.", zoom: "Zobraziť pôvodnú fotku", showEmail: "Zobraziť e-mail",
    },
    de: {
      "ad": "Anzeige", "cookies": "Cookie-Einstellungen", "offersOf": "Angebote von {total}", "offersOf.one": "Angebot von {total}", "nav.saved": "Merkliste", "save.add": "Merken", "save.remove": "Von der Merkliste entfernen", "save.saved": "Gemerkt", "saved.title": "Merkliste", "saved.empty": "Noch nichts gemerkt. Klicke bei einem Produkt auf das Lesezeichen, dann findest du es hier mit aktuellem Preis.", "saved.note": "Nur in diesem Browser gespeichert. Die Preise werden mehrmals täglich aktualisiert.", "saved.gone": "Einige gemerkte Produkte gibt es nicht mehr; sie wurden entfernt.", "search.ph": "Waffen, Magazine, Red Dots suchen…", "search.btn": "Suchen", "nav.shops": "Shops", loading: "Wird geladen…",
      "foot.about": "Keine Lust mehr, jeden Shop einzeln zu besuchen, um zu sehen, wo es günstiger ist? Das musst du jetzt nicht mehr!\nAlles an einem Ort.", "foot.browse": "Stöbern", "foot.know": "Gut zu wissen",
      "foot.photos": "Produktfotos © die genannten Shops.", "foot.disclaimer": "Die Preise stammen aus öffentlichen Feeds und Produktseiten der Shops und können veraltet sein. Bitte vor dem Kauf im Shop prüfen.",
      updated: "Preise zuletzt aktualisiert am {d}.", all: "Alle Produkte", "sec.most": "In den meisten Shops verglichen", "sec.diff": "Größte Preisunterschiede",
      "nf.title": "Seite nicht gefunden", "nf.home": "Zur Startseite", home: "Start",
      "hero.title": "Finde die günstigste Airsoft-Ausrüstung", "desc.home": "Preisvergleich für Airsoft-Waffen, Magazine, BBs, Optiken, Kleidung und Ausrüstung aus tschechischen Airsoft-Shops an einem Ort. Das günstigste Angebot steht immer oben.", "desc.list": "{name}: {n} Produkte aus {shops} Airsoft-Shops an einem Ort. Vergleiche die Preise und finde das günstigste Angebot.", "desc.list.one": "{name}: 1 Produkt aus {shops} Airsoft-Shops an einem Ort. Vergleiche die Preise und finde das günstigste Angebot.", "desc.product": "{name}: Preisvergleich in {shops} Shops, ab {price}. Preisverlauf, Verfügbarkeit und das günstigste Angebot an einem Ort.", "desc.product.one": "{name}: Preisvergleich, ab {price}. Preisverlauf, Verfügbarkeit und das günstigste Angebot an einem Ort.", "brief.h1": "<em>{shops} Shops.</em> Alles an einem Ort.", quick: "Beliebt:", "strip.upd": "Aktualisiert {d}", "strip.shops": "{n} Shops", "strip.shops.one": "1 Shop", "strip.offers": "{n} Angebote", "sec.deals": "Angebote der Woche", "hero.text": "Wir vergleichen <b>{offers}</b> Angebote aus <b>{shops}</b> Airsoft-Shops, damit du nicht jeden einzeln öffnen musst.", categories: "Kategorien",
      nprod: "{n} Produkte", nprod1: "1 Produkt", browseAll: "Alle {n} Produkte anzeigen", showAll: "Alle anzeigen ›",
      filters: "Filter", price: "Preis", from: "von", to: "bis", avail: "Verfügbarkeit", inStockOnly: "Nur auf Lager", clear: "Filter zurücksetzen",
      showMore: "Mehr anzeigen", showLess: "Weniger anzeigen", any: "Beliebig", allOf: "Alle", results: "{n} Produkte anzeigen",
      "sort.cheap_here": "Hier am günstigsten", "sort.relevance": "Meist verglichen", "sort.price_asc": "Günstigste", "sort.price_desc": "Teuerste", "sort.savings": "Größte Ersparnis", "sort.name": "Name",
      prev: "‹ Zurück", next: "Weiter ›", pageOf: "Seite {p} von {n}", nothing: "Keine Produkte passen zu diesen Filtern.",
      "watch.price": "Preis beobachten", "watch.stock": "Benachrichtigen, wenn wieder auf Lager", "watch.target": "Schreib mir, wenn es höchstens kostet", "watch.stockText": "Wir schreiben dir einmal, sobald ein Shop es wieder auf Lager hat.", "watch.email": "Deine E-Mail", "watch.consent": "Ich bin einverstanden, dass meine E-Mail nur für diesen Alarm genutzt wird (gelöscht, sobald die E-Mail verschickt ist).", "watch.go": "Beobachten", "watch.sent": "Fast geschafft: bestätige den Alarm über den Link, den wir dir gerade geschickt haben.", "watch.on": "Dieser Alarm läuft schon; der Wunschpreis ist aktualisiert.", "watch.err": "Das hat nicht geklappt. Prüfe die E-Mail-Adresse und versuche es erneut.", "watch.rate": "Zu viele Alarme auf einmal. Versuch es in einer Stunde.", "watch.needConsent": "Bitte setze das Häkchen zur Einwilligung.", shipFree: "Versandkostenfrei", shipFrom: "+ Versand ab {v}", cheapestShip: "Am günstigsten mit Versand", inStock: "Auf Lager", inStockOf: "Auf Lager · {k} von {s} Shops", outOfStock: "Nicht auf Lager", fromP: "ab", compareN: "{n} Shops vergleichen ›", oneShop: "1 Shop",
      compareOffers: "{n} Angebote vergleichen", compareOffer: "Angebot ansehen", priceCmp: "Preisvergleich", priceHist: "Preisverlauf", similar: "Ähnliche Produkte",
      brand: "Marke", category: "Kategorie", upTo: "bis {v}", save: "Ersparnis", inStockAt: "Auf Lager in {k} von {s} Shops", outEverywhere: "Überall ausverkauft",
      removed: "Entfernt", unknown: "Verfügbarkeit unbekannt", goShop: "Zum Shop", cheapest: "Günstigster",
      "pnf.title": "Produkt nicht gefunden", "pnf.text": "Es wurde nach dem letzten Update eventuell mit einem anderen Angebot zusammengeführt.", "pnf.link": "Auf der Startseite suchen",
      "shops.title": "Verglichene Shops", nshops: "{n} Shops", "nshops.one": "1 Shop", offersLbl: "Angebote", cheapestOn: "am günstigsten bei", updatedLbl: "Aktualisiert {d}", feed: "Feed", crawled: "gecrawlt",
      showProducts: "Produkte anzeigen", failed: "Update fehlgeschlagen", upToDate: "Aktuell", pending: "Wird geladen…",
      cheapestNote: "„Am günstigsten bei“ zählt die Produkte, die dieser Shop unter allen Anbietern am günstigsten verkauft.",
      loadError: "Daten konnten nicht geladen werden. Bitte Seite neu laden.",
      "f.minshops": "Erhältlich in", "f.save": "Ersparnis mindestens", "f.brand": "Marke", "f.color": "Farbe", "f.power": "Antrieb", "f.material": "Material",
      "f.cap": "Magazintyp", "f.bbw": "BB-Gewicht", "f.shop": "Shop", shopsPlus: "{n}+ Shops",
      "pw.electric": "Elektrisch (AEG)", "pw.gas": "Gas (GBB)", "pw.co2": "CO2", "pw.hpa": "HPA", "pw.spring": "Feder / manuell", "allResults": "Alle Ergebnisse", "allParams": "Alle Parameter", "clearParams": "Ausgewählte Parameter löschen", "close": "Schließen", "showN": "{n} anzeigen", "tile.electric": "AEG", "tile.gas": "GBB", "tile.co2": "CO₂", "tile.spring": "Federdruck", "tile.hpa": "HPA", "f.platform": "Plattform", "pl.ak": "AK", "pl.m4": "M4 & M16", "pl.mp5": "MP5", "pl.ww2": "Zweiter Weltkrieg", "pl.bullpup": "Bullpup", "pl.mg": "Maschinengewehre", "ag.rifle": "Gewehre", "ag.pistol": "Pistolen", "ag.pellets": "Diabolos", "ag.acc": "Zubehör & Teile", "f.airgun": "Typ", "f.caliber": "Kaliber",
      "mt.metal": "Metall", "mt.plastic": "Kunststoff / ABS", "cap.low": "Low-Cap", "cap.mid": "Mid-Cap", "cap.hi": "Hi-Cap", "cap.real": "Real-Cap",
      "col.black": "Schwarz", "col.green": "Grün", "col.olive": "Oliv", "col.tan": "Tan", "col.brown": "Braun", "col.grey": "Grau", "col.white": "Weiß",
      "col.red": "Rot", "col.blue": "Blau", "col.pink": "Rosa", "col.orange": "Orange", "col.camo": "Tarn",
      "theme": "Dunkel / hell", lang: "Sprache", privacy: "Datenschutz", about: "Über uns & Kontakt", deals: "Angebote der Woche", cheapestPicks: "Günstigste Tipps", articles: "Ratgeber", photoFrom: "Foto: {shop} – im Shop öffnen", onlyDiscount: "Mindestens 10 % gespart", soldIn2: "In 2+ Shops erhältlich", availAll: "Alle Artikel", availStock: "Irgendwo auf Lager", moreN: "{n} weitere", lessBtn: "Weniger anzeigen", priceUpTo: "Bis {v}", removeAll: "Alle entfernen", origName: "Originalname", ratesNote: "Preise in {c} sind aus CZK zum Kurs der Tschechischen Nationalbank vom {d} umgerechnet.", zoom: "Originalfoto anzeigen", showEmail: "E-Mail-Adresse anzeigen",
    },
  };
  const CAT_NAMES = {
    // order: en, cs, sk, de
    weapons: ["Guns", "Zbraně", "Zbrane", "Waffen"], ammo: ["Magazines, BBs & gas", "Zásobníky, kuličky a plyn", "Zásobníky, guličky a plyn", "Magazine, BBs & Gas"],
    sights: ["Optics & lights", "Optika a svítilny", "Optika a svietidlá", "Optik & Licht"], upgrades: ["Parts & accessories", "Díly a příslušenství", "Diely a príslušenstvo", "Teile & Zubehör"],
    gear: ["Tactical gear", "Taktická výstroj", "Taktická výstroj", "Taktische Ausrüstung"], protection: ["Protection", "Ochrana", "Ochrana", "Schutz"],
    apparel: ["Clothing & boots", "Oblečení a obuv", "Oblečenie a obuv", "Kleidung & Schuhe"], misc: ["Other", "Ostatní", "Ostatné", "Sonstiges"],
    radios: ["Radios & headsets", "Vysílačky a headsety", "Vysielačky a headsety", "Funk & Headsets"], food: ["Food", "Jídlo", "Jedlo", "Essen"],
    guns: ["Rifles", "Pušky", "Pušky", "Gewehre"], smgs: ["SMGs", "Samopaly", "Samopaly", "Maschinenpistolen"], pistols: ["Pistols", "Pistole", "Pištole", "Pistolen"],
    snipers: ["Snipers", "Odstřelovací pušky", "Odstreľovacie pušky", "Scharfschützengewehre"], shotguns: ["Shotguns", "Brokovnice", "Brokovnice", "Schrotflinten"],
    magazines: ["Magazines", "Zásobníky", "Zásobníky", "Magazine"], bbs: ["BBs", "Kuličky", "Guličky", "BBs"], gas: ["Gas & CO2", "Plyn a CO2", "Plyn a CO2", "Gas & CO2"],
    optics: ["Optics", "Optika", "Optika", "Optiken"], lights: ["Lights", "Svítilny", "Svietidlá", "Lampen"],
    speedloaders: ["Speedloaders", "Rychloplničky", "Rýchloplničky", "Speedloader"],
    reddots: ["Red dots & holographic sights", "Kolimátory a holografy", "Kolimátory a holografy", "Red Dots & Holosights"],
    lasers: ["Lasers", "Lasery", "Lasery", "Laser"], headlamps: ["Headlamps", "Čelovky", "Čelovky", "Stirnlampen"],
    cleaning: ["Cleaning products", "Čisticí prostředky", "Čistiace prostriedky", "Reinigungsmittel"],
    sightsother: ["Others", "Ostatní", "Ostatné", "Sonstiges"],
    parts: ["Parts & upgrades", "Díly a upgrady", "Diely a upgrady", "Teile & Tuning"], batteries: ["Batteries", "Baterie", "Batérie", "Akkus"], chargers: ["Chargers", "Nabíječky", "Nabíjačky", "Ladegeräte"],
    vests: ["Vests & plate carriers", "Vesty a nosiče plátů", "Vesty a nosiče plátov", "Westen & Plattenträger"], pouches: ["Pouches & bags", "Sumky a tašky", "Sumky a tašky", "Taschen & Rucksäcke"],
    holsters: ["Holsters", "Pouzdra", "Puzdrá", "Holster"], slings: ["Slings", "Popruhy", "Popruhy", "Tragegurte"],
    masks: ["Masks", "Masky", "Masky", "Masken"], eyewear: ["Goggles & glasses", "Brýle", "Okuliare", "Schutzbrillen"], helmets: ["Helmets", "Helmy", "Prilby", "Helme"], gloves: ["Gloves", "Rukavice", "Rukavice", "Handschuhe"],
    hats: ["Hats & caps", "Čepice a kšiltovky", "Čiapky a šiltovky", "Mützen & Caps"], balaclavas: ["Balaclavas", "Kukly", "Kukly", "Sturmhauben"],
    scarves: ["Scarves", "Šátky a nákrčníky", "Šatky a nákrčníky", "Tücher & Schals"], shirts: ["Shirts", "Trička a košile", "Tričká a košele", "Shirts & Hemden"],
    patches: ["Patches", "Nášivky", "Nášivky", "Patches"], hoodies: ["Hoodies", "Mikiny", "Mikiny", "Hoodies & Pullover"],
    jackets: ["Jackets", "Bundy", "Bundy", "Jacken"], ghillie: ["Ghillie suits", "Hejkalové obleky", "Ghillie obleky", "Ghillie-Anzüge"],
    boots: ["Boots", "Boty", "Topánky", "Stiefel & Schuhe"], trousers: ["Trousers", "Kalhoty", "Nohavice", "Hosen"],
    shorts: ["Shorts", "Kraťasy", "Kraťasy", "Shorts"],
    clothing: ["Others", "Ostatní", "Ostatné", "Sonstiges"],
    comms: ["Radios & headsets", "Vysílačky a headsety", "Vysielačky a headsety", "Funk & Headsets"], grenades: ["Pyro & grenade launchers", "Pyro a granátomety", "Pyro a granátomety", "Pyro & Granatwerfer"],
    food: ["Food", "Jídlo", "Jedlo", "Essen"],
    airguns: ["Airguns", "Vzduchové zbraně", "Vzduchové zbrane", "Luftdruckwaffen"], melee: ["Melee", "Chladné zbraně", "Chladné zbrane", "Nahkampfwaffen"],
    bows: ["Bows & crossbows", "Luky a kuše", "Luky a kuše", "Bögen & Armbrüste"], targets: ["Targets", "Terče", "Terče", "Zielscheiben"],
    magnets: ["Magnets", "Magnetky", "Magnetky", "Magnete"], books: ["Books, journals & catalogues", "Knihy, časopisy a katalogy", "Knihy, časopisy a katalógy", "Bücher, Zeitschriften & Kataloge"],
    cables: ["Cables & adapters", "Kabely a redukce", "Káble a redukcie", "Kabel & Adapter"],
    other: ["Other", "Ostatní", "Ostatné", "Sonstiges"],
  };
  // Header slogans: the first one explains the name and is shown on a visitor's first visit;
  // after that a random one, never the same twice in a row. Keep each under ~36 characters.
  const SLOGANS = {
    en: ["Compare? Airsoft? Compairsoft.", "Every shop in your sights.", "Zero in on the best price.", "Lock on to the best deal.",
      "Don't blind-fire. Compare first.", "Your wallet takes no hits.", "Overpaying is friendly fire."],
    cs: ["Porovnat? Airsoft? Compairsoft.", "Všechny obchody na mušce.", "Zamiř na nejlepší cenu.", "Nestřílej naslepo. Porovnej.",
      "Peněženka bez zásahu.", "Přeplácení je friendly fire.", "Stejná zbraň, nižší cena."],
    sk: ["Porovnať? Airsoft? Compairsoft.", "Všetky obchody na muške.", "Zameraj sa na najlepšiu cenu.", "Nestrieľaj naslepo. Porovnaj.",
      "Peňaženka bez zásahu.", "Preplácanie je friendly fire.", "Rovnaká zbraň, nižšia cena."],
    de: ["Vergleichen? Airsoft? Compairsoft.", "Alle Shops im Visier.", "Den besten Preis im Fadenkreuz.", "Nicht blind feuern. Vergleichen.",
      "Kein Treffer für deinen Geldbeutel.", "Zu viel zahlen ist Friendly Fire.", "Gleiche Waffe, besserer Preis."],
  };
  const sloganIdx = (() => {
    let last = null;
    try { last = localStorage.getItem("slogan"); } catch (e) { /* private mode */ }
    let i = 0;
    if (last !== null) do i = Math.floor(Math.random() * SLOGANS.en.length); while (String(i) === last);
    try { localStorage.setItem("slogan", String(i)); } catch (e) { /* private mode */ }
    return i;
  })();
  function showSlogan() {
    const el = document.getElementById("slogan");
    if (!el) return;
    const text = (SLOGANS[lang] || SLOGANS.en)[sloganIdx];
    const [before, after] = text.split("Compairsoft");
    el.textContent = before;
    if (after !== undefined) {  // the name keeps the logo's two colours
      const name = document.createElement("i"), b = document.createElement("b");
      b.textContent = "airsoft"; name.append("Comp", b, after); el.append(name);
    }
  }
  let lang = LANGS.includes(document.documentElement.lang) ? document.documentElement.lang : "en";
  const plural = {};
  const t = (key, vars) => {
    const n = vars && (vars.n ?? vars.shops);
    let s;
    if (typeof n === "number" && T[lang]) {
      plural[lang] ??= new Intl.PluralRules(lang);
      s = T[lang][`${key}.${plural[lang].select(n)}`];
    }
    s ??= (T[lang] && T[lang][key]) ?? T.en[key] ?? key;
    if (vars) for (const [k, v] of Object.entries(vars)) s = s.replaceAll(`{${k}}`, v);
    return s;
  };
  const catName = (slug) => (CAT_NAMES[slug] || CAT_NAMES.other)[["en", "cs", "sk", "de"].indexOf(lang)];
  // Czech and Slovak: 1 produkt, 2–4 produkty, 5+ produktů / produktov
  const nprod = (n) => (n === 1 ? t("nprod1") : n >= 2 && n <= 4 && T[lang].nprod2 ? t("nprod2", { n: fmt(n) }) : t("nprod", { n: fmt(n) }));

  // ---------------------------------------------------------------- helpers
  // Links and images come from shop data: only absolute http(s) URLs (no javascript:, data:…).
  // The export checks them too; this second guard also covers JSON left over in caches.
  const safeUrl = (u) => {
    try {
      const x = new URL(String(u ?? ""));
      return x.protocol === "http:" || x.protocol === "https:" ? x.href : "";
    } catch { return ""; }
  };
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const cache = {};
  const json = (u) => (cache[u] ||= fetch(`${u}?v=${V}`).then((r) => { if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); }));
  const fold = (s) => String(s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  // Dates are always DD.MM.YYYY (with HH:MM when the value has a time), whatever the language.
  const fmtDate = (v) => {
    const m = /^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}:\d{2}))?/.exec(v || "");
    return m ? `${m[3]}.${m[2]}.${m[1]}${m[4] ? " " + m[4] : ""}` : v;
  };
  const fmt = (n) => Math.round(n).toLocaleString("cs-CZ").replace(/\s/g, " ");
  // Prices are stored in the base currency (CZK) and converted for display at the ČNB daily rate.
  const LOCALES = { cs: "cs-CZ", sk: "sk-SK", en: "en-GB", de: "de-DE" };
  let RATES = { [BASE]: 1 };
  let cur = (() => { try { return localStorage.getItem("currency"); } catch (e) { return null; } })()
    || ({ sk: "EUR", de: "EUR" }[document.documentElement.lang] || BASE);
  const rate = () => RATES[cur] || 1;
  const toCur = (v) => v / rate();
  const fmtCur = (x) => (cur === "CZK" ? fmt(x) + " Kč"
    : x.toLocaleString(LOCALES[lang] || "en-GB", { style: "currency", currency: cur, maximumFractionDigits: x >= 1000 ? 0 : 2 }));
  const money = (v) => (v == null ? "–" : fmtCur(toCur(v)));
  // Icons and drawings are separate SVG files, cached by the browser (the HTML is sent uncompressed).
  const SPRITE_V = (document.documentElement.dataset.v || "").replace(/\D/g, "");  // digits only
  // a product photo: lists give our copies as "<bucket><hash>" (SITE.img holds the hosts), else a full address
  const pic = (x) => { const i = x && x.i; if (!i) return "";
    if (/^\d[0-9a-f]{20}$/.test(i) && (SITE.img || [])[+i[0]]) return safeUrl(`${SITE.img[+i[0]]}/${i.slice(1)}.webp`);
    return safeUrl(i); };
  const ICONS_SVG = `/static/icons.svg?v=${SPRITE_V}`, ILLU_SVG = `/static/illustrations.svg?v=${SPRITE_V}`;
  const icon = (name, cls = "ic") => `<svg class="${cls}"><use href="${ICONS_SVG}#i-${name}"/></svg>`;
  const groupIcon = (c) => icon(ICONS[GROUP_OF[c] || c] || "image", "ph");
  const P = () => new URLSearchParams(location.search);
  const url = (over) => {
    const p = P();
    for (const [k, v] of Object.entries(over)) (v === "" || v == null) ? p.delete(k) : p.set(k, v);
    const s = p.toString();
    return "/" + (s ? "?" + s : "");
  };
  // Only categories the site defines; anything else from the address bar is ignored.
  const knownCat = (v) => (v && (GROUPS[v] || CATS[v]) ? v : "");
  const catHref = (c) => (knownCat(c) ? "/?cat=" + encodeURIComponent(c) : "/?all=1");
  const list = (p, k) => (p.get(k) || "").split(",").filter(Boolean);

  // ---------------------------------------------------------------- shell: language, theme
  function applyShell() {
    document.documentElement.lang = lang;
    showSlogan();
    document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
    document.querySelectorAll("[data-i18n-ph]").forEach((el) => { el.placeholder = t(el.dataset.i18nPh); });
    document.querySelectorAll(".catbar [data-group] span").forEach((el) => { el.textContent = catName(el.parentElement.dataset.group); });
    document.querySelectorAll('a[data-i18n="articles"]').forEach((a) => { a.href = ARTICLE_LISTS[lang] || "/clanky/"; });
    const sel = document.getElementById("lang");
    sel.value = lang; sel.setAttribute("aria-label", t("lang"));
    document.getElementById("theme").setAttribute("aria-label", t("theme"));
  }
  const store = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } };
  // Saved products ("bookmarks"): kept in this browser only, newest first, as a small copy of the product
  // card so the list draws without loading the big product files; prices are refreshed from data/q.
  const SAVED_MAX = 200;
  let saved = (() => { try { const v = JSON.parse(localStorage.getItem("saved") || "[]"); return Array.isArray(v) ? v.filter((x) => x && /^[0-9a-f]{12}$/.test(x.id))
    .map((x) => ({ ...x, ...Object.fromEntries(["p", "w", "x", "s", "k"].map((f) => [f, Number(x[f]) || 0])) })) : []; } catch (e) { return []; } })();
  const CARDS = new Map();  // id -> card data seen on this page, copied when the product is saved
  const isSaved = (id) => saved.some((x) => x.id === id);
  const snap = (p) => ({ id: p.id, t: p.t, c: p.c, p: p.p, x: p.x, s: p.s, k: p.k, i: p.i, b: p.b, ...(p.il ? { il: p.il, iw: p.iw } : {}) });
  function showSavedCount() {
    const el = document.getElementById("saved-n");
    if (el) { el.textContent = saved.length; el.hidden = !saved.length; }
  }
  function writeSaved() { store("saved", JSON.stringify(saved)); showSavedCount(); }
  const saveBtn = (id, big = false) => {
    const on = isSaved(id), label = t(on ? "save.remove" : "save.add");
    return `<button type="button" class="save-btn${big ? " big" : ""}${on ? " on" : ""}" data-save="${id}" aria-pressed="${on}" aria-label="${esc(label)}" title="${esc(label)}">${icon("bookmark")}${big ? `<span>${t(on ? "save.saved" : "save.add")}</span>` : ""}</button>`;
  };
  function markSaveButtons(id) {
    const on = isSaved(id), label = t(on ? "save.remove" : "save.add");
    document.querySelectorAll(`[data-save="${id}"]`).forEach((b) => {
      b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); b.setAttribute("aria-label", label); b.title = label;
      const span = b.querySelector("span"); if (span) span.textContent = t(on ? "save.saved" : "save.add");
    });
  }
  document.addEventListener("click", (e) => {
    const b = e.target.closest("[data-save]");
    if (!b) return;
    e.preventDefault(); e.stopPropagation();  // the button sits on a card link
    const id = b.dataset.save;
    if (isSaved(id)) saved = saved.filter((x) => x.id !== id);
    else if (CARDS.has(id)) saved = [snap(CARDS.get(id)), ...saved].slice(0, SAVED_MAX);
    writeSaved(); markSaveButtons(id);
  }, true);
  // Ads (Google AdSense): one spot between product rows on lists, one under the price comparison. A spot
  // Google leaves empty (no ad, or no consent yet decided) collapses through CSS.
  const AD_SLOTS = SITE.adSlots || {};
  const adBox = (where) => (SITE.ads && /^\d{6,15}$/.test(AD_SLOTS[where] || "")) ? `<div class="ad ad-${where}"><span class="ad-label">${t("ad")}</span>
      <ins class="adsbygoogle" data-ad-client="${esc(SITE.adClient)}" data-ad-slot="${AD_SLOTS[where]}" data-ad-format="auto" data-full-width-responsive="true"></ins></div>` : "";
  function fillAds() {
    document.querySelectorAll("ins.adsbygoogle:not([data-adsbygoogle-status])").forEach(() => {
      try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) { /* blocked or not loaded */ }
    });
  }
  document.addEventListener("click", (e) => {  // "Cookie settings": Google's consent dialog, to change or withdraw consent
    if (!e.target.closest("[data-consent]")) return;
    e.preventDefault();
    window.googlefc = window.googlefc || {};
    window.googlefc.callbackQueue = window.googlefc.callbackQueue || [];
    window.googlefc.callbackQueue.push({ CONSENT_API_READY: () => window.googlefc.showRevocationMessage() });
  });
  addEventListener("storage", (e) => {  // another tab changed the list
    if (e.key !== "saved") return;
    try { saved = JSON.parse(e.newValue || "[]"); } catch (err) { saved = []; }
    showSavedCount(); document.querySelectorAll("[data-save]").forEach((b) => markSaveButtons(b.dataset.save));
  });
  // Filters fold away: the whole box (its bar) and each section (its heading). Remembered in the browser.
  const folded = new Set((() => { try { return JSON.parse(localStorage.getItem("folded") || "[]"); } catch (e) { return []; } })());
  const foldCls = (key) => (folded.has(key) ? "folded" : "");
  const filtersOpen = () => { let v = null; try { v = localStorage.getItem("filtersOpen"); } catch (e) { /* private mode */ }
    return v === null ? innerWidth >= 900 : v === "1"; };
  document.getElementById("cur").addEventListener("change", (e) => {
    cur = e.target.value; store("currency", cur); go(() => {});
  });
  document.getElementById("lang").addEventListener("change", (e) => {
    lang = e.target.value; store("lang", lang);
    // An article in another language is a page of its own: open it instead of translating around this one.
    const other = document.body.dataset.page === "article" && document.querySelector(`link[rel="alternate"][hreflang="${lang}"]`);
    if (other) { location.href = new URL(other.href).pathname; return; }
    TR = {}; itemsCache.trKey = null; applyShell(); go(() => {});
  });
  document.getElementById("theme").addEventListener("click", () => {
    const d = document.documentElement;
    const dark = d.dataset.theme ? d.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    d.dataset.theme = dark ? "light" : "dark"; store("theme", d.dataset.theme);
  });

  // ---------------------------------------------------------------- pieces
  // i: position in its row or grid. The first few are on screen at once, so they load straight
  // away (and the very first with high priority); the rest wait until they are scrolled to.
  function card(p, i = 99) {
    CARDS.set(p.id, p);
    // a deal shows its drop against the earlier / next-cheapest price ("w"), others the spread between shops
    const ref = p.w > p.p ? p.w : p.s > 1 ? p.x : 0;
    const save = ref > p.p ? `<span class="badge-save">−${Math.round((1 - p.p / ref) * 100)} %</span>` : "";
    const stock = p.k ? `<span class="stock yes">${p.s > 1 ? `${p.k}/${p.s} ${t("inStock").toLowerCase()}` : t("inStock")}</span>` : `<span class="stock no">${t("outOfStock")}</span>`;
    const img = pic(p) ? `<img src="${esc(safeUrl(pic(p)))}" alt="" ${i < 5 ? `loading="eager"${i === 0 ? ' fetchpriority="high"' : ""}` : 'loading="lazy"'} referrerpolicy="no-referrer">` : "";
    // A shop that allows its photo only with a link back: the photo opens that shop's product page,
    // the rest of the card our comparison as usual.
    const link = img && safeUrl(p.il);
    const thumb = link
      ? `<a class="thumb" href="${esc(safeUrl(p.il))}" target="_blank" rel="noopener noreferrer nofollow" title="${esc(t("photoFrom", { shop: p.iw || "" }))}">${groupIcon(p.c)}${img}${save}${saveBtn(p.id)}</a>`
      : `<div class="thumb">${groupIcon(p.c)}${img}${save}${saveBtn(p.id)}</div>`;
    return `<${link ? 'div class="card card-split"' : `a class="card" href="/product/${p.id}"`}>
      ${thumb}
      <${link ? `a class="card-rest" href="/product/${p.id}"` : 'div class="card-rest"'}><div class="card-body">
        <div class="card-meta"><span class="card-brand">${esc(p.b || "")}</span>${stock}</div><div class="name">${esc(nameOf(p))}</div>
        <div class="price-row"><div class="price">${p.s > 1 ? `<small>${t("fromP")}</small> ` : ""}${money(p.p)}</div>${p.w > p.p ? `<s class="was">${money(p.w)}</s>` : ""}</div>
        <div class="cmp ${p.s > 1 ? "multi" : ""}">${p.s > 1 ? t("compareN", { n: p.s }) : t("oneShop")}</div>
      </div></${link ? "a" : "div"}></${link ? "div" : "a"}>`;
  }
  const row = (title, more, items) => items.length ? `
    <div class="sec-head"><h2 class="sec-title">${esc(title)}</h2>${more ? `<a href="${more}">${t("showAll")}</a>` : ""}</div>
    <div class="row-one">${items.map(card).join("")}</div>` : "";
  const markGroup = (g) => document.querySelectorAll(".catbar a").forEach((a) => a.classList.toggle("on", a.dataset.group === g));

  // ---------------------------------------------------------------- home
  // On the homepage the category bar slides in only once the category tiles have scrolled away.
  let tilesObserver = null;
  function catbarFollow(target) {
    const top = document.querySelector(".top");
    if (tilesObserver) { tilesObserver.disconnect(); tilesObserver = null; }
    if (!target || !("IntersectionObserver" in window)) {
      top.classList.remove("cats-hidden"); document.documentElement.classList.remove("home-start"); return;
    }
    tilesObserver = new IntersectionObserver(([entry]) => {
      top.classList.toggle("cats-hidden", entry.isIntersecting);
      document.documentElement.classList.remove("home-start");
    }, { threshold: 0 });
    tilesObserver.observe(target);
  }
  // Some category tiles have several pictures; one is picked at random per visit.
  const ILLU = {
    weapons: ["weapons", "weapons-ak", "weapons-smg", "weapons-pistol", "weapons-sniper", "weapons-shotgun"],
    protection: ["protection", "protection-goggles", "protection-glasses", "protection-mask", "protection-glove", "protection-headset"],
  };
  // subcategory -> drawing in illustrations.svg (cat-<name>)
  const SUB_ILLU = {
    pistols: "weapons-pistol", guns: "weapons", smgs: "weapons-smg", shotguns: "weapons-shotgun", snipers: "weapons-sniper",
    airguns: "sub-airguns", grenades: "sub-grenades", magazines: "sub-magazines", bbs: "sub-bbs", gas: "sub-gas",
    optics: "sights", lights: "sub-lights", reddots: "sub-reddots", speedloaders: "sub-speedloaders", lasers: "sub-lasers", headlamps: "sub-headlamps",
    cleaning: "sub-cleaning", sightsother: "sub-sightsother", parts: "upgrades", batteries: "sub-batteries", chargers: "sub-chargers",
    vests: "gear", pouches: "sub-pouches", holsters: "sub-holsters", slings: "sub-slings",
    masks: "protection-mask", eyewear: "protection-goggles", helmets: "protection", gloves: "protection-glove",
    clothing: "apparel", comms: "radios", food: "food",
    hats: "sub-hats", balaclavas: "sub-balaclavas", scarves: "sub-scarves", shirts: "sub-shirts", patches: "sub-patches", hoodies: "sub-hoodies",
    jackets: "sub-jackets", ghillie: "sub-ghillie", boots: "sub-boots", trousers: "sub-trousers", shorts: "sub-shorts",
    melee: "sub-melee", bows: "sub-bows", targets: "sub-targets", magnets: "sub-magnets", books: "sub-books", cables: "sub-cables", other: "misc",
  };
  const ILLU_PICK = Object.fromEntries(Object.entries(ILLU).map(([g, l]) => [g, l[Math.floor(Math.random() * l.length)]]));
  const QUICK = ["Glock 17", "M4", "AK-74", "0,25 g", "Green gas", "CO2", "LiPo"];
  function home(m) {
    setCanonical("/");
    setJsonLd(null);
    markGroup(null);
    if (TR_LANGS.includes(lang) && m.tr) Object.assign(TR, m.tr[lang] || {});
    document.title = `CompAirsoft – ${t("hero.title")}`;
    setDesc(t("desc.home"));
    // categories as numbered crates
    let no = 0;
    const tiles = Object.entries(GROUPS).map(([g, [, , subs]]) => {
      const total = subs.reduce((n, s) => n + (m.counts[s] || 0), 0);
      if (!total) return "";
      no += 1;
      return `<a class="crate" href="/?cat=${g}"><span class="no">${String(no).padStart(2, "0")}</span>
        <svg class="illu" viewBox="0 0 160 90" aria-hidden="true"><use href="${ILLU_SVG}#cat-${ILLU_PICK[g] || g}"/></svg>
        <span class="lbl">${esc(catName(g))}</span><span class="cnt">${nprod(total)}</span></a>`;
    }).join("");
    const titles = { "Deals of the week": t("sec.deals"), "Compared in the most shops": t("sec.most"), "Biggest price differences": t("sec.diff") };
    const quick = QUICK.map((q) => `<a href="${url({ q })}">${esc(q)}</a>`).join("");
    app.innerHTML = `
      <section class="brief"><div><h1>${t("brief.h1", { shops: m.stats.shops })}</h1><p data-nosnippet>${t("foot.about").replace("\n", "<br>")}</p></div>
        <div class="quick"><span class="lab">${t("quick")}</span>${quick}</div></section>
      <div class="hero-cats"><div class="sec-head"><h2 class="sec-title">${t("categories")}</h2></div><section class="crates">${tiles}</section></div>
      ${m.sections.map((s) => row(titles[s.title] || s.title, s.more, s.items)).join("")}
      <div class="center"><a class="btn btn-big" href="/?all=1">${t("browseAll", { n: fmt(m.stats.products) })}</a></div>`;
    catbarFollow(app.querySelector(".hero-cats"));
  }

  // ---------------------------------------------------------------- listing with facets
  // A search word matches at the start of a word in the name. Model codes stay whole: "m4" finds
  // M4, M4A1 and M4/M16 but not M40 or M45; short words find themselves and their plural
  // ("ak" finds AK-47 and AKS-74U, not "akumulátor"); longer words also match as a prefix
  // ("pistol" finds "pistole"); numbers also match after letters ("416" finds HK416).
  const wordRx = (w) => {
    const e = w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const head = /^[0-9]/.test(w) ? "(?:^|[^0-9])" : "(?:^|[^a-z0-9])";
    const tail = /[0-9]$/.test(w) ? "(?![0-9])" : w.length <= 3 ? "(?=s?(?![a-z]))" : "";
    return new RegExp(head + e + tail);
  };
  function matcher(q, syn) {
    const words = fold(q).split(/[^a-z0-9.]+/).filter(Boolean);
    const alts = words.map((w) => [w, ...(syn[w] || [])].map(wordRx));
    return (p) => { const k = "_f" + lang, s = (p[k] ||= fold(p.t + " " + (TR[p.id] || "") + " " + (p.b || ""))); return alts.every((o) => o.some((rx) => rx.test(s))); };
  }
  const tagVals = (prefix) => (p) => (p.a || []).filter((x) => x.startsWith(prefix)).map((x) => x.slice(prefix.length));
  // name, url param, values of a product, label of a value
  const DRILL_TYPES = ["pistols", "guns", "smgs", "shotguns", "snipers"];
  const DRILL_POWERS = ["electric", "gas", "co2", "hpa", "spring"];
  const DRILL_PLATFORMS = ["ak", "m4", "mp5", "ww2", "bullpup", "mg"];
  const DRILL_VALUES = { power: DRILL_POWERS, platform: DRILL_PLATFORMS, airgun: ["rifle", "pistol", "pellets", "acc"],
    caliber: ["4.5", "5.0", "5.5", "6.35", "7.62", "9"],
    // parts: system (AEG, GBB, manual) > kind of part
    psys: ["aeg", "gbb", "manual", "other"],
    ptype: ["barrel", "bucking", "hopup", "spring", "gearbox", "gbparts", "motor", "piston", "cylinder", "nozzle", "gears", "mosfet",
      "trigger", "wiring", "bolt", "seals", "stock", "handguard", "grip", "rail", "suppressor", "muzzle", "sights", "bipod", "catch",
      "screws", "care", "tools", "kit", "other"] };
  // Filter parameters come from meta.json (airsoftcompare/params.py): definitions, tabs and which
  // category uses which. A facet is [id, url key, values of a product, label of a value, kind].
  let PARAMS = {}, PSECT = {}, CATP = {};
  const LI = () => Math.max(0, ["en", "cs", "sk", "de"].indexOf(lang));
  const pName = (id) => (PARAMS[id] ? PARAMS[id].l[LI()] : t("f." + id));
  const pUrl = (id) => (PARAMS[id] && PARAMS[id].u) || id;
  const pLabel = (id) => (v) => {
    const d = PARAMS[id] || {};
    if (d.v && d.v[v]) return d.v[v][LI()];
    if (d.vp && t(d.vp + v) !== d.vp + v) return t(d.vp + v);
    if (d.f === "g") return v.replace(".", ",") + " g";
    if (d.f === "mm") return (lang === "en" ? v : v.replace(".", ",") + " ") + "mm";
    return id === "color" ? v[0].toUpperCase() + v.slice(1) : v;
  };
  const facetOf = (id) => {
    const d = PARAMS[id];
    if (d.k === "range") return [id, pUrl(id), (p) => (p.n && p.n[id] != null ? [p.n[id]] : []), null, "range"];
    return [id, pUrl(id), tagVals((d.t || id) + ":"), d.k === "bool" ? () => pName(id) : pLabel(id), d.k];
  };
  const BRAND = ["brand", "brand", (p) => (p.b ? [p.b] : []), (v) => v, "enum"];
  const SHOP = ["shop", "shop", (p) => p.h.map(String), null, "enum"];
  function facetsFor(c) {
    const conf = CATP[c];
    // without a category (all products, a shop, a search) only filters that fit every product
    const ids = (conf ? conf.a : ["color"]).filter((id) => PARAMS[id]);
    return { facets: [BRAND, ...ids.map(facetOf), SHOP], basic: ["brand", ...(conf ? conf.b : [])] };
  }
  // every address key a filter can use (to tell a filtered listing from the homepage)
  const paramKeys = () => Object.keys(PARAMS).flatMap((id) => (PARAMS[id].k === "range" ? [pUrl(id) + "_min", pUrl(id) + "_max"] : [pUrl(id)]));
  let itemsCache = { key: null, items: [] };
  const TR_LANGS = ["en", "de", "sk"];
  let TR = {};  // product id -> name in the current language (machine translation)
  const nameOf = (p) => TR[p.id] || p.t;
  // Product lists: one category group (data/g/<group>.json), one shop's products (data/s/<id>.json,
  // so "Show products" of a shop doesn't download the whole catalogue) or everything (all groups).
  const itemsKey = (group, shop, sub = "") => (sub ? "c" + sub : group || (shop ? "s" + shop : "*"));
  async function loadItems(group, shop = "", sub = "") {
    const key = itemsKey(group, shop, sub);
    if (!group && shop && itemsCache.key === "*") return itemsCache.items;  // everything is here already
    if (sub && itemsCache.key === group) return itemsCache.items;  // the whole category is here already
    const files = sub ? [`/data/c/${sub}`] : group ? [`/data/g/${group}`] : shop ? [`/data/s/${shop}`] : Object.keys(GROUPS).map((g) => `/data/g/${g}`);
    if (itemsCache.key !== key) {
      const items = (await Promise.all(files.map((f) => json(`${f}.json`)))).flat();
      itemsCache = { key, items };
    }
    if (TR_LANGS.includes(lang) && itemsCache.trKey !== lang + key) {
      for (const m of await Promise.all(files.map((f) => json(`${f}.${lang}.json`).catch(() => ({}))))) Object.assign(TR, m);
      itemsCache.trKey = lang + key;
    }
    return itemsCache.items;
  }
  const TOP_PAGES = 5;  // data/top.json: the first pages of "All products", shown while the rest loads

  // 1, 2, two pages either side of the current one, and the last page; 0 marks a gap ("…").
  const pageNumbers = (page, pages) => {
    const want = [...new Set([1, 2, page - 2, page - 1, page, page + 1, page + 2, pages])].filter((n) => n >= 1 && n <= pages).sort((a, b) => a - b);
    return want.flatMap((n, i) => (i && n - want[i - 1] > 1 ? (n - want[i - 1] === 2 ? [n - 1, n] : [0, n]) : [n]));
  };
  async function listing(m) {
    const p = P();
    const q = p.get("q") || "", c = knownCat(p.get("cat"));
    const group = GROUPS[c] ? c : GROUP_OF[c];
    setCanonical(c ? `/?cat=${c}` : q ? `/?q=${encodeURIComponent(q)}` : "/?all=1");
    setJsonLd(null);
    const stock = p.has("stock");
    const minShops = Math.max(+p.get("minshops") || 0, p.has("multi") ? 2 : 0);
    const minSave = +p.get("save") || 0;
    const pmin = parseFloat(p.get("pmin")), pmax = parseFloat(p.get("pmax"));
    const sort = p.get("sort") || "relevance", page = Math.max(1, +p.get("page") || 1);
    const chosenShops = list(p, "shop"), shopHere = chosenShops.length === 1 ? +chosenShops[0] : null;
    const cheapHere = (x) => (shopHere != null && (x.cs || []).includes(shopHere) ? 1 : 0);
    markGroup(group);
    document.querySelector(".search input").value = q;
    const shopSel = list(p, "shop"), oneShop = !group && shopSel.length === 1 ? shopSel[0] : "";
    const sub = c && !GROUPS[c] && group && GROUPS[group][2].length > 1 ? c : "";
    const have = itemsCache.key === itemsKey(group, oneShop, sub) || (sub && itemsCache.key === group) || (oneShop && itemsCache.key === "*");
    // All products, or one shop's products, with nothing else chosen: the first pages come from a small
    // file (data/top.json, data/s/<id>.top.json) and the whole list loads behind them.
    const plain = !group && !q && shopSel.length <= 1 && [...p.keys()].every((k) => ["all", "page", "sort", "shop"].includes(k))
      && sort === "relevance" && page <= TOP_PAGES;
    const quick = plain && !have;
    if (!quick && !have) app.innerHTML = `<div class="loading">${t("loading")}</div>`;

    let base, quickTotal = 0;
    if (quick) {
      const f = oneShop ? `/data/s/${oneShop}.top` : "/data/top";
      const top = await json(`${f}.json`);
      base = top.items; quickTotal = top.n;
      if (TR_LANGS.includes(lang)) Object.assign(TR, await json(`${f}.${lang}.json`).catch(() => ({})));
      const here = location.href;
      loadItems(null, oneShop).then(() => { if (location.href === here) listing(m); }).catch(() => {});
    } else base = await loadItems(group, oneShop, sub);
    if (c && !GROUPS[c]) base = base.filter((x) => x.c === c);
    if (q) base = base.filter(matcher(q, m.syn));
    if (stock) base = base.filter((x) => x.k > 0);
    if (minShops) base = base.filter((x) => x.s >= minShops);
    if (minSave) base = base.filter((x) => x.s > 1 && x.x > 0 && (1 - x.p / x.x) * 100 >= minSave);
    const prices = base.map((x) => toCur(x.p)).filter((v) => v > 0);
    const lo = prices.length ? Math.floor(Math.min(...prices)) : 0, hi = prices.length ? Math.ceil(Math.max(...prices)) : 0;
    if (!isNaN(pmin)) base = base.filter((x) => toCur(x.p) >= pmin);
    if (!isNaN(pmax)) base = base.filter((x) => toCur(x.p) <= pmax);

    const { facets: FACETS, basic: BASIC } = facetsFor(c);
    const isRange = (n) => FACETS.find((f) => f[0] === n)[4] === "range";
    const current = {
      sets: Object.fromEntries(FACETS.filter((f) => f[4] !== "range").map(([n, k]) => [n, new Set(list(p, k))])),
      ranges: Object.fromEntries(FACETS.filter((f) => f[4] === "range").map(([n, k]) => [n, [parseFloat(p.get(k + "_min")), parseFloat(p.get(k + "_max"))]])),
    };
    const chosen = current.sets;
    // does a product pass the chosen parameters (all but one, to count that one's values)?
    // the filters something is chosen in; only these can turn a product away
    const activeIn = (st) => FACETS.filter(([n, , , , kind]) => (kind === "range" ? !(isNaN(st.ranges[n][0]) && isNaN(st.ranges[n][1])) : st.sets[n].size > 0));
    const passOne = (st, [n, , vals, , kind], x) => {
      if (kind === "range") {
        const [a, b] = st.ranges[n], v = x.n && x.n[n];
        return v != null && (isNaN(a) || v >= a) && (isNaN(b) || v <= b);
      }
      return vals(x).some((v) => st.sets[n].has(v));
    };
    // does a product pass the chosen parameters (all but one, to count that one's values)?
    const passesWith = (st) => { const act = activeIn(st); return (x, except) => act.every((f) => f[0] === except || passOne(st, f, x)); };
    // Counts per filter value, as if that filter's own choice were cleared. One pass over the products:
    // a product turned away by two chosen filters counts nowhere, by one only in that filter, by none everywhere.
    const countsWith = (st) => {
      const act = activeIn(st);
      const out = Object.fromEntries(FACETS.map(([n, , , , kind]) => [n, kind === "range" ? { lo: Infinity, hi: -Infinity, cnt: 0 } : new Map()]));
      for (const x of base) {
        let miss = null, out2 = false;
        for (const f of act) if (!passOne(st, f, x)) { if (miss) { out2 = true; break; } miss = f[0]; }
        if (out2) continue;
        for (const [n, , vals, , kind] of FACETS) {
          if (miss && miss !== n) continue;
          if (kind === "range") {
            const v = x.n && x.n[n];
            if (v != null) { const r = out[n]; r.lo = Math.min(r.lo, v); r.hi = Math.max(r.hi, v); r.cnt++; }
          } else {
            const cnt = out[n];
            for (const v of new Set(vals(x))) cnt.set(v, (cnt.get(v) || 0) + 1);
          }
        }
      }
      return out;
    };
    const passes = passesWith(current);
    const items = base.filter((x) => passes(x, null));
    const facetCounts = countsWith(current);
    const shown_ = (n, counts, st) => {  // worth showing: more than one choice, or something chosen
      const [, , , , kind] = FACETS.find((f) => f[0] === n), cnt = counts[n];
      if (kind === "range") { const [a, b] = st.ranges[n]; return (cnt.cnt >= 3 && cnt.hi > cnt.lo) || !isNaN(a) || !isNaN(b); }
      if (kind === "bool") return cnt.size > 0 || st.sets[n].size > 0;
      return cnt.size > 1 || st.sets[n].size > 0 || (n === "shop" && cnt.size > 0);
    };

    const by = {
      relevance: (a, b) => b.s - a.s || a.p - b.p, shops: (a, b) => b.s - a.s || a.p - b.p, price_asc: (a, b) => a.p - b.p, price_desc: (a, b) => b.p - a.p,
      savings: (a, b) => (b.x - b.p) - (a.x - a.p), name: (a, b) => a.t.localeCompare(b.t, lang),
      // one shop chosen: the products it sells for the lowest price first, biggest lead over the others first
      cheap_here: (a, b) => cheapHere(b) - cheapHere(a) || (b.x - b.p) - (a.x - a.p) || b.s - a.s,
    }[sort] || ((a, b) => b.s - a.s || a.p - b.p);
    items.sort(by);
    const total = quick ? quickTotal : items.length, pages = Math.max(1, Math.ceil(total / PAGE_SIZE));
    const shown = items.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);
    const shopName = Object.fromEntries(m.shops.map((s) => [String(s.id), s.name]));

    // ---- sidebar, in the style of alza.cz: plain sections, checkbox lists with counts, price slider
    const VISIBLE = 5;
    const collator = new Intl.Collator(LOCALES[lang] || "en-GB", { numeric: true, sensitivity: "base" });
    const unitOf = (n) => (PARAMS[n] && PARAMS[n].un) || "";
    const fmtNum = (v) => fmt(Math.round(v * 10) / 10);
    const rangeBox = (n, key, info, [a, b], cls = "") => {
      const lo = info.lo === Infinity ? (isNaN(a) ? 0 : a) : info.lo, hi = info.hi === -Infinity ? (isNaN(b) ? 0 : b) : info.hi;
      const st = stepFor(lo, hi), from = isNaN(a) ? lo : Math.max(lo, Math.min(hi, a)), to = isNaN(b) ? hi : Math.max(lo, Math.min(hi, b));
      return `<div class="f-sec range-filter ${cls} ${foldCls(n)}" data-facet="${n}" data-lo="${lo}" data-hi="${hi}" data-kmin="${key}_min" data-kmax="${key}_max">
        <h3>${esc(pName(n))}${unitOf(n) ? ` <span class="muted">(${esc(unitOf(n))})</span>` : ""}</h3>${dualSlider(lo, hi, st, from, to, pName(n))}</div>`;
    };
    const facetBox = (name) => {
      const [, key, , lbl0, kind] = FACETS.find((f) => f[0] === name);
      if (!shown_(name, facetCounts, current)) return "";
      if (kind === "range") return rangeBox(name, key, facetCounts[name], current.ranges[name]);
      if (kind === "bool") {
        const on = chosen[name].has("y");
        return `<div class="f-sec" data-facet="${name}"><div class="opts"><a class="opt ${on ? "on" : ""}" href="${url({ [key]: on ? "" : "y", page: "" })}">
          <span class="box"></span><span class="opt-l">${esc(pName(name))} <span class="opt-n">(${fmt(facetCounts[name].get("y") || 0)})</span></span></a></div></div>`;
      }
      const cnt = facetCounts[name], lbl = lbl0 || ((v) => shopName[v] || v);
      // A–Z by the shown label; numbers by value ("0,20 g" before "0,25 g", "2" before "10").
      const vals = [...cnt.entries()].sort((a, b) => collator.compare(lbl(a[0]), lbl(b[0])));
      const rows = vals.map(([v, n], i) => {
        const on = chosen[name].has(v);
        const next = new Set(chosen[name]); on ? next.delete(v) : next.add(v);
        return `<a class="opt ${on ? "on" : ""} ${i >= VISIBLE && !on ? "extra" : ""}" href="${url({ [key]: [...next].join(","), page: "" })}">
          <span class="box"></span><span class="opt-l">${esc(lbl(v))} <span class="opt-n">(${fmt(n)})</span></span></a>`;
      }).join("");
      const hidden = vals.filter(([v], i) => i >= VISIBLE && !chosen[name].has(v)).length;
      const more = hidden ? `<button type="button" class="more-btn" data-more data-less="${t("lessBtn")}">${t("moreN", { n: hidden })}</button>` : "";
      return `<div class="f-sec ${foldCls(name)}" data-facet="${name}"><h3>${esc(pName(name))}</h3><div class="opts">${rows}</div>${more}</div>`;
    };
    const isChosen = (n) => (isRange(n) ? current.ranges[n].some((v) => !isNaN(v)) : chosen[n].size > 0);
    const sideIds = [...BASIC.filter((n) => FACETS.some((f) => f[0] === n)), ...FACETS.map((f) => f[0]).filter((n) => !BASIC.includes(n) && n !== "shop" && isChosen(n))];
    const anyChosen = FACETS.some(([n]) => isChosen(n));
    const clearAll = Object.fromEntries([...FACETS.flatMap(([n, k]) => (isRange(n) ? [[k + "_min", ""], [k + "_max", ""]] : [[k, ""]])), ["page", ""]]);
    const moreCount = FACETS.filter(([n]) => !sideIds.includes(n) && shown_(n, facetCounts, current)).length;
    const paramsBtn = moreCount || anyChosen ? `<div class="f-sec f-all">${moreCount ? `<button type="button" class="btn all-params" data-params>${icon("sliders-horizontal")} ${t("allParams")}</button>` : ""}
      ${anyChosen ? `<a class="clear-params" href="${url(clearAll)}">${t("clearParams")}</a>` : ""}</div>` : "";
    // the "All parameters" window works on a copy of the choices and applies them in one go
    openParams = () => paramsDialog({ FACETS, current, countsWith, passesWith, base, shown_, rangeBox, collator, shopName, isRange });
    const check = (on, over, label) => `<a class="opt ${on ? "on" : ""}" href="${url(over)}"><span class="box"></span><span class="opt-l">${label}</span></a>`;
    const radio = (on, over, label) => `<a class="opt radio ${on ? "on" : ""}" href="${url(over)}"><span class="box"></span><span class="opt-l">${label}</span></a>`;
    const from = isNaN(pmin) ? lo : Math.max(lo, Math.min(hi, pmin)), to = isNaN(pmax) ? hi : Math.max(lo, Math.min(hi, pmax));
    const priceBox = hi > lo ? `<div class="f-sec price-filter range-filter ${foldCls("price")}" data-facet="price" data-lo="${lo}" data-hi="${hi}" data-kmin="pmin" data-kmax="pmax">
        <h3>${t("price")} <span class="muted">(${cur === "CZK" ? "Kč" : cur})</span></h3>${dualSlider(lo, hi, stepFor(lo, hi), from, to, t("price"))}</div>` : "";

    // active filters as removable chips, like alza.cz
    const chips = [];
    if (q) chips.push([`“${esc(q)}”`, { q: "", page: "" }]);
    if (!isNaN(pmin) || !isNaN(pmax)) chips.push([`${t("price")}: ${isNaN(pmin) ? ((x) => x[0].toLowerCase() + x.slice(1))(t("priceUpTo", { v: fmtCur(pmax) }))
      : isNaN(pmax) ? `${t("fromP")} ${fmtCur(pmin)}` : `${fmtCur(pmin)} – ${fmtCur(pmax)}`}`, { pmin: "", pmax: "", page: "" }]);
    if (stock) chips.push([t("availStock"), { stock: "", page: "" }]);
    if (minSave) chips.push([t("onlyDiscount"), { save: "", page: "" }]);
    if (minShops) chips.push([t("soldIn2"), { minshops: "", multi: "", page: "" }]);
    for (const [n, k, , lb, kind] of FACETS) {
      if (kind === "range") {
        const [a, b] = current.ranges[n], u = unitOf(n) ? " " + unitOf(n) : "";
        if (!isNaN(a) || !isNaN(b)) chips.push([`${esc(pName(n))}: ${isNaN(a) ? "…" : fmtNum(a)} – ${isNaN(b) ? "…" : fmtNum(b)}${esc(u)}`, { [k + "_min"]: "", [k + "_max"]: "", page: "" }]);
        continue;
      }
      for (const v of chosen[n]) {
        const rest = [...chosen[n]].filter((x) => x !== v);
        chips.push([esc((lb || ((x) => shopName[x] || x))(v)), { [k]: rest.join(","), page: "" }]);
      }
    }

    // quick tiles above the results: subcategories
    // fixed per category (chosen at export), so the tiles don't change with filters
    const photoOf = (sub) => safeUrl((m.catImages || {})[sub]) || "";
    // category tiles show the site's own drawing of the category (illustrations.svg)
    const drawing = (sub) => `<span class="qimg qill"><svg viewBox="0 0 160 90" aria-hidden="true"><use href="${ILLU_SVG}#cat-${SUB_ILLU[sub] || "misc"}"/></svg></span>`;
    // the category icon sits under the photo, so a photo that fails to load (an expired shop link) leaves the icon
    const qimg = (img) => `<span class="qimg">${icon(ICONS[group], "ic")}${img ? `<img src="${esc(safeUrl(img))}" alt="" loading="lazy" referrerpolicy="no-referrer">` : ""}</span>`;
    let subTiles = group && GROUPS[group][2].length > 1 ? GROUPS[group][2].filter((sub) => m.counts[sub]).map((sub) =>
      `<a class="qtile ${c === sub ? "on" : ""}" href="${url({ cat: c === sub ? group : sub, page: "" })}">${drawing(sub)}${esc(catName(sub))}</a>`).join("") : "";
    // Guns go one step deeper per click: type > power (AEG, GBB, CO2, spring) > platform (AK, M4, …);
    // air guns: kind (rifles, pistols, diabolos) > calibre for diabolos.
    const one = (name) => (chosen[name].size === 1 ? [...chosen[name]][0] : "");
    const path = DRILL_TYPES.includes(c) ? ["power", "platform"] : c === "airguns" ? ["airgun", ...(one("airgun") === "pellets" ? ["caliber"] : [])]
      : c === "parts" ? ["psys", "ptype"] : [];
    const level = path.find((n) => !one(n)) || path[path.length - 1];
    if (level) {
      const [, key, , label] = FACETS.find((f) => f[0] === level);
      const tag = { power: "pw:", platform: "pl:", airgun: "ag:", caliber: "cal:", psys: "psys:", ptype: "ptype:" }[level];
      const shownLabel = level === "power" ? (v) => t("tile." + v) : label;
      // photo from the whole category, not the filtered results, so it stays the same
      const pool = itemsCache.items.filter((y) => y.c === c);
      // our own cached copies first (a shop's original link can expire), then the most compared product
      const ours = (y) => (SITE.img || []).some((h) => pic(y).startsWith(h + "/"));
      const rank = (y) => [ours(y) ? 1 : 0, y.s, y.p];
      const better = (y, b) => { const [r, q] = [rank(y), rank(b)]; return r[0] - q[0] || r[1] - q[1] || r[2] - q[2]; };
      // a photo many products share is a shop's "no image" placeholder: skip it
      const uses = new Map(); for (const y of pool) { const u = pic(y); if (u) uses.set(u, (uses.get(u) || 0) + 1); }
      const best = (v) => { let b = null; for (const y of pool) if ((y.a || []).includes(tag + v) && pic(y) && uses.get(pic(y)) < 4 && (!b || better(y, b) > 0)) b = y; return b ? pic(b) : ""; };
      subTiles = DRILL_VALUES[level].filter((v) => facetCounts[level].get(v)).map((v) => {
        const on = one(level) === v;
        return `<a class="qtile ${on ? "on" : ""}" href="${url({ [key]: on ? "" : v, page: "" })}">${qimg(best(v))}${esc(shownLabel(v))}</a>`;
      }).join("");
    }
    // A search across all categories: tiles for the categories it found, most results first.
    const catTile = (sub, label, href, on) => `<a class="qtile ${on ? "on" : ""}" href="${url(href)}">${drawing(sub)}${label}</a>`;
    if (q && !c) {
      const found = new Map();
      for (const x of items) found.set(x.c, (found.get(x.c) || 0) + 1);
      const top = [...found.entries()].sort((a, b) => b[1] - a[1]).slice(0, 12);
      subTiles = top.length > 1 ? top.map(([sub, n]) => catTile(sub, `${esc(catName(sub))} <span class="qn">${fmt(n)}</span>`, { cat: sub, page: "" }, false)).join("") : "";
    } else if (q && c) {
      subTiles = `<a class="qtile" href="${url({ cat: "", page: "" })}"><span class="qimg qprice">${icon("search", "ic")}</span>${t("allResults")}</a>` + subTiles;
    }
    const priceTiles = "";  // no "up to X Kč" tiles: the price slider in the filters does that

    const steps = [];
    if (c && c !== group) steps.push([catName(c), Object.fromEntries([...path.map((n) => [FACETS.find((f) => f[0] === n)[1], ""]), ["page", ""]])]);
    for (const [i, n] of path.entries()) {
      if (!one(n)) break;
      const [, , , label] = FACETS.find((f) => f[0] === n);
      const clear = Object.fromEntries([...path.slice(i + 1).map((m) => [FACETS.find((f) => f[0] === m)[1], ""]), ["page", ""]]);
      steps.push([n === "power" ? t("tile." + one(n)) : label(one(n)), clear]);
    }
    const named = c ? [catName(c), ...steps.slice(1).map(([l]) => l)].join(" · ") : t("all");
    const title = q ? `“${esc(q)}”` : esc(named);
    document.title = `${q || named} – CompAirsoft`;
    setDesc(q ? t("desc.home") : t("desc.list", { name: named, n: total, shops: m.stats.shops }));
    const open = filtersOpen() ? "open" : "";
    const crumbs = steps.map(([l, h], i) => `<span>›</span>${i < steps.length - 1 ? `<a href="${url(h)}">${esc(l)}</a>` : `<span>${esc(l)}</span>`}`).join("");
    app.innerHTML = `${group ? `<nav class="crumbs"><a href="/">${t("home")}</a><span>›</span><a href="/?cat=${group}">${esc(catName(group))}</a>${crumbs}</nav>` : ""}
      <div class="layout">
      <aside class="filters ${quick ? "pending" : ""}"><details class="filters-box" ${open}><summary>${icon("sliders-horizontal")} ${t("filters")}</summary>
        ${priceBox}
        <div class="f-sec">${check(minSave >= 10, { save: minSave ? "" : 10, page: "" }, t("onlyDiscount"))}
          ${check(minShops >= 2, { minshops: minShops ? "" : 2, multi: "", page: "" }, t("soldIn2"))}</div>
        <div class="f-sec ${foldCls("avail")}" data-facet="avail"><h3>${t("avail")}</h3><div class="opts">
          ${radio(!stock, { stock: "", page: "" }, t("availAll"))}${radio(stock, { stock: "1", page: "" }, t("availStock"))}</div></div>
        ${sideIds.map((n) => facetBox(n)).join("")}
        ${paramsBtn}
      </details></aside>
      <section class="results">
        <div class="results-head"><h1>${title}</h1></div>
        ${subTiles || priceTiles ? `<div class="qtiles">${subTiles}${priceTiles}</div>` : ""}
        ${chips.length ? `<div class="chips">${chips.map(([l, over]) => `<a class="chip" href="${url(over)}">${l} ${icon("x")}</a>`).join("")}<a class="chip-clear" href="${catHref(c)}">${t("removeAll")}</a></div>` : ""}
        <div class="count">${nprod(total)}</div>
        <nav class="sort-tabs">${["relevance", "price_asc", "price_desc", "savings", "name", ...(shopHere != null ? ["cheap_here"] : [])].map((k) => `<a href="${url({ sort: k, page: "" })}" class="${sort === k ? "on" : ""}">${t("sort." + k)}</a>`).join("")}</nav>
        ${total ? `<div class="grid">${shown.map((x, i) => card(x, i) + (i === 11 && shown.length > 12 ? adBox("list") : "")).join("")}</div>` : `<div class="empty">${t("nothing")}</div>`}
        ${pages > 1 ? `<nav class="pager" aria-label="${t("pageOf", { p: page, n: pages })}">${page > 1 ? `<a class="pg-step" href="${url({ page: page - 1 })}">${t("prev")}</a>` : ""}
          ${pageNumbers(page, pages).map((n) => n === 0 ? `<span class="pg-gap">…</span>` : n === page ? `<span class="pg on" aria-current="page">${n}</span>`
            : `<a class="pg" href="${url({ page: n === 1 ? "" : n })}">${n}</a>`).join("")}
          ${page < pages ? `<a class="pg-step" href="${url({ page: page + 1 })}">${t("next")}</a>` : ""}</nav>` : ""}
      </section></div>`;
    fillAds();
    rangeSliders(app);
  }

  const stepFor = (lo, hi) => {
    const r = Math.max(hi - lo, 0.1) / 200, e = 10 ** Math.floor(Math.log10(r));
    return [1, 2, 5, 10].map((k) => k * e).find((x) => x >= r) || 1;
  };
  const roundTo = (v, st) => (st < 1 ? Math.round(v * 10) / 10 : Math.round(v));
  const dualSlider = (lo, hi, st, from, to, label) => `<div class="dual"><div class="dual-track"><span class="dual-fill"></span></div>
      <input type="range" class="r-min" min="${lo}" max="${hi}" step="${st}" value="${from}" aria-label="${esc(label)} ${t("from")}">
      <input type="range" class="r-max" min="${lo}" max="${hi}" step="${st}" value="${to}" aria-label="${esc(label)} ${t("to")}"></div>
    <div class="price-inputs"><input type="number" class="n-min" value="${roundTo(from, st)}" min="${lo}" max="${hi}" step="${st < 1 ? 0.1 : 1}" aria-label="${esc(label)} ${t("from")}">
      <span>–</span><input type="number" class="n-max" value="${roundTo(to, st)}" min="${lo}" max="${hi}" step="${st < 1 ? 0.1 : 1}" aria-label="${esc(label)} ${t("to")}"></div>`;

  // Range sliders (price and number parameters): dragging updates the boxes live; releasing, or
  // editing a box, applies the filter - in the sidebar through the address, in the window through onSet.
  function rangeSliders(root, onSet) {
    for (const box of root.querySelectorAll(".range-filter")) {
      const [rMin, rMax, nMin, nMax] = [".r-min", ".r-max", ".n-min", ".n-max"].map((sel) => box.querySelector(sel));
      const lo = +box.dataset.lo, hi = +box.dataset.hi, st = +rMin.step;
      const paint = () => {
        const a = hi > lo ? (+rMin.value - lo) / (hi - lo) * 100 : 0, b = hi > lo ? (+rMax.value - lo) / (hi - lo) * 100 : 100;
        box.querySelector(".dual-fill").style.cssText = `left:${a}%;right:${100 - b}%`;
      };
      const apply = () => {
        let a = +nMin.value, b = +nMax.value;
        if (a > b) [a, b] = [b, a];
        const vals = { [box.dataset.kmin]: a > lo ? roundTo(a, st) : "", [box.dataset.kmax]: b < hi ? roundTo(b, st) : "" };
        if (onSet) return onSet(box.dataset.facet, vals);
        history.pushState(null, "", url({ ...vals, page: "" })); go(() => {});
      };
      rMin.addEventListener("input", () => { if (+rMin.value > +rMax.value) rMin.value = rMax.value; nMin.value = roundTo(+rMin.value, st); paint(); });
      rMax.addEventListener("input", () => { if (+rMax.value < +rMin.value) rMax.value = rMin.value; nMax.value = roundTo(+rMax.value, st); paint(); });
      for (const el of [rMin, rMax, nMin, nMax]) el.addEventListener("change", apply);
      paint();
    }
  }

  // "All parameters": every parameter of the category in tabs, like alza.cz. Choices are made on a
  // copy and counted live; "Show N products" applies them all at once.
  let openParams = null;
  function paramsDialog(ctx) {
    const { FACETS, current, countsWith, passesWith, base, shown_, rangeBox, collator, shopName, isRange } = ctx;
    const draft = { sets: Object.fromEntries(Object.entries(current.sets).map(([n, s]) => [n, new Set(s)])),
      ranges: Object.fromEntries(Object.entries(current.ranges).map(([n, r]) => [n, [...r]])) };
    const secOf = (n) => (n === "brand" ? "basic" : n === "shop" ? "shops" : (PARAMS[n] && PARAMS[n].s) || "basic");
    const order = Object.keys(PSECT);
    let tab = null;
    const dlg = document.createElement("dialog");
    dlg.className = "pdlg";
    dlg.setAttribute("aria-labelledby", "pdlg-h");
    document.body.appendChild(dlg);
    const render = () => {
      const counts = countsWith(draft), ok = passesWith(draft);
      const total = base.filter((x) => ok(x, null)).length;
      const visible = FACETS.filter(([n]) => shown_(n, counts, draft));
      const tabs = order.filter((s) => visible.some(([n]) => secOf(n) === s));
      if (!tabs.includes(tab)) tab = tabs[0];
      const chosenIn = (s) => visible.some(([n]) => secOf(n) === s && (isRange(n) ? draft.ranges[n].some((v) => !isNaN(v)) : draft.sets[n].size));
      const inTab = visible.filter(([n]) => secOf(n) === tab);
      const tile = (n, v, label, cnt) => `<button type="button" class="ptile ${draft.sets[n].has(v) ? "on" : ""}" data-f="${esc(n)}" data-v="${esc(v)}" ${cnt ? "" : "disabled"}>
          <span class="box"></span><span class="ptile-l">${esc(label)} <span class="opt-n">(${fmt(cnt)})</span></span></button>`;
      const bools = inTab.filter((f) => f[4] === "bool");
      const blocks = inTab.filter((f) => f[4] !== "bool").map(([n, key, , lbl, kind]) => {
        if (kind === "range") return rangeBox(n, key, counts[n], draft.ranges[n], "p-range");
        const label = lbl || ((v) => shopName[v] || v);
        const vals = [...counts[n].entries(), ...[...draft.sets[n]].filter((v) => !counts[n].has(v)).map((v) => [v, 0])]
          .sort((a, b) => collator.compare(label(a[0]), label(b[0])));
        return `<div class="p-block"><h3>${esc(pName(n))}</h3><div class="ptiles">${vals.map(([v, cnt]) => tile(n, v, label(v), cnt)).join("")}</div></div>`;
      });
      if (bools.length) blocks.push(`<div class="p-block"><h3>${esc(PSECT.features ? PSECT.features[LI()] : "")}</h3><div class="ptiles">${bools.map(([n]) => tile(n, "y", pName(n), counts[n].get("y") || 0)).join("")}</div></div>`);
      dlg.innerHTML = `<div class="pdlg-head"><h2 id="pdlg-h">${t("allParams")}</h2><button type="button" class="pdlg-x" data-close aria-label="${t("close")}">${icon("x")}</button></div>
        <div class="pdlg-body"><nav class="pdlg-tabs">${tabs.map((s) => `<button type="button" class="${s === tab ? "on" : ""} ${chosenIn(s) ? "has" : ""}" data-tab="${s}">${esc(PSECT[s][LI()])}</button>`).join("")}</nav>
          <div class="pdlg-panel">${blocks.join("") || `<p class="muted">${t("nothing")}</p>`}</div></div>
        <div class="pdlg-foot"><button type="button" class="linkish" data-clear>${t("clearParams")}</button>
          <span class="sp"></span><button type="button" class="btn btn-ghost" data-close>${t("close")}</button>
          <button type="button" class="btn" data-apply ${total ? "" : "disabled"}>${t("showN", { n: nprod(total) })}</button></div>`;
      rangeSliders(dlg, (n, vals) => {
        const k = FACETS.find((f) => f[0] === n)[1];
        draft.ranges[n] = [parseFloat(vals[k + "_min"]), parseFloat(vals[k + "_max"])];
        const y = dlg.querySelector(".pdlg-panel").scrollTop; render(); dlg.querySelector(".pdlg-panel").scrollTop = y;
      });
    };
    const close = () => { dlg.close(); dlg.remove(); };
    dlg.addEventListener("click", (e) => {
      if (e.target === dlg || e.target.closest("[data-close]")) return close();
      const tb = e.target.closest("[data-tab]");
      if (tb) { tab = tb.dataset.tab; render(); dlg.querySelector(".pdlg-panel").scrollTop = 0; return; }
      const pt = e.target.closest(".ptile");
      if (pt && !pt.disabled) {
        const s = draft.sets[pt.dataset.f], v = pt.dataset.v;
        s.has(v) ? s.delete(v) : s.add(v);
        const y = dlg.querySelector(".pdlg-panel").scrollTop; render(); dlg.querySelector(".pdlg-panel").scrollTop = y;
        return;
      }
      if (e.target.closest("[data-clear]")) {
        for (const s of Object.values(draft.sets)) s.clear();
        for (const n of Object.keys(draft.ranges)) draft.ranges[n] = [NaN, NaN];
        return render();
      }
      if (e.target.closest("[data-apply]")) {
        const over = { page: "" };
        for (const [n, k, , , kind] of FACETS) {
          if (kind === "range") { const [a, b] = draft.ranges[n]; over[k + "_min"] = isNaN(a) ? "" : a; over[k + "_max"] = isNaN(b) ? "" : b; }
          else over[k] = [...draft.sets[n]].join(",");
        }
        close();
        history.pushState(null, "", url(over));
        go(() => {});
      }
    });
    dlg.addEventListener("close", () => dlg.remove());
    render();
    dlg.showModal();
  }

  // ---------------------------------------------------------------- product
  const PALETTE = ["#4f9d69", "#d9822b", "#3a7bd5", "#c94f6d", "#8e6cc9", "#2aa7a0", "#b8a12d", "#7a7a7a"];
  function chart(hist) {
    const shops = Object.keys(hist);
    const pts = shops.flatMap((s) => hist[s]);
    const days = [...new Set(pts.map((x) => x[0]))].sort();
    if (days.length < 2) return "";
    const d0 = Date.parse(days[0]), d1 = Date.parse(days[days.length - 1]);
    let lo = Math.min(...pts.map((x) => x[1])), hi = Math.max(...pts.map((x) => x[1]));
    const pad = (hi - lo) * 0.1 || hi * 0.05 || 1; lo -= pad; hi += pad;
    const W = 1000, H = 280, L = 70, R = 12, Tp = 10, B = 26;
    const x = (d) => L + (W - L - R) * (Date.parse(d) - d0) / (d1 - d0), y = (v) => Tp + (H - Tp - B) * (1 - (v - lo) / (hi - lo));
    const lines = shops.map((s, n) => {
      const ser = hist[s]; let d = `M${x(ser[0][0]).toFixed(1)},${y(ser[0][1]).toFixed(1)}`;
      for (let i = 1; i < ser.length; i++) d += `H${x(ser[i][0]).toFixed(1)}V${y(ser[i][1]).toFixed(1)}`;
      const last = ser[ser.length - 1];
      return { s, color: PALETTE[n % PALETTE.length], d, cx: x(last[0]), cy: y(last[1]) };
    });
    const ticks = [0, 1, 2, 3].map((k) => lo + (hi - lo) * k / 3);
    return `<h2 class="sec-title">${t("priceHist")}</h2><div class="chart"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${t("priceHist")}">
        ${ticks.map((v) => `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" class="grid-line"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end" class="axis">${money(v)}</text>`).join("")}
        <text x="${L}" y="${H - 6}" class="axis">${fmtDate(days[0])}</text><text x="${W - R}" y="${H - 6}" text-anchor="end" class="axis">${fmtDate(days[days.length - 1])}</text>
        ${lines.map((l) => `<path d="${l.d}" fill="none" stroke="${l.color}" stroke-width="2.5" stroke-linejoin="round"/><circle cx="${l.cx}" cy="${l.cy}" r="4" fill="${l.color}"/>`).join("")}
      </svg><div class="legend">${lines.map((l) => `<span><svg class="sw" width="14" height="4" aria-hidden="true"><rect width="14" height="4" rx="2" fill="${l.color}"/></svg>${esc(l.s)}</span>`).join("")}</div></div>`;
  }

  // Price alert (alerts/worker.js): a target price while it's in stock somewhere, else "back in stock".
  function watchBox(p) {
    if (!SITE.alerts) return "";  // switched on in shops.yaml (settings.price_alerts) once e-mail sending works
    const kind = p.k ? "price" : "stock";
    return `<details class="watch"><summary>${icon("bell")} ${t(kind === "price" ? "watch.price" : "watch.stock")}</summary>
      <form class="watch-form" data-product="${esc(p.id)}" data-kind="${kind}" novalidate>
        ${kind === "price" ? `<label class="w-row">${t("watch.target")} <span class="w-price"><input type="number" name="target" min="1" step="1" inputmode="numeric" value="${Math.max(1, Math.floor(p.p * 0.9))}" required> Kč</span></label>`
          : `<p class="w-note">${t("watch.stockText")}</p>`}
        <label class="w-row">${t("watch.email")} <input type="email" name="email" required autocomplete="email" maxlength="254"></label>
        <label class="check w-consent"><input type="checkbox" name="consent"> <span>${t("watch.consent")} <a href="/privacy">${t("privacy")}</a></span></label>
        <button class="btn" type="submit">${icon("bell")} ${t("watch.go")}</button>
        <p class="w-msg" role="status" aria-live="polite"></p>
      </form></details>`;
  }
  document.addEventListener("click", (e) => {
    const h = e.target.closest(".filters .f-sec > h3");
    if (!h) return;
    const sec = h.parentElement, key = sec.dataset.facet;
    if (!key) return;
    sec.classList.toggle("folded");
    sec.classList.contains("folded") ? folded.add(key) : folded.delete(key);
    store("folded", JSON.stringify([...folded]));
  });
  document.addEventListener("toggle", (e) => {
    if (e.target.classList && e.target.classList.contains("filters-box")) store("filtersOpen", e.target.open ? "1" : "0");
  }, true);
  document.addEventListener("submit", async (e) => {
    const f = e.target.closest(".watch-form");
    if (!f) return;
    e.preventDefault();
    const msg = f.querySelector(".w-msg"), btn = f.querySelector("button");
    const say = (key, good) => { msg.textContent = t(key); msg.className = "w-msg " + (good ? "good" : "bad"); };
    if (!f.consent.checked) return say("watch.needConsent", false);
    btn.disabled = true;
    try {
      const r = await fetch("/api/alerts", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({
        email: f.email.value.trim(), product: f.dataset.product, kind: f.dataset.kind,
        target: f.target ? Number(f.target.value) : null, lang, consent: true }) });
      const res = await r.json().catch(() => ({}));
      if (res.ok) say(res.confirmed ? "watch.on" : "watch.sent", true);
      else say(r.status === 429 ? "watch.rate" : "watch.err", false);
    } catch { say("watch.err", false); }
    btn.disabled = false;
  });

  async function product() {
    let id = (location.pathname.match(/\/product\/([0-9a-f]+)/) || [])[1] || P().get("id") || "";
    if (!/^[0-9a-f]{12}$/.test(id)) id = "";  // product ids are 12 hex digits; anything else is "not found"
    const shard = id ? await json(`/data/p/${id.slice(0, 3)}.json`).catch(() => ({})) : {};
    const d = shard[id];
    if (!d) {
      app.innerHTML = `<div class="empty"><h1>${t("pnf.title")}</h1><p>${t("pnf.text")} <a href="/">${t("pnf.link")}</a>.</p></div>`;
      return;
    }
    const p = d.p, g = GROUP_OF[p.c] || "misc";
    CARDS.set(id, { ...p, id });
    const tr = (TR_LANGS.includes(lang) && d.tr && d.tr[lang]) || null;
    if (tr) d.sim.forEach((q, i) => { if (tr.sim[i]) TR[q.id] = tr.sim[i]; });
    const title = (tr && tr.t) || p.t;
    markGroup(g);
    document.title = `${title} – ${t("priceCmp")} | CompAirsoft`;
    const live = d.o.filter((o) => o.a);
    setDesc(t("desc.product", { name: title, shops: live.length || d.o.length, price: money(p.p) }));
    setCanonical(`/product/${id}`);
    const img = safeUrl(p.orig) || pic(p);
    const crumbs = [["CompAirsoft", "/"], [CAT_NAMES[g][0], `/?cat=${g}`], ...(GROUPS[g][2].length > 1 ? [[(CAT_NAMES[p.c] || CAT_NAMES.other)[0], `/?cat=${p.c}`]] : [])];
    setJsonLd({
      "@context": "https://schema.org",
      "@graph": [{
        "@type": "Product", name: p.t, url: `${SITE_URL}/product/${id}`, ...(img ? { image: [img] } : {}),
        ...(p.b ? { brand: { "@type": "Brand", name: p.b } } : {}), ...(p.e ? { gtin: String(p.e) } : {}),
        category: (CAT_NAMES[p.c] || CAT_NAMES.other)[0],
        offers: {
          "@type": "AggregateOffer", priceCurrency: BASE, lowPrice: p.p, highPrice: Math.max(p.x || p.p, p.p),
          offerCount: live.length || 1,
          availability: p.k ? "https://schema.org/InStock" : "https://schema.org/OutOfStock",
        },
      }, {
        "@type": "BreadcrumbList",
        itemListElement: crumbs.map(([name, path], i) => ({ "@type": "ListItem", position: i + 1, name, item: SITE_URL + path })),
      }],
    });
    // The offer that is cheapest once delivery is added: only when delivery is known for every offer in
    // stock (an unknown one could be cheaper still)
    const inStock = d.o.map((o, i) => [i, o]).filter(([, o]) => o.a && o.k !== 0);
    const bestShip = inStock.length > 1 && inStock.every(([, o]) => o.d != null)
      ? inStock.reduce((b, x) => (x[1].v + x[1].d < b[1].v + b[1].d ? x : b))[0] : -1;
    const offers = d.o.map((o, i) => {
      const best = i === 0 && o.k && o.a;  // offers come in-stock first, cheapest first
      const st = !o.a ? `<span class="stock no">${t("removed")}</span>` : o.k === 1 ? `<span class="stock yes">${t("inStock")}</span>`
        : o.k === 0 ? `<span class="stock no">${t("outOfStock")}</span>` : `<span class="stock">${t("unknown")}</span>`;
      const foreign = o.y && o.y !== cur && o.y !== BASE && o.r != null ? `<small>${o.r.toFixed(2)} ${esc(o.y)}</small>` : "";
      const ship = o.d == null ? "" : `<small class="o-ship">${o.d > 0 ? t("shipFrom", { v: money(o.d) }) : t("shipFree")}</small>`;
      const shipTag = i === bestShip && !best ? `<span class="tag tag-ship">${t("cheapestShip")}</span>` : "";
      return `<div class="offer ${best ? "best" : ""} ${o.a ? "" : "gone"}">
        <div class="o-shop"><b>${esc(o.s)}</b>${best && d.o.length > 1 ? `<span class="tag">${t("cheapest")}</span>` : ""}${shipTag}<div class="o-title" title="${esc(o.t)}">${esc((tr && tr.o[i]) || o.t)}</div></div>
        <div class="o-stock">${st}</div><div class="o-price">${money(o.v)}${foreign}${ship}</div>
        <a class="btn btn-shop" href="${esc(safeUrl(o.u) || "#")}" target="_blank" rel="noopener noreferrer nofollow">${t("goShop")}</a></div>`;
    }).join("");
    app.innerHTML = `
      <nav class="crumbs"><a href="/">${t("home")}</a><span>›</span><a href="/?cat=${g}">${esc(catName(g))}</a>${GROUPS[g][2].length > 1 ? `<span>›</span><a href="/?cat=${p.c}">${esc(catName(p.c))}</a>` : ""}</nav>
      <section class="pd"><div class="pd-img">${groupIcon(p.c)}${pic(p) ? (safeUrl(p.il)
        // the shop allows its photo only with a link to its product page: the photo opens it, credited
        ? `<a class="zoom" href="${esc(safeUrl(p.il))}" target="_blank" rel="noopener noreferrer nofollow" title="${esc(t("photoFrom", { shop: p.iw || "" }))}"><img src="${esc(safeUrl(pic(p)))}" alt="${esc(p.t)}" fetchpriority="high" referrerpolicy="no-referrer"><span class="zoom-hint">${icon("store")}</span></a><span class="photo-credit">${esc(t("photoFrom", { shop: p.iw || "" }))}</span>`
        : `<button type="button" class="zoom" data-orig="${esc(safeUrl(p.orig || pic(p)))}" aria-label="${t("zoom")}"><img src="${esc(safeUrl(pic(p)))}" alt="${esc(p.t)}" fetchpriority="high" referrerpolicy="no-referrer"><span class="zoom-hint">${icon("search")}</span></button>`) : ""}</div>
        <div class="pd-info"><h1>${esc(title)}</h1>${title !== p.t ? `<div class="orig-name">${t("origName")}: ${esc(p.t)}</div>` : ""}
          <div class="pd-meta">${p.b ? `<span>${t("brand")}: <b>${esc(p.b)}</b></span>` : ""}<span>${t("category")}: <a href="/?cat=${p.c}">${esc(catName(p.c))}</a></span>${p.e ? `<span>EAN: ${esc(p.e)}</span>` : ""}</div>
          <div class="pd-buy"><div>
            <div class="pd-price">${p.s > 1 ? `<small>${t("fromP")}</small> ` : ""}${money(p.p)}</div>
            ${p.s > 1 && p.x > p.p ? `<div class="pd-range">${t("upTo", { v: money(p.x) })} · ${t("save")} <b>${money(p.x - p.p)}</b></div>` : ""}
            <div class="stock ${p.k ? "yes" : "no"}">${p.k ? t("inStockAt", { k: p.k, s: p.s }) : t("outEverywhere")}</div></div>
            <div class="pd-actions"><a class="btn btn-big" href="#offers">${live.length === 1 ? t("compareOffer") : t("compareOffers", { n: live.length })}</a>${saveBtn(id, true)}</div></div>
          ${watchBox(p)}</div></section>
      <h2 class="sec-title" id="offers">${t("priceCmp")}</h2><div class="offers">${offers}</div>
      ${adBox("product")}
      ${chart(d.hist)}
      ${row(t("similar"), `/?cat=${p.c}`, d.sim)}`;
    fillAds();
  }

  // ---------------------------------------------------------------- saved products
  async function savedPage() {
    markGroup(null);
    document.title = `${t("saved.title")} – CompAirsoft`;
    setDesc(t("desc.home"));
    setCanonical("/");
    if (!document.getElementById("robots-saved")) {  // a personal list: nothing for search engines
      const m = document.createElement("meta"); m.name = "robots"; m.content = "noindex"; m.id = "robots-saved"; document.head.appendChild(m);
    }
    const head = `<nav class="crumbs"><a href="/">${t("home")}</a><span>›</span><span>${t("saved.title")}</span></nav>
      <div class="results-head"><h1>${t("saved.title")}</h1>${saved.length ? `<span class="muted">${nprod(saved.length)}</span>` : ""}</div>`;
    if (!saved.length) { app.innerHTML = `${head}<div class="empty">${t("saved.empty")}</div>`; return; }
    // today's cheapest in-stock price per product (null: out of stock everywhere); a missing id was merged or delisted
    const shards = {};
    await Promise.all([...new Set(saved.map((x) => x.id.slice(0, 2)))].map(async (sh) => { shards[sh] = await json(`/data/q/${sh}.json`).catch(() => null); }));
    const gone = saved.filter((x) => shards[x.id.slice(0, 2)] && !shards[x.id.slice(0, 2)][x.id]);
    if (gone.length) { saved = saved.filter((x) => !gone.includes(x)); writeSaved(); }
    const items = saved.map((x) => {
      const q = (shards[x.id.slice(0, 2)] || {})[x.id];
      if (!q) return x;
      return q[0] == null ? { ...x, k: 0 } : { ...x, p: q[0], k: Math.max(x.k || 0, 1) };
    });
    app.innerHTML = `${head}<p class="muted saved-note">${t("saved.note")}</p>${gone.length ? `<p class="saved-note">${t("saved.gone")}</p>` : ""}
      <div class="grid">${items.map(card).join("")}</div>`;
  }

  // ---------------------------------------------------------------- shops
  function shopsPage(m) {
    markGroup(null);
    document.title = `${t("shops.title")} – CompAirsoft`;
    setDesc(t("desc.home"));
    app.innerHTML = `<div class="results-head"><h1>${t("shops.title")}</h1><span class="muted">${t("nshops", { n: m.shops.length })}</span></div>
      <div class="shop-grid">${m.shops.map((s) => `<div class="shop-card">
        <div class="sc-head"><a class="sc-name" href="/?shop=${s.id}&all=1">${esc(s.name)}</a>${
          s.status && s.status.startsWith("error") ? `<span class="pill bad">${t("failed")}</span>` : s.updated ? `<span class="pill good">${t("upToDate")}</span>` : `<span class="pill">${t("pending")}</span>`}</div>
        ${safeUrl(s.url) ? `<a class="sc-url" href="${esc(safeUrl(s.url))}" target="_blank" rel="noopener noreferrer nofollow">${esc(s.url.split("//").pop().replace(/\/$/, ""))}</a>` : ""}
        <div class="sc-stats"><div><b>${fmt(s.offers || 0)}</b><span>${s.catalog ? t("offersOf", { n: s.offers || 0, total: fmt(Math.max(s.catalog, s.offers || 0)) }) : t("offersLbl")}</span></div><a class="sc-cheap" href="/?shop=${s.id}&all=1&sort=cheap_here"><b>${fmt(s.cheapest)}</b><span>${t("cheapestOn")} ›</span></a></div>
        <div class="sc-foot">${t("updatedLbl", { d: esc(s.updated ? fmtDate(s.updated) : "–") })} · ${s.type === "feed" ? t("feed") : t("crawled")}</div>
        <a class="btn btn-ghost" href="/?shop=${s.id}&all=1">${t("showProducts")}</a></div>`).join("")}</div>
      <p class="muted small">${t("cheapestNote")}</p>`;
  }


  // ---------------------------------------------------------------- privacy
  const PRIVACY = {
    en: ["Privacy", "Last updated: 28.11.2026",
      [["What we collect", "Nothing about you personally. CompAirsoft has no user accounts, uses no cookies and runs no analytics, advertising or tracking scripts. The one exception is a price alert you set yourself (see below)."],
       ["Stored in your browser", "Your choice of language and dark/light mode, and the products you save, are kept in your browser's local storage so the site remembers it. It never leaves your device; you can delete it by clearing the site data in your browser."],
       ["Hosting (Cloudflare)", "The site is delivered by Cloudflare, Inc. To deliver it and protect it against attacks, Cloudflare processes technical data of each request, such as your IP address, browser type and the page requested. Legal basis: legitimate interest in running a secure website (Art. 6(1)(f) GDPR). See Cloudflare's privacy policy: https://www.cloudflare.com/privacypolicy/"],
       ["Product photos and shop links", "Product photos are shown as small copies stored on this website's own hosting. Only when you click a photo to enlarge it is the original loaded from the shop's server; that shop then receives your IP address and browser details (we tell your browser not to send which page you were on). When you click “Go to shop”, the shop's own privacy policy applies."],
       ["Price alerts", "If you set a price or stock alert on a product page, we store your e-mail address, the product, your target price, your language and a daily-changing hash of your IP address (only to stop abuse) in a database at Cloudflare. We use them only to send the confirmation e-mail and the one alert. The record is deleted as soon as the alert e-mail is sent, when you cancel it with the link in the e-mail, or 7 days after sign-up if you never confirm it. The e-mails are sent through Resend (Resend, Inc., USA). Legal basis: your consent (Art. 6(1)(a) GDPR), which you can withdraw at any time with the cancel link."],
       ["Fonts and icons", "Fonts and icons are served from this website itself; nothing is loaded from Google or other font services."],
       ["Your rights", "Under the GDPR you may ask for access to, correction or deletion of personal data, object to processing, and complain to a data protection authority (in the Czech Republic: Úřad pro ochranu osobních údajů, www.uoou.cz). As we store no personal data ourselves, requests about request logs are best directed to Cloudflare."]],
      "Contact"],
    cs: ["Ochrana soukromí", "Poslední aktualizace: 28.11.2026",
      [["Co shromažďujeme", "O vás osobně nic. CompAirsoft nemá uživatelské účty, nepoužívá cookies a nespouští žádné analytické, reklamní ani sledovací skripty. Jedinou výjimkou je hlídání ceny, které si sami nastavíte (viz níže)."],
       ["Uloženo ve vašem prohlížeči", "Zvolený jazyk, tmavý/světlý režim a uložené produkty se ukládají do místního úložiště vašeho prohlížeče, aby si je web pamatoval. Nikdy neopouštějí vaše zařízení; smažete je vymazáním dat webu v prohlížeči."],
       ["Hosting (Cloudflare)", "Web doručuje společnost Cloudflare, Inc. Aby ho mohla doručit a chránit před útoky, zpracovává technické údaje každého požadavku, např. vaši IP adresu, typ prohlížeče a požadovanou stránku. Právní základ: oprávněný zájem na provozu bezpečného webu (čl. 6 odst. 1 písm. f) GDPR). Zásady ochrany soukromí Cloudflare: https://www.cloudflare.com/privacypolicy/"],
       ["Fotografie produktů a odkazy do obchodů", "Fotografie produktů zobrazujeme jako zmenšené kopie uložené na hostingu tohoto webu. Teprve když fotku kliknutím zvětšíte, načte se originál ze serveru obchodu; ten pak obdrží vaši IP adresu a údaje o prohlížeči (prohlížeči zakazujeme posílat, na které stránce jste byli). Po kliknutí na „Do obchodu“ platí zásady ochrany soukromí daného obchodu."],
       ["Hlídání ceny", "Když si na stránce produktu nastavíte hlídání ceny nebo dostupnosti, uložíme do databáze u Cloudflare váš e-mail, produkt, cílovou cenu, jazyk a denně se měnící otisk (hash) vaší IP adresy (jen proti zneužití). Použijeme je výhradně k odeslání potvrzovacího e-mailu a jednoho upozornění. Záznam se smaže hned po odeslání upozornění, když hlídání zrušíte odkazem v e-mailu, nebo 7 dní po zadání, pokud ho nepotvrdíte. E-maily odesíláme přes službu Resend (Resend, Inc., USA). Právní základ: váš souhlas (čl. 6 odst. 1 písm. a) GDPR), který můžete kdykoli odvolat odkazem pro zrušení."],
       ["Písma a ikony", "Písma a ikony poskytuje přímo tento web; nic se nenačítá od Googlu ani jiných služeb."],
       ["Vaše práva", "Podle GDPR můžete požádat o přístup k osobním údajům, jejich opravu či výmaz, vznést námitku proti zpracování a podat stížnost u dozorového úřadu (v ČR: Úřad pro ochranu osobních údajů, www.uoou.cz). Protože sami žádné osobní údaje neukládáme, žádosti týkající se záznamů o požadavcích směřujte na Cloudflare."]],
      "Kontakt"],
    sk: ["Ochrana súkromia", "Posledná aktualizácia: 28.11.2026",
      [["Čo zhromažďujeme", "O vás osobne nič. CompAirsoft nemá používateľské účty, nepoužíva cookies a nespúšťa žiadne analytické, reklamné ani sledovacie skripty. Jedinou výnimkou je stráženie ceny, ktoré si sami nastavíte (pozri nižšie)."],
       ["Uložené vo vašom prehliadači", "Zvolený jazyk, tmavý/svetlý režim a uložené produkty sa ukladajú do lokálneho úložiska vášho prehliadača, aby si ich web pamätal. Nikdy neopúšťajú vaše zariadenie; vymažete ich vymazaním údajov webu v prehliadači."],
       ["Hosting (Cloudflare)", "Web doručuje spoločnosť Cloudflare, Inc. Aby ho mohla doručiť a chrániť pred útokmi, spracúva technické údaje každej požiadavky, napr. vašu IP adresu, typ prehliadača a požadovanú stránku. Právny základ: oprávnený záujem na prevádzke bezpečného webu (čl. 6 ods. 1 písm. f) GDPR). Zásady ochrany súkromia Cloudflare: https://www.cloudflare.com/privacypolicy/"],
       ["Fotografie produktov a odkazy do obchodov", "Fotografie produktov zobrazujeme ako zmenšené kópie uložené na hostingu tohto webu. Až keď fotku kliknutím zväčšíte, načíta sa originál zo servera obchodu; ten potom dostane vašu IP adresu a údaje o prehliadači (prehliadaču zakazujeme posielať, na ktorej stránke ste boli). Po kliknutí na „Do obchodu“ platia zásady ochrany súkromia daného obchodu."],
       ["Stráženie ceny", "Keď si na stránke produktu nastavíte stráženie ceny alebo dostupnosti, uložíme do databázy u Cloudflare váš e-mail, produkt, cieľovú cenu, jazyk a denne sa meniaci odtlačok (hash) vašej IP adresy (len proti zneužitiu). Použijeme ich výhradne na odoslanie potvrdzovacieho e-mailu a jedného upozornenia. Záznam sa zmaže hneď po odoslaní upozornenia, keď stráženie zrušíte odkazom v e-maile, alebo 7 dní po zadaní, ak ho nepotvrdíte. E-maily odosielame cez službu Resend (Resend, Inc., USA). Právny základ: váš súhlas (čl. 6 ods. 1 písm. a) GDPR), ktorý môžete kedykoľvek odvolať odkazom na zrušenie."],
       ["Písma a ikony", "Písma a ikony poskytuje priamo tento web; nič sa nenačítava od Googlu ani iných služieb."],
       ["Vaše práva", "Podľa GDPR môžete požiadať o prístup k osobným údajom, ich opravu či vymazanie, namietať proti spracúvaniu a podať sťažnosť dozornému orgánu (na Slovensku: Úrad na ochranu osobných údajov SR, v ČR: ÚOOÚ). Keďže sami žiadne osobné údaje neukladáme, žiadosti týkajúce sa záznamov o požiadavkách smerujte na Cloudflare."]],
      "Kontakt"],
    de: ["Datenschutz", "Stand: 28.11.2026",
      [["Was wir erheben", "Nichts über dich persönlich. CompAirsoft hat keine Benutzerkonten, verwendet keine Cookies und keine Analyse-, Werbe- oder Tracking-Skripte. Die einzige Ausnahme ist ein Preisalarm, den du selbst einrichtest (siehe unten)."],
       ["In deinem Browser gespeichert", "Deine Sprache, der Dunkel-/Hellmodus und deine Merkliste werden im lokalen Speicher deines Browsers gespeichert, damit die Seite sie sich merkt. Sie verlassen nie dein Gerät; du kannst sie löschen, indem du die Websitedaten im Browser löschst."],
       ["Hosting (Cloudflare)", "Die Seite wird von Cloudflare, Inc. ausgeliefert. Um sie auszuliefern und vor Angriffen zu schützen, verarbeitet Cloudflare technische Daten jeder Anfrage, z. B. deine IP-Adresse, den Browsertyp und die aufgerufene Seite. Rechtsgrundlage: berechtigtes Interesse am Betrieb einer sicheren Website (Art. 6 Abs. 1 lit. f DSGVO). Datenschutzerklärung von Cloudflare: https://www.cloudflare.com/privacypolicy/"],
       ["Produktfotos und Shop-Links", "Produktfotos zeigen wir als verkleinerte Kopien, die auf dem Hosting dieser Website liegen. Erst wenn du ein Foto zum Vergrößern anklickst, wird das Original vom Server des Shops geladen; dieser erhält dann deine IP-Adresse und Browserangaben (wir weisen deinen Browser an, nicht mitzuteilen, auf welcher Seite du warst). Nach einem Klick auf „Zum Shop“ gilt die Datenschutzerklärung des jeweiligen Shops."],
       ["Preisalarm", "Wenn du auf einer Produktseite einen Preis- oder Verfügbarkeitsalarm einrichtest, speichern wir deine E-Mail-Adresse, das Produkt, deinen Wunschpreis, deine Sprache und einen täglich wechselnden Hash deiner IP-Adresse (nur gegen Missbrauch) in einer Datenbank bei Cloudflare. Wir nutzen sie ausschließlich für die Bestätigungs-E-Mail und den einen Alarm. Der Eintrag wird gelöscht, sobald die Alarm-E-Mail verschickt ist, wenn du ihn über den Link in der E-Mail löschst, oder 7 Tage nach der Anmeldung, falls du ihn nie bestätigst. Die E-Mails werden über Resend (Resend, Inc., USA) verschickt. Rechtsgrundlage: deine Einwilligung (Art. 6 Abs. 1 lit. a DSGVO), die du jederzeit über den Löschlink widerrufen kannst."],
       ["Schriften und Icons", "Schriften und Icons werden von dieser Website selbst geladen; nichts wird von Google oder anderen Diensten geladen."],
       ["Deine Rechte", "Nach der DSGVO kannst du Auskunft, Berichtigung oder Löschung personenbezogener Daten verlangen, der Verarbeitung widersprechen und dich bei einer Datenschutzbehörde beschweren. Da wir selbst keine personenbezogenen Daten speichern, richte Anfragen zu Anfrageprotokollen am besten an Cloudflare."]],
      "Kontakt"],
  };
  // With ads on (SITE.ads): what changes on the privacy page.
  const PRIVACY_ADS = {
    en: ["Last updated: 30.11.2026", "What we collect", "We keep nothing about you ourselves: CompAirsoft has no user accounts and runs no analytics or tracking scripts of its own. Ads are shown by Google, which uses cookies only with your consent (see Advertising). The only other exception is a price alert you set yourself (see Price alerts).",
      ["Advertising (Google AdSense)", "The site is paid for by ads from Google Ireland Ltd. (Google AdSense). With your consent, Google and its partners may store cookies and similar data on your device and use them to choose and measure ads, including personalised ones. Without consent you only see non-personalised or limited ads. You can change or withdraw your consent at any time with “Cookie settings” at the bottom of every page. How Google uses data: https://policies.google.com/technologies/partner-sites"]],
    cs: ["Poslední aktualizace: 30.11.2026", "Co shromažďujeme", "Sami si o vás nic neukládáme: CompAirsoft nemá uživatelské účty a nespouští vlastní analytické ani sledovací skripty. Reklamy zobrazuje Google, který cookies používá jen s vaším souhlasem (viz Reklama). Jedinou další výjimkou je hlídání ceny, které si sami nastavíte (viz Hlídání ceny).",
      ["Reklama (Google AdSense)", "Web se financuje z reklam od Google Ireland Ltd. (Google AdSense). S vaším souhlasem mohou Google a jeho partneři ukládat do zařízení cookies a podobné údaje a používat je k výběru a měření reklam, i personalizovaných. Bez souhlasu uvidíte jen nepersonalizované nebo omezené reklamy. Souhlas můžete kdykoli změnit nebo odvolat odkazem „Nastavení cookies“ v patičce každé stránky. Jak Google údaje používá: https://policies.google.com/technologies/partner-sites"]],
    sk: ["Posledná aktualizácia: 30.11.2026", "Čo zhromažďujeme", "Sami si o vás nič neukladáme: CompAirsoft nemá používateľské účty a nespúšťa vlastné analytické ani sledovacie skripty. Reklamy zobrazuje Google, ktorý cookies používa len s vaším súhlasom (pozri Reklama). Jedinou ďalšou výnimkou je stráženie ceny, ktoré si sami nastavíte (pozri Stráženie ceny).",
      ["Reklama (Google AdSense)", "Web sa financuje z reklám od Google Ireland Ltd. (Google AdSense). S vaším súhlasom môžu Google a jeho partneri ukladať do zariadenia cookies a podobné údaje a používať ich na výber a meranie reklám, aj personalizovaných. Bez súhlasu uvidíte len nepersonalizované alebo obmedzené reklamy. Súhlas môžete kedykoľvek zmeniť alebo odvolať odkazom „Nastavenia cookies“ v pätičke každej stránky. Ako Google údaje používa: https://policies.google.com/technologies/partner-sites"]],
    de: ["Stand: 30.11.2026", "Was wir erheben", "Wir selbst speichern nichts über dich: CompAirsoft hat keine Benutzerkonten und keine eigenen Analyse- oder Tracking-Skripte. Werbung zeigt Google, das Cookies nur mit deiner Einwilligung verwendet (siehe Werbung). Die einzige weitere Ausnahme ist ein Preisalarm, den du selbst einrichtest (siehe Preisalarm).",
      ["Werbung (Google AdSense)", "Die Seite finanziert sich durch Werbung von Google Ireland Ltd. (Google AdSense). Mit deiner Einwilligung können Google und seine Partner Cookies und ähnliche Daten auf deinem Gerät speichern und zur Auswahl und Messung von Anzeigen nutzen, auch personalisierter. Ohne Einwilligung siehst du nur nicht personalisierte oder eingeschränkte Anzeigen. Du kannst deine Einwilligung jederzeit über „Cookie-Einstellungen“ unten auf jeder Seite ändern oder widerrufen. Wie Google Daten nutzt: https://policies.google.com/technologies/partner-sites"]],
  };
  function privacyPage() {
    let [title, updated, sections, contactLbl] = PRIVACY[lang] || PRIVACY.en;
    if (SITE.ads) {
      const [upd, firstH, firstText, adsSec] = PRIVACY_ADS[lang] || PRIVACY_ADS.en;
      updated = upd;
      sections = [[firstH, firstText], ...sections.slice(1, 3), adsSec, ...sections.slice(3)];
    }
    document.title = `${title} – CompAirsoft`;
    markGroup(null);
    const linkify = (text) => esc(text).replace(/https:\/\/[^\s)]+/g, (u) => `<a href="${esc(safeUrl(u.replaceAll("&amp;", "&")))}" rel="noopener noreferrer" target="_blank">${u}</a>`);
    const contact = SITE.contact ? `<h2>${esc(contactLbl)}</h2><p id="contact"><button type="button" class="btn btn-ghost" id="show-email">${t("showEmail")}</button></p>` : "";
    app.innerHTML = `<article class="prose"><h1>${esc(title)}</h1><p class="muted small">${esc(updated)}</p>
      ${sections.map(([h, txt]) => `<h2>${esc(h)}</h2><p>${linkify(txt)}</p>`).join("")}${contact}</article>`;
    const btn = document.getElementById("show-email");
    if (btn) btn.addEventListener("click", () => {
      const mail = atob(SITE.contact).split("").reverse().join("");
      document.getElementById("contact").innerHTML = `<a href="mailto:${esc(mail)}">${esc(mail)}</a>`;
    });
  }


  // ---------------------------------------------------------------- about
  // [title, sections [heading, text], contact heading, contact text]; {shops} is filled in.
  const ABOUT = {
    en: ["About CompAirsoft", [
      ["What this is", "CompAirsoft compares the prices of airsoft guns, magazines, BBs, optics, tactical gear and clothing across Czech airsoft shops. Instead of opening every shop separately, you see all offers for a product side by side, the cheapest first."],
      ["Where the prices come from", "We read each shop's public product feed or product pages several times a day. Prices, stock and product names come straight from the shops, so they can be a few hours old. Always check the price in the shop before you buy."],
      ["We don't sell anything", "CompAirsoft is not a shop. An offer takes you straight to the shop's own page; we don't take orders or payments. No shop pays for its position: offers are sorted by price."],
      ["Shops we compare", "{shops}"]],
      "Contact", "A wrong price, a missing product, or a shop you'd like to see here? Write to us."],
    cs: ["O CompAirsoftu", [
      ["Co to je", "CompAirsoft porovnává ceny airsoftových zbraní, zásobníků, kuliček, optiky, taktické výstroje a oblečení napříč českými airsoftovými obchody. Místo procházení každého obchodu zvlášť vidíte všechny nabídky na jeden produkt vedle sebe, od nejlevnější."],
      ["Odkud ceny bereme", "Několikrát denně čteme veřejné produktové feedy nebo stránky produktů jednotlivých obchodů. Ceny, dostupnost a názvy jsou přímo od obchodů, takže mohou být pár hodin staré. Před nákupem si cenu vždy ověřte v obchodě."],
      ["Nic neprodáváme", "CompAirsoft není obchod. Nabídka vás pošle rovnou na stránku obchodu; objednávky ani platby nepřijímáme. Žádný obchod si neplatí za pozici: nabídky jsou seřazené podle ceny."],
      ["Obchody, které porovnáváme", "{shops}"]],
      "Kontakt", "Špatná cena, chybějící produkt nebo obchod, který byste tu rádi viděli? Napište nám."],
    sk: ["O CompAirsofte", [
      ["Čo to je", "CompAirsoft porovnáva ceny airsoftových zbraní, zásobníkov, guličiek, optiky, taktickej výstroje a oblečenia naprieč českými airsoftovými obchodmi. Namiesto prechádzania každého obchodu zvlášť vidíte všetky ponuky na jeden produkt vedľa seba, od najlacnejšej."],
      ["Odkiaľ ceny berieme", "Niekoľkokrát denne čítame verejné produktové feedy alebo stránky produktov jednotlivých obchodov. Ceny, dostupnosť a názvy sú priamo od obchodov, takže môžu byť pár hodín staré. Pred nákupom si cenu vždy overte v obchode."],
      ["Nič nepredávame", "CompAirsoft nie je obchod. Ponuka vás pošle rovno na stránku obchodu; objednávky ani platby neprijímame. Žiadny obchod si neplatí za pozíciu: ponuky sú zoradené podľa ceny."],
      ["Obchody, ktoré porovnávame", "{shops}"]],
      "Kontakt", "Zlá cena, chýbajúci produkt alebo obchod, ktorý by ste tu radi videli? Napíšte nám."],
    de: ["Über CompAirsoft", [
      ["Was das ist", "CompAirsoft vergleicht die Preise von Airsoft-Waffen, Magazinen, BBs, Optiken, taktischer Ausrüstung und Kleidung tschechischer Airsoft-Shops. Statt jeden Shop einzeln zu öffnen, siehst du alle Angebote zu einem Produkt nebeneinander, das günstigste zuerst."],
      ["Woher die Preise kommen", "Wir lesen mehrmals täglich die öffentlichen Produkt-Feeds oder Produktseiten der Shops. Preise, Verfügbarkeit und Namen kommen direkt von den Shops und können daher einige Stunden alt sein. Prüfe den Preis vor dem Kauf immer im Shop."],
      ["Wir verkaufen nichts", "CompAirsoft ist kein Shop. Ein Angebot führt dich direkt auf die Seite des Shops; wir nehmen keine Bestellungen oder Zahlungen an. Kein Shop zahlt für seine Position: Angebote sind nach Preis sortiert."],
      ["Verglichene Shops", "{shops}"]],
      "Kontakt", "Ein falscher Preis, ein fehlendes Produkt oder ein Shop, den du hier sehen möchtest? Schreib uns."],
  };
  function aboutPage(m) {
    const [title, sections, contactH, contactTxt] = ABOUT[lang] || ABOUT.en;
    document.title = `${title} – CompAirsoft`;
    markGroup(null);
    const shops = m.shops.map((s) => s.name).sort((a, b) => a.localeCompare(b));
    const body = (txt) => (txt === "{shops}" ? `${shops.map(esc).join(", ")}. <a href="/shops">${t("nav.shops")} ›</a>` : esc(txt));
    app.innerHTML = `<article class="prose"><h1>${esc(title)}</h1>
      ${sections.filter(([, txt]) => txt !== "{shops}" || shops.length).map(([h, txt]) => `<h2>${esc(h)}</h2><p>${body(txt)}</p>`).join("")}
      <h2>${esc(contactH)}</h2><p>${esc(contactTxt)}</p>
      ${SITE.contact ? `<p id="contact"><button type="button" class="btn btn-ghost" id="show-email">${t("showEmail")}</button></p>` : ""}</article>`;
    const btn = document.getElementById("show-email");
    if (btn) btn.addEventListener("click", () => {
      const mail = atob(SITE.contact).split("").reverse().join("");
      document.getElementById("contact").innerHTML = `<a href="mailto:${esc(mail)}">${esc(mail)}</a>`;
    });
  }

  // ---------------------------------------------------------------- search engines
  // The canonical address of what is shown (filters, sorting and paging collapse onto the category),
  // and structured data for product pages. Google reads both after running the page.
  const SITE_URL = (SITE.site || location.origin).replace(/\/$/, "");
  function setCanonical(path) {
    let l = document.querySelector('link[rel="canonical"]');
    if (!l) { l = document.createElement("link"); l.rel = "canonical"; document.head.appendChild(l); }
    l.href = SITE_URL + path;
  }
  // The page's description (search results and link previews show it): one per category and product,
  // so they don't all share the site's general text.
  function setDesc(text) {
    for (const sel of ['meta[name="description"]', 'meta[property="og:description"]']) {
      const e = document.querySelector(sel);
      if (e) e.content = text;
    }
  }
  function setJsonLd(data) {
    let s = document.getElementById("ld-page");
    if (!data) { if (s) s.remove(); return; }
    if (!s) { s = document.createElement("script"); s.type = "application/ld+json"; s.id = "ld-page"; document.head.appendChild(s); }
    s.textContent = JSON.stringify(data);
  }

  // The header's height as --hdr-h, for things that stick below it (breadcrumbs, filters)
  (() => {
    const top = document.querySelector(".top");
    const set = () => document.documentElement.style.setProperty("--hdr-h", top.offsetHeight + "px");
    set();
    if ("ResizeObserver" in window) new ResizeObserver(set).observe(top);
  })();

  // ---------------------------------------------------------------- phone header
  // On phones the header takes a lot of the screen: scrolling down folds it to the logo row (with
  // the theme button moved up into it); scrolling up or reaching the top unfolds it. Never while
  // typing in the search.
  (() => {
    const top = document.querySelector(".top"), phone = matchMedia("(max-width: 640px)");
    const logo = top.querySelector(".logo"), theme = top.querySelector(".theme-btn");
    let lastY = scrollY, queued = false;
    const fold = () => {
      if (top.classList.contains("hdr-hidden")) return;
      const t = top.getBoundingClientRect(), l = logo.getBoundingClientRect(), b = theme.getBoundingClientRect();
      top.style.setProperty("--hdr-keep", `${Math.round(l.bottom - t.top + (l.top - t.top))}px`);
      top.style.setProperty("--theme-dy", `${Math.round((l.top + l.height / 2) - (b.top + b.height / 2))}px`);
      top.classList.add("hdr-hidden");
    };
    addEventListener("scroll", () => {
      if (queued) return;
      queued = true;
      requestAnimationFrame(() => {
        queued = false;
        const y = scrollY;
        if (!phone.matches || y <= top.offsetHeight || top.contains(document.activeElement)) top.classList.remove("hdr-hidden");
        else if (y > lastY + 6) fold();
        else if (y < lastY - 6) top.classList.remove("hdr-hidden");
        if (Math.abs(y - lastY) > 6 || y <= top.offsetHeight) lastY = y;
      });
    }, { passive: true });
  })();

  // ---------------------------------------------------------------- router
  const page = document.body.dataset.page;
  async function route() {
    if (page === "404") return;
    try {
      const m = await json("/data/meta.json");
      PARAMS = m.params || {}; PSECT = m.paramSections || {}; CATP = m.catParams || {};
      RATES = { [BASE]: 1, ...(m.rates || {}) };
      if (!RATES[cur]) cur = BASE;
      document.getElementById("cur").value = cur;
      document.getElementById("updated").textContent = t("updated", { d: fmtDate(m.generated) })
        + (cur !== BASE && m.rates_date ? " " + t("ratesNote", { c: cur, d: fmtDate(m.rates_date) }) : "");
      catbarFollow(null);
      const strip = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
      strip("strip-upd", t("strip.upd", { d: fmtDate(m.generated) }));
      strip("strip-shops", t("strip.shops", { n: m.stats.shops }));
      strip("strip-offers", t("strip.offers", { n: fmt(m.stats.offers) }));
      if (page === "product") return await product();
      if (page === "shops") return shopsPage(m);
      if (page === "privacy") return privacyPage();
      if (page === "about") return aboutPage(m);
      if (page === "deals" || page === "guide" || page === "article") return;  // Czech promo pages and articles: rendered on the server
      const p = P();
      if (p.get("saved")) return await savedPage();
      document.getElementById("robots-saved")?.remove();
      const filtered = ["q", "cat", "shop", "stock", "multi", "minshops", "save", "pmin", "pmax", "all", "brand", ...paramKeys()].some((k) => p.get(k))
        || (p.get("sort") || "relevance") !== "relevance" || +p.get("page") > 1;
      return filtered ? await listing(m) : home(m);
    } catch (e) {
      console.error(e);
      app.innerHTML = `<div class="empty">${t("loadError")}</div>`;
    }
  }
  // A click or search first lets the browser paint (the results dim slightly), then builds the new page:
  // filtering and drawing thousands of products takes a moment, and the click should answer at once.
  const afterPaint = () => new Promise((r) => requestAnimationFrame(() => setTimeout(r, 0)));
  async function go(then) {
    app.classList.add("busy");
    try { await afterPaint(); await route(); } finally { app.classList.remove("busy"); }
    then();
  }
  // Filters, sorting and paging on the listing page update in place instead of reloading.
  if (page === "index") {
    document.addEventListener("click", (e) => {
      if (e.target.closest("[data-params]") && openParams) return openParams();
      const more = e.target.closest("[data-more]");
      if (more) {
        const g = more.closest(".f-sec, .f-group"); g.classList.toggle("expanded");
        if (!more.dataset.more2) more.dataset.more2 = more.textContent;
        more.textContent = g.classList.contains("expanded") ? (more.dataset.less || t("showLess")) : more.dataset.more2;
        return;
      }
      const a = e.target.closest("a[href]");
      if (!a || e.ctrlKey || e.metaKey || e.shiftKey || a.target) return;
      const href = a.getAttribute("href");
      if (!href.startsWith("/?") && href !== "/") return;
      e.preventDefault();
      history.pushState(null, "", href);
      const inList = a.closest(".results, .filters");
      go(() => { if (!inList || a.closest(".pager")) scrollTo(0, 0); });
    });
    document.addEventListener("submit", (e) => {
      const f = e.target;
      if (f.getAttribute("action") !== "/") return;
      e.preventDefault();
      const qs = new URLSearchParams([...new FormData(f)].filter(([, v]) => v !== ""));
      history.pushState(null, "", "/?" + qs.toString());
      go(() => { if (f.classList.contains("search")) scrollTo(0, 0); });
    });
    addEventListener("popstate", route);
  }
  // Full-size photo straight from the shop, only when the visitor asks for it.
  document.addEventListener("click", (e) => {
    const z = e.target.closest("button.zoom");  // a linked shop photo (a.zoom) opens the shop instead
    if (z) {
      const box = document.createElement("div");
      box.className = "lightbox";
      box.innerHTML = `<button type="button" class="lb-close" aria-label="×">${icon("x")}</button><img src="${esc(safeUrl(z.dataset.orig))}" alt="" referrerpolicy="no-referrer">`;
      const close = () => { box.remove(); document.removeEventListener("keydown", onKey); };
      const onKey = (ev) => { if (ev.key === "Escape") close(); };
      box.addEventListener("click", close);
      document.addEventListener("keydown", onKey);
      document.body.appendChild(box);
    }
  });
  document.addEventListener("error", (e) => { if (e.target.tagName === "IMG") e.target.remove(); }, true);
  applyShell();
  showSavedCount();
  route();
})();
