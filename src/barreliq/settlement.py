"""From delivery to money in the bank: measured quantity, invoice, payment, reconciliation, and what is still owed.

Rules enforced here:
  a trade is delivered once, inside its quantity tolerance
  every invoice is checked against our own quantity and price; a wrong one is stored as DISPUTED and cannot be paid
  a payment needs a matched invoice, a new bank reference, and (when we pay) a second person
  a trade is SETTLED only when what was owed has been cleared to the cent
Money is signed from our side: positive = received.
"""
import numpy as np
import pandas as pd

from .contracts import HOLIDAYS, expiry, to_bbl
from .lifecycle import LifecycleError, next_status
from .market import ROOT, bbl_factor, front_month, pricing_days
from .valuation import pay_date, value

CENT = 0.01
WRITE_OFF_LIMIT = 100.0             # USD; a bigger gap has to be chased, not written off


def load_terms(path=ROOT / "data" / "assumptions" / "delivery_terms.csv") -> dict:
    return pd.read_csv(path, index_col="trade_id").to_dict("index")


def business_days_after(day: str, n: int) -> str:
    return str(np.busday_offset(day, n, roll="forward", holidays=HOLIDAYS))


# ---- delivery
def plan(store, trade_id: str, delivery_date: str, user: str, ts: str, note: str | None = None) -> None:
    """Book a delivery date. Planning again records a delay; the old date is kept."""
    t = store.get(trade_id)
    if t["status"] == "CONFIRMED":
        store.act(trade_id, "SCHEDULE", user, ts)
    elif t["status"] != "SCHEDULED":
        raise LifecycleError(f"cannot plan delivery of a {t['status']} trade")
    with store.db:
        store.db.execute("INSERT INTO deliveries (trade_id, version, kind, recorded_on, delivery_date, user, note) "
                         "VALUES (?,?,'PLAN',?,?,?,?)", (trade_id, t["version"], ts[:10], delivery_date, user, note))


def payable_bbl(loaded: float, outturn: float, terms: dict | None) -> float:
    """Default: pay for what arrived. BILL_OF_LADING: pay for what was loaded, less any loss above the allowance."""
    if not terms or terms["pay_on"] == "OUTTURN":
        return outturn
    return loaded - max(loaded - outturn - loaded * terms["allowed_loss_pct"] / 100, 0.0)


def actualize(store, trade_id: str, loaded: float, outturn: float, user: str, ts: str, terms: dict | None = None,
              note: str | None = None) -> None:
    """Replace the planned quantity with the measured one (in the trade's own unit)."""
    t = store.get(trade_id)
    if t["status"] != "SCHEDULED":
        raise LifecycleError(f"cannot ACTUALIZE a {t['status']} trade")
    if abs(loaded / t["quantity"] - 1) * 100 > t["tolerance_pct"] + 1e-9:
        raise ValueError(f"{trade_id}: {loaded:,.0f} {t['unit']} is outside {t['quantity']:,.0f} +/- {t['tolerance_pct']}%")
    if outturn > loaded:
        raise ValueError("more arrived than was loaded: check the measurements before booking")
    bbl = [to_bbl(x, t["unit"]) for x in (loaded, outturn, payable_bbl(loaded, outturn, terms))]
    with store.db:                          # the quantity and the status change together, or not at all
        store.db.execute("INSERT INTO deliveries (trade_id, version, kind, recorded_on, delivery_date, loaded_bbl, "
                         "outturn_bbl, pay_bbl, user, note) VALUES (?,?,'ACTUAL',?,?,?,?,?,?,?)",
                         (trade_id, t["version"], ts[:10], ts[:10], *bbl, user, note))
        store._event(trade_id, t["version"], ts, "ACTUALIZE", t["status"], "ACTUALIZED", user, note)


# ---- price and invoice
def contract_price(t, market, day: str) -> tuple[float, bool]:
    """Price per unit using settlements up to `day`, and whether every pricing day has passed."""
    if t["pricing_start"] is None:
        return t["fixed_price"], True
    days = pricing_days(t["pricing_start"], t["pricing_end"])
    known = [market.settle(t["commodity"], front_month(t["commodity"], d), d) for d in days if d <= day]
    if not known:
        raise ValueError(f"{t['trade_id']}: no pricing day has passed by {day}")
    return sum(known) / len(known) + (t["differential"] or 0.0), len(known) == len(days)


def _cleared(store, trade_id: str) -> float:
    return store.db.execute("SELECT COALESCE(SUM(clears_usd), 0) FROM cash_ledger WHERE trade_id = ?",
                            (trade_id,)).fetchone()[0]


def invoice(store, market, trade_id: str, invoice_id: str, kind: str, day: str, user: str, quantity: float | None = None,
            price: float | None = None, replaces: str | None = None) -> str:
    """Record a bill and check it. Leave quantity and price out when the bill agrees with our own numbers."""
    t = store.get(trade_id)
    our_price, final = contract_price(t, market, day)
    if kind == "SWAP":
        if t["deal_type"] != "SWAP" or t["status"] != "CONFIRMED":
            raise LifecycleError(f"cannot settle a {t['status']} {t['deal_type']}")
        our_qty, our_price = t["quantity"], our_price - t["fixed_price"]
        sign = 1 if t["side"] == "BUY" else -1                  # swap buyer receives floating minus fixed
    else:
        if t["deal_type"] != "PHYSICAL" or t["status"] != "ACTUALIZED":
            raise LifecycleError(f"cannot invoice a {t['status']} {t['deal_type']}")
        bbl = store.db.execute("SELECT pay_bbl FROM deliveries WHERE trade_id = ? AND kind = 'ACTUAL'",
                               (trade_id,)).fetchone()[0]
        our_qty = bbl * (42 if t["unit"] == "GAL" else 1)
        sign = 1 if t["side"] == "SELL" else -1
    if kind != "PROVISIONAL" and not final:
        raise ValueError(f"{trade_id}: pricing is not finished on {day}, only a provisional invoice is possible")
    quantity, price = our_qty if quantity is None else quantity, our_price if price is None else price
    problems = []
    if abs(quantity - our_qty) > 0.5:
        problems.append(f"quantity {quantity:,.0f} against our {our_qty:,.0f} {t['unit']}")
    if abs(price - our_price) > 0.00005:
        problems.append(f"price {price:.4f} against our {our_price:.4f}")
    gross = round(sign * quantity * price, 2)
    paid = round(_cleared(store, trade_id), 2)
    due = business_days_after(day, 5) if kind == "PROVISIONAL" else pay_date(dict(t))
    status = "DISPUTED" if problems else "MATCHED"
    with store.db:
        store.db.execute(f"INSERT INTO invoices VALUES ({','.join('?' * 16)})",
                         (invoice_id, trade_id, t["version"], kind, day, due, quantity, t["unit"], price, gross, paid,
                          round(gross - paid, 2), status, "; ".join(problems) or None, replaces, user))
        if kind == "FINAL" and status == "MATCHED":
            store._event(trade_id, t["version"], f"{day}T12:00:00", "INVOICE", t["status"], "INVOICED", user, invoice_id)
    return status


# ---- cash
def _post(store, day, trade_id, kind, invoice_id, cash, clears, ref, user, note=None) -> None:
    with store.db:
        store.db.execute("INSERT INTO cash_ledger (paid_on, trade_id, kind, invoice_id, cash_usd, clears_usd, bank_ref, "
                         "user, note) VALUES (?,?,?,?,?,?,?,?,?)",
                         (day, trade_id, kind, invoice_id, cash, clears, ref, user, note))


def _open_amount(store, invoice_id: str):
    inv = store.db.execute("SELECT * FROM invoices WHERE invoice_id = ?", (invoice_id,)).fetchone()
    if inv is None:
        raise KeyError(invoice_id)
    if inv["status"] != "MATCHED":
        raise LifecycleError(f"{invoice_id} is disputed and cannot be paid: {inv['note']}")
    done = store.db.execute("SELECT COALESCE(SUM(clears_usd), 0) FROM cash_ledger WHERE invoice_id = ?",
                            (invoice_id,)).fetchone()[0]
    return inv, round(inv["amount_usd"] - done, 2)


def pay(store, invoice_id: str, day: str, bank_ref: str, user: str, amount: float | None = None) -> None:
    """Book money that moved at the bank against one invoice. `amount` defaults to everything still open."""
    inv, left = _open_amount(store, invoice_id)
    amount = left if amount is None else amount
    if amount < 0 and user == inv["user"]:
        raise LifecycleError("the person who recorded the invoice cannot release the payment")
    if amount == 0 or amount * left <= 0 or abs(amount) > abs(left) + CENT / 2:
        raise ValueError(f"{invoice_id}: {amount:,.2f} does not fit the open amount {left:,.2f}")
    _post(store, day, inv["trade_id"], "INVOICE", invoice_id, amount, amount, bank_ref, user)


def write_off(store, invoice_id: str, day: str, user: str, note: str) -> None:
    inv, left = _open_amount(store, invoice_id)
    if not 0 < abs(left) <= WRITE_OFF_LIMIT:
        raise ValueError(f"{left:,.2f} cannot be written off (limit {WRITE_OFF_LIMIT:,.0f} USD)")
    _post(store, day, inv["trade_id"], "WRITE_OFF", invoice_id, 0.0, left, f"WO-{invoice_id}", user, note)


def margin(store, market, day: str) -> None:
    """Post the day's variation margin: the change in each future's value since the last posting."""
    for t in store.trades_on(day):
        if t["deal_type"] == "FUTURE":
            move = value(t, market, day) - _cleared(store, t["trade_id"])
            _post(store, day, t["trade_id"], "VARIATION_MARGIN", None, move, move, f"VM-{t['trade_id']}-{day}", "clearing")


def settle(store, trade_id: str, ts: str, user: str, closed_by: str | None = None) -> None:
    """Final step. Physical and swap: nothing left to pay. Future: expired, or closed by an equal and opposite trade."""
    t = store.get(trade_id)
    if t["deal_type"] == "FUTURE":
        if closed_by:
            o = store.get(closed_by)
            same = all(t[f] == o[f] for f in ("commodity", "delivery_month", "book", "quantity", "unit"))
            if not same or t["side"] == o["side"] or o["deal_type"] != "FUTURE":
                raise ValueError(f"{closed_by} does not close {trade_id}")
        elif ts[:10] < expiry(t["commodity"], t["delivery_month"]).isoformat():
            raise LifecycleError(f"{trade_id} is still trading")
        if not store.db.execute("SELECT 1 FROM cash_ledger WHERE trade_id = ? AND paid_on = ?",
                                (trade_id, ts[:10])).fetchone():
            raise LifecycleError(f"{trade_id}: post the last day's margin first")
    else:
        inv = store.db.execute("SELECT invoice_id FROM invoices WHERE trade_id = ? AND status = 'MATCHED' "
                               "AND kind <> 'PROVISIONAL'", (trade_id,)).fetchone()
        if inv is None:
            raise LifecycleError(f"{trade_id} has no matched final invoice")
        left = _open_amount(store, inv["invoice_id"])[1]
        if abs(left) >= CENT:
            raise LifecycleError(f"{trade_id} still has {left:,.2f} open")
    with store.db:
        store._event(trade_id, t["version"], ts, "SETTLE", t["status"], next_status(t["deal_type"], t["status"], "SETTLE"),
                     user, closed_by)


# ---- reports
def table(store, name: str) -> pd.DataFrame:
    if name not in ("deliveries", "invoices", "cash_ledger"):
        raise KeyError(name)
    return pd.read_sql(f"SELECT * FROM {name}", store.db)


def reconcile(store, day: str) -> pd.DataFrame:
    """Every matched invoice issued by `day` against the money that arrived by `day`."""
    inv, cash = table(store, "invoices"), table(store, "cash_ledger")
    inv = inv[(inv.issued_on <= day) & (inv.status == "MATCHED")]
    cash = cash[cash.paid_on <= day]
    rows = []
    for i in inv.itertuples():
        c = cash[cash.invoice_id == i.invoice_id]
        left = round(i.amount_usd - c.clears_usd.sum(), 2)
        last = c[c.kind == "INVOICE"].paid_on.max() if len(c) else None
        if abs(left) >= CENT:
            status = ("PAID SHORT" if len(c) else "OVERDUE") if day > i.due_on or len(c) else "NOT DUE"
        else:
            status = "PAID LATE" if last > i.due_on else "WRITTEN OFF PART" if (c.kind == "WRITE_OFF").any() else "PAID"
        rows.append({"invoice_id": i.invoice_id, "trade_id": i.trade_id, "kind": i.kind, "due_on": i.due_on,
                     "paid_on": last, "invoiced_usd": i.amount_usd, "bank_usd": c.cash_usd.sum(), "open_usd": left,
                     "status": status})
    return pd.DataFrame(rows, columns=["invoice_id", "trade_id", "kind", "due_on", "paid_on", "invoiced_usd", "bank_usd",
                                       "open_usd", "status"])


def inventory(store, day: str) -> pd.DataFrame:
    """Barrels received minus barrels delivered, by place. Zero means every cargo in has gone out again."""
    q = ("SELECT t.book, t.commodity, t.location, SUM(CASE t.side WHEN 'BUY' THEN 1 ELSE -1 END * d.outturn_bbl) AS bbl "
         "FROM deliveries d JOIN trades t USING (trade_id, version) WHERE d.kind = 'ACTUAL' AND d.delivery_date <= ? "
         "GROUP BY t.book, t.commodity, t.location")
    return pd.read_sql(q, store.db, params=(day,))


def desk_value(store, market, day: str) -> dict:
    """What the desk has made so far: money in the bank + what open deals are worth + oil in tank.

    Futures count only through their margin cash, and an invoice only for its unpaid part, so nothing counts twice.
    """
    ledger = table(store, "cash_ledger")
    ledger = ledger[ledger.paid_on <= day]
    is_margin = ledger.kind == "VARIATION_MARGIN"
    out = {"day": day, "margin_cash": ledger.cash_usd[is_margin].sum(), "invoice_cash": ledger.cash_usd[~is_margin].sum(),
           "not_delivered": 0.0, "delivered_unpaid": 0.0, "inventory": 0.0}
    for t in store.trades_on(day):
        if t["deal_type"] != "FUTURE":
            out["delivered_unpaid" if t["status"] in ("ACTUALIZED", "INVOICED") else "not_delivered"] += value(t, market, day)
    for r in inventory(store, day).itertuples():
        if abs(r.bbl) > 1e-6:
            price = market.curve(r.commodity, day).price(front_month(r.commodity, day)) * bbl_factor(r.commodity)
            out["inventory"] += r.bbl * (price + market.location_basis(r.commodity, r.location, day)[0])
    out["total"] = sum(v for k, v in out.items() if k != "day")
    return out


def exceptions(store, day: str) -> pd.DataFrame:
    """The settlement clerk's worklist: everything that needs a person on `day`."""
    rows = []
    d, inv = table(store, "deliveries"), table(store, "invoices")
    d, inv = d[d.recorded_on <= day], inv[inv.issued_on <= day]
    replaced = set(inv.replaces.dropna())
    done = set(d.trade_id[d.kind == "ACTUAL"])
    for t in store.trades_on(day):
        tid = t["trade_id"]
        if t["status"] == "CAPTURED" and t["trade_date"] < day:
            rows.append((tid, "UNCONFIRMED", "no confirmation from the counterparty"))
        plans = d[(d.trade_id == tid) & (d.kind == "PLAN")]
        if len(plans) and tid not in done:
            if plans.delivery_date.iloc[-1] < day:
                rows.append((tid, "DELIVERY LATE", f"planned for {plans.delivery_date.iloc[-1]}, no measured quantity"))
            elif len(plans) > 1:
                rows.append((tid, "DELIVERY MOVED", f"{plans.delivery_date.iloc[0]} to {plans.delivery_date.iloc[-1]}: "
                                                    f"{plans.note.iloc[-1]}"))
    for i in inv[(inv.status == "DISPUTED") & ~inv.invoice_id.isin(replaced)].itertuples():
        rows.append((i.trade_id, "INVOICE DISPUTED", f"{i.invoice_id}: {i.note}"))
    rec = reconcile(store, day)
    for r in rec[rec.status.isin(["OVERDUE", "PAID SHORT"])].itertuples():
        rows.append((r.trade_id, r.status, f"{r.invoice_id}: {r.open_usd:,.2f} open, due {r.due_on}"))
    return pd.DataFrame(rows, columns=["trade_id", "problem", "detail"])
