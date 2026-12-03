// Product pages (/product/<id>) as search engines first see them. The site's product page is one shell
// that the app fills in the browser, so without this every one of ~90 000 product addresses would arrive
// as the same empty "CompAirsoft" page. Here, at Cloudflare, the shell gets the product's own title,
// description, canonical address and structured data, plus a plain HTML summary (name, prices per shop,
// similar products) that the app replaces as soon as it runs. Unknown products answer 404 + noindex.
//
// Deployed as the site's _worker.js; _routes.json sends only /product/* here, everything else stays static.
// export.py fills in NAMES (Czech category and group names), GROUP_OF, SITE and HEADERS (the page headers
// _headers gives static pages: they may not be applied to what a worker sends).
const NAMES = /*NAMES*/{};
const GROUP_OF = /*GROUP_OF*/{};
const SITE = /*SITE*/"https://www.compairsoft.eu";
const HEADERS = /*HEADERS*/{};

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const kc = (n) => Math.round(+n || 0).toString().replace(/\B(?=(\d{3})+(?!\d))/g, " ") + " Kč";
const shops = (n) => (n === 1 ? "obchod" : n >= 2 && n <= 4 ? "obchody" : "obchodů");
const safeHref = (u) => (/^https:\/\//.test(u || "") ? u : null);

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    // The shell, always fetched whole (no conditional headers: its ETag doesn't describe what we send).
    const shell = await env.ASSETS.fetch(new Request(new URL("/product", url)));
    const id = (url.pathname.match(/^\/product\/([0-9a-f]{12})\/?$/) || [])[1];
    let d = null;
    if (id) {
      try {
        const r = await env.ASSETS.fetch(new Request(new URL(`/data/p/${id.slice(0, 3)}.json`, url)));
        if (r.ok) d = (await r.json())[id] || null;
      } catch (e) { d = null; }
    }
    const headers = new Headers(shell.headers);
    headers.delete("etag"); headers.delete("content-length");
    for (const [k, v] of Object.entries(HEADERS)) headers.set(k, v);
    headers.delete("access-control-allow-origin");
    const out = new Response(shell.body, { status: d ? 200 : 404, headers });
    if (!d) {
      return new HTMLRewriter()
        .on("head", { element(e) { e.append('<meta name="robots" content="noindex">', { html: true }); } })
        .transform(out);
    }

    const p = d.p, site = SITE;
    const page = `${site}/product/${id}`;
    const live = (d.o || []).filter((o) => o.a);
    const n = live.length || (d.o || []).length;
    const title = `${p.t} – Porovnání cen | CompAirsoft`;
    const desc = n > 1
      ? `${p.t}: porovnání cen – ${n} ${shops(n)}, od ${kc(p.p)}. Historie cen, dostupnost a nejlevnější nabídka na jednom místě.`
      : `${p.t}: porovnání cen, od ${kc(p.p)}. Historie cen, dostupnost a nejlevnější nabídka na jednom místě.`;
    const g = GROUP_OF[p.c] || "misc";
    const crumbs = [["CompAirsoft", "/"], [NAMES[g] || g, `/?cat=${g}`], ...(p.c && p.c !== g && NAMES[p.c] ? [[NAMES[p.c], `/?cat=${p.c}`]] : [])];
    const img = safeHref(p.orig) || safeHref(p.i);
    const ld = {
      "@context": "https://schema.org",
      "@graph": [{
        "@type": "Product", name: p.t, url: page, ...(img ? { image: [img] } : {}),
        ...(p.b ? { brand: { "@type": "Brand", name: p.b } } : {}), ...(p.e ? { gtin: String(p.e) } : {}),
        category: NAMES[p.c] || NAMES[g] || "",
        offers: {
          "@type": "AggregateOffer", priceCurrency: "CZK", lowPrice: p.p, highPrice: Math.max(p.x || p.p, p.p),
          offerCount: n || 1, availability: p.k ? "https://schema.org/InStock" : "https://schema.org/OutOfStock",
        },
      }, {
        "@type": "BreadcrumbList",
        itemListElement: crumbs.map(([name, path], i) => ({ "@type": "ListItem", position: i + 1, name, item: site + path })),
      }],
    };
    const rows = [...(live.length ? live : d.o || [])].sort((a, b) => a.v - b.v).map((o) =>
      `<tr><td>${esc(o.s)}</td><td>${safeHref(o.u) ? `<a href="${esc(o.u)}" rel="nofollow noopener">${esc(o.t)}</a>` : esc(o.t)}</td>` +
      `<td>${kc(o.v)}</td><td>${o.k ? "skladem" : "není skladem"}</td></tr>`).join("");
    const sim = (d.sim || []).filter((q) => /^[0-9a-f]{12}$/.test(q.id || ""))
      .map((q) => `<li><a href="/product/${q.id}">${esc(q.t)}</a> – od ${kc(q.p)}</li>`).join("");
    const summary =
      `<div class="ssr"><nav class="crumbs">${crumbs.map(([name, path]) => `<a href="${esc(path)}">${esc(name)}</a>`).join(" › ")}</nav>` +
      `<h1>${esc(p.t)}</h1><p>${n > 1 ? `Cena v ${n} obchodech od ${kc(p.p)}.` : `Cena od ${kc(p.p)}.`}` +
      `${p.b ? ` Značka: ${esc(p.b)}.` : ""}</p>` +
      (rows ? `<table><thead><tr><th>Obchod</th><th>Nabídka</th><th>Cena</th><th>Dostupnost</th></tr></thead><tbody>${rows}</tbody></table>` : "") +
      (sim ? `<h2>Podobné produkty</h2><ul>${sim}</ul>` : "") + "</div>";

    // "</" can't end the JSON-LD script early.
    const ldText = JSON.stringify(ld).replace(/</g, "\\u003c");
    return new HTMLRewriter()
      .on("title", { element(e) { e.setInnerContent(title); } })
      .on('meta[name="description"]', { element(e) { e.setAttribute("content", desc); } })
      .on('meta[property="og:description"]', { element(e) { e.setAttribute("content", desc); } })
      .on('meta[property="og:title"]', { element(e) { e.setAttribute("content", p.t); } })
      .on("head", { element(e) {
        e.append(`<link rel="canonical" href="${esc(page)}"><meta property="og:url" content="${esc(page)}">` +
          `<script type="application/ld+json" id="ld-page">${ldText}</script>`, { html: true });
      } })
      .on("#app", { element(e) { e.append(summary, { html: true }); } })
      .transform(out);
  },
};
