"""Stress tests: what today's book would make or lose in named events, real and invented.

Real events use the actual moves of the nth-nearest contracts between two closes. Invented ones move prices by hand.
Location premiums that have no market data (Houston crude, Gulf Brent cargo) are only reachable by hand.
"""
import pandas as pd

from .market import Market, bbl_factor
from .risk import exposure
from .scenarios import column
from .valuation import legs

# name: (last close before the event, last close of the event)
EVENTS = {
    "2008 crash, one month": ("2008-09-26", "2008-10-24"),
    "Hurricane Harvey 2017": ("2017-08-24", "2017-08-31"),
    "OPEC price war, one day": ("2020-03-06", "2020-03-09"),
    "WTI goes negative 2020": ("2020-04-17", "2020-04-21"),
    "Ukraine invasion 2022": ("2022-02-23", "2022-03-08"),
    "Sharp reversal, one day": ("2022-03-08", "2022-03-09"),
}


def event_moves(changes: pd.DataFrame, start: str, end: str) -> pd.Series:
    """Compound the daily percentage changes; add up the daily changes of the Gulf gap."""
    part = changes.loc[pd.Timestamp(start) + pd.Timedelta(days=1):end]
    moves = (1 + part).prod() - 1
    moves["RBOB_US_GULF"] = part.RBOB_US_GULF.sum()
    return moves


def event_pnl(dollar_exp: pd.DataFrame, moves: pd.Series) -> float:
    return float((dollar_exp * moves[dollar_exp.columns]).sum().sum())


def shock_pnl(trades: list[dict], market: Market, as_of: str, pct: dict | None = None, usd: dict | None = None,
              front_usd: dict | None = None, location: dict | None = None) -> float:
    """Hand-made shock. pct and usd (per barrel) move whole curves by commodity, front_usd only the nearest contract,
    location moves premiums, keyed by (commodity, location)."""
    pct, usd, front_usd, location = pct or {}, usd or {}, front_usd or {}, location or {}
    total = 0.0
    for t in trades:
        l = legs(t, as_of, market.settle)
        c, curve, k = l.commodity, market.curve(l.commodity, as_of), bbl_factor(l.commodity)
        df = 1.0 if l.pay_date is None else market.discount_factor(as_of, l.pay_date)
        for m, bbl in l.flat.items():
            move = curve.price(m) * k * pct.get(c, 0.0) + usd.get(c, 0.0)
            move += front_usd.get(c, 0.0) if column(c, m, as_of).endswith("_1") else 0.0
            total += df * bbl * move
        total += df * l.basis_bbl * location.get((c, l.location), 0.0)
    return total


def location_barrels(trades: list[dict], market: Market, as_of: str) -> pd.Series:
    e = exposure(trades, market.settle, as_of)
    return e[e.kind == "BASIS"].groupby(["commodity", "bucket"]).bbl.sum()
