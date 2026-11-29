// node alerts/test_worker.mjs — sign-up, confirm, cancel and the hourly check, against an in-memory
// SQLite standing in for D1 and fake site / Resend responses.
import { DatabaseSync } from "node:sqlite";
import { readFileSync } from "node:fs";
import worker, { checkAlerts, SITE } from "./worker.js";

const sqlite = new DatabaseSync(":memory:");
sqlite.exec(readFileSync(new URL("./schema.sql", import.meta.url), "utf8"));
const D1 = {
  prepare(sql) {
    const st = sqlite.prepare(sql);
    let args = [];
    const api = {
      bind: (...a) => { args = a; return api; },
      first: async () => st.get(...args) ?? null,
      all: async () => ({ results: st.all(...args) }),
      run: async () => st.run(...args),
    };
    return api;
  },
};
const env = { DB: D1, RESEND_KEY: "re_test" };
const mails = [];
let prices = { "ab0000000001": [2500, "Glock 17 <Gen5> CO2"], "ab0000000002": [null, "AK-74 out of stock"] };
globalThis.fetch = async (url, init = {}) => {
  if (String(url).startsWith(`${SITE}/data/q/`)) return new Response(JSON.stringify(String(url).endsWith("/ab.json") ? prices : {}));
  if (String(url) === "https://api.resend.com/emails") { mails.push(JSON.parse(init.body)); return new Response("{}", { status: 200 }); }
  throw new Error("unexpected fetch " + url);
};
let ok = true;
const expect = (cond, msg) => { if (!cond) { ok = false; console.error("FAIL", msg); } else console.log("ok  ", msg); };
const post = (body, headers = {}) => worker.fetch(new Request(`${SITE}/api/alerts`, {
  method: "POST", body: JSON.stringify(body), headers: { Origin: SITE, "CF-Connecting-IP": "1.2.3.4", ...headers } }), env);
const get = (path) => worker.fetch(new Request(`${SITE}${path}`), env);

// validation
expect((await post({ email: "a@b.cz", product: "ab0000000001", kind: "price", target: 2000, lang: "cs" })).status === 400, "needs consent");
expect((await post({ email: "nope", product: "ab0000000001", kind: "price", target: 2000, consent: true })).status === 400, "rejects a bad e-mail");
expect((await post({ email: "a@b.cz", product: "zz", kind: "price", target: 2000, consent: true })).status === 400, "rejects a bad product id");
expect((await post({ email: "a@b.cz", product: "ab0000000099", kind: "price", target: 2000, consent: true })).status === 404, "rejects an unknown product");
expect((await post({ email: "a@b.cz", product: "ab0000000001", kind: "price", target: 2000, consent: true }, { Origin: "https://evil.example" })).status === 403, "rejects other sites");

// sign-up sends a confirmation with the site's own product name, escaped
let r = await post({ email: "Jan@Example.CZ", product: "ab0000000001", kind: "price", target: 2000, lang: "cs", consent: true });
expect(r.status === 200 && (await r.json()).confirm, "price alert created");
expect(mails.length === 1 && mails[0].to[0] === "jan@example.cz" && mails[0].html.includes("Glock 17 &lt;Gen5&gt; CO2") && mails[0].html.includes("2 000 Kč"), "confirmation e-mail, name escaped");
expect(mails[0].reply_to === "contact@compairsoft.eu", "replies go to the contact address");
const token = mails[0].html.match(/confirm\?t=([0-9a-f]{48})/)[1];

// unconfirmed: the hourly check sends nothing even when the price is reached
prices["ab0000000001"][0] = 1900;
await checkAlerts(env);
expect(mails.length === 1, "unconfirmed alerts are not checked");

r = await get(`/api/alerts/confirm?t=${token}`);
const page1 = await r.text();
expect(r.status === 200 && page1.includes("Hlídání je zapnuté"), "confirm link works");
expect(page1.includes("Toto okno můžete zavřít, nebo se <a href=\"https://www.compairsoft.eu/product/ab0000000001\"") && page1.includes(">vrátit k produktu</a>."), "close-or-back line links to the product");
expect((await (await get("/api/alerts/confirm?t=" + "0".repeat(48))).text()).includes("neplatný"), "unknown token is refused");

// price above target: nothing; at or below: one e-mail, then the alert is gone
prices["ab0000000001"][0] = 2100;
await checkAlerts(env);
expect(mails.length === 1, "no e-mail above the target");
prices["ab0000000001"][0] = 1990;
let res = await checkAlerts(env);
expect(res.sent === 1 && mails.length === 2 && mails[1].subject.includes("1 990 Kč"), "e-mail when the target is reached");
expect(sqlite.prepare("SELECT COUNT(*) AS n FROM alerts").get().n === 0, "alert deleted after sending");

// back in stock
r = await post({ email: "eva@example.cz", product: "ab0000000002", kind: "stock", lang: "en", consent: true });
const t2 = mails.at(-1).html.match(/confirm\?t=([0-9a-f]{48})/)[1];
await get(`/api/alerts/confirm?t=${t2}`);
await checkAlerts(env);
expect(mails.length === 3, "no stock e-mail while out of stock");
prices["ab0000000002"][0] = 3200;
await checkAlerts(env);
expect(mails.length === 4 && mails[3].subject.startsWith("Back in stock"), "stock e-mail in the visitor's language");

// cancel link deletes
r = await post({ email: "petr@example.cz", product: "ab0000000001", kind: "price", target: 500, lang: "cs", consent: true });
const t3 = mails.at(-1).html.match(/stop\?t=([0-9a-f]{48})/)[1];
expect((await (await get(`/api/alerts/stop?t=${t3}`)).text()).includes("zrušené") && sqlite.prepare("SELECT COUNT(*) AS n FROM alerts").get().n === 0, "cancel link deletes the alert");

// rate limit per address: 5 unconfirmed a day
for (let i = 0; i < 5; i++) await post({ email: "spam@example.cz", product: "ab0000000001", kind: i % 2 ? "stock" : "price", target: 100 + i, consent: true, lang: "cs" }, { "CF-Connecting-IP": `9.9.9.${i}` });
const before = mails.length;
for (let i = 0; i < 3; i++) await post({ email: "victim@example.cz", product: "ab0000000001", kind: "price", target: 100, consent: true }, { "CF-Connecting-IP": "5.5.5.5" });
expect(mails.length - before <= 3, "one address can't be flooded with confirmations");

console.log(ok ? "all alert checks passed" : "SOME CHECKS FAILED");
process.exit(ok ? 0 : 1);
