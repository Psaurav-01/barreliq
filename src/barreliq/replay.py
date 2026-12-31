"""Run the desk from 8 March to 8 July 2024, until every deal is delivered, billed, paid and closed.

Prices are real (see market.py). The new deals, quantities, delays and mistakes are invented. Deals after 8 March:
  physical deals that buy what was sold and sell what was bought, so the tanks end empty. WTI, gasoline and diesel at
  that day's EIA spot price; at Houston and for the cargo, the reference price plus the assumed local premium
  futures that hedge the cargo while it is being priced, move hedges to the next month, and close them on delivery
"""
from collections import defaultdict

from . import settlement as st
from .market import Market, pricing_days
from .seed import AS_OF, _t, build

END = "2024-07-08"
TRADER, OPS, BACK, CONTROL = "trader1", "scheduler", "back_office", "controller"


def run(market: Market | None = None, until: str = END):
    market = market or Market(extended=True)
    s, todo = build(), defaultdict(list)
    for name, kind in [("Gulf Coast Marketing", "TRADER"), ("Atlantic Supply", "TRADER")]:
        s.add_counterparty(name, kind)
    s.act("T011", "CONFIRM", "middle_office", "2024-03-12T10:00:00")
    spot = lambda col, day: float(market.spot[col].dropna().loc[day])               # noqa: E731
    front = lambda c, m, day: round(market.settle(c, m, day), 4)                    # noqa: E731
    terms, refs = st.load_terms(), iter(range(3001, 4000))

    def deal(day, tid, cpty, kind, side, cmdty, loc, qty, unit, month, price):
        book = "CRUDE" if cmdty in ("WTI", "BRENT") else "PRODUCTS"
        s.capture(tid, _t(f"RUN-{next(refs)}", book, cpty, kind, side, cmdty, loc, qty, unit, day, month, price),
                  TRADER, f"{day}T10:00:00")
        s.act(tid, "CONFIRM", "middle_office", f"{day}T11:00:00")

    def future(day, tid, side, cmdty, lots, month):
        loc = {"WTI": "CUSHING", "BRENT": "NORTH SEA"}.get(cmdty, "NY HARBOR")
        deal(day, tid, "Clearing House", "FUTURE", side, cmdty, loc, lots, "LOT", month, front(cmdty, month, day))

    def deliver(day, tid, loaded, outturn=None, note=None):
        st.actualize(s, tid, loaded, outturn or loaded, OPS, f"{day}T11:45:00", terms.get(tid), note)

    def spot_deal(day, tid, cpty, side, cmdty, loc, qty, unit, price):
        """A deal done and delivered the same day, to empty or fill the tank."""
        deal(day, tid, cpty, "PHYSICAL", side, cmdty, loc, qty, unit, day[:7], price)
        st.plan(s, tid, day, OPS, f"{day}T11:30:00")
        deliver(day, tid, qty)

    def at(day, *steps):
        todo[day] += steps

    def bill(day, tid, inv, kind="FINAL", **kw):
        at(day, lambda: st.invoice(s, market, tid, inv, kind, day, BACK, **kw))

    def paid(day, inv, amount=None):
        at(day, lambda: st.pay(s, inv, day, f"BANK-{inv}-{day}", CONTROL, amount))

    def close(day, tid, by=None):                                                    # runs after the day's margin
        closing[day].append((tid, by))
    closing = defaultdict(list)

    # ---- plans
    for day, tid, date in [("2024-04-03", "T004", "2024-04-10"), ("2024-04-03", "T007", "2024-04-11"),
                           ("2024-04-08", "T009", "2024-04-22"), ("2024-04-19", "T003", "2024-05-06"),
                           ("2024-05-01", "T001", "2024-05-15")]:
        at(day, lambda tid=tid, date=date, day=day: st.plan(s, tid, date, OPS, f"{day}T09:00:00"))
    at("2024-04-12", lambda: st.plan(s, "T007", "2024-04-18", OPS, "2024-04-12T09:00:00", "barge held up by weather"))
    at("2024-05-06", lambda: st.plan(s, "T003", "2024-05-09", OPS, "2024-05-06T09:00:00", "berth occupied"))
    close("2024-03-28", "T008")

    # ---- T004: crude sale delivered before its price is known, so billed twice
    at("2024-04-10",
       lambda: spot_deal("2024-04-10", "T014", "Prairie Producers", "BUY", "WTI", "HOUSTON", 50_000, "BBL",
                         round(spot("WTI", "2024-04-10") + market.location_basis("WTI", "HOUSTON", "2024-04-10")[0], 4)),
       lambda: deliver("2024-04-10", "T004", 50_000))
    bill("2024-04-11", "T014", "PRA-771")
    bill("2024-04-11", "T004", "BQ-101", "PROVISIONAL")
    paid("2024-04-18", "BQ-101")
    bill("2024-05-01", "T004", "BQ-102")
    paid("2024-05-20", "PRA-771")
    paid("2024-05-20", "BQ-102")                             # prices fell after the provisional bill: we pay some back

    # ---- T003: the cargo. Hedged as each day is priced, hedge moved to July, closed when the oil is sold
    for n, day in enumerate(pricing_days("2024-04-15", "2024-04-19")):
        at(day, lambda day=day, n=n: future(day, f"T{15 + n:03}", "SELL", "BRENT", 100, "2024-06"))
    at("2024-04-30", lambda: future("2024-04-30", "T024", "BUY", "BRENT", 500, "2024-06"),
       lambda: future("2024-04-30", "T025", "SELL", "BRENT", 500, "2024-07"))
    for tid in ["T005", "T015", "T016", "T017", "T018", "T019", "T024"]:
        close("2024-04-30", tid)                             # June Brent expires
    at("2024-05-09", lambda: deliver("2024-05-09", "T003", 512_000, 508_400, "loss 0.70% against 0.5% allowed"),
       lambda: spot_deal("2024-05-09", "T027", "Gulf Coast Marketing", "SELL", "BRENT", "US GULF", 508_400, "BBL",
                         round(front("BRENT", "2024-07", "2024-05-09")
                               + market.location_basis("BRENT", "US GULF", "2024-05-09")[0], 4)),
       lambda: future("2024-05-09", "T028", "BUY", "BRENT", 500, "2024-07"))
    close("2024-05-09", "T025", "T028")
    close("2024-05-09", "T028", "T025")
    wrong = sum(front("BRENT", "2024-06", d) for d in pricing_days("2024-04-15", "2024-04-18")) / 4 + 1.20
    bill("2024-05-10", "T003", "NST-88", quantity=512_000, price=wrong)          # last pricing day missed, full loaded quantity
    bill("2024-05-14", "T003", "NST-88R", replaces="NST-88")
    bill("2024-05-10", "T027", "BQ-103")
    paid("2024-06-20", "NST-88R")
    paid("2024-06-20", "BQ-103")

    # ---- T007: diesel delivered a week late, paid $25 short
    at("2024-04-18", lambda: spot_deal("2024-04-18", "T020", "Atlantic Supply", "BUY", "ULSD", "NY HARBOR", 2_127_300, "GAL",
                                       spot("ULSD_NYH", "2024-04-18")),
       lambda: deliver("2024-04-18", "T007", 2_127_300, note="1.3% over, inside the 5% tolerance"))
    bill("2024-04-19", "T007", "BQ-104")
    bill("2024-04-19", "T020", "ATL-310")
    paid("2024-05-20", "BQ-104", round(2_127_300 * 2.70 - 25, 2))
    at("2024-05-21", lambda: st.write_off(s, "BQ-104", "2024-05-21", CONTROL, "customer's bank took a transfer fee"))
    paid("2024-05-20", "ATL-310")

    # ---- T009 gasoline, and its hedge T010 closed the same day
    at("2024-04-22", lambda: deliver("2024-04-22", "T009", 1_050_000),
       lambda: spot_deal("2024-04-22", "T021", "Gulf Coast Marketing", "SELL", "RBOB", "US GULF", 1_050_000, "GAL",
                         spot("GASOLINE_USGC", "2024-04-22")),
       lambda: future("2024-04-22", "T022", "BUY", "RBOB", 25, "2024-05"))
    close("2024-04-22", "T010", "T022")
    close("2024-04-22", "T022", "T010")
    bill("2024-04-23", "T009", "BAY-52")
    bill("2024-04-23", "T021", "BQ-105")
    paid("2024-05-20", "BAY-52")
    paid("2024-05-22", "BQ-105")                             # two days late

    # ---- T001 crude: hedge T002 expires before delivery and is replaced by June
    at("2024-04-22", lambda: future("2024-04-22", "T023", "SELL", "WTI", 100, "2024-06"))
    close("2024-04-22", "T002")
    at("2024-05-15", lambda: deliver("2024-05-15", "T001", 100_000),
       lambda: spot_deal("2024-05-15", "T029", "Gulf Coast Marketing", "SELL", "WTI", "CUSHING", 100_000, "BBL",
                         spot("WTI", "2024-05-15")),
       lambda: future("2024-05-15", "T030", "BUY", "WTI", 100, "2024-06"))
    close("2024-05-15", "T023", "T030")
    close("2024-05-15", "T030", "T023")
    bill("2024-05-16", "T001", "PRA-802")
    bill("2024-05-16", "T029", "BQ-106")
    paid("2024-06-20", "PRA-802")
    paid("2024-06-20", "BQ-106")

    # ---- the Brent-WTI spread: when the Brent side expires, close the WTI side too
    at("2024-04-30", lambda: future("2024-04-30", "T026", "BUY", "WTI", 50, "2024-06"))
    close("2024-04-30", "T006", "T026")
    close("2024-04-30", "T026", "T006")

    # ---- swaps: one net payment five business days after the averaging month
    bill("2024-06-03", "T011", "UB-11", "SWAP")
    paid("2024-06-07", "UB-11")
    bill("2024-07-01", "T012", "UB-12", "SWAP")
    paid("2024-07-08", "UB-12")

    days = [d for d in pricing_days("2024-03-01", until)]
    for day in days:
        for step in todo[day]:
            step()
        st.margin(s, market, day)
        for tid, by in closing[day]:
            st.settle(s, tid, f"{day}T17:00:00", "clearing", by)
        for t in s.trades_on(day):                           # close every deal whose bill has just been cleared
            if t["deal_type"] != "FUTURE" and _fully_paid(s, t["trade_id"]):
                st.settle(s, t["trade_id"], f"{day}T18:00:00", CONTROL)
    return s, market, [d for d in days if d >= AS_OF]


def _fully_paid(s, tid) -> bool:
    row = s.db.execute("SELECT i.amount_usd - (SELECT COALESCE(SUM(clears_usd), 0) FROM cash_ledger c "
                       "WHERE c.invoice_id = i.invoice_id) AS still_open FROM invoices i WHERE trade_id = ? "
                       "AND status = 'MATCHED' AND kind <> 'PROVISIONAL'", (tid,)).fetchone()
    return row is not None and abs(row["still_open"]) < st.CENT
