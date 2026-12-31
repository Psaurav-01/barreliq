"""One-day price changes of the SAME contract, from real settlements since 2007.

A published "contract 1" series jumps when it switches to the next contract. That jump is not a price move anybody
earned, so every price is first filed under its real delivery month and changes are taken within one month.

Columns: WTI_1..4, RBOB_1..4, ULSD_1..4, BRENT_1..3   relative change of the nth-nearest contract
         RBOB_US_GULF                                 change of the Gulf-minus-New-York spot gap, USD per barrel
"""
import numpy as np
import pandas as pd

from .contracts import GAL_PER_BBL
from .market import Market, front_month

DEPTH = {"WTI": 4, "RBOB": 4, "ULSD": 4, "BRENT": 3}


def front_months(commodity: str, idx: pd.DatetimeIndex) -> np.ndarray:
    """Delivery month (year x 12 + month) of the nearest contract on each trading day.

    Works from the trading days in the data, so it needs no holiday calendar and covers every year.
    """
    key = np.asarray(idx.year * 12 + idx.month)
    if commodity in ("RBOB", "ULSD"):                       # trades to the last business day before the month
        return key + 1
    if commodity == "WTI":                                  # 3 trading days before the last one up to the 25th
        rolled = np.zeros(len(idx), bool)
        for k in np.unique(key):
            days = np.flatnonzero(key == k)
            anchor = days[idx.day[days] <= 25]
            if len(anchor) and days[-1] > anchor[-1]:       # the month is complete enough to know the expiry
                rolled[days] = days > anchor[-1] - 3
        return key + 1 + rolled
    out = key + 2                                           # Brent since the March 2016 contract
    old = idx < pd.Timestamp("2016-01-15")                  # before: ended the day before the 15th day before delivery
    first = pd.PeriodIndex(idx, freq="M").to_timestamp() + pd.offsets.MonthBegin(1)
    return np.where(old, key + 1 + (idx >= first - pd.Timedelta(days=15)), out)


def by_month(prices: pd.DataFrame, front: np.ndarray) -> pd.DataFrame:
    """Turn columns 'nearest, second, ...' into one column per delivery month."""
    out = {}
    for n, col in enumerate(prices.columns):
        for month in np.unique(front + n):
            here = front + n == month
            out.setdefault(month, pd.Series(np.nan, index=prices.index))[here] = prices[col].to_numpy()[here]
    return pd.DataFrame(out).sort_index(axis=1)


def _changes(wide: pd.DataFrame, front: np.ndarray, depth: int, name: str) -> pd.DataFrame:
    before = wide.shift(1)
    rel = (wide / before - 1).where(before > 0)             # a percentage of a negative price means nothing
    pos = {m: i for i, m in enumerate(rel.columns)}
    values = rel.to_numpy()
    cols = {f"{name}_{n + 1}": [values[i, pos[f + n]] if f + n in pos else np.nan for i, f in enumerate(front)]
            for n in range(depth)}
    # on a roll day the last contract was not published yesterday: use its neighbour's change
    return pd.DataFrame(cols, index=wide.index).ffill(axis=1).bfill(axis=1)


def daily_changes(market: Market) -> pd.DataFrame:
    fut = market.futures.dropna()
    idx, parts, wide = fut.index, [], {}
    for c in ("WTI", "RBOB", "ULSD"):
        front = front_months(c, idx)
        wide[c] = by_month(fut[[f"{c}_{n}" for n in range(1, 5)]], front)
        parts.append(_changes(wide[c], front, DEPTH[c], c))

    # Brent as the valuation sees it: the real front price, later months = WTI month + the day's gap
    brent = market.brent["BRENT_FRONT"].reindex(idx).dropna()
    front, wti = front_months("BRENT", brent.index), wide["WTI"].loc[brent.index]
    gap = brent - np.array([wti.at[d, f] for d, f in zip(brent.index, front)])
    parts.append(_changes(wti.add(gap, axis=0), front, DEPTH["BRENT"], "BRENT"))

    spot = (market.spot.GASOLINE_USGC - market.spot.GASOLINE_NYH).reindex(idx).dropna() * GAL_PER_BBL
    parts.append(spot.diff().rename("RBOB_US_GULF"))
    return pd.concat(parts, axis=1).dropna()


def column(commodity: str, month: str, as_of: str) -> str:
    """Which column describes this contract today. Months beyond the last one borrow the last one's change."""
    n = int((np.datetime64(month, "M") - np.datetime64(front_month(commodity, as_of), "M")).astype(int)) + 1
    return f"{commodity}_{min(n, DEPTH[commodity])}"
