"""Trade capture on SQLite: capture, amend, and move a trade through its lifecycle."""
import sqlite3
from datetime import date
from pathlib import Path

import pandas as pd

from .contracts import CONTRACTS, expiry
from .lifecycle import LifecycleError, next_status

SCHEMA = Path(__file__).with_name("schema.sql")
FIELDS = ["source_ref", "book", "counterparty", "deal_type", "side", "commodity", "location", "quantity", "unit",
          "trade_date", "delivery_month", "price_type", "fixed_price", "differential", "price_unit",
          "pricing_start", "pricing_end", "tolerance_pct"]


class TradeStore:
    def __init__(self, path: str = ":memory:"):
        self.db = sqlite3.connect(path, check_same_thread=False)      # the dashboard reads from several threads
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA.read_text())
        with self.db:
            self.db.executemany("INSERT INTO contracts VALUES (?,?,?,?)",
                                [(c.commodity, c.exchange, c.lot_size, c.unit) for c in CONTRACTS.values()])

    def add_counterparty(self, name: str, kind: str) -> None:
        with self.db:
            self.db.execute("INSERT INTO counterparties VALUES (?,?)", (name, kind))

    def get(self, trade_id: str) -> sqlite3.Row:
        row = self.db.execute("SELECT * FROM blotter WHERE trade_id = ?", (trade_id,)).fetchone()
        if row is None:
            raise KeyError(trade_id)
        return row

    @staticmethod
    def _validate(t: dict) -> None:
        unknown = set(t) - set(FIELDS)
        if unknown:
            raise ValueError(f"unknown fields: {sorted(unknown)}")
        traded = date.fromisoformat(t["trade_date"])
        if t["price_unit"] != CONTRACTS[t["commodity"]].unit:
            raise ValueError(f"{t['commodity']} is quoted per {CONTRACTS[t['commodity']].unit}, not {t['price_unit']}")
        if t["deal_type"] == "FUTURE":
            if float(t["quantity"]) != int(t["quantity"]):
                raise ValueError("futures trade in whole lots")
            last = expiry(t["commodity"], t["delivery_month"])
            if traded > last:
                raise ValueError(f"{t['commodity']} {t['delivery_month']} expired on {last}")
        elif t["delivery_month"] < t["trade_date"][:7]:
            raise ValueError("delivery month is before the trade date")

    def _insert(self, trade_id: str, version: int, t: dict) -> None:
        values = {f: t.get(f) for f in FIELDS}
        values["tolerance_pct"] = values["tolerance_pct"] or 0
        self.db.execute(f"INSERT INTO trades (trade_id, version, {', '.join(FIELDS)}) "
                        f"VALUES (?, ?, {', '.join('?' * len(FIELDS))})",
                        [trade_id, version, *values.values()])

    def _event(self, trade_id, version, ts, action, prior, new, user, reason) -> None:
        self.db.execute("INSERT INTO trade_events (trade_id, version, event_time, action, prior_status, new_status, "
                        "user, reason) VALUES (?,?,?,?,?,?,?,?)",
                        (trade_id, version, ts, action, prior, new, user, reason))

    def capture(self, trade_id: str, trade: dict, user: str, ts: str) -> None:
        self._validate(trade)
        with self.db:                       # both rows are written, or neither is
            self._insert(trade_id, 1, trade)
            self._event(trade_id, 1, ts, "CAPTURE", None, "CAPTURED", user, None)

    def amend(self, trade_id: str, changes: dict, user: str, ts: str, reason: str) -> None:
        """Add a new version. The trade goes back to CAPTURED, because the new terms need a new confirmation."""
        old = self.get(trade_id)
        new_status = next_status(old["deal_type"], old["status"], "AMEND")
        frozen = {"source_ref", "deal_type", "counterparty"} & set(changes)
        if frozen:                          # a different counterparty is a different legal contract
            raise ValueError(f"cancel and rebook to change {sorted(frozen)}")
        new = {f: old[f] for f in FIELDS} | changes
        self._validate(new)
        with self.db:
            self._insert(trade_id, old["version"] + 1, new)
            self._event(trade_id, old["version"] + 1, ts, "AMEND", old["status"], new_status, user, reason)

    def act(self, trade_id: str, action: str, user: str, ts: str, reason: str | None = None) -> None:
        """CONFIRM, SCHEDULE or CANCEL. The later steps live in settlement.py."""
        if action == "AMEND":
            raise ValueError("use amend()")
        t = self.get(trade_id)
        new = next_status(t["deal_type"], t["status"], action)
        if action in ("ACTUALIZE", "INVOICE", "SETTLE"):
            raise ValueError(f"use settlement.{action.lower()}(), which checks the quantity, the bill or the money")
        if action == "CANCEL" and not reason:
            raise ValueError("a cancellation needs a reason")
        if action == "CONFIRM":
            maker = self.db.execute("SELECT user FROM trade_events WHERE trade_id = ? AND version = ? "
                                    "AND action IN ('CAPTURE','AMEND')", (trade_id, t["version"])).fetchone()["user"]
            if maker == user:
                raise LifecycleError("the person who entered a trade cannot confirm it")
        with self.db:
            self._event(trade_id, t["version"], ts, action, t["status"], new, user, reason)

    def blotter(self) -> pd.DataFrame:
        return pd.read_sql("SELECT * FROM blotter ORDER BY trade_id", self.db)

    def history(self, trade_id: str) -> pd.DataFrame:
        return pd.read_sql("SELECT * FROM trade_events WHERE trade_id = ? ORDER BY event_id", self.db,
                           params=(trade_id,))

    def trades_on(self, day: str) -> list[dict]:
        """Open trades as they stood at the end of `day`: the version and status known then, not today's."""
        rows = self.db.execute(
            "SELECT t.*, e.new_status AS status FROM trades t JOIN trade_events e USING (trade_id, version) "
            "WHERE e.event_id = (SELECT MAX(event_id) FROM trade_events WHERE trade_id = t.trade_id "
            "AND substr(event_time, 1, 10) <= ?) ORDER BY t.trade_id", (day,)).fetchall()
        out = [dict(r) for r in rows if r["status"] not in ("SETTLED", "CANCELLED")]
        for t in out:
            if t["status"] in ("ACTUALIZED", "INVOICED"):       # delivered: only the unpaid bill is left
                t["pay_bbl"] = self.db.execute("SELECT pay_bbl FROM deliveries WHERE trade_id = ? AND kind = 'ACTUAL'",
                                               (t["trade_id"],)).fetchone()[0]
                t["cleared_usd"] = self.db.execute("SELECT COALESCE(SUM(clears_usd), 0) FROM cash_ledger "
                                                   "WHERE trade_id = ? AND paid_on <= ?", (t["trade_id"], day)).fetchone()[0]
        return out

    def save_curve(self, curve) -> None:
        unit = CONTRACTS[curve.commodity].unit
        with self.db:
            self.db.executemany("INSERT OR IGNORE INTO market_prices VALUES (?,?,?,?,?,?,?)",
                                [(curve.as_of, curve.commodity, m, float(p.price), unit, p.quality, p.source)
                                 for m, p in curve.points.iterrows()])

    def save_marks(self, marks: pd.DataFrame) -> None:
        cols = ["trade_id", "version", "as_of", "forward", "basis_usd_bbl", "discount_factor", "value_usd",
                "quality", "model_version"]
        rows = marks[cols].astype(object).where(marks[cols].notna(), None)
        with self.db:
            self.db.executemany(f"INSERT INTO daily_marks ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                                rows.values.tolist())

    def positions(self, as_of: str) -> pd.DataFrame:
        """Open positions. Refuses once any averaging window has opened: part of that price is already fixed,
        which a sum over trades cannot see. Use risk.exposure() instead, which works on any date."""
        started = self.db.execute("SELECT trade_id FROM blotter WHERE pricing_start <= ? AND status IN "
                                  "('CAPTURED','CONFIRMED','SCHEDULED')", (as_of,)).fetchall()
        if started:
            raise NotImplementedError(f"pricing has started for {[r['trade_id'] for r in started]}")
        return pd.read_sql("SELECT * FROM positions ORDER BY book, commodity, location, delivery_month", self.db)
