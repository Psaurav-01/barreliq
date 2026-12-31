"""How much each counterparty could owe us: today, on future dates, and the expected cost of default (CVA).

Before delivery the risk is replacement cost: the market moved our way and they walk away.
After we deliver a physical cargo, the risk is the whole unpaid invoice.
Simplification: each physical deal is delivered in full on the last day of its delivery month.
"""
import numpy as np
import pandas as pd

from .contracts import HOLIDAYS
from .market import ROOT, Market, bbl_factor, front_month, next_month, pricing_days
from .scenarios import column
from .valuation import legs, pay_date

COMMODITIES = ("WTI", "BRENT", "RBOB", "ULSD")


def load_terms(path=ROOT / "data" / "assumptions" / "counterparties.csv") -> pd.DataFrame:
    return pd.read_csv(path, index_col="counterparty")


def delivered(t: dict, day: str) -> bool:
    return t["deal_type"] == "PHYSICAL" and day >= next_month(t["delivery_month"]) + "-01"


class SimulatedMarket:
    """Thousands of possible price paths, with the same interface as Market, so trades are valued by the same code.

    Each future day copies the price changes of one random past day for every commodity at once. That keeps the way they
    move together. The average change is removed, so the paths assume no trend.
    """

    def __init__(self, market: Market, changes: pd.DataFrame, as_of: str, end: str, paths: int = 2000, seed: int = 7):
        self.real, self.as_of, self.paths = market, as_of, paths
        self.days = [d for d in pricing_days(as_of, end) if d > as_of]
        moves = np.log1p(changes.drop(columns="RBOB_US_GULF"))
        moves -= moves.mean()
        cols = {c: i for i, c in enumerate(moves.columns)}
        table, rng = moves.to_numpy(), np.random.default_rng(seed)
        self._log = {}
        for c in COMMODITIES:
            curve, m = market.curve(c, as_of), front_month(c, as_of)
            for month in [next_month(m, n) for n in range(6)]:
                self._log[c, month] = {as_of: np.full(paths, np.log(curve.price(month)))}
        previous = as_of
        for d in self.days:
            pick = table[rng.integers(0, len(table), paths)]
            for (c, month), prices in self._log.items():
                if month >= front_month(c, d):              # an expired contract keeps its last price
                    prices[d] = prices[previous] + pick[:, cols[column(c, month, d)]]
            previous = d

    def settle(self, commodity, month, day):
        if day <= self.as_of:
            return self.real.settle(commodity, month, day)
        return np.exp(self._log[commodity, month][day])

    def value(self, t: dict, day: str) -> np.ndarray:
        """What the counterparty would owe us (+) or we would owe them (-) on this deal, seen from `day`."""
        paid = pay_date(t)
        if day > paid:
            return np.zeros(self.paths)
        l = legs(t, day, self.settle)
        df = self.real.discount_factor(day, paid, self.as_of)
        if delivered(t, day):                               # the oil has moved: only the invoice is left
            return np.broadcast_to(df * l.cash, self.paths)
        k = bbl_factor(l.commodity)
        basis = self.real.location_basis(l.commodity, l.location, self.as_of)[0]
        total = l.cash + l.basis_bbl * basis
        for m, q in l.flat.items():
            total = total + q * k * (np.exp(self._log[l.commodity, m][day]) if day > self.as_of
                                     else self.real.curve(l.commodity, day).price(m))
        return np.broadcast_to(df * total, self.paths)


def net(values: list[np.ndarray], netting: bool) -> np.ndarray:
    """With a netting agreement gains and losses offset first. Without one, every gain counts and no loss helps."""
    stack = np.array(values)
    return np.maximum(stack.sum(0), 0) if netting else np.maximum(stack, 0).sum(0)


def profile(trades: list[dict], sim: SimulatedMarket, terms: pd.DataFrame, dates: list[str]) -> pd.DataFrame:
    """Expected exposure and 95% potential future exposure for each counterparty and date."""
    rows = []
    otc = [t for t in trades if t["deal_type"] != "FUTURE"]  # futures face the clearing house, settled every day
    for cpty in sorted({t["counterparty"] for t in otc}):
        own = [t for t in otc if t["counterparty"] == cpty]
        for d in dates:
            e = net([sim.value(t, d) for t in own], bool(terms.at[cpty, "netting"]))
            rows.append({"counterparty": cpty, "date": d, "expected": e.mean(), "pfe95": np.quantile(e, 0.95)})
    return pd.DataFrame(rows)


def cva(prof: pd.DataFrame, pd_1y: float, lgd: float, market: Market, as_of: str) -> float:
    """Sum over periods of: discounted average exposure x chance of default in the period x share lost."""
    d = prof.sort_values("date")
    years = (pd.to_datetime(d.date) - pd.Timestamp(as_of)).dt.days.to_numpy() / 365
    alive = (1 - pd_1y) ** years
    df = np.array([market.discount_factor(as_of, x) for x in d.date])
    ee = d.expected.to_numpy() * df
    return float(lgd * ((ee[1:] + ee[:-1]) / 2 * (alive[:-1] - alive[1:])).sum())


def summary(trades, prof, terms, market, as_of) -> pd.DataFrame:
    rows = []
    for cpty, p in prof.groupby("counterparty"):
        top = p.loc[p.pfe95.idxmax()]
        terms_ = terms.loc[cpty]
        rows.append({"counterparty": cpty, "today": p[p.date == as_of].expected.iloc[0], "peak_pfe95": top.pfe95,
                     "peak_date": top.date, "limit": terms_["limit"], "used_pct": 100 * top.pfe95 / terms_["limit"],
                     "cva": cva(p, terms_.pd_1y, terms_.lgd, market, as_of)})
    return pd.DataFrame(rows)


def weekly(as_of: str, end: str) -> list[str]:
    days = pd.date_range(as_of, end, freq="7D")
    good = np.busday_offset(days.values.astype("datetime64[D]"), 0, roll="forward", holidays=HOLIDAYS)
    return sorted({str(d) for d in good if str(d) <= end} | {as_of})
