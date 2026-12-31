"""A fictional desk in March 2024. All deals, names and prices are invented.

March 2024 is chosen because EIA publishes real NYMEX settlements for the first four contract months only up to
5 April 2024, so these deals can later be marked against a real forward curve.
"""
from .store import TradeStore

AS_OF = "2024-03-08"


def _t(ref, book, cpty, kind, side, cmdty, loc, qty, unit, traded, month, price=None, diff=None, window=None, tol=0):
    return dict(source_ref=ref, book=book, counterparty=cpty, deal_type=kind, side=side, commodity=cmdty,
                location=loc, quantity=qty, unit=unit, trade_date=traded, delivery_month=month,
                price_type="FIXED" if diff is None else "INDEX", fixed_price=price, differential=diff,
                price_unit="BBL" if cmdty in ("WTI", "BRENT") else "GAL",
                pricing_start=window[0] if window else None, pricing_end=window[1] if window else None,
                tolerance_pct=tol)


APR, MAY, JUN = ("2024-04-01", "2024-04-30"), ("2024-05-01", "2024-05-31"), ("2024-06-01", "2024-06-30")

DEALS = {
    # Crude book: a fixed-price purchase and its futures hedge
    "T001": _t("BRK-1001", "CRUDE", "Prairie Producers", "PHYSICAL", "BUY", "WTI", "CUSHING", 100_000, "BBL", "2024-03-01", "2024-05", 78.50),
    "T002": _t("EXC-2001", "CRUDE", "Clearing House", "FUTURE", "SELL", "WTI", "CUSHING", 100, "LOT", "2024-03-01", "2024-05", 78.60),
    # An import cargo priced off Brent, and an index-linked crude sale
    "T003": _t("BRK-1002", "CRUDE", "North Sea Trading", "PHYSICAL", "BUY", "BRENT", "US GULF", 500_000, "BBL", "2024-03-04", "2024-05", diff=1.20, window=("2024-04-15", "2024-04-19"), tol=5),
    "T004": _t("BRK-1003", "CRUDE", "Bayou Refining", "PHYSICAL", "SELL", "WTI", "HOUSTON", 50_000, "BBL", "2024-03-04", "2024-04", diff=1.50, window=APR),
    # A Brent-WTI spread
    "T005": _t("EXC-2002", "CRUDE", "Clearing House", "FUTURE", "BUY", "BRENT", "NORTH SEA", 50, "LOT", "2024-03-05", "2024-06", 81.90),
    "T006": _t("EXC-2003", "CRUDE", "Clearing House", "FUTURE", "SELL", "WTI", "CUSHING", 50, "LOT", "2024-03-05", "2024-06", 77.60),
    # Products book: a matched diesel hedge
    "T007": _t("BRK-1004", "PRODUCTS", "Harbor Fuels", "PHYSICAL", "SELL", "ULSD", "NY HARBOR", 2_100_000, "GAL", "2024-03-05", "2024-04", 2.70, tol=5),
    "T008": _t("EXC-2004", "PRODUCTS", "Clearing House", "FUTURE", "BUY", "ULSD", "NY HARBOR", 50, "LOT", "2024-03-05", "2024-04", 2.66),
    # A gasoline hedge that is wrong in both place and month
    "T009": _t("BRK-1005", "PRODUCTS", "Bayou Refining", "PHYSICAL", "BUY", "RBOB", "US GULF", 1_050_000, "GAL", "2024-03-06", "2024-04", 2.48),
    "T010": _t("EXC-2005", "PRODUCTS", "Clearing House", "FUTURE", "SELL", "RBOB", "NY HARBOR", 25, "LOT", "2024-03-06", "2024-05", 2.56),
    # Swaps
    "T011": _t("OTC-3001", "PRODUCTS", "Union Bank", "SWAP", "BUY", "ULSD", "NY HARBOR", 1_050_000, "GAL", "2024-03-07", "2024-05", 2.62, window=MAY),
    "T012": _t("OTC-3002", "CRUDE", "Union Bank", "SWAP", "SELL", "WTI", "CUSHING", 25_000, "BBL", "2024-03-07", "2024-06", 77.40, window=JUN),
    "T013": _t("OTC-3003", "PRODUCTS", "Union Bank", "SWAP", "SELL", "RBOB", "NY HARBOR", 4_200_000, "GAL", "2024-03-07", "2024-05", 2.55, window=MAY),
}


def build(path: str = ":memory:") -> TradeStore:
    s = TradeStore(path)
    for name, kind in [("Prairie Producers", "PRODUCER"), ("North Sea Trading", "TRADER"), ("Bayou Refining", "REFINER"),
                       ("Harbor Fuels", "TRADER"), ("Union Bank", "BANK"), ("Clearing House", "CLEARER")]:
        s.add_counterparty(name, kind)
    for tid, deal in DEALS.items():
        s.capture(tid, deal, "trader1", f"{deal['trade_date']}T10:00:00")
    for tid, deal in DEALS.items():
        if tid not in ("T011", "T013"):                     # T011 is still waiting for its confirmation
            s.act(tid, "CONFIRM", "middle_office", f"{deal['trade_date']}T16:00:00")
    s.act("T013", "CANCEL", "trader1", "2024-03-07T10:20:00", "Fat finger: 4.2m gal entered instead of 0.42m")
    s.act("T007", "SCHEDULE", "scheduler", "2024-03-08T09:00:00")
    s.amend("T012", {"quantity": 30_000}, "trader1", "2024-03-08T11:00:00", "Counterparty agreed larger volume")
    s.act("T012", "CONFIRM", "middle_office", "2024-03-08T15:00:00")
    return s
