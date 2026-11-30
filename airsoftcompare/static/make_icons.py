"""Draw the site's share picture and icons in the site's own look (fonts, camouflage, drawings).

    python airsoftcompare/static/make_icons.py
      -> static/icons/og-image.png (1200 x 630, shown when a link is shared), favicon.svg, favicon.ico,
         icon-192.png, icon-512.png, apple-touch-icon.png

A development tool: it needs Node with Playwright (a headless browser) and Pillow; the site itself does not.
"""
from __future__ import annotations

import http.server
import threading
from functools import partial
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent                 # airsoftcompare/static
ROOT = HERE.parent                           # airsoftcompare
OUT = HERE / "icons"
OLIVE, OLIVE_DARK, CREAM, KHAKI, ORANGE, INK = "#424829", "#2b301b", "#f4f1e6", "#c7bc96", "#ff9a4d", "#17190f"

CROSSHAIR = ('<circle cx="12" cy="12" r="9"/><path d="M22 12h-4M6 12H2M12 6V2M12 22v-4"/>')
FAVICON = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><rect width='24' height='24' rx='2.5' fill='{OLIVE}'/>"
           f"<g transform='translate(2.64 2.64) scale(.78)' fill='none' stroke='{ORANGE}' stroke-width='2.6' stroke-linecap='round'>"
           f"{CROSSHAIR.replace(chr(34), chr(39))}</g></svg>")

FONT_FACES = "".join(
    f'@font-face{{font-family:"{fam}";font-weight:{w};src:url(/static/fonts/{file}-latin.woff2)}}'
    f'@font-face{{font-family:"{fam}";font-weight:{w};src:url(/static/fonts/{file}-latin-ext.woff2);unicode-range:U+0100-024F}}'
    for fam, w, file in [("Barlow", 500, "barlow-500"), ("Barlow Condensed", 800, "barlow-condensed-800"),
                         ("Saira Stencil One", 400, "saira-stencil-one-400"), ("JetBrains Mono", 500, "jetbrains-mono-var")])

TILES = ["weapons", "ammo", "sights", "gear", "protection", "radios"]

SHARE = f"""<!doctype html><meta charset="utf-8"><style>{FONT_FACES}
:root {{ --il-bg: transparent; --il-main: #2c311c; --il-mid: #8d8664; --il-accent: #e8641b; }}
* {{ box-sizing: border-box; margin: 0; }}
body {{ width: 1200px; height: 630px; overflow: hidden; color: {CREAM}; font-family: Barlow;
  background: linear-gradient(rgba(24,26,15,.74), rgba(24,26,15,.74)), url(/static/camo-light.svg) 0 0 / 640px 400px; }}
.wrap {{ padding: 54px 64px; height: 100%; display: flex; flex-direction: column; }}
.logo {{ display: flex; align-items: center; gap: 18px; }}
.mark {{ width: 66px; height: 66px; border: 4px solid {CREAM}; display: grid; place-items: center; background: {OLIVE_DARK}; }}
.mark svg {{ width: 42px; height: 42px; }}
.name {{ font: 400 62px "Saira Stencil One"; letter-spacing: .02em; line-height: 1; }}
.name b {{ font-weight: 400; color: {ORANGE}; }}
.slogan {{ font: 500 22px "JetBrains Mono"; color: {KHAKI}; margin: 10px 0 0 86px; }}
.slogan i {{ font-style: normal; color: {CREAM}; }} .slogan b {{ font-weight: 500; color: {ORANGE}; }}
h1 {{ font: 800 86px/0.98 "Barlow Condensed"; text-transform: uppercase; margin-top: 44px; letter-spacing: .005em; }}
h1 em {{ font-style: normal; color: {OLIVE_DARK}; background: linear-gradient(transparent 14%, {KHAKI} 14%, {KHAKI} 92%, transparent 92%); padding: 0 8px; }}
p {{ font-size: 27px; line-height: 1.35; color: #e4dcc0; margin-top: 18px; max-width: 900px; }}
.tiles {{ margin-top: auto; display: flex; gap: 14px; align-items: flex-end; }}
.tile {{ width: 126px; height: 74px; background: {CREAM}; border: 2px solid {INK}; display: grid; place-items: center; }}
.tile svg {{ width: 118px; height: 66px; }}
.url {{ margin-left: auto; font: 500 30px "JetBrains Mono"; color: {ORANGE}; }}
</style>
<div class="wrap">
  <div class="logo"><span class="mark"><svg viewBox="0 0 24 24" fill="none" stroke="{CREAM}" stroke-width="2.4" stroke-linecap="round">{CROSSHAIR}</svg></span>
    <span class="name">COMP<b>AIRSOFT</b></span></div>
  <div class="slogan">Compare? Airsoft? <i>Comp<b>airsoft</b>.</i></div>
  <h1>The cheapest airsoft<br><em>in one place</em></h1>
  <p>Prices of guns, magazines, BBs, optics and gear from Czech and European airsoft shops. The cheapest offer always comes first.</p>
  <div class="tiles">{"".join(f'<span class="tile"><svg viewBox="0 0 160 90"><use href="/site/illustrations.svg#cat-{t}"/></svg></span>' for t in TILES)}
    <span class="url">compairsoft.eu</span></div>
</div>"""


NODE = r"""
const { chromium } = require('playwright');
(async () => {
  const [base, out, favicon] = process.argv.slice(1);  // node -e: no script name in argv
  const b = await chromium.launch();
  const page = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await page.goto(base + '/_share.html', { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(300);
  await page.screenshot({ path: out + '/og-image.png' });
  const big = favicon.replace("rx='2.5'", "rx='0'");
  for (const [size, name] of [[512, 'icon-512.png'], [192, 'icon-192.png'], [180, 'apple-touch-icon.png'], [64, '_fav64.png']]) {
    const p = await b.newPage({ viewport: { width: size, height: size } });
    await p.setContent(`<style>*{margin:0}svg{display:block;width:${size}px;height:${size}px}</style>${name === '_fav64.png' ? favicon : big}`);
    await p.screenshot({ path: out + '/' + name, omitBackground: name === '_fav64.png' });
  }
  await b.close();
})();
"""


def main() -> None:
    import subprocess

    handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    handler.log_message = lambda *a: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    (ROOT / "_share.html").write_text(SHARE, encoding="utf-8")
    (OUT / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    try:  # Playwright for Node (npm i playwright), run on a page served from this folder
        subprocess.run(["node", "-e", NODE, base, str(OUT), FAVICON], check=True)
    finally:
        (ROOT / "_share.html").unlink(missing_ok=True)
        server.shutdown()
    for name in ("og-image.png", "icon-512.png", "icon-192.png", "apple-touch-icon.png"):
        Image.open(OUT / name).convert("RGB").save(OUT / name, optimize=True)
    fav = OUT / "_fav64.png"
    Image.open(fav).save(OUT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    fav.unlink()
    for f in ("og-image.png", "icon-512.png", "icon-192.png", "apple-touch-icon.png", "favicon.ico", "favicon.svg"):
        print(f, (OUT / f).stat().st_size, "bytes")


if __name__ == "__main__":
    main()
