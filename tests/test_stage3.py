import pytest

from barreliq import pnl, risk
from barreliq.market import Market, bbl_factor, pricing_days
from barreliq.seed import AS_OF, DEALS, build
from barreliq.valuation import legs


@pytest.fixture(scope="module")
def m():
    return Market()


@pytest.fixture(scope="module")
def s():
    return build()


@pytest.fixture(scope="module")
def hist(s, m):
    return pnl.history(s, m, pricing_days("2024-03-01", "2024-04-05"))


def flat(tid, day):
    return sum(legs(DEALS[tid], day, lambda *a: 0.0).flat.values())


def test_exposure_by_hand(s, m):
    n = risk.net_position(risk.exposure(s.trades_on(AS_OF), m.settle, AS_OF))
    net = n.set_index(["commodity", "contract_month"]).NET
    assert net["WTI", "2024-05"] == 0 and net["WTI", "2024-06"] == -50_000
    # the June swap sits in July and August, the contracts it averages
    assert net["WTI", "2024-07"] == pytest.approx(-30_000 * 13 / 19)
    assert net["WTI", "2024-08"] == pytest.approx(-30_000 * 6 / 19)
    assert net["RBOB", "2024-04"] == 25_000 and net["RBOB", "2024-05"] == -25_000
    assert net["ULSD", "2024-06"] == pytest.approx(25_000)           # May swap averages the June contract


def test_index_cargo_gains_exposure_and_swap_loses_it():
    # T003 buys 500,000 bbl priced 15 to 19 April: 100,000 bbl become exposed each day
    assert [round(flat("T003", d)) for d in ("2024-04-12", "2024-04-15", "2024-04-17", "2024-04-19")] == \
        [0, 100_000, 300_000, 500_000]
    # T011 buys 25,000 bbl of swap averaged over May's 22 days: exposure runs off to zero
    assert flat("T011", "2024-04-30") == pytest.approx(25_000)
    assert flat("T011", "2024-05-01") == pytest.approx(25_000 * 21 / 22)
    assert flat("T011", "2024-05-31") == 0


def test_exposure_is_the_response_to_a_one_dollar_move(s, m):
    """Independent check: bump the whole WTI curve by $1 and revalue."""
    bumped = Market()
    bumped.futures = bumped.futures.copy()
    bumped.futures[[f"WTI_{n}" for n in range(1, 5)]] += 1
    bumped.brent = bumped.brent + 1                                   # keeps the Brent-WTI gap where it was
    for t in s.trades_on(AS_OF):
        if t["commodity"] != "WTI" or t["deal_type"] == "PHYSICAL" and t["price_type"] == "INDEX":
            continue
        l = legs(t, AS_OF, m.settle)
        df = 1 if l.pay_date is None else m.discount_factor(AS_OF, l.pay_date)
        move = l.value(bumped.curve("WTI", AS_OF), 0, df) - l.value(m.curve("WTI", AS_OF), 0, df)
        assert move == pytest.approx(df * sum(l.flat.values()) * bbl_factor("WTI"))


def test_hedge_leaves_less_than_half_a_lot(s, m):
    h = risk.hedge(risk.net_position(risk.exposure(s.trades_on(AS_OF), m.settle, AS_OF)))
    assert (h.left_over_bbl.abs() <= 500).all()
    lots = h.set_index(["commodity", "contract_month"]).hedge_lots
    assert lots["BRENT", "2024-06"] == -50 and lots["WTI", "2024-06"] == 50 and lots["WTI", "2024-05"] == 0


def test_explained_pnl_adds_up(hist, s, m):
    assert hist.unexplained.abs().max() < 5                           # dollars, on a book moving six figures a day
    final = pnl.explain([], s.trades_on("2024-04-05"), m, "2024-04-05", "2024-04-05").actual.sum()
    assert hist.actual.sum() == pytest.approx(final)                  # daily P&L sums to the closing value


def test_pnl_pieces_by_hand(hist):
    day = hist[hist.to == AS_OF].set_index("trade_id")
    assert day.loc["T002", "flat_price"] == pytest.approx(-100_000 * (77.50 - 78.32))
    assert day.loc["T008", "flat_price"] == pytest.approx(2_100_000 * (2.641 - 2.695))
    # T012 grew from 25,000 to 30,000 bbl: the extra 5,000 enter at yesterday's prices, 77.20 and 76.62
    avg = (13 * 77.20 + 6 * 76.62) / 19
    assert day.loc["T012", "amendments"] == pytest.approx(-5_000 * (avg - 77.40) / (1 + 0.0531 * 122 / 360), abs=0.01)


def test_a_missing_cause_shows_up_as_unexplained(s, m):
    """If the location move is left out of the explain, the residual must reveal it."""
    a, b = s.trades_on("2024-03-08"), s.trades_on("2024-03-11")
    good = pnl.explain(a, b, m, "2024-03-08", "2024-03-11").set_index("trade_id").loc["T009"]
    assert good.basis > 10_000 and abs(good.unexplained) < 1
    assert good.actual - good[[c for c in pnl.CAUSES if c != "basis"]].sum() == pytest.approx(good.basis, abs=1)
