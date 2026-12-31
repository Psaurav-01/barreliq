"""Real market prices and the forward curves built from them.

WTI, RBOB, ULSD  EIA daily NYMEX settlements for the four nearest contract months.
Brent            one real price (the nearest Brent future, Yahoo BZ=F). Later months = WTI month + today's Brent-WTI gap.
Beyond month 4   the last month-to-month step is repeated.
After 5 April   EIA's curve stops. Market(extended=True) goes on with the real nearest contract (Yahoo) and keeps the last
                real month-to-month steps for later months, flagged DERIVED. Roll-day settlements come from news reports.
Every curve point carries a quality flag that says which of these it is.
"""
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from .contracts import CONTRACTS, GAL_PER_BBL, HOLIDAYS, ONE_MONTH, expiry

ROOT = Path(__file__).resolve().parent.parent.parent
MAX_STALE_DAYS = 4          # covers a long weekend; anything older is an error
BASIS_WINDOW = 10           # trading days averaged for the US Gulf gasoline differential


def bbl_factor(commodity: str) -> float:
    """Turns a quoted price into USD per barrel."""
    return GAL_PER_BBL if CONTRACTS[commodity].unit == "GAL" else 1.0


def next_month(month: str, n: int = 1) -> str:
    return str(np.datetime64(month, "M") + n * ONE_MONTH)


def front_month(commodity: str, day: str) -> str:
    """The nearest contract that has not expired. A contract still trades on its expiry day."""
    d, month = date.fromisoformat(day), day[:7]
    while expiry(commodity, month) < d:
        month = next_month(month)
    return month


def pricing_days(start: str, end: str) -> list[str]:
    days = np.arange(np.datetime64(start), np.datetime64(end) + np.timedelta64(1, "D"))
    return [str(d) for d in days[np.is_busday(days, holidays=HOLIDAYS)]]


@dataclass(frozen=True)
class Curve:
    """Prices by contract month for one commodity on one day, in the exchange's own unit."""
    commodity: str
    as_of: str
    points: pd.DataFrame            # index month; columns price, quality, source

    def point(self, month: str) -> pd.Series:
        first, last = self.points.index[0], self.points.index[-1]
        if month < first:
            raise KeyError(f"{self.commodity} {month} has expired by {self.as_of}")
        if month <= last:
            return self.points.loc[month]
        steps = int((np.datetime64(month, "M") - np.datetime64(last, "M")) / ONE_MONTH)
        step = self.points.price.iloc[-1] - self.points.price.iloc[-2]
        return pd.Series({"price": self.points.price.iloc[-1] + steps * step, "quality": "EXTRAPOLATED",
                          "source": f"last step {step:+.3f} repeated {steps}x"})

    def price(self, month: str) -> float:
        return float(self.point(month).price)


class Market:
    def __init__(self, raw: Path = ROOT / "data" / "raw", assumptions: Path = ROOT / "data" / "assumptions",
                 extended: bool = False):
        def read(stem):
            files = sorted(Path(raw).glob(f"{stem}_*.csv"))
            if not files:
                raise FileNotFoundError(f"no {stem}_*.csv in {raw}: run scripts/fetch_market_data.py")
            return pd.read_csv(files[-1], index_col="date", parse_dates=True)
        self.futures, self.spot, self.brent = read("eia_futures"), read("eia_spot"), read("yahoo_brent")
        self.sofr = read("sofr")["SOFR"].dropna()
        self.assumed = pd.read_csv(Path(assumptions) / "market_differentials.csv").set_index(["commodity", "location"])
        self._curves: dict = {}
        self.front = read("yahoo_front").rename(columns={"HO": "ULSD"}) if extended else None
        if extended:                                 # Yahoo stores floats such as 82.68999: back to the exchange's tick
            self.front, self.brent = self.front.round({"WTI": 2, "RBOB": 4, "ULSD": 4}), self.brent.round(2)
        self.rolls = pd.read_csv(sorted(Path(raw).glob("roll_settlements_*.csv"))[-1]) if extended else None

    @staticmethod
    def _latest(data, as_of: str, what: str):
        """Last row on or before as_of, and whether it is older than as_of. Never looks ahead."""
        past = data.loc[:as_of].dropna()
        if past.empty or (pd.Timestamp(as_of) - past.index[-1]).days > MAX_STALE_DAYS:
            raise ValueError(f"no usable {what} price for {as_of}")
        return past.iloc[-1], past.index[-1].date().isoformat()

    def curve(self, commodity: str, as_of: str) -> Curve:
        key = (commodity, as_of)
        if key not in self._curves:
            c = self._brent_curve(as_of) if commodity == "BRENT" else self._nymex_curve(commodity, as_of)
            if self.rolls is not None:
                for r in self.rolls[(self.rolls.commodity == commodity) & (self.rolls.date == as_of)].itertuples():
                    c.points.loc[r.month] = (r.price, "EXCHANGE", r.source)
            self._curves[key] = c
        return self._curves[key]

    def _nymex_curve(self, commodity: str, as_of: str) -> Curve:
        columns = [f"{commodity}_{n}" for n in range(1, 5)]
        if self.front is not None and pd.Timestamp(as_of) > self.futures[columns].dropna().index[-1]:
            return self._extended_curve(commodity, as_of, self.futures[columns].dropna().iloc[-1])
        row, used = self._latest(self.futures[columns], as_of, commodity)
        first = front_month(commodity, used)
        pts = pd.DataFrame({"price": row.values, "quality": "EXCHANGE" if used == as_of else "STALE",
                            "source": f"EIA NYMEX settlement {used}"},
                           index=[next_month(first, n) for n in range(4)])
        return Curve(commodity, as_of, pts[pts.index >= front_month(commodity, as_of)])

    def _extended_curve(self, commodity: str, as_of: str, last: pd.Series) -> Curve:
        front, used = self._latest(self.front[commodity], as_of, commodity)
        first = front_month(commodity, used)
        rows = {first: (float(front), "EXCHANGE" if used == as_of else "STALE", f"Yahoo front month {used}")}
        rows |= {next_month(first, n): (float(front + last.iloc[n] - last.iloc[0]), "DERIVED",
                                        f"front + step of {last.name.date()}") for n in range(1, 4)}
        pts = pd.DataFrame.from_dict(rows, orient="index", columns=["price", "quality", "source"])
        return Curve(commodity, as_of, pts[pts.index >= front_month(commodity, as_of)])

    def _brent_curve(self, as_of: str) -> Curve:
        front, used = self._latest(self.brent["BRENT_FRONT"], as_of, "BRENT")
        wti = self.curve("WTI", used)
        first = front_month("BRENT", used)
        gap = front - wti.price(first)
        rows = {first: (front, "EXCHANGE" if used == as_of else "STALE", f"Yahoo BZ=F {used}")}
        rows |= {m: (wti.price(m) + gap, "DERIVED", f"WTI {m} + Brent-WTI gap {gap:+.2f}")
                 for m in wti.points.index if m > first}
        pts = pd.DataFrame.from_dict(rows, orient="index", columns=["price", "quality", "source"])
        return Curve("BRENT", as_of, pts[pts.index >= front_month("BRENT", as_of)])

    def settle(self, commodity: str, month: str, day: str) -> float:
        """Settlement of one contract on one day: used for index fixings and final futures settlement."""
        return self.curve(commodity, day).price(month)

    def location_basis(self, commodity: str, location: str, as_of: str) -> tuple[float, str]:
        """USD per barrel over the exchange price at this location, and where the number comes from."""
        if (commodity, location) in {("WTI", "CUSHING"), ("RBOB", "NY HARBOR"), ("ULSD", "NY HARBOR"),
                                     ("BRENT", "NORTH SEA")}:
            return 0.0, "contract delivery point"
        if (commodity, location) == ("RBOB", "US GULF"):
            gap = (self.spot.GASOLINE_USGC - self.spot.GASOLINE_NYH).dropna().loc[:as_of].iloc[-BASIS_WINDOW:]
            self._latest(gap, as_of, "US Gulf gasoline")
            return float(gap.mean()) * GAL_PER_BBL, f"EIA spot, US Gulf minus New York, {BASIS_WINDOW}-day average"
        if (commodity, location) in self.assumed.index:
            return float(self.assumed.loc[(commodity, location), "usd_per_bbl"]), "INVENTED assumption"
        raise KeyError(f"no location basis for {commodity} at {location}")

    def discount_factor(self, as_of: str, pay_date: str, rate_date: str | None = None) -> float:
        """Simple interest at one flat SOFR rate, actual days over 360."""
        rate, _ = self._latest(self.sofr, rate_date or as_of, "SOFR")
        days = max((date.fromisoformat(pay_date) - date.fromisoformat(as_of)).days, 0)
        return 1 / (1 + rate / 100 * days / 360)
