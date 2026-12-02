"""Keyword-based product categorisation (Czech, Slovak and English keywords).

A product name says what it is in its *head*: the words before "pro / na / s / for / with",
a dash or a comma. "Sumka na zásobník" is a pouch, "Zásobník pro M4, 150 BB" a magazine,
"Pistolové pouzdro" a holster. So the categoriser looks at the head first and takes the
earliest product word in it; when that word is directly followed by another product word
("magazine pouch", "nabíjecí tryska") the second one is the noun and wins.

Gun model names (M4, Glock, VSR…) and loose hints (BB, CO2) are *weak*: they only decide when
no product word is found, because they also appear in names of parts and accessories.
"""
from __future__ import annotations

import re

from .text import strip_accents

# slug, label, icon, regex of product words (applied to lowercase text without diacritics).
# Order breaks ties between rules matching at the same place.
RULES: list[tuple[str, str, str, str]] = [
    # speedloaders, but not CO2 / gas fillers ("CO2 plnička")
    ("speedloaders", "Speedloaders", "🥫", r"\b(rychlo-?plnick\w*|rychlo plnick\w*|rychloplnick\w*|rychloplnic\w*|plnick\w*|speed ?-?loader\w*|"
                                          r"bb ?loader\w*|loading (stick|tube|tool)\w*|nabijec\w* kulic\w*)\b(?!.*\b(co2|plyn\w*|88 ?g|gas)\b)"),
    ("bbs", "BBs", "⚪", r"\b(kulic\w*|gulick\w*|bio ?bbs?|tracer ?bbs?|bbs? \d[.,]\d+ ?g|\d[.,]\d+ ?g bbs?)\b"),
    ("gas", "Gas & CO2", "🧯", r"\b(gas|plyn\w*|propan\w*)\b(?=.*\b\d+ ?ml\b)|\bco2 ?(bombick\w*|capsul\w*|cartridg\w*|nabo\w*)|\bbombick\w*|\bplynov\w* lahe?v\w*"),
    ("holsters", "Holsters", "🪢", r"\b(holster\w*|(pistolov|stehenn|podpazn|serpa)\w* pouzdr\w*|pouzdr\w* (na|pro) (pistol|revolver)\w*)"),
    ("pouches", "Pouches & bags", "👝", r"\b(opas\w*|belt\w*|sumk\w*|pouch\w*|batoh\w*|backpack\w*|kufr\w*|case|spacak\w*|ruksak\w*|brasn\w*|bag|bags|kaps\w*|dump ?pouch|admin panel|pouzdr\w*|obal|obalu|vak|vaku|tas[ek]\w*|ledvink\w*|organiz\w*|ammo bucket|odhazov\w*|karabin[ay]|karabinou)\b"),
    ("chargers", "Chargers", "🔌", r"\b(nabij[ae]c(k\w*)?|charger\w*|nabijeci (adapter|kabel|stanic|zdroj)\w*)\b"),
    ("batteries", "Batteries", "🔋", r"\b(bateri\w*|akumulator\w*|batter\w*|lipo|li-?po[ln]?|nimh|li-?ion|li-?fe|cr123\w*)\b"),
    ("magazines", "Magazines", "📦", r"\b(zasobn\w*|magazin\w*|magazine\w*|mags?|hi-?cap|mid-?cap|low-?cap|real-?cap|drum|patron[ay]?)\b"),
    ("optics", "Optics & red dots", "🎯", r"\b(red ?-?dot\w*|kill ?-?flash\w*|kolimator\w*|holo\w*|holografick\w*|puskohl[ae]d\w*|scope\w*|magnifier\w*|zvetsovac\w*|optik\w*|optics?\b|reflex sight)\b"),
    ("eyewear", "Goggles & glasses", "🥽", r"\b(bryl\w*|okuliar\w*|goggle\w*|glasses|eyewear|eye protection)\b"),
    ("masks", "Masks", "😷", r"\b(mask(?!ov|ac)\w*|mesh|obliceje|face ?(guard|protect\w*)|faceprotect\w*|lower face)\b"),
    ("helmets", "Helmets", "⛑️", r"\b(helm\w*|prilb\w*|prilba)\b"),
    ("vests", "Vests & plate carriers", "🦺", r"\b(vest\w*|nosic\w*|plate ?carrier\w*|chest ?rig\w*|hrudnik\w*|jpc|avs)\b"),
    ("gloves", "Gloves", "🧤", r"\b(rukavic\w*|glove\w*)\b"),
    ("slings", "Slings", "➰", r"\b(popruh\w*|sling\w*|remen\w*)\b"),
    ("lights", "Lights & lasers", "🔦", r"\b(svitiln\w*|ngal|znackovac\w*|marker ?light\w*|(?:tlakov|dalkov|vzdalen)\w* spinac\w*|remote switch\w*|flashlight\w*|weapon ?light|laser(?! ?-?cut)\w*|peq|baterk\w*|lucern\w*|celovk\w*|svetl[oa]|svetlem)\b"),
    ("comms", "Radios & headsets", "📻", r"\b(vysilac\w*|radio\w*|headset\w*|sluchat\w*|ptt|pmr|radiostanic\w*|nahlavn\w* soupra\w*|"
                                       r"chranic\w* sluchu|handsfree|hands-free|mikrofon\w*|anten\w*|spunt\w* do usi|walkie)\b"),
    ("food", "Food", "🥫", r"\b(potravin\w*|jidl[oaeu]|jidlem|ration\w*|food\w*|mre|adventure menu|jerky|snack\w*|salami|"
                          r"maso|masem|polevk\w*|omack\w*|kase|rizot\w*|testovin\w*|nakyp\w*|gulas\w*|zemlovk\w*|"
                          r"samoohrev\w*|emergency water|baleni vody)\b"),
    # cleaning products for optics, lenses and goggles (both words in the name, in either order)
    ("cleaning", "Cleaning products", "🧽", r"\b(cistic\w*|cistici|cleaning|cleaner\w*|lens ?pen\w*|uterk\w*|hadrik\w*|roztok\w*|sprej\w*|spray\w*)\b(?=.*\b(optik\w*|optics?|cock\w*|lens\w*|skl[ao]\w*|bryl\w*|glass\w*|goggle\w*|kolimator\w*|puskohled\w*|scope\w*|anti-?fog\w*|antimlz\w*|mlzen\w*|zorn\w*))|\b(optik\w*|optics?|cock\w*|lens\w*|skl[ao]\w*|bryl\w*|glass\w*|goggle\w*|kolimator\w*|puskohled\w*|scope\w*|anti-?fog\w*|antimlz\w*|mlzen\w*|zorn\w*)\b(?=.*\b(cistic\w*|cistici|cleaning|cleaner\w*|lens ?pen\w*|uterk\w*|hadrik\w*|roztok\w*|sprej\w*|spray\w*)\b)"),
    ("parts", "Parts & upgrades", "⚙️", r"\b(hop-?up\w*|gumic\w*|telo|tela|zapadk\w*|miridl\w*|iron ?sight\w*|pist|pistu|pistem|pisty|pazb\w*|predpazb\w*|rukojet\w*|grip\w*|krytk\w*|spoust\w*|dorazec\w*|vack\w*|adapter\w*|podavac\w*|natahovac\w*|ramink\w*|upgrade\w*|ris|rail\w*|lista|listy|lisht\w*|montaz\w*|mount\w*|kabelaz\w*|wiring|stock|handguard|tlumic\w*|suppressor\w*|silencer\w*|flash ?hider\w*|kompenzator\w*|bipod\w*|dvojnoz\w*|udrzb\w*|cistic\w*|cisteni|sprej\w*|olej\w*|silikon\w*|lube|valec\w*|valc\w*|cylinder\w*|dil|dilu|dily|dilem|nahradn\w*|kulis\w*|prepinac\w*|selector\w*|lozisk\w*|bearing\w*|bushing\w*|gearbox\w*|mechabox\w*|piest\w*|piston\w*|pruzin\w*|spring\w*|hlav\w*|barrel\w*|motor\w*|mosfet\w*|gumick\w*|bucking\w*|nozzle\w*|tryska|trysk[yau]\w*|cylind\w*|ozuben\w*|gears?|valve\w*|ventil\w*|tappet\w*|trigger\w*|nub|o-?ring\w*|o-?krouz\w*|krouz\w*|tesnen\w*|gate|hpa engine|polarstar|zaver\w*|zachyt\w*|patk[ay]\w*|usti|klapk\w*|trn|buffer ?tube|cover|magwell|svetlovodn\w*|srouby|sroub\w*|charging handle|handle\w*|musk[ay]|cep|cepy|udernik\w*|licnic\w*|(?<!z-)(?<!z )(?<!up )(?<!airsoft )parts?|npas|konverzn\w* kit\w*|conversion kit\w*|bolt ?carrier\w*|bcg|guide ?rod\w*|nozzel\w*|bolt ?end\w*)\b"),
    ("grenades", "Pyro & grenade launchers", "💥", r"\b(granat\w*|grenade\w*|min[ay]|pyro\w*|dymovnic\w*|smoke)\b"),
    ("clothing", "Clothing & boots", "👕", r"\b(nasivk\w*|patch\w*|velcro|morale|kalhot\w*|bluz\w*|uniform\w*|kosil\w*|combat ?(shirt|pants)|pants|jacket\w*|bund(?!l)\w*|cepic\w*|(?<!replacement )(?<!end )(?<!dust )(?<!lens )cap|boot\w*|boty|obuv\w*|ghillie|kuklic\w*|kukl[ay]|balaclava|nakolen\w*|naloketn\w*|knee ?pads?|chranic\w* (kolen|loktu)|mikin\w*|hoodie|satek|satk[ayu]|shemag\w*|klobouk\w*|ksiltovk\w*|trick[oa]|triko|t-?shirt|shirt|spodk\w*|ponozk\w*|kombinez\w*|natelnik\w*|brigadyrk\w*|hejkal\w*|oblek\w*)\b"),
    ("pistols", "Pistols", "🔫", r"\b(pistol\w*|revolver\w*)\b"),
    ("snipers", "Snipers", "🎯", r"\b(sniper\w*|odstrelov\w*|bolt ?action)\b"),
    ("shotguns", "Shotguns", "💨", r"\b(brokovnic\w*|shotgun\w*)\b"),
    # Not airsoft, but sold by the same shops; named so a gun model in the name can't claim them.
    # Not airsoft, but sold by the same shops; named so a gun model in the name can't claim them.
    ("airguns", "Airguns", "🎯", r"\b(vzduchov\w*|diabol\w*|airgun\w*|air ?rifle\w*|air ?pistol\w*|broky)\b"),
    ("melee", "Melee", "🗡️", r"\b(nuz|noze|nozem|nozu|knife|knives|katan\w*|maceta|macet\w*|machete\w*|sekyr\w*|sekerk\w*|"
                            r"tomahawk\w*|bajonet\w*|dyk[ay]|dagger\w*|karambit\w*|obusek|obusk\w*|boxer|mec|mece|sword\w*|"
                            r"ocilk\w*|brousek|brousk\w*|pochv\w*)\b"),
    ("bows", "Bows & crossbows", "🏹", r"\b(luk|luky|lukem|luku|kus[ei]|crossbow\w*|bows?|tetiv\w*|sip|sipy|sipu|sipk\w*|"
                                     r"arrow\w*|toulec\w*|hrot|foukack\w*|prak)\b"),
    ("targets", "Targets", "🎯", r"\b(terc\w*|target\w*|popper\w*|lapac\w*|strelnic\w*)\b"),
    ("magnets", "Magnets", "🧲", r"\b(magnetk\w*|fridge magnet\w*|magnet na lednic\w*)\b"),
    ("books", "Books, journals & catalogues", "📚", r"\b(knih\w*|kniha|book|books|casopis\w*|katalog\w*|journal\w*|"
                                                r"prirucka|prirucky|encyklop\w*|komiks\w*)\b"),
    ("cables", "Cables & adapters", "🔌", r"\b(kabel(?!az)\w*|kabl\w*|cables?|konektor\w*|connector\w*|redukcni kabel|"
                                        r"redukce (z |na |pro )?(t-?dean|dean|tamiya|xt-?\d+|konektor|velk|mal)\w*|"
                                        r"sitov\w* adapter\w*|napajec\w*|usb adapter\w*)\b"),
    ("other", "Other", "🧩", r"\b(paracord|karimatk\w*)\b"),
    ("guns", "Rifles", "🪖", r"\b(kulomet\w*|machine ?gun\w*|zbran\w*|samopal\w*|smg|pusk[ayu]|puskou|rifle\w*|carbine\w*)\b"),
]

# Weak hints, used only when the name has no product word: gun models also name their parts.
WEAK: list[tuple[str, str]] = [
    ("pistols", r"\b(fn ?5-?7|five-?seven|glock\w*|g17|hi-?capa|m?1911\w*|desert ?eagle|usp|p226|beretta|m9a?1?|m92\w*|cz ?75\w*|cz ?p-?(0[79]|10)\w*|aep)\b"),
    ("snipers", r"\b(vsr\w*|l96\w*|m24|m40\w*|srs ?a\d\w*|desert tech|ssg\d*|mb\d{2,}\w*|svd|mosin\w*|kar ?98\w*)\b"),
    ("shotguns", r"\b(m870|m3 ?super|super 90|spas\w*|aa-?12)\b"),
    ("guns", r"\b(lmg|cm\.?\d{3}\w*|cm ?16\w*|gr ?16\w*|tr ?16\w*|arp ?\d+\w*|gbb|m4\w*|m16\w*|ak-?\d*\w*|mp5\w*|g36\w*|scar\w*|hk416|416|ump\w*|vss|aug|famas|fa-mas|p90|mp7\w*|g3\w*|pdw)\b"),
    ("helmets", r"\b(fast|mich)\b"),
    ("guns", r"\b(aeg|gbbr|karabin\w*)\b"),
    ("comms", r"\b(baofeng|midland|motorola|kenwood|peltor|comtac|sordin|earmor|uv-?5r\w*|uv-?82)\b"),
    ("bbs", r"\b(bbs?)\b(?! ?proof)"),
    ("gas", r"\b(green ?gas|red ?gas|top ?gas|black ?gas|co2)\b"),
]

CATEGORIES = {slug: (label, icon) for slug, label, icon, _ in RULES if slug != "other"}
CATEGORIES["smgs"] = ("SMGs", "🔫")  # split off "guns" after matching, see _SMG

# Clothing is matched as one category ("clothing" above), then split by what the name calls it.
# The head of the name decides: in Czech the first such word, in English the last ("Fleece jacket").
CLOTHING_TYPES: list[tuple[str, str, str, str]] = [
    ("hats", "Hats & caps", "🧢", r"\b(cepic\w*|cepice|ksiltovk\w*|siltovk\w*|klobouk\w*|kulich\w*|ciapk\w*|baret\w*|brigadyrk\w*|"
                                  r"(?<!replacement )(?<!end )(?<!dust )(?<!lens )caps?|hat|hats|beanie\w*|boonie\w*|mutze\w*|muetze\w*|kappe)\b"),
    ("balaclavas", "Balaclavas", "🥷", r"\b(kukl\w*|balaclava\w*|sturmhaube\w*)\b"),
    ("scarves", "Scarves", "🧣", r"\b(satek|satk\w*|shemag\w*|nakrcnik\w*|nakrcnik|scarf\w*|scarves|bandan\w*|snood|neck ?gaiter\w*|"
                                 r"halstuch\w*|schal|tube ?scarf)\b"),
    ("shirts", "Shirts", "👕", r"\b(trick\w*|triko|t-?shirt\w*|shirt\w*|kosil\w*|bluz\w*|polo|polokosil\w*|natelnik\w*|tilk[oa]|tank ?top|ubacs|hemd\w*)\b"),
    ("patches", "Patches", "🎖️", r"\b(nasivk\w*|patch\w*|velcro|morale|odznak\w*|krevni skupin\w*|aufnaher\w*|abzeichen)\b"),
    ("hoodies", "Hoodies", "🧥", r"\b(mikin\w*|hoodie\w*|hoody|sweatshirt\w*|pullover\w*|svetr\w*|sveter\w*|kapuzen\w*)\b"),
    ("jackets", "Jackets", "🧥", r"\b(bund(?!l)\w*|jacket\w*|jacke\w*|parka\w*|softshell\w*|vetrovk\w*|kabat\w*|coat|smock\w*|anorak\w*)\b"),
    ("ghillie", "Ghillie suits", "🌿", r"\b(ghillie|hejkal\w*|maskovac\w* oblek\w*|tarnanzug\w*)\b"),
    ("boots", "Boots", "🥾", r"\b(boty|bot|botama|obuv\w*|boot\w*|kanad\w*|stiefel\w*|schuh\w*|shoes?|sneaker\w*|tenisk\w*|zabk[ay]|polobotk\w*|topank\w*|cizm\w*)\b"),
    ("trousers", "Trousers", "👖", r"\b(kalhot\w*|nohavic\w*|pants|trousers?|jeans|riflov\w*)\b"),
    ("shorts", "Shorts", "🩳", r"\b(shorts?|kratas\w*|sortk\w*|kratk\w* kalhot\w*|kratk\w* nohavic\w*|bermud\w*)\b"),
    # not a subcategory of its own: these stay in "other clothing" even when the rest names boots etc.
    ("clothing", "Other clothing", "👕", r"\b(ponozk\w*|socks?|spodk\w*|boxerk\w*|uniform\w*|kombinez\w*|nakolen\w*|naloket\w*|kolenn\w*|loketn\w*|"
                                         r"knee ?pads?|elbow ?pads?|chranic\w* (kolen|loktu))\b"),
]
# The optics group is matched as "optics" or "lights" (above) and then split the same way as clothing.
SIGHT_TYPES: list[tuple[str, str, str, str]] = [
    ("optics", "Optics", "🔭", r"\b(puskohl[ae]d\w*|scope\w*|optik[ay]?|optics?|magnifier\w*|zvetsov\w*|acog|lpvo|prism\w*|"
                               r"dalekohled\w*|binocular\w*|monokul\w*|\d+(?:[.,]\d+)? ?- ?\d+ ?x ?\d{2}|(?<![\d.,x])(?:[2-9]|\d{2})(?:[.,]\d)? ?x ?\d{2})\b"),
    ("reddots", "Red dots & holographic sights", "🔴", r"\b(kolimator\w*|red ?-?dot\w*|holo\w*|1 ?x ?\d{2}|holografick\w*|reflex\w*|rmr|mrds|"
                                                      r"micro ?dot|aimpoint|eotech|exps\w*|t-?[12])\b"),
    ("headlamps", "Headlamps", "🔦", r"\b(celovk\w*|celov\w* svitiln\w*|headlamp\w*|head ?torch\w*|stirnlamp\w*)\b"),
    ("lasers", "Lasers", "🔺", r"\b(laser(?! ?-?cut)\w*|peq\w*|dbal\w*|ukazovatk\w*)\b"),
    ("lights", "Lights", "💡", r"\b(svitiln\w*|flashlight\w*|weapon ?light\w*|baterk\w*|lucern\w*|svetl[oa]|svetlem|torch\w*|"
                              r"lights?|lamp\w*|lightstick\w*|chemick\w* svetl\w*)\b"),
    ("cleaning", "Cleaning products", "🧽", r"\b(cistic\w*|cistici|cleaning|cleaner\w*|lens ?pen\w*|uterk\w*|hadrik\w*|roztok\w*|sprej\w*|spray\w*)\b"),
    ("sightsother", "Others", "🧩", r"\b(killflash|kill ?flash|krytk\w*|cover\w*|obal\w*|montaz\w*|mount\w*|riser\w*|krouzk\w*|rings?|"
                                    r"battery ?box\w*|spinac\w*|switch\w*|tlakov\w*|sluneck\w*|sunshade|honeycomb|filtr\w*|filter\w*|"
                                    r"klips\w*|clips?|adapter\w*|drzak\w*|holder\w*)\b"),
]
for _slug, _label, _icon, _ in SIGHT_TYPES:
    CATEGORIES[_slug] = (_label, _icon)
_SIGHTS = [(slug, re.compile(rx)) for slug, _, _, rx in SIGHT_TYPES]

for _slug, _label, _icon, _ in CLOTHING_TYPES:
    if _slug != "clothing":
        CATEGORIES[_slug] = (_label, _icon)
# Every word of a clothing type also makes a product clothing in the first place ("Kraťasy …").
RULES = [(slug, label, icon, rx if slug != "clothing" else "|".join([rx, *(r for _, _, _, r in CLOTHING_TYPES)]))
         for slug, label, icon, rx in RULES]
CATEGORIES["clothing"] = ("Other clothing", "👕")  # what is clothing but none of the above (knee pads, uniforms, socks…)
CATEGORIES["other"] = ("Other", "🧩")

# Top-level groups shown in the menu; each opens into its subcategories.
GROUPS: dict[str, tuple[str, str, list[str]]] = {
    "weapons": ("Guns", "🔫", ["pistols", "guns", "smgs", "shotguns", "snipers", "airguns", "grenades"]),
    "ammo": ("Magazines, BBs & gas", "📦", ["magazines", "bbs", "gas", "speedloaders"]),
    "sights": ("Optics & lights", "🔭", ["optics", "reddots", "lights", "lasers", "headlamps", "cleaning", "sightsother"]),
    "upgrades": ("Parts & accessories", "⚙️", ["parts", "batteries", "chargers"]),
    "gear": ("Tactical gear", "🦺", ["vests", "pouches", "holsters", "slings"]),
    "protection": ("Protection", "🥽", ["masks", "eyewear", "helmets", "gloves"]),
    "apparel": ("Clothing & boots", "👕", [*(slug for slug, _, _, _ in CLOTHING_TYPES if slug != "clothing"), "clothing"]),
    "radios": ("Radios & headsets", "📻", ["comms"]),
    "food": ("Food", "🥫", ["food"]),
    "misc": ("Other", "🧩", ["melee", "bows", "targets", "magnets", "books", "cables", "other"]),
}
GROUP_OF = {sub: g for g, (_, _, subs) in GROUPS.items() for sub in subs}

_COMPILED = [(slug, re.compile(rx)) for slug, _, _, rx in RULES]
_CLOTHING = [(slug, re.compile(rx)) for slug, _, _, rx in CLOTHING_TYPES]
_WEAK = [(slug, re.compile(rx)) for slug, rx in WEAK]
GUN_TYPES = {"guns", "smgs", "pistols", "snipers", "shotguns"}
# Where the head of a name ends: a preposition, a dash, a plus, a comma or a bracket.
_HEAD_END = re.compile(r"\s(pro|pre|na|k|ke|do|s|se|z|ze|od|for|with|to|fits?|incl\w*|vcetne|w/)\s|\s[-–+|/]\s|,\s|\(")
# Czech adjective endings (accents stripped): "zásobníková", "nabíjecí", "bateriového".
_ADJ = re.compile(r"\w+(ov(y|a|e|i|eho|emu|ych|ym|ymi|ou)|n(i|iho|imu|ich|im|imi)|sk(y|e|eho|ych|ym|ou)"
                  r"|ck(y|e|eho|ych|ym|ou)|ci(ho|mu|ch|m|mi)?)")
# Words that describe rather than name the product; like adjectives, they give way to a later noun.
_MODIFIER = re.compile(r"li-?po[ln]?|lipo|nimh|li-?ion|li-?fe|holo\w*|laser\w*")
_RADIO_HINT = re.compile(r"\b(vysilac\w*|radiostanic\w*|pmr|baofeng|midland|motorola|kenwood|uv-?5r\w*|uv-?82|"
                         r"headset\w*|sluchat\w*|chranic\w* sluchu|earmor|peltor|comtac|sordin|handsfree)\b")
# Submachine guns among "guns" (rifles): by type word or by model.
_SMG = re.compile(r"\b(samopal\w*|smg|submachine\w*|machine pistol|mp-?5\w*|mp-?7\w*|mp-?9\w*|mpx|mp-?x|ump\w*|p90|ps90|"
                  r"vector|kriss|scorpion|skorpion|vz\.? ?61|evo ?3|uzi|thompson|ppsh\w*|pps-?43|mp-?40|sten|mac-?1[01]|m11|"
                  r"ingram|pp-?19\w*|bizon|pp-?2000|ppk-?20|vityaz|apc ?9\w*|tmp|mp ?18|veresk|m3a1|grease gun|pdw\w*)\b")
# Calibres of air guns and their pellets (airsoft is 6 mm, so these don't clash).
_AIRGUN_CALIBER = re.compile(r"\b(4[.,]5\d? ?mm|5[.,]5\d? ?mm|6[.,]35 ?mm|cal\.? ?\d[.,]\d+|\.177|\.22 ?(cal|lr)?)\b")
_CZECH = re.compile(r"[áčďéěíňóřšťúůýžľĺŕô]")
_HOLSTER_HINT = re.compile(r"\b(pistol\w*|revolver\w*|serpa|safariland|blackhawk|glock\w*|sig|p226|p320|1911|"
                           r"cz ?75|p-?0[79]|p-?10|beretta|m9|m92\w*|usp|walther|p99|hi-?capa)\b")


_BRAND_OPTICS = re.compile(r"\b(vector|theta|guerilla|tactical|swiss arms|aim-?o|sightmark|wadsn|element) optics?\b")


def _norm(text: str) -> str:
    t = re.sub(r"\s+", " ", strip_accents(text.lower())).strip()
    return " " + _BRAND_OPTICS.sub(lambda m: m.group(1), t) + " "


def _takes_over(old: str, new: str) -> bool:
    """A gun type never takes over from another category ("Boty Sniper Pro" are boots)."""
    return new not in GUN_TYPES


def _strong(t: str, czech: bool) -> str | None:
    """The product noun among the product words of a name.

    Czech puts the noun first ("Krytka bateriového prostoru"), so the earliest word wins unless it
    is an adjective ("Zásobníková sumka", "Nabíjecí tryska"); then the next product noun does.
    English puts it last ("Magazine pouch", "Battery cover"): a product word directly after the
    chosen one takes over.
    """
    hits = sorted((m.start(), order, m.end(), slug)
                  for order, (slug, rx) in enumerate(_COMPILED) for m in rx.finditer(t))
    if not hits:
        return None
    first = hits[0]
    if czech:
        if _ADJ.fullmatch(t[first[0]:first[2]]) or _MODIFIER.fullmatch(t[first[0]:first[2]]):
            later = [h for h in hits if h[0] > first[0] and h[3] != first[3]
                     and not _ADJ.fullmatch(t[h[0]:h[2]]) and _takes_over(first[3], h[3])]
            if later:
                return later[0][3]
        return first[3]
    _, _, end, slug = first
    while True:
        nxt = [h for h in hits if h[0] == end + 1 and h[3] != slug and _takes_over(slug, h[3])]
        if not nxt:
            return slug
        _, _, end, slug = nxt[0]


def _weak(t: str) -> str | None:
    hits = sorted((m.start(), i, slug) for i, (slug, rx) in enumerate(_WEAK) for m in [rx.search(t)] if m)
    return hits[0][2] if hits else None


def _classify(text: str) -> tuple[str | None, bool]:
    """(category, sure). Sure = a product word in the head of the name."""
    t = _norm(text)
    czech = bool(_CZECH.search(text.lower()))
    cut = _HEAD_END.search(t, 1)
    head = t[:cut.start() + 1] + " " if cut else t
    found = _strong(head, czech)
    sure = found is not None
    if not found and cut and cut.group(0).startswith(","):
        # "M4A1 MWS GBB, Magazine 35 BB": the gun it belongs to, then what it is, right after the comma
        # (only a magazine with its capacity: gun names list their parts after commas, "AK-105, pažba MOE")
        if re.match(r"(magazine|mag|zasobnik)\w* \d{1,4} ?(bbs?|rds|rounds|ran|kulic\w*)\b", t[cut.end():]):
            found, sure = "magazines", True
    if not found:
        found = _weak(head) or _strong(t, czech) or _weak(t)
    if found == "pouches" and re.search(r"\bpouzdr", t) and _HOLSTER_HINT.search(t):
        found = "holsters"  # "Pouzdro Blackhawk SERPA pro Glock 17"
    if found in GUN_TYPES | {"other", None} and _AIRGUN_CALIBER.search(t):
        found = "airguns"  # "CZ 75D Compact - CO2, 4,5mm", "Vzduchovka … cal.5,5mm"
    if found == "guns" and _is_smg(t):
        found = "smgs"
    if found in ("batteries", "chargers", "parts", "guns", "smgs") and _RADIO_HINT.search(t):
        found = "comms"  # "Baterie BL-5 pro rádiostanici Baofeng UV-5R", "Handsfree MA 31-L, Midland"
    return found, sure


def _match(text: str) -> str | None:
    return _classify(text)[0]


def _match_path(shop_category: str) -> str | None:
    """Category from the shop's own path, most specific part first. A gun type only counts in
    the last part: "Airsoft guns | Maintenance" is about maintenance, not guns."""
    parts = [p for p in re.split(r"\s*[|>/»]\s*", shop_category) if p]
    for i, part in enumerate(reversed(parts)):
        found = _match(part)
        if found and (found not in GUN_TYPES or i == 0):
            return found
    return None


def categorize(title: str, shop_category: str | None = None) -> str:
    """The product name decides when it names the product; otherwise the shop's own category
    path is asked before loose hints like a gun model or "CO2"."""
    found, sure = _classify(title)
    # Foreign shops name whole guns by their type: "LCT AK 105 Semi AEG with Begadi CORE EFCS / Mosfet",
    # "ICS PAR MK3 S-AEG mit …", "Cyma CM.127A AEP with …". A part says what it's for ("… for AEP").
    t = _norm(title)
    if not re.search(r"\b(for|fur|pro(?! arms)|na|do|pasuje|kompatib\w*|compatible|fits?)\b[^,]{0,25}\b(s-?aeg|semi aeg|aeg|aep)\b", t):
        if re.search(r"\b(s-?aeg|semi aeg)\b", t) and found in (None, "parts", "other", "guns"):
            found, sure = "guns", True
        elif re.search(r"\baep\b", t) and found in (None, "parts", "other", "guns"):
            found, sure = "pistols", True
    if not sure:
        shop_says = _match_path(shop_category) if shop_category else None
        if shop_says and (not found or found in GUN_TYPES | {"gas", "bbs"} or shop_says not in GUN_TYPES):
            found = shop_says
    if found == "guns" and _is_smg(_norm(title)):
        found = "smgs"
    _loader = r"\b(rychlo ?-?plni[c]?k\w*|plnick\w*|speed ?-?loader\w*)\b"
    if found == "parts" and re.search(_loader, t) and not re.search(r"\b(co2|88 ?g|plyn\w*)\b", t):
        found = "speedloaders"  # adapters, nozzles and spare parts for speedloaders
    if found == "magazines":  # "M4 Mag Size BB Speed Loader", but not "Magazine with BB speed loader"
        cut = _HEAD_END.search(t, 1)
        if re.search(_loader, t[:cut.start() + 1] if cut else t) and not re.search(r"\b(co2|88 ?g|plyn\w*)\b", t):
            found = "speedloaders"
    if found == "clothing":
        found = clothing_type(title)
    if found in ("optics", "lights"):
        found = sight_type(title, found)
    return found or "other"


def sight_type(title: str, found: str) -> str:
    """Which kind of optics-group product a name is, read like clothing_type: the head first."""
    t = _norm(title)
    czech = bool(_CZECH.search(title.lower()))
    cut = _HEAD_END.search(t, 1)
    for part in ((t[:cut.start() + 1] + " ") if cut else t, t):
        hits = sorted((m.start(), slug) for slug, rx in _SIGHTS for m in rx.finditer(part))
        if hits:
            return (hits[0] if czech else hits[-1])[1]
    return found


def clothing_type(title: str) -> str:
    """Which kind of clothing a name is: the head of the name first ("Kalhoty s nášivkami" are
    trousers), then the whole name; "clothing" (other clothing) when it names none of them."""
    t = _norm(title)
    czech = bool(_CZECH.search(title.lower()))
    cut = _HEAD_END.search(t, 1)
    for part in ((t[:cut.start() + 1] + " ") if cut else t, t):
        hits = sorted((m.start(), slug) for slug, rx in _CLOTHING for m in rx.finditer(part))
        if hits:
            return (hits[0] if czech else hits[-1])[1]
    return "clothing"


def _is_smg(t: str) -> bool:
    return bool(_SMG.search(t)) and not re.search(r"\b(kulomet\w*|machine ?gun\w*|pusk[ay])\b", t)
