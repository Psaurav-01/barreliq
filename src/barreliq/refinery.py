"""A refinery's margin (3 crude -> 2 gasoline + 1 diesel) and how well futures protect it, month by month since 2006.

Story for each month M: on the first trading day of the month before, the refinery decides to hedge M's margin.
Hedge    buy 3 crude futures, sell 2 gasoline and 1 diesel futures. Take it off in equal parts on every day of M.
Contracts products M+1 and crude M+2, because those still trade on the last day of M.
Physical margin of M: average US Gulf spot gasoline and diesel against WTI spot at Cushing. The refinery, its crude and
its yields are simplified; the prices are real.
"""
import numpy as np
import pandas as pd

from .contracts import GAL_PER_BBL
from .market import Market
from .scenarios import by_month, front_months

RATIO = {"RBOB": 2 / 3, "ULSD": 1 / 3, "WTI": -1.0}          # per barrel of crude processed


def crack(gasoline_gal, diesel_gal, crude_bbl):
    """3-2-1 crack spread in USD per barrel of crude."""
    return (2 * gasoline_gal + diesel_gal) * GAL_PER_BBL / 3 - crude_bbl


def monthly_study(market: Market) -> pd.DataFrame:
    fut = market.futures.dropna()
    wide = {c: by_month(fut[[f"{c}_{n}" for n in range(1, 5)]], front_months(c, fut.index)) for c in RATIO}
    s = market.spot[["GASOLINE_USGC", "ULSD_USGC", "WTI"]].dropna()
    spot = crack(s.GASOLINE_USGC, s.ULSD_USGC, s.WTI)
    key = pd.Series(np.asarray(fut.index.year * 12 + fut.index.month), index=fut.index)
    rows = []
    for m in range(key.iloc[0] + 1, key.iloc[-1]):
        start, during = key.index[key == m - 1][0], key.index[key == m]
        s_during = spot[(spot.index.year * 12 + spot.index.month) == m]
        past = spot.loc[:start]
        if past.empty or s_during.empty:
            continue
        gain = {}
        for c, w in RATIO.items():
            p = wide[c][m + 2 if c == "WTI" else m + 1]
            k = 1.0 if c == "WTI" else GAL_PER_BBL
            gain[c] = -w * k * (p.loc[during].mean() - p.loc[start])        # hedge sells what the refinery will sell
        rows.append({"month": f"{(m - 1) // 12}-{(m - 1) % 12 + 1:02d}", "hedge_day": start.date().isoformat(),
                     "expected": past.iloc[-1], "realised": s_during.mean(), "hedge_3_2_1": sum(gain.values()),
                     "hedge_crude_only": gain["WTI"]})
    out = pd.DataFrame(rows).dropna()
    out["surprise"] = out.realised - out.expected
    out["left_3_2_1"] = out.surprise + out.hedge_3_2_1
    out["left_crude_only"] = out.surprise + out.hedge_crude_only
    return out


def effectiveness(study: pd.DataFrame) -> pd.DataFrame:
    """Share of the variance removed. 1 is a perfect hedge, 0 is useless, below 0 makes things worse."""
    base = study.surprise.var()
    return pd.DataFrame([{"hedge": n, "std": study[c].std(), "worst_month": study[c].min(),
                          "variance_removed": 1 - study[c].var() / base}
                         for n, c in [("none", "surprise"), ("3-2-1 futures", "left_3_2_1"),
                                      ("crude only", "left_crude_only")]])
