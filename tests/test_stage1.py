import sqlite3
from datetime import date

import pytest

from barreliq.contracts import expiry, to_bbl
from barreliq.lifecycle import LifecycleError
from barreliq.seed import AS_OF, DEALS, build


@pytest.fixture
def s():
    return build()


def test_units():
    assert to_bbl(42_000, "GAL") == 1_000
    assert to_bbl(3, "LOT", "RBOB") == to_bbl(3, "LOT", "WTI") == 3_000


@pytest.mark.parametrize("cmdty, month, expected", [
    ("WTI", "2024-04", date(2024, 3, 20)),
    ("WTI", "2024-05", date(2024, 4, 22)),
    ("WTI", "2024-06", date(2024, 5, 21)),    # 25 May is a Saturday
    ("RBOB", "2024-04", date(2024, 3, 28)),   # 29 March is Good Friday
    ("ULSD", "2024-05", date(2024, 4, 30)),
    ("BRENT", "2024-05", date(2024, 3, 28)),
    ("BRENT", "2024-06", date(2024, 4, 30)),
])
def test_expiry(cmdty, month, expected):
    assert expiry(cmdty, month) == expected


def test_sql_and_python_agree_on_signed_barrels(s):
    for r in s.blotter().itertuples():
        sign = 1 if r.side == "BUY" else -1
        assert r.signed_bbl == pytest.approx(sign * to_bbl(r.quantity, r.unit, r.commodity))


def test_positions_by_hand(s):
    p = s.positions(AS_OF).set_index(["book", "commodity", "location", "delivery_month"])
    hedged = p.loc[("CRUDE", "WTI", "CUSHING", "2024-05")]
    assert (hedged.physical_bbl, hedged.paper_bbl, hedged.flat_price_bbl) == (100_000, -100_000, 0)
    cargo = p.loc[("CRUDE", "BRENT", "US GULF", "2024-05")]
    assert (cargo.physical_bbl, cargo.flat_price_bbl) == (500_000, 0)       # index-linked: barrels, no flat price
    assert p.loc[("CRUDE", "WTI", "CUSHING", "2024-06")].flat_price_bbl == -80_000    # -50 lots and amended swap
    assert p.loc[("PRODUCTS", "ULSD", "NY HARBOR", "2024-04")].flat_price_bbl == 0
    # gasoline: flat in total, but two open rows because place and month differ
    assert p.loc[("PRODUCTS", "RBOB", "US GULF", "2024-04")].flat_price_bbl == 25_000
    assert p.loc[("PRODUCTS", "RBOB", "NY HARBOR", "2024-05")].flat_price_bbl == -25_000   # T013 cancelled


def test_amend_keeps_the_old_version(s):
    rows = s.db.execute("SELECT version, quantity FROM trades WHERE trade_id='T012' ORDER BY version").fetchall()
    assert [tuple(r) for r in rows] == [(1, 25_000), (2, 30_000)]
    assert list(s.history("T012").new_status) == ["CAPTURED", "CONFIRMED", "CAPTURED", "CONFIRMED"]


@pytest.mark.parametrize("sql", ["UPDATE trades SET quantity = 1", "DELETE FROM trades",
                                 "UPDATE trade_events SET user = 'x'", "DELETE FROM trade_events"])
def test_history_cannot_be_rewritten(s, sql):
    with pytest.raises(sqlite3.IntegrityError):
        s.db.execute(sql)


def test_illegal_transitions(s):
    for tid, action in [("T001", "INVOICE"), ("T013", "CONFIRM"), ("T002", "SCHEDULE"), ("T001", "CONFIRM")]:
        with pytest.raises(LifecycleError):
            s.act(tid, action, "someone", "2024-03-08T17:00:00", "x")
    with pytest.raises(LifecycleError):
        s.amend("T013", {"quantity": 1}, "trader1", "2024-03-08T17:00:00", "x")


def test_trader_cannot_confirm_own_trade(s):
    with pytest.raises(LifecycleError, match="cannot confirm"):
        s.act("T011", "CONFIRM", "trader1", "2024-03-08T17:00:00")


def test_late_steps_need_the_settlement_module(s):
    for action in ["ACTUALIZE", "INVOICE", "SETTLE"]:           # these also need a quantity, a bill or money
        with pytest.raises((ValueError, LifecycleError)):
            s.act("T007", action, "ops", "2024-04-30T17:00:00")
    assert s.get("T007")["status"] == "SCHEDULED"


def test_duplicate_reference_rejected_and_nothing_saved(s):
    with pytest.raises(sqlite3.IntegrityError):
        s.capture("T099", DEALS["T001"], "trader1", "2024-03-08T17:00:00")
    with pytest.raises(KeyError):
        s.get("T099")


@pytest.mark.parametrize("base, change, error", [
    ("T001", {"quantity": -5}, sqlite3.IntegrityError),
    ("T001", {"counterparty": "Nobody"}, sqlite3.IntegrityError),
    ("T001", {"fixed_price": None}, sqlite3.IntegrityError),
    ("T001", {"differential": 1.0}, sqlite3.IntegrityError),
    ("T011", {"pricing_start": None, "pricing_end": None}, sqlite3.IntegrityError),
    ("T007", {"price_unit": "BBL"}, ValueError),                       # USD/gal product booked as USD/bbl
    ("T002", {"quantity": 1.5}, ValueError),
    ("T002", {"trade_date": "2024-04-23"}, ValueError),                # May WTI expired on 22 April
    ("T001", {"trade_date": "2024-06-03"}, ValueError),
])
def test_bad_trades_rejected(s, base, change, error):
    with pytest.raises(error):
        s.capture("T099", DEALS[base] | {"source_ref": "NEW"} | change, "trader1", "2024-03-08T17:00:00")


def test_positions_refuse_once_pricing_has_started(s):
    with pytest.raises(NotImplementedError):
        s.positions("2024-04-02")


def test_rebuild_is_deterministic():
    assert list(build().db.iterdump()) == list(build().db.iterdump())
