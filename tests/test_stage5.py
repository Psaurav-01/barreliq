"""Stage 5: delivery, invoices, cash, reconciliation and the full run to the last payment."""
import sqlite3

import pytest

from barreliq import pnl, replay, settlement as st
from barreliq.lifecycle import LifecycleError
from barreliq.market import Market, front_month, pricing_days
from barreliq.seed import build
from barreliq.valuation import value


@pytest.fixture(scope="module")
def market():
    return Market(extended=True)


@pytest.fixture(scope="module")
def done(market):
    return replay.run(market)


@pytest.fixture
def s():
    return build()                                              # 8 March: T007 is SCHEDULED


def deliver_t007(s, loaded=2_100_000, outturn=None):
    st.actualize(s, "T007", loaded, outturn or loaded, "ops", "2024-04-18T12:00:00")


# ---- prices after 5 April
def test_yahoo_front_month_equals_eia_settlement(market):
    for c in ("WTI", "RBOB", "ULSD"):
        gap = (market.front[c] - market.futures[f"{c}_1"]).dropna().loc["2023-01-01":"2024-04-05"]
        assert len(gap) > 300 and gap.abs().max() < 0.0006          # EIA prints three decimals


def test_extended_curve_uses_real_front_and_flags_the_rest(market):
    c = market.curve("WTI", "2024-05-15")
    assert c.points.index[0] == "2024-06" and c.price("2024-06") == 78.63
    assert list(c.points.quality) == ["EXCHANGE"] + ["DERIVED"] * 3
    assert market.curve("BRENT", "2024-04-30").price("2024-07") == 86.33       # published roll-day settlement
    with pytest.raises(ValueError):
        Market().curve("WTI", "2024-05-15")                                    # the default market still refuses


# ---- delivery
def test_quantity_outside_tolerance_is_refused_and_nothing_saved(s):
    with pytest.raises(ValueError, match="outside"):
        deliver_t007(s, 2_210_000)
    assert s.get("T007")["status"] == "SCHEDULED" and st.table(s, "deliveries").empty


def test_cannot_deliver_twice_or_before_scheduling(s):
    deliver_t007(s)
    with pytest.raises(LifecycleError):
        deliver_t007(s)
    with pytest.raises(LifecycleError):
        st.actualize(s, "T001", 100_000, 100_000, "ops", "2024-05-15T12:00:00")


@pytest.mark.parametrize("outturn, paid", [(511_000, 512_000), (509_440, 512_000), (508_400, 510_960)])
def test_loss_allowance(outturn, paid):
    assert st.payable_bbl(512_000, outturn, {"pay_on": "BILL_OF_LADING", "allowed_loss_pct": 0.5}) == pytest.approx(paid)
    assert st.payable_bbl(512_000, outturn, None) == outturn


def test_delay_keeps_the_old_date(s):
    st.plan(s, "T007", "2024-04-11", "ops", "2024-04-03T09:00:00")
    st.plan(s, "T007", "2024-04-18", "ops", "2024-04-12T09:00:00", "weather")
    assert list(st.table(s, "deliveries").delivery_date) == ["2024-04-11", "2024-04-18"]
    assert "DELIVERY MOVED" in st.exceptions(s, "2024-04-12").problem.tolist()
    assert "DELIVERY LATE" in st.exceptions(s, "2024-04-19").problem.tolist()


# ---- invoices and payments
def test_wrong_invoice_is_kept_but_cannot_be_paid(s, market):
    deliver_t007(s)
    assert st.invoice(s, market, "T007", "A1", "FINAL", "2024-04-19", "back", price=2.75) == "DISPUTED"
    assert s.get("T007")["status"] == "ACTUALIZED"
    with pytest.raises(LifecycleError, match="disputed"):
        st.pay(s, "A1", "2024-05-20", "X1", "boss")
    assert st.invoice(s, market, "T007", "A2", "FINAL", "2024-04-19", "back", replaces="A1") == "MATCHED"
    assert "INVOICE DISPUTED" not in st.exceptions(s, "2024-04-19").problem.tolist()


def test_final_invoice_waits_for_the_last_pricing_day(s, market):
    st.plan(s, "T004", "2024-04-10", "ops", "2024-04-03T09:00:00")
    st.actualize(s, "T004", 50_000, 50_000, "ops", "2024-04-10T12:00:00")
    with pytest.raises(ValueError, match="pricing is not finished"):
        st.invoice(s, market, "T004", "B1", "FINAL", "2024-04-11", "back")
    st.invoice(s, market, "T004", "B1", "PROVISIONAL", "2024-04-11", "back")
    row = st.table(s, "invoices").iloc[0]
    known = [market.settle("WTI", front_month("WTI", d), d) for d in pricing_days("2024-04-01", "2024-04-11")]
    assert row.price == pytest.approx(sum(known) / len(known) + 1.50)


def test_payment_controls(s, market):
    deliver_t007(s)
    st.invoice(s, market, "T007", "A1", "FINAL", "2024-04-19", "back")
    with pytest.raises(ValueError, match="does not fit"):
        st.pay(s, "A1", "2024-05-20", "X1", "boss", 5_670_001)
    st.pay(s, "A1", "2024-05-20", "X1", "boss", 5_669_975)
    with pytest.raises(LifecycleError, match="25.00 open"):
        st.settle(s, "T007", "2024-05-20T18:00:00", "boss")
    with pytest.raises(sqlite3.IntegrityError):                 # same bank reference again
        st.pay(s, "A1", "2024-05-20", "X1", "boss")
    st.write_off(s, "A1", "2024-05-21", "boss", "fee")
    st.settle(s, "T007", "2024-05-21T18:00:00", "boss")
    assert s.get("T007")["status"] == "SETTLED"


def test_large_gap_cannot_be_written_off(s, market):
    deliver_t007(s)
    st.invoice(s, market, "T007", "A1", "FINAL", "2024-04-19", "back")
    st.pay(s, "A1", "2024-05-20", "X1", "boss", 5_600_000)
    with pytest.raises(ValueError, match="written off"):
        st.write_off(s, "A1", "2024-05-21", "boss", "too big")


def test_person_who_booked_the_bill_cannot_pay_it(market):
    s, _, _ = replay.run(market, until="2024-05-17")
    with pytest.raises(LifecycleError, match="cannot release"):
        st.pay(s, "BAY-52", "2024-05-20", "X1", "back_office")


def test_unconfirmed_swap_cannot_be_settled(s, market):
    with pytest.raises(LifecycleError):
        st.invoice(s, market, "T011", "U1", "SWAP", "2024-06-03", "back")


def test_future_closes_only_at_expiry_or_against_its_opposite(s, market):
    st.margin(s, market, "2024-03-08")
    with pytest.raises(LifecycleError, match="still trading"):
        st.settle(s, "T002", "2024-03-08T17:00:00", "clearing")
    with pytest.raises(ValueError, match="does not close"):
        st.settle(s, "T002", "2024-03-08T17:00:00", "clearing", "T006")


@pytest.mark.parametrize("name", ["deliveries", "invoices", "cash_ledger"])
def test_records_are_append_only(done, name):
    for sql in (f"DELETE FROM {name}", f"UPDATE {name} SET user = 'x'"):
        with pytest.raises(sqlite3.IntegrityError, match="append-only"):
            done[0].db.execute(sql)


# ---- the full run
def test_everything_closes(done):
    s, market, days = done
    assert set(s.blotter().status) == {"SETTLED", "CANCELLED"}
    assert s.trades_on(days[-1]) == [] and st.exceptions(s, days[-1]).empty
    assert st.inventory(s, days[-1]).bbl.abs().max() < 1e-6
    assert (st.reconcile(s, days[-1]).open_usd == 0).all()


def test_nothing_is_counted_twice(done):
    s, market, days = done
    assert st.desk_value(s, market, days[-1])["total"] == pytest.approx(st.table(s, "cash_ledger").cash_usd.sum())
    before = st.desk_value(s, market, "2024-06-18")             # $46m paid and $51m received on 20 June
    after = st.desk_value(s, market, "2024-06-20")
    assert abs(after["invoice_cash"] - before["invoice_cash"]) > 2e6
    assert abs(after["total"] - before["total"]) < 15_000


def test_total_matches_the_stage_3_book_before_any_delivery(done):
    s, market, _ = done
    book = sum(value(t, Market(), "2024-04-05") for t in build().trades_on("2024-04-05"))
    assert st.desk_value(s, market, "2024-04-05")["total"] == pytest.approx(book, abs=5)


def test_cargo_price_is_the_five_day_average(done):
    s, market, _ = done
    price, final = st.contract_price(s.get("T003"), market, "2024-04-19")
    assert final and price == pytest.approx((90.10 + 90.02 + 87.29 + 87.11 + 87.29) / 5 + 1.20)


def test_margin_sums_to_the_futures_gain(done):
    s, _, _ = done
    cash = st.table(s, "cash_ledger").groupby("trade_id").cash_usd.sum()
    assert cash["T002"] == pytest.approx(-100_000 * (82.85 - 78.60))
    assert cash["T025"] + cash["T028"] == pytest.approx(500_000 * (86.33 - 83.88))


def test_receivable_still_moves_until_its_price_is_fixed(done):
    s, market, _ = done
    t = next(x for x in s.trades_on("2024-04-10") if x["trade_id"] == "T004")
    from barreliq.valuation import legs
    l = legs(t, "2024-04-10", market.settle)                    # 14 of 22 April days still to be priced
    assert sum(l.flat.values()) == pytest.approx(50_000 * 14 / 22) and l.basis_bbl == 0


def test_daily_explain_refuses_delivered_trades(done):
    s, market, _ = done
    with pytest.raises(NotImplementedError):
        pnl.explain(s.trades_on("2024-04-10"), s.trades_on("2024-04-11"), market, "2024-04-10", "2024-04-11")
