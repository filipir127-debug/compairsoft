-- D1 database "compairsoft-alerts" (binding DB). One row per alert; a row is deleted once its e-mail
-- is sent, when the visitor cancels it, or 7 days after sign-up if never confirmed.
CREATE TABLE IF NOT EXISTS alerts (
    id        INTEGER PRIMARY KEY,
    email     TEXT NOT NULL,
    product   TEXT NOT NULL,           -- product id (12 hex)
    kind      TEXT NOT NULL,           -- "price" (target reached) or "stock" (back in stock)
    target    REAL,                    -- CZK, price alerts only
    lang      TEXT NOT NULL,           -- e-mail language: cs, sk, en, de
    token     TEXT NOT NULL UNIQUE,    -- in the confirm / cancel links
    confirmed INTEGER NOT NULL DEFAULT 0,
    created   TEXT NOT NULL,
    ip        TEXT,                    -- salted daily hash of the sign-up IP, for rate limiting only
    checked   TEXT                     -- last time the hourly check looked at it
);
CREATE INDEX IF NOT EXISTS alerts_email ON alerts(email);
CREATE INDEX IF NOT EXISTS alerts_due ON alerts(confirmed, checked);
CREATE INDEX IF NOT EXISTS alerts_ip ON alerts(ip, created);
