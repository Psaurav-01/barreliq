"""What each open trade is worth.

Every deal here is linear in prices, so each one can be written as
    value = discount factor x (cash + sum over contract months of barrels x futures price + barrels x location basis)
`legs` builds that form. The barrels in it are also the trade's price exposure, so value and exposure always agree.
"""
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .contracts import HOLIDAYS, expiry, to_bbl
from .market import Curve, Market, bbl_factor, front_month, next_month, pricing_days

MODEL_VERSION = "2024.1"


@dataclass
class Legs:
    commodity: str
    location: str
    pay_date: str | None                         # None = futures, settled in cash every day, so never discounted
    cash: float = 0.0                            # USD already certain
    flat: dict = field(default_factory=dict)     # contract month -> barrels that move with that futures price
    basis_bbl: float = 0.0                       # barrels that move with the location differential

    def add(self, month: str, bbl: float) -> None:
        self.flat[month] = self.flat.get(month, 0.0) + bbl

    def value(self, curve: Curve, basis: float, df: float) -> float:
        k = bbl_factor(self.commodity)
        return df * (self.cash + sum(q * k * curve.price(m) for m, q in self.flat.items()) + self.basis_bbl * basis)


def pay_date(t: dict) -> str | None:
    """Physical: the 20th of the month after delivery. Swap: 5 business days after the averaging window."""
    if t["deal_type"] == "FUTURE":
        return None
    if t["deal_type"] == "PHYSICAL":
        day = np.datetime64(next_month(t["delivery_month"]) + "-20")
        return str(np.busday_offset(day, 0, roll="forward", holidays=HOLIDAYS))
    return str(np.busday_offset(np.datetime64(t["pricing_end"]), 5, roll="backward", holidays=HOLIDAYS))


def legs(t: dict, day: str, settle, fixed_through: str | None = None) -> Legs:
    """Break a trade into cash, futures-price barrels and location barrels, as seen on `day`.

    settle(commodity, month, day) returns a past settlement. Pricing days up to `fixed_through` (default: `day`)
    are already fixed.
    """
    fixed_through = fixed_through or day
    c, k = t["commodity"], bbl_factor(t["commodity"])
    q = (1 if t["side"] == "BUY" else -1) * to_bbl(t["quantity"], t["unit"], c)
    out, nearest = Legs(c, t["location"], pay_date(t)), front_month(c, day)

    if t["deal_type"] == "FUTURE":
        out.cash = -q * k * t["fixed_price"]
        if t["delivery_month"] >= nearest:
            out.add(t["delivery_month"], q)
        else:                                    # expired: the last settlement is final
            last = expiry(c, t["delivery_month"]).isoformat()
            out.cash += q * k * settle(c, t["delivery_month"], last)
        return out

    delivered = t.get("status") in ("ACTUALIZED", "INVOICED")
    if delivered:                                # the oil has changed hands: what is left is an unpaid bill
        q = (1 if t["side"] == "BUY" else -1) * t["pay_bbl"]
        out.cash = -t["cleared_usd"]
        if t["price_type"] == "FIXED":
            out.cash -= q * k * t["fixed_price"]
            return out
    elif t["deal_type"] == "PHYSICAL":
        out.basis_bbl = q
    if t["deal_type"] == "PHYSICAL" and t["price_type"] == "FIXED":
        # once the delivery month's future has expired, the nearest live contract stands in for it
        out.add(max(t["delivery_month"], nearest), q)
        out.cash = -q * k * t["fixed_price"]
        return out

    days = pricing_days(t["pricing_start"], t["pricing_end"])
    share = q / len(days)
    for d in days:
        month, fixed = front_month(c, d), d <= fixed_through
        if t["deal_type"] == "SWAP":             # floating minus fixed: exposed until the day is fixed
            if fixed:
                out.cash += share * k * settle(c, month, d)
            else:
                out.add(month, share)
        elif delivered:                          # the bill still moves with the days that are not fixed yet
            if fixed:
                out.cash -= share * k * settle(c, month, d)
            else:
                out.add(month, -share)
        elif fixed:                              # index cargo: exposed only once the day is fixed
            out.add(max(month, nearest), share)
            out.cash -= share * k * settle(c, month, d)
    out.cash -= q * k * (t["fixed_price"] if t["deal_type"] == "SWAP" else t["differential"])
    return out


def value(t: dict, market: Market, as_of: str) -> float:
    """Value in USD. For futures: the variation margin received (+) or paid (-) since the trade was done."""
    l = legs(t, as_of, market.settle)
    return l.value(market.curve(l.commodity, as_of), market.location_basis(l.commodity, l.location, as_of)[0],
                   1.0 if l.pay_date is None else market.discount_factor(as_of, l.pay_date))


RANK = ["EXCHANGE", "STALE", "DERIVED", "EXTRAPOLATED"]


def mark_book(trades: list[dict], market: Market, as_of: str) -> pd.DataFrame:
    """One row per open trade: value, the average forward used, and the weakest price quality it relies on."""
    rows = []
    for t in trades:
        l = legs(t, as_of, market.settle)
        curve, k = market.curve(l.commodity, as_of), bbl_factor(l.commodity)
        basis, basis_source = market.location_basis(l.commodity, l.location, as_of)
        used = l.flat or ({front_month(l.commodity, d): 1.0 for d in pricing_days(t["pricing_start"], t["pricing_end"])}
                          if t["pricing_start"] else {})
        used = {m: q for m, q in used.items() if m >= curve.points.index[0]}     # fully priced: no live month left
        quality = max((curve.point(m).quality for m in l.flat), key=RANK.index, default="NOT NEEDED")
        if "INVENTED" in basis_source and l.basis_bbl:
            quality = "ASSUMPTION"
        fwd = sum(abs(q) * curve.price(m) for m, q in used.items()) / sum(map(abs, used.values())) if used else None
        rows.append({"trade_id": t["trade_id"], "version": t["version"], "as_of": as_of, "book": t["book"],
                     "deal_type": t["deal_type"], "side": t["side"], "commodity": t["commodity"],
                     "location": t["location"], "status": t["status"], "contract_months": "/".join(sorted(used)),
                     "forward": fwd, "basis_usd_bbl": basis if l.basis_bbl else 0.0,
                     "contract_price": t["fixed_price"] if t["price_type"] == "FIXED" else t["differential"],
                     "discount_factor": 1.0 if l.pay_date is None else market.discount_factor(as_of, l.pay_date),
                     "value_usd": value(t, market, as_of), "quality": quality, "model_version": MODEL_VERSION})
    return pd.DataFrame(rows)
