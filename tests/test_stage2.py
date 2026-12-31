"""Expected values here are worked out by hand from the published prices, not by calling the code under test."""
from types import SimpleNamespace

import pandas as pd
import pytest

from barreliq.market import Market, front_month, pricing_days
from barreliq.seed import AS_OF, DEALS, build
from barreliq.valuation import legs, mark_book, value


@pytest.fixture(scope="module")
def m():
    return Market()


@pytest.fixture(scope="module")
def v(m):
    return mark_book(build().trades_on(AS_OF), m, AS_OF).set_index("trade_id")


def trade(**changes):
    return DEALS["T001"] | {"trade_id": "X", "version": 1, "status": "CONFIRMED"} | changes


def test_eia_contract_numbers_become_delivery_months(m):
    c = m.curve("WTI", AS_OF).points
    assert list(c.index) == ["2024-04", "2024-05", "2024-06", "2024-07"]
    assert list(c.price) == [78.01, 77.50, 77.03, 76.51]
    # 20 March is the April contract's last day, so May moves up to first place on the 21st
    assert front_month("WTI", "2024-03-20") == "2024-04"
    assert front_month("WTI", "2024-03-21") == "2024-05"
    assert m.curve("WTI", "2024-03-21").price("2024-05") == 81.07


def test_brent_is_anchored_on_the_real_front_month(m):
    c = m.curve("BRENT", AS_OF)
    assert c.point("2024-05").quality == "EXCHANGE" and c.point("2024-06").quality == "DERIVED"
    assert c.price("2024-05") == pytest.approx(82.08, abs=1e-4)
    assert c.price("2024-06") == pytest.approx(77.03 + (82.08 - 77.50), abs=1e-4)


def test_months_past_the_data_are_flagged(m):
    p = m.curve("WTI", AS_OF).point("2024-08")
    assert p.price == pytest.approx(76.51 - 0.52) and p.quality == "EXTRAPOLATED"
    with pytest.raises(KeyError, match="expired"):
        m.curve("WTI", "2024-03-21").price("2024-04")


def test_old_and_missing_prices(m):
    good_friday = m.curve("WTI", "2024-03-29")
    assert good_friday.price("2024-05") == 83.17 and set(good_friday.points.quality) == {"STALE"}
    assert front_month("ULSD", "2024-03-29") == "2024-05"            # April expired on the 28th
    assert m.curve("ULSD", "2024-03-29").points.index[0] == "2024-05"
    with pytest.raises(ValueError, match="no usable"):
        m.curve("WTI", "2024-04-15")                                 # data ends 5 April
    with pytest.raises(FileNotFoundError):
        Market(raw="/nowhere")


def test_curve_never_uses_later_prices(m):
    cut = SimpleNamespace(futures=m.futures[:AS_OF], brent=m.brent[:AS_OF])
    copy = Market()
    copy.futures, copy.brent = cut.futures, cut.brent
    for c in ("WTI", "BRENT", "ULSD"):
        pd.testing.assert_frame_equal(copy.curve(c, AS_OF).points, m.curve(c, AS_OF).points)


# Discount factor by hand: 1 / (1 + 5.31% x days / 360); 104 days to 20 June, 73 to 20 May
DF_JUN20, DF_MAY20 = 1 / (1 + 0.0531 * 104 / 360), 1 / (1 + 0.0531 * 73 / 360)
# June 2024 has 19 pricing days: 13 on the July contract (76.51) and 6 on August (75.99)
JUNE_AVG = (13 * 76.51 + 6 * 75.99) / 19


@pytest.mark.parametrize("tid, expected", [
    ("T001", 100_000 * (77.50 - 78.50) * DF_JUN20),
    ("T002", -100_000 * (77.50 - 78.60)),                            # futures: cash daily, so no discounting
    ("T003", 500_000 * (1.10 - 1.20) * DF_JUN20),
    ("T004", -50_000 * (1.60 - 1.50) * DF_MAY20),
    ("T006", -50_000 * (77.03 - 77.60)),
    ("T007", -2_100_000 * (2.641 - 2.70) * DF_MAY20),
    ("T008", 2_100_000 * (2.641 - 2.66)),
    ("T010", -1_050_000 * (2.521 - 2.56)),
    ("T011", 1_050_000 * (2.553 - 2.62) / (1 + 0.0531 * 91 / 360)),  # window ends 31 May, paid 7 June
    ("T012", -30_000 * (JUNE_AVG - 77.40) / (1 + 0.0531 * 122 / 360)),   # paid 8 July
])
def test_marks_by_hand(v, tid, expected):
    assert v.loc[tid, "value_usd"] == pytest.approx(expected, abs=0.01)


def test_gulf_gasoline_includes_the_real_location_gap(v, m):
    days = m.spot.loc["2024-02-26":AS_OF]
    gap = ((days.GASOLINE_USGC - days.GASOLINE_NYH).sum() / 10)
    assert len(days) == 10 and gap == pytest.approx(0.0378)
    assert v.loc["T009", "value_usd"] == pytest.approx(1_050_000 * (2.527 + gap - 2.48) * DF_MAY20, abs=0.01)


def test_buy_and_sell_are_mirror_images(m):
    for tid, deal in DEALS.items():
        t = deal | {"trade_id": tid}
        flipped = t | {"side": "SELL" if t["side"] == "BUY" else "BUY"}
        assert value(t, m, AS_OF) == pytest.approx(-value(flipped, m, AS_OF))


def test_gallons_and_barrels_agree(m):
    gal = trade(commodity="ULSD", location="NY HARBOR", price_unit="GAL", fixed_price=2.5, quantity=420_000, unit="GAL")
    assert value(gal, m, AS_OF) == pytest.approx(value(gal | {"quantity": 10_000, "unit": "BBL"}, m, AS_OF))


def test_expired_future_keeps_its_final_settlement(m):
    t = DEALS["T008"] | {"trade_id": "T008"}
    final = 2_100_000 * (2.616 - 2.66)                               # April ULSD settled 2.616 on 28 March
    assert value(t, m, "2024-03-28") == pytest.approx(final)
    assert value(t, m, "2024-04-05") == pytest.approx(final)


def test_partly_fixed_index_sale(m):
    """T004 on 5 April: 5 of April's 22 pricing days are fixed; the May contract was the front month on all five."""
    t = DEALS["T004"] | {"trade_id": "T004"}
    assert len(pricing_days("2024-04-01", "2024-04-30")) == 22
    fixes = [83.71, 85.15, 85.43, 86.59, 86.91]
    per_bbl = sum(86.91 - f for f in fixes) / 22 + (1.60 - 1.50)
    df = 1 / (1 + 0.0532 * 45 / 360)
    assert value(t, m, "2024-04-05") == pytest.approx(-50_000 * per_bbl * df, abs=0.01)
    assert sum(legs(t, "2024-04-05", m.settle).flat.values()) == pytest.approx(-50_000 * 5 / 22)


def test_trades_are_seen_as_they_stood_on_the_day():
    s = build()
    seven = {t["trade_id"]: t for t in s.trades_on("2024-03-07")}
    assert seven["T012"]["quantity"] == 25_000 and seven["T007"]["status"] == "CONFIRMED"
    eight = {t["trade_id"]: t for t in s.trades_on(AS_OF)}
    assert eight["T012"]["quantity"] == 30_000 and "T013" not in eight
    assert [t["trade_id"] for t in s.trades_on("2024-03-01")] == ["T001", "T002"]


def test_a_new_counterparty_needs_a_new_trade():
    with pytest.raises(ValueError, match="cancel and rebook"):
        build().amend("T001", {"counterparty": "Harbor Fuels"}, "trader1", "2024-03-08T12:00:00", "novation")


def test_saved_marks_cannot_be_changed(m):
    s = build()
    marks = mark_book(s.trades_on(AS_OF), m, AS_OF)
    s.save_marks(marks)
    s.save_curve(m.curve("BRENT", AS_OF))
    assert s.db.execute("SELECT COUNT(*) FROM daily_marks").fetchone()[0] == 12
    for sql in ("UPDATE daily_marks SET value_usd = 0", "DELETE FROM daily_marks"):
        with pytest.raises(Exception, match="immutable"):
            s.db.execute(sql)
    with pytest.raises(Exception, match="UNIQUE"):
        s.save_marks(marks)
