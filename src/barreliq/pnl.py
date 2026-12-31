"""Daily P&L and its explanation.

Actual P&L = today's value minus yesterday's value, trade by trade. The explanation rebuilds that number one cause at
a time, using yesterday's barrels and today's price moves:
  new_trades   value at tonight's prices of deals done today
  amendments   effect of changed or cancelled terms, at yesterday's prices
  time_roll    one day less discounting, and expired contracts replaced by the next month
  flat_price   yesterday's barrels x change in each futures price
  basis        yesterday's physical barrels x change in the location differential
  rates        change in SOFR
Whatever is left is `unexplained`. It should be close to zero; a large number means a missing cause or a bug.
"""
import pandas as pd

from .market import Market, bbl_factor
from .valuation import legs, value

CAUSES = ["new_trades", "amendments", "time_roll", "flat_price", "basis", "rates"]


def _price(t, market, day, prices_from, fixed_through, rate_from):
    """Value on calendar date `day`, but with curve, basis and rate taken from earlier days if asked."""
    l = legs(t, day, market.settle, fixed_through)
    df = 1.0 if l.pay_date is None else market.discount_factor(day, l.pay_date, rate_from)
    basis = market.location_basis(l.commodity, l.location, prices_from)[0]
    return l.value(market.curve(l.commodity, prices_from), basis, df)


def explain(before: list[dict], after: list[dict], market: Market, d0: str, d1: str) -> pd.DataFrame:
    """P&L from the close of d0 to the close of d1, one row per trade."""
    if any(t["status"] in ("ACTUALIZED", "INVOICED") for t in before + after):
        raise NotImplementedError("the explain covers undelivered deals: use settlement.desk_value() after delivery")
    old, new, rows = {t["trade_id"]: t for t in before}, {t["trade_id"]: t for t in after}, []
    for tid in sorted(old | new):
        t0, t1 = old.get(tid), new.get(tid)
        row = dict.fromkeys(CAUSES, 0.0)
        v0 = value(t0, market, d0) if t0 else 0.0
        v1 = value(t1, market, d1) if t1 else 0.0
        if t0 is None:
            row["new_trades"] = v1
        else:
            stepped = _price(t0, market, d1, d0, d0, d0)
            row["time_roll"] = stepped - v0
            amended = _price(t1, market, d1, d0, d0, d0) if t1 else 0.0
            row["amendments"] = amended - stepped
            if t1:
                l = legs(t1, d1, market.settle, fixed_through=d0)
                df = 1.0 if l.pay_date is None else market.discount_factor(d1, l.pay_date, d0)
                c0, c1, k = market.curve(l.commodity, d0), market.curve(l.commodity, d1), bbl_factor(l.commodity)
                row["flat_price"] = df * sum(q * k * (c1.price(m) - c0.price(m)) for m, q in l.flat.items())
                b0, b1 = (market.location_basis(l.commodity, l.location, d)[0] for d in (d0, d1))
                row["basis"] = df * l.basis_bbl * (b1 - b0)
                row["rates"] = _price(t1, market, d1, d0, d0, d1) - amended
        any_t = t1 or t0
        rows.append({"trade_id": tid, "book": any_t["book"], "commodity": any_t["commodity"], "from": d0, "to": d1,
                     **row, "actual": v1 - v0, "unexplained": v1 - v0 - sum(row.values())})
    return pd.DataFrame(rows)


def history(store, market: Market, days: list[str]) -> pd.DataFrame:
    """P&L explain for every step between consecutive days. The first day counts all its deals as new."""
    empty: list[dict] = []
    steps = [explain(empty, store.trades_on(days[0]), market, days[0], days[0])]
    steps += [explain(store.trades_on(a), store.trades_on(b), market, a, b) for a, b in zip(days, days[1:])]
    return pd.concat(steps, ignore_index=True)
