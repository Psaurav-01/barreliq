"""One-day Value at Risk and expected shortfall by historical simulation, and the backtest.

Method: take tonight's barrels, apply the price changes of each of the last 500 trading days, sort the 500 results.
Losses are reported as positive numbers.
"""
from math import erfc, log, sqrt

import numpy as np
import pandas as pd

from .contracts import HOLIDAYS
from .market import Market, bbl_factor
from .scenarios import column
from .valuation import legs

WINDOW = 500


def dollar_exposure(trades: list[dict], market: Market, as_of: str) -> pd.DataFrame:
    """Rows = trades, columns = risk factors: USD gained if the factor moves by +1 (100%, or $1 for the Gulf gap).

    VaR is about tomorrow, so the barrels are those that will move tomorrow: a future that expired tonight is gone.
    """
    tomorrow, rows = str(np.busday_offset(as_of, 1, roll="backward", holidays=HOLIDAYS)), {}
    for t in trades:
        l = legs(t, tomorrow, market.settle, fixed_through=as_of)
        df = 1.0 if l.pay_date is None else market.discount_factor(as_of, l.pay_date)
        curve, k, row = market.curve(l.commodity, as_of), bbl_factor(l.commodity), {}
        for month, bbl in l.flat.items():
            c = column(l.commodity, month, tomorrow)
            row[c] = row.get(c, 0.0) + df * bbl * k * curve.price(month)
        if (l.commodity, l.location) == ("RBOB", "US GULF"):
            row["RBOB_US_GULF"] = df * l.basis_bbl
        rows[t["trade_id"]] = row
    return pd.DataFrame.from_dict(rows, orient="index").reindex([t["trade_id"] for t in trades]).fillna(0.0)


def simulate(exposure: pd.DataFrame, changes: pd.DataFrame) -> pd.DataFrame:
    """P&L of tonight's book on each historical day, one column per trade."""
    return changes[exposure.columns] @ exposure.T


def n_worst(n: int, level: float) -> int:
    return max(int(n * (1 - level) + 1e-9), 1)


def var(pnl, level: float = 0.99) -> float:
    """The k-th worst loss, where k = (1 - level) x number of days."""
    x = np.sort(np.asarray(pnl))
    return 0.0 - float(x[n_worst(len(x), level) - 1])


def es(pnl, level: float = 0.975) -> float:
    """Average of the k worst losses."""
    x = np.sort(np.asarray(pnl))
    return 0.0 - float(x[:n_worst(len(x), level)].mean())


def normal_var(pnl, level: float = 0.99) -> float:
    """Parametric VaR: assume a bell curve with the same standard deviation and a mean of zero."""
    z = {0.95: 1.644854, 0.99: 2.326348}[level]
    return z * float(np.std(pnl, ddof=1))


def ewma_vol(pnl: pd.Series, lam: float = 0.94) -> pd.Series:
    """Volatility forecast for each day, using only the days before it."""
    return pnl.pow(2).ewm(alpha=1 - lam, adjust=False).mean().pow(0.5).shift(1)


def backtest(pnl: pd.Series, level: float = 0.99, window: int = WINDOW) -> pd.DataFrame:
    """Forecast each day's VaR from the `window` days before it, then compare it with what happened."""
    vol = ewma_vol(pnl)
    x, z, s = pnl.to_numpy(), (pnl / vol).to_numpy(), vol.to_numpy()
    rows = []
    for i in range(window + 60, len(x)):                    # 60 days to warm up the volatility estimate
        rows.append((pnl.index[i], x[i], var(x[i - window:i], level), normal_var(x[i - window:i], level),
                     s[i] * var(z[i - window:i], level)))
    return pd.DataFrame(rows, columns=["date", "pnl", "historical", "normal", "filtered"]).set_index("date")


def chi2_p(lr: float) -> float:
    return erfc(sqrt(max(lr, 0.0) / 2))                     # chi-squared, 1 degree of freedom


def _ll(hits: int, n: int, p: float) -> float:
    return (hits * log(p) if hits else 0.0) + ((n - hits) * log(1 - p) if n > hits else 0.0)


def coverage_tests(hit, level: float = 0.99) -> dict:
    """Kupiec: is the NUMBER of breaches right? Christoffersen: do breaches come in CLUSTERS?"""
    h = np.asarray(hit).astype(int)
    n, x, p = len(h), int(h.sum()), 1 - level
    kupiec = -2 * (_ll(x, n, p) - _ll(x, n, x / n))
    after_ok, after_hit = h[1:][h[:-1] == 0], h[1:][h[:-1] == 1]
    one = _ll(h[1:].sum(), n - 1, h[1:].mean())
    two = _ll(after_ok.sum(), len(after_ok), after_ok.mean())
    two += _ll(after_hit.sum(), len(after_hit), after_hit.mean()) if len(after_hit) else 0.0
    return {"days": n, "breaches": x, "expected": round(n * p, 1), "kupiec_p": chi2_p(kupiec),
            "back_to_back": int(after_hit.sum()), "independence_p": chi2_p(-2 * (one - two))}
