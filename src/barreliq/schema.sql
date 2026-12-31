PRAGMA foreign_keys = ON;

CREATE TABLE counterparties (
    counterparty TEXT PRIMARY KEY,
    kind         TEXT NOT NULL CHECK (kind IN ('PRODUCER','REFINER','TRADER','BANK','CLEARER'))
);

CREATE TABLE contracts (
    commodity TEXT PRIMARY KEY,
    exchange  TEXT NOT NULL,
    lot_size  REAL NOT NULL,
    unit      TEXT NOT NULL CHECK (unit IN ('BBL','GAL'))
);

-- One row per VERSION of a trade. An amendment adds a row; it never changes an old one.
CREATE TABLE trades (
    trade_id       TEXT    NOT NULL,
    version        INTEGER NOT NULL CHECK (version >= 1),
    source_ref     TEXT    NOT NULL,               -- reference from the broker/exchange, used to catch duplicates
    book           TEXT    NOT NULL,
    counterparty   TEXT    NOT NULL REFERENCES counterparties,
    deal_type      TEXT    NOT NULL CHECK (deal_type IN ('PHYSICAL','FUTURE','SWAP')),
    side           TEXT    NOT NULL CHECK (side IN ('BUY','SELL')),  -- swap BUY = pay fixed, receive floating
    commodity      TEXT    NOT NULL REFERENCES contracts,
    location       TEXT    NOT NULL,
    quantity       REAL    NOT NULL CHECK (quantity > 0),            -- always positive; side carries the sign
    unit           TEXT    NOT NULL CHECK (unit IN ('BBL','GAL','LOT')),
    trade_date     TEXT    NOT NULL,
    delivery_month TEXT    NOT NULL,               -- YYYY-MM
    price_type     TEXT    NOT NULL CHECK (price_type IN ('FIXED','INDEX')),
    fixed_price    REAL,                           -- USD per price_unit, FIXED deals
    differential   REAL,                           -- USD per price_unit over the benchmark, INDEX deals
    price_unit     TEXT    NOT NULL CHECK (price_unit IN ('BBL','GAL')),
    pricing_start  TEXT,                           -- averaging window for INDEX deals and swaps
    pricing_end    TEXT,
    tolerance_pct  REAL    NOT NULL DEFAULT 0 CHECK (tolerance_pct BETWEEN 0 AND 10),
    PRIMARY KEY (trade_id, version),
    UNIQUE (source_ref, version),
    CHECK ((price_type = 'FIXED' AND fixed_price IS NOT NULL AND differential IS NULL)
        OR (price_type = 'INDEX' AND fixed_price IS NULL AND differential IS NOT NULL)),
    CHECK ((unit = 'LOT') = (deal_type = 'FUTURE')),
    CHECK (deal_type = 'PHYSICAL' OR price_type = 'FIXED'),
    CHECK ((pricing_start IS NOT NULL AND pricing_end >= pricing_start)
           = (deal_type = 'SWAP' OR price_type = 'INDEX'))
);

-- Append-only history. A trade's status is whatever its latest event says.
CREATE TABLE trade_events (
    event_id    INTEGER PRIMARY KEY,
    trade_id    TEXT    NOT NULL,
    version     INTEGER NOT NULL,
    event_time  TEXT    NOT NULL,
    action      TEXT    NOT NULL,
    prior_status TEXT,
    new_status  TEXT    NOT NULL,
    user        TEXT    NOT NULL,
    reason      TEXT,
    FOREIGN KEY (trade_id, version) REFERENCES trades
);

CREATE TRIGGER trades_no_update BEFORE UPDATE ON trades
BEGIN SELECT RAISE(ABORT, 'trades are immutable: amend instead'); END;
CREATE TRIGGER trades_no_delete BEFORE DELETE ON trades
BEGIN SELECT RAISE(ABORT, 'trades are immutable: cancel instead'); END;
CREATE TRIGGER events_no_update BEFORE UPDATE ON trade_events
BEGIN SELECT RAISE(ABORT, 'the event log is append-only'); END;
CREATE TRIGGER events_no_delete BEFORE DELETE ON trade_events
BEGIN SELECT RAISE(ABORT, 'the event log is append-only'); END;

-- Every curve point the system used, with its unit, source and quality flag.
CREATE TABLE market_prices (
    as_of     TEXT NOT NULL,
    commodity TEXT NOT NULL REFERENCES contracts,
    month     TEXT NOT NULL,
    price     REAL NOT NULL,
    unit      TEXT NOT NULL CHECK (unit IN ('BBL','GAL')),
    quality   TEXT NOT NULL CHECK (quality IN ('EXCHANGE','STALE','DERIVED','EXTRAPOLATED')),
    source    TEXT NOT NULL,
    PRIMARY KEY (as_of, commodity, month)
);

-- Official end-of-day marks: which trade version, which day, which model version.
CREATE TABLE daily_marks (
    trade_id      TEXT    NOT NULL,
    version       INTEGER NOT NULL,
    as_of         TEXT    NOT NULL,
    forward       REAL,                            -- average futures price used, exchange unit
    basis_usd_bbl REAL    NOT NULL,
    discount_factor REAL  NOT NULL,
    value_usd     REAL    NOT NULL,
    quality       TEXT    NOT NULL,
    model_version TEXT    NOT NULL,
    PRIMARY KEY (trade_id, as_of, model_version),
    FOREIGN KEY (trade_id, version) REFERENCES trades
);
CREATE TRIGGER marks_no_update BEFORE UPDATE ON daily_marks
BEGIN SELECT RAISE(ABORT, 'official marks are immutable: publish a new model version'); END;
CREATE TRIGGER marks_no_delete BEFORE DELETE ON daily_marks
BEGIN SELECT RAISE(ABORT, 'official marks are immutable: publish a new model version'); END;

-- The blotter: latest version of each trade with its current status and signed barrels.
CREATE VIEW blotter AS
SELECT t.*,
       e.new_status AS status,
       CASE t.side WHEN 'BUY' THEN 1 ELSE -1 END
         * t.quantity
         * CASE t.unit WHEN 'LOT' THEN c.lot_size ELSE 1 END
         / CASE WHEN t.unit = 'GAL' OR (t.unit = 'LOT' AND c.unit = 'GAL') THEN 42.0 ELSE 1 END
         AS signed_bbl
FROM trades t
JOIN contracts c USING (commodity)
JOIN trade_events e ON e.event_id = (SELECT MAX(event_id) FROM trade_events WHERE trade_id = t.trade_id)
WHERE t.version = (SELECT MAX(version) FROM trades WHERE trade_id = t.trade_id);

-- Open position. physical_bbl = barrels to receive (+) or deliver (-).
-- flat_price_bbl = barrels whose value moves one-for-one with the outright price.
-- An INDEX deal that has not started pricing has physical barrels but no flat-price exposure.
CREATE VIEW positions AS
SELECT book, commodity, location, delivery_month,
       SUM(CASE WHEN deal_type = 'PHYSICAL' THEN signed_bbl ELSE 0 END) AS physical_bbl,
       SUM(CASE WHEN deal_type = 'PHYSICAL' AND price_type = 'FIXED' THEN signed_bbl ELSE 0 END) AS physical_fixed_bbl,
       SUM(CASE WHEN deal_type <> 'PHYSICAL' THEN signed_bbl ELSE 0 END) AS paper_bbl,
       SUM(CASE WHEN price_type = 'FIXED' THEN signed_bbl ELSE 0 END) AS flat_price_bbl
FROM blotter
WHERE status IN ('CAPTURED','CONFIRMED','SCHEDULED')
GROUP BY book, commodity, location, delivery_month;

-- Delivery plans and results. A new date is a new PLAN row, so every delay stays visible.
CREATE TABLE deliveries (
    delivery_id INTEGER PRIMARY KEY,
    trade_id    TEXT NOT NULL,
    version     INTEGER NOT NULL,
    kind        TEXT NOT NULL CHECK (kind IN ('PLAN','ACTUAL')),
    recorded_on TEXT NOT NULL,
    delivery_date TEXT NOT NULL,
    loaded_bbl  REAL CHECK (loaded_bbl > 0),       -- bill of lading or meter ticket
    outturn_bbl REAL CHECK (outturn_bbl > 0),      -- measured on receipt
    pay_bbl     REAL CHECK (pay_bbl > 0),          -- what the contract says is paid for
    user        TEXT NOT NULL,
    note        TEXT,
    FOREIGN KEY (trade_id, version) REFERENCES trades,
    CHECK ((kind = 'ACTUAL') = (loaded_bbl IS NOT NULL AND outturn_bbl IS NOT NULL AND pay_bbl IS NOT NULL))
);
CREATE UNIQUE INDEX one_actual_delivery ON deliveries (trade_id) WHERE kind = 'ACTUAL';

-- Every bill sent or received. A wrong one stays here as DISPUTED and a new one replaces it.
-- Money is signed from our side: positive = they pay us.
CREATE TABLE invoices (
    invoice_id   TEXT PRIMARY KEY,
    trade_id     TEXT NOT NULL,
    version      INTEGER NOT NULL,
    kind         TEXT NOT NULL CHECK (kind IN ('PROVISIONAL','FINAL','SWAP')),
    issued_on    TEXT NOT NULL,
    due_on       TEXT NOT NULL,
    quantity     REAL NOT NULL,
    unit         TEXT NOT NULL,
    price        REAL NOT NULL,
    gross_usd    REAL NOT NULL,
    already_paid_usd REAL NOT NULL,
    amount_usd   REAL NOT NULL,                    -- gross less already paid
    status       TEXT NOT NULL CHECK (status IN ('MATCHED','DISPUTED')),
    note         TEXT,
    replaces     TEXT REFERENCES invoices,
    user         TEXT NOT NULL,
    FOREIGN KEY (trade_id, version) REFERENCES trades
);

-- Money that moved through the bank. A WRITE_OFF moves no cash but closes a small difference.
CREATE TABLE cash_ledger (
    entry_id   INTEGER PRIMARY KEY,
    paid_on    TEXT NOT NULL,
    trade_id   TEXT NOT NULL,
    kind       TEXT NOT NULL CHECK (kind IN ('VARIATION_MARGIN','INVOICE','WRITE_OFF')),
    invoice_id TEXT REFERENCES invoices,
    cash_usd   REAL NOT NULL,
    clears_usd REAL NOT NULL,                      -- how much of what was owed this entry closes
    bank_ref   TEXT NOT NULL UNIQUE,               -- stops the same payment being booked twice
    user       TEXT NOT NULL,
    note       TEXT,
    CHECK ((kind = 'VARIATION_MARGIN') = (invoice_id IS NULL)),
    CHECK (CASE kind WHEN 'WRITE_OFF' THEN cash_usd = 0 ELSE cash_usd = clears_usd END)
);
CREATE TRIGGER deliveries_no_update BEFORE UPDATE ON deliveries
BEGIN SELECT RAISE(ABORT, 'deliveries are append-only: add a new row'); END;
CREATE TRIGGER deliveries_no_delete BEFORE DELETE ON deliveries
BEGIN SELECT RAISE(ABORT, 'deliveries are append-only'); END;
CREATE TRIGGER invoices_no_update BEFORE UPDATE ON invoices
BEGIN SELECT RAISE(ABORT, 'invoices are append-only: issue a replacement'); END;
CREATE TRIGGER invoices_no_delete BEFORE DELETE ON invoices
BEGIN SELECT RAISE(ABORT, 'invoices are append-only'); END;
CREATE TRIGGER cash_no_update BEFORE UPDATE ON cash_ledger
BEGIN SELECT RAISE(ABORT, 'the cash ledger is append-only: post a new entry'); END;
CREATE TRIGGER cash_no_delete BEFORE DELETE ON cash_ledger
BEGIN SELECT RAISE(ABORT, 'the cash ledger is append-only'); END;
