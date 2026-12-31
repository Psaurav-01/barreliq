"""Futures contract specifications, unit conversion and expiry dates.

Sources: NYMEX rulebook chapter 200 (WTI), ICE product 219 (Brent), EIA futures definitions (heating oil).
RBOB uses the same last-business-day rule as ULSD.
"""
from dataclasses import dataclass
from datetime import date

import numpy as np

GAL_PER_BBL = 42.0
ONE_MONTH = np.timedelta64(1, "M")

# US exchange holidays that matter for 2024 expiries. Extend this list before using other years.
HOLIDAYS = np.array(["2024-01-01", "2024-01-15", "2024-02-19", "2024-03-29", "2024-05-27", "2024-06-19",
                     "2024-07-04", "2024-09-02", "2024-11-28", "2024-12-25"], dtype="datetime64[D]")


@dataclass(frozen=True)
class Contract:
    commodity: str
    exchange: str
    lot_size: float      # in `unit`
    unit: str            # BBL or GAL; prices are quoted in USD per this unit

    @property
    def bbl_per_lot(self) -> float:
        return to_bbl(self.lot_size, self.unit)


CONTRACTS = {
    "WTI": Contract("WTI", "NYMEX", 1_000, "BBL"),
    "BRENT": Contract("BRENT", "ICE", 1_000, "BBL"),
    "RBOB": Contract("RBOB", "NYMEX", 42_000, "GAL"),
    "ULSD": Contract("ULSD", "NYMEX", 42_000, "GAL"),
}


def to_bbl(quantity: float, unit: str, commodity: str | None = None) -> float:
    """Convert BBL, GAL or LOT to barrels. LOT needs the commodity, because lot sizes differ."""
    if unit == "BBL":
        return quantity
    if unit == "GAL":
        return quantity / GAL_PER_BBL
    if unit == "LOT":
        if commodity is None:
            raise ValueError("LOT needs a commodity")
        return quantity * CONTRACTS[commodity].bbl_per_lot
    raise ValueError(f"unknown unit {unit!r}")


def expiry(commodity: str, month: str) -> date:
    """Last trading day of the futures contract for delivery month 'YYYY-MM'."""
    m = np.datetime64(month, "M")
    if m < np.datetime64("2024-02") or m > np.datetime64("2024-12"):
        raise ValueError(f"holiday calendar only covers 2024 expiries, got {month}")
    if commodity == "WTI":
        # 3 business days before the 25th of the prior month; if the 25th is not a business day,
        # 3 business days before the last business day preceding it
        d25 = (m - ONE_MONTH).astype("datetime64[D]") + np.timedelta64(24, "D")
        anchor = np.busday_offset(d25, 0, roll="backward", holidays=HOLIDAYS)
        d = np.busday_offset(anchor, -3, holidays=HOLIDAYS)
    elif commodity in ("RBOB", "ULSD"):
        d = np.busday_offset(m.astype("datetime64[D]"), -1, roll="forward", holidays=HOLIDAYS)
    elif commodity == "BRENT":
        # last business day of the second month before the contract month
        d = np.busday_offset((m - ONE_MONTH).astype("datetime64[D]"), -1, roll="forward", holidays=HOLIDAYS)
    else:
        raise ValueError(f"unknown commodity {commodity!r}")
    return d.astype(object)
