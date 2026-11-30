// CompAirsoft price alerts: a Cloudflare Worker on www.compairsoft.eu/api/alerts*.
//
//   POST /api/alerts               {email, product, kind: "price"|"stock", target, lang, consent: true}
//                                  -> stores an unconfirmed alert and e-mails a confirmation link
//   GET  /api/alerts/confirm?t=…   -> the alert starts
//   GET  /api/alerts/stop?t=…      -> the alert is deleted
//   cron (hourly)                  -> confirmed alerts whose price was reached (or that are back in stock)
//                                     get one e-mail and are deleted; unconfirmed ones go after 7 days
//
// Prices come from the site's own data/q/<xx>.json (cheapest in-stock price, short name), so nothing a
// visitor types ever appears in an e-mail. E-mails are sent with Resend.
//
// Bindings: D1 database DB (schema: alerts/schema.sql). Secret RESEND_KEY: a Resend API key for the
// verified domain compairsoft.eu. Set it in the Cloudflare dashboard (Workers & Pages >
// compairsoft-alerts > Settings > Variables and Secrets), never in this file.

export const SITE = "https://www.compairsoft.eu";
const FROM = "CompAirsoft <alerty@compairsoft.eu>";   // send-only name; replies go to REPLY_TO
const REPLY_TO = "contact@compairsoft.eu";
const LANGS = ["cs", "sk", "en", "de"];
const PER_RUN_SHARDS = 20;   // the free plan allows 50 subrequests per run: price files + e-mails
const PER_RUN_MAILS = 25;
const MAX_PENDING_PER_DAY = 60;  // confirmation e-mails a day, all visitors together (Resend's free plan: 100)
const EMAIL_RX = /^[^\s@<>"',;]{1,64}@[^\s@<>"',;]{1,190}\.[a-z]{2,24}$/i;

const T = {
  cs: {
    confirmSubject: "Potvrďte hlídání: {name}",
    confirmPrice: "Pošleme vám e-mail, až bude <b>{name}</b> někde skladem za <b>{target}</b> nebo méně.",
    confirmStock: "Pošleme vám e-mail, až bude <b>{name}</b> zase někde skladem.",
    confirmBtn: "Potvrdit hlídání", confirmNote: "Pokud jste o hlídání nežádali, tento e-mail ignorujte. Bez potvrzení vám nic dalšího nepošleme.",
    priceSubject: "Cena klesla: {name} za {price}", stockSubject: "Zase skladem: {name}",
    priceText: "<b>{name}</b> je teď skladem od <b>{price}</b> (hlídali jste {target}).", stockText: "<b>{name}</b> je zase skladem, od <b>{price}</b>.",
    offersBtn: "Zobrazit nabídky", doneNote: "Hlídání bylo jednorázové a tímto končí. Ceny jsou z obchodů a mohou se rychle změnit.",
    stop: "Zrušit hlídání", confirmed: "Hlídání je zapnuté. Jakmile cena klesne, pošleme vám e-mail.", stopped: "Hlídání je zrušené.",
    invalid: "Odkaz je neplatný nebo už vypršel.", closeOr: "Toto okno můžete zavřít, nebo se {link}.", toProduct: "vrátit k produktu", toHome: "vrátit na úvodní stránku",
  },
  sk: {
    confirmSubject: "Potvrďte stráženie: {name}",
    confirmPrice: "Pošleme vám e-mail, keď bude <b>{name}</b> niekde skladom za <b>{target}</b> alebo menej.",
    confirmStock: "Pošleme vám e-mail, keď bude <b>{name}</b> opäť niekde skladom.",
    confirmBtn: "Potvrdiť stráženie", confirmNote: "Ak ste o stráženie nežiadali, tento e-mail ignorujte. Bez potvrdenia vám nič ďalšie nepošleme.",
    priceSubject: "Cena klesla: {name} za {price}", stockSubject: "Opäť skladom: {name}",
    priceText: "<b>{name}</b> je teraz skladom od <b>{price}</b> (strážili ste {target}).", stockText: "<b>{name}</b> je opäť skladom, od <b>{price}</b>.",
    offersBtn: "Zobraziť ponuky", doneNote: "Stráženie bolo jednorazové a týmto končí. Ceny sú z obchodov a môžu sa rýchlo zmeniť.",
    stop: "Zrušiť stráženie", confirmed: "Stráženie je zapnuté. Hneď ako cena klesne, pošleme vám e-mail.", stopped: "Stráženie je zrušené.",
    invalid: "Odkaz je neplatný alebo už vypršal.", closeOr: "Toto okno môžete zavrieť, alebo sa {link}.", toProduct: "vrátiť k produktu", toHome: "vrátiť na úvodnú stránku",
  },
  en: {
    confirmSubject: "Confirm your alert: {name}",
    confirmPrice: "We'll e-mail you when <b>{name}</b> is in stock somewhere for <b>{target}</b> or less.",
    confirmStock: "We'll e-mail you when <b>{name}</b> is back in stock somewhere.",
    confirmBtn: "Confirm alert", confirmNote: "If you didn't ask for this, ignore this e-mail. Without confirmation we won't send anything else.",
    priceSubject: "Price drop: {name} for {price}", stockSubject: "Back in stock: {name}",
    priceText: "<b>{name}</b> is now in stock from <b>{price}</b> (you watched for {target}).", stockText: "<b>{name}</b> is back in stock, from <b>{price}</b>.",
    offersBtn: "See the offers", doneNote: "This was a one-time alert and it has now ended. Prices come from the shops and can change quickly.",
    stop: "Cancel alert", confirmed: "Your alert is on. We'll e-mail you as soon as the price drops.", stopped: "Your alert is cancelled.",
    invalid: "This link is not valid or has expired.", closeOr: "You can close this window or {link}.", toProduct: "go back to the product", toHome: "go to the homepage",
  },
  de: {
    confirmSubject: "Preisalarm bestätigen: {name}",
    confirmPrice: "Wir schreiben dir, sobald <b>{name}</b> irgendwo für <b>{target}</b> oder weniger auf Lager ist.",
    confirmStock: "Wir schreiben dir, sobald <b>{name}</b> wieder irgendwo auf Lager ist.",
    confirmBtn: "Alarm bestätigen", confirmNote: "Wenn du das nicht angefordert hast, ignoriere diese E-Mail. Ohne Bestätigung schicken wir nichts weiter.",
    priceSubject: "Preis gesunken: {name} für {price}", stockSubject: "Wieder auf Lager: {name}",
    priceText: "<b>{name}</b> ist jetzt ab <b>{price}</b> auf Lager (dein Wunschpreis: {target}).", stockText: "<b>{name}</b> ist wieder auf Lager, ab <b>{price}</b>.",
    offersBtn: "Angebote ansehen", doneNote: "Der Alarm war einmalig und endet hiermit. Die Preise stammen von den Shops und können sich schnell ändern.",
    stop: "Alarm löschen", confirmed: "Dein Alarm ist aktiv. Sobald der Preis sinkt, schreiben wir dir.", stopped: "Dein Alarm ist gelöscht.",
    invalid: "Dieser Link ist ungültig oder abgelaufen.", closeOr: "Du kannst dieses Fenster schließen oder {link}.", toProduct: "zurück zum Produkt gehen", toHome: "zur Startseite gehen",
  },
};

export const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
export const czk = (v) => `${Math.round(v).toString().replace(/\B(?=(\d{3})+(?!\d))/g, " ")} Kč`;
const fill = (s, vars) => s.replace(/\{(\w+)\}/g, (_, k) => vars[k] ?? "");
const plain = (html) => html.replace(/<[^>]+>/g, "").replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'");
const json = (data, status = 200) => new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" } });
const hex = (bytes) => [...new Uint8Array(bytes)].map((b) => b.toString(16).padStart(2, "0")).join("");
const newToken = () => hex(crypto.getRandomValues(new Uint8Array(24)));

async function ipHash(ip, day) {
  return hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${ip}|${day}|compairsoft`))).slice(0, 24);
}

// the site's own price file for a product's shard: {id: [cheapest in-stock price | null, name]}
export async function priceFile(shard) {
  const r = await fetch(`${SITE}/data/q/${shard}.json`, { cf: { cacheTtl: 300 } });
  return r.ok ? r.json() : {};
}

function mailHtml(lang, intro, button, href, note, stopHref) {
  const t = T[lang];
  return `<!doctype html><html lang="${lang}"><body style="margin:0;background:#e9e4d4;font-family:Arial,Helvetica,sans-serif;color:#17190f">
<div style="max-width:560px;margin:0 auto;padding:24px 16px">
<div style="background:#424829;color:#f4f1e6;padding:14px 18px;font:bold 20px Arial,sans-serif;letter-spacing:.04em">COMP<span style="color:#ff9a4d">AIRSOFT</span></div>
<div style="background:#f4f1e6;border:1.5px solid #17190f;border-top:0;padding:20px 18px;font-size:15px;line-height:1.5">
<p style="margin:0 0 16px">${intro}</p>
<p style="margin:0 0 18px"><a href="${esc(href)}" style="display:inline-block;background:#e8641b;color:#17190f;border:2px solid #17190f;padding:10px 18px;font-weight:bold;text-decoration:none;text-transform:uppercase;letter-spacing:.06em">${esc(button)}</a></p>
<p style="margin:0;color:#55574a;font-size:13px">${esc(note)}</p>
${stopHref ? `<p style="margin:12px 0 0;font-size:13px"><a href="${esc(stopHref)}" style="color:#46561c">${esc(t.stop)}</a></p>` : ""}
</div></div></body></html>`;
}

export async function sendMail(env, to, subject, html, stopHref) {
  if (!env.RESEND_KEY) return false;
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${env.RESEND_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({ from: FROM, reply_to: REPLY_TO, to: [to], subject, html, text: plain(html.replace(/<\/p>/g, "\n\n")).replace(/\n{3,}/g, "\n\n").trim(),
      headers: stopHref ? { "List-Unsubscribe": `<${stopHref}>`, "List-Unsubscribe-Post": "List-Unsubscribe=One-Click" } : {} }),
  });
  return r.ok;
}

export async function createAlert(req, env, now = Date.now()) {
  const origin = req.headers.get("Origin");
  if (origin && origin !== SITE) return json({ ok: false, error: "origin" }, 403);
  const raw = await req.text();
  if (raw.length > 2000) return json({ ok: false, error: "size" }, 413);
  let b;
  try { b = JSON.parse(raw); } catch { return json({ ok: false, error: "json" }, 400); }
  const email = String(b.email || "").trim().toLowerCase();
  const product = String(b.product || "");
  const kind = b.kind === "stock" ? "stock" : "price";
  const lang = LANGS.includes(b.lang) ? b.lang : "cs";
  const target = kind === "price" ? Number(b.target) : null;
  if (b.consent !== true) return json({ ok: false, error: "consent" }, 400);
  if (!EMAIL_RX.test(email)) return json({ ok: false, error: "email" }, 400);
  if (!/^[0-9a-f]{12}$/.test(product)) return json({ ok: false, error: "product" }, 400);
  if (kind === "price" && !(target >= 1 && target <= 10_000_000)) return json({ ok: false, error: "target" }, 400);
  const info = (await priceFile(product.slice(0, 2)))[product];
  if (!info) return json({ ok: false, error: "product" }, 404);

  const day = new Date(now).toISOString().slice(0, 10), since = new Date(now - 3600e3).toISOString();
  const ip = await ipHash(req.headers.get("CF-Connecting-IP") || "?", day);
  const db = env.DB;
  const perIp = await db.prepare("SELECT COUNT(*) AS n FROM alerts WHERE ip = ? AND created > ?").bind(ip, since).first();
  if (perIp.n >= 10) return json({ ok: false, error: "rate" }, 429);
  const mine = await db.prepare("SELECT COUNT(*) AS n, SUM(confirmed = 0 AND created > ?) AS pending FROM alerts WHERE email = ?")
    .bind(new Date(now - 86400e3).toISOString(), email).first();
  if (mine.n >= 30 || (mine.pending || 0) >= 5) return json({ ok: false, error: "rate" }, 429);

  const existing = await db.prepare("SELECT id, confirmed, token, created FROM alerts WHERE email = ? AND product = ? AND kind = ?").bind(email, product, kind).first();
  const created = new Date(now).toISOString(), dayAgo = new Date(now - 86400e3).toISOString();
  if (existing && existing.confirmed) {
    await db.prepare("UPDATE alerts SET target = ?, lang = ? WHERE id = ?").bind(target, lang, existing.id).run();
    return json({ ok: true, confirmed: true });
  }
  // The same unconfirmed alert asked for again: its confirmation e-mail goes out at most once a day
  // ("created" is when it was last sent), so the form can't be used to flood someone's inbox.
  if (existing && existing.created > dayAgo) {
    await db.prepare("UPDATE alerts SET target = ?, lang = ? WHERE id = ?").bind(target, lang, existing.id).run();
    return json({ ok: true, confirm: true });
  }
  // All confirmation e-mails together stay well inside the mail service's daily allowance.
  const today = await db.prepare("SELECT COUNT(*) AS n FROM alerts WHERE confirmed = 0 AND created > ?").bind(dayAgo).first();
  if (today.n >= MAX_PENDING_PER_DAY) return json({ ok: false, error: "rate" }, 429);
  const token = newToken();
  if (existing) await db.prepare("UPDATE alerts SET target = ?, lang = ?, token = ?, created = ?, ip = ? WHERE id = ?").bind(target, lang, token, created, ip, existing.id).run();
  else await db.prepare("INSERT INTO alerts (email, product, kind, target, lang, token, confirmed, created, ip) VALUES (?, ?, ?, ?, ?, ?, 0, ?, ?)")
    .bind(email, product, kind, target, lang, token, created, ip).run();

  const t = T[lang], name = esc(info[1]);
  const intro = kind === "price" ? fill(t.confirmPrice, { name, target: czk(target) }) : fill(t.confirmStock, { name });
  const stopHref = `${SITE}/api/alerts/stop?t=${token}`;
  const sent = await sendMail(env, email, fill(t.confirmSubject, { name: info[1] }),
    mailHtml(lang, intro, t.confirmBtn, `${SITE}/api/alerts/confirm?t=${token}`, t.confirmNote, stopHref), stopHref);
  return sent ? json({ ok: true, confirm: true }) : json({ ok: false, error: "mail" }, 502);
}

function page(lang, text, product) {
  const t = T[lang] || T.cs;
  return new Response(`<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>CompAirsoft</title></head>
<body style="margin:0;background:#e9e4d4;font-family:Arial,Helvetica,sans-serif;color:#17190f"><div style="max-width:560px;margin:40px auto;padding:0 16px">
<div style="background:#424829;color:#f4f1e6;padding:14px 18px;font:bold 20px Arial,sans-serif;letter-spacing:.04em">COMP<span style="color:#ff9a4d">AIRSOFT</span></div>
<div style="background:#f4f1e6;border:1.5px solid #17190f;border-top:0;padding:20px 18px;font-size:16px"><p style="margin:0 0 14px">${esc(text)}</p>
<p style="margin:0">${fill(esc(t.closeOr), { link: `<a href="${esc(product ? `${SITE}/product/${product}` : SITE)}" style="color:#46561c;font-weight:bold">${esc(product ? t.toProduct : t.toHome)}</a>` })}</p></div></div></body></html>`,
    { headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "X-Robots-Tag": "noindex" } });
}

export async function confirmOrStop(url, env, action, method = "GET") {
  const token = url.searchParams.get("t") || "";
  const row = /^[0-9a-f]{48}$/.test(token) ? await env.DB.prepare("SELECT id, product, lang FROM alerts WHERE token = ?").bind(token).first() : null;
  if (!row) return page("cs", T.cs.invalid, null);
  // Opening the cancel link only shows a button: mail scanners that open every link in an e-mail
  // (the confirmation e-mail has both) must not cancel the alert. Mail apps' one-click unsubscribe
  // (List-Unsubscribe-Post) and the button send a POST.
  if (action === "stop" && method !== "POST") return stopPage(row.lang, token);
  if (action === "confirm") await env.DB.prepare("UPDATE alerts SET confirmed = 1 WHERE id = ?").bind(row.id).run();
  else await env.DB.prepare("DELETE FROM alerts WHERE id = ?").bind(row.id).run();
  return page(row.lang, T[row.lang][action === "confirm" ? "confirmed" : "stopped"], row.product);
}

function stopPage(lang, token) {
  const t = T[lang] || T.cs;
  return new Response(`<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>CompAirsoft</title></head>
<body style="margin:0;background:#e9e4d4;font-family:Arial,Helvetica,sans-serif;color:#17190f"><div style="max-width:560px;margin:40px auto;padding:0 16px">
<div style="background:#424829;color:#f4f1e6;padding:14px 18px;font:bold 20px Arial,sans-serif;letter-spacing:.04em">COMP<span style="color:#ff9a4d">AIRSOFT</span></div>
<div style="background:#f4f1e6;border:1.5px solid #17190f;border-top:0;padding:20px 18px;font-size:16px">
<form method="post" action="${SITE}/api/alerts/stop?t=${esc(token)}" style="margin:0"><button type="submit" style="background:#e8641b;color:#17190f;border:2px solid #17190f;padding:10px 18px;font:bold 15px Arial,sans-serif;text-transform:uppercase;letter-spacing:.06em;cursor:pointer">${esc(t.stop)}</button></form>
</div></div></body></html>`, { headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "X-Robots-Tag": "noindex" } });
}

// Hourly: one e-mail per reached alert, then the alert is gone.
export async function checkAlerts(env, now = Date.now()) {
  const db = env.DB;
  await db.prepare("DELETE FROM alerts WHERE confirmed = 0 AND created < ?").bind(new Date(now - 7 * 86400e3).toISOString()).run();
  // the shards checked longest ago first, so every alert gets its turn within the per-run limits
  const rows = (await db.prepare("SELECT id, email, product, kind, target, lang, token FROM alerts WHERE confirmed = 1 ORDER BY COALESCE(checked, '') LIMIT 2000").all()).results;
  const shards = [...new Set(rows.map((r) => r.product.slice(0, 2)))].slice(0, PER_RUN_SHARDS);
  let mails = 0;
  const result = { checked: 0, sent: 0 };
  for (const shard of shards) {
    const prices = await priceFile(shard);
    const mine = rows.filter((r) => r.product.startsWith(shard));
    for (const r of mine) {
      result.checked++;
      const info = prices[r.product];
      const price = info ? info[0] : null;
      const hit = price != null && (r.kind === "stock" || price <= r.target);
      if (hit && mails < PER_RUN_MAILS) {
        mails++;
        const t = T[r.lang] || T.cs, name = esc(info[1]);
        const intro = r.kind === "price" ? fill(t.priceText, { name, price: czk(price), target: czk(r.target) }) : fill(t.stockText, { name, price: czk(price) });
        const subject = fill(r.kind === "price" ? t.priceSubject : t.stockSubject, { name: info[1], price: czk(price) });
        if (await sendMail(env, r.email, subject, mailHtml(r.lang, intro, t.offersBtn, `${SITE}/product/${r.product}`, t.doneNote, null), null)) {
          await db.prepare("DELETE FROM alerts WHERE id = ?").bind(r.id).run();
          result.sent++;
        }
      }
    }
    await db.prepare(`UPDATE alerts SET checked = ? WHERE confirmed = 1 AND product LIKE ?`).bind(new Date(now).toISOString(), `${shard}%`).run();
  }
  return result;
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === "/api/alerts" && req.method === "POST") return createAlert(req, env);
    if (url.pathname === "/api/alerts/confirm" && req.method === "GET") return confirmOrStop(url, env, "confirm");
    if (url.pathname === "/api/alerts/stop" && (req.method === "GET" || req.method === "POST")) return confirmOrStop(url, env, "stop", req.method);
    return json({ ok: false, error: "not found" }, 404);
  },
  async scheduled(event, env, ctx) {
    ctx.waitUntil(checkAlerts(env).then((r) => console.log("[alerts]", JSON.stringify(r))));
  },
};
