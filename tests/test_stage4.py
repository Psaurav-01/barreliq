import numpy as np
import pandas as pd
import pytest

from barreliq import credit, limits, refinery, risk, stress, var
from barreliq.market import Market, front_month, pricing_days
from barreliq.scenarios import _changes, by_month, daily_changes, front_months
from barreliq.seed import AS_OF, build


@pytest.fixture(scope="module")
def market():
    return Market()


@pytest.fixture(scope="module")
def changes(market):
    return daily_changes(market)


@pytest.fixture(scope="module")
def store():
    return build()


@pytest.fixture(scope="module")
def trades(store):
    return store.trades_on(AS_OF)


@pytest.fixture(scope="module")
def sim(market, changes):
    return credit.SimulatedMarket(market, changes.loc[:AS_OF].iloc[-500:], AS_OF, "2024-07-08", paths=500)


def pick(trades, tid):
    return next(t for t in trades if t["trade_id"] == tid)


# ---- price changes
@pytest.mark.parametrize("commodity", ["WTI", "BRENT", "RBOB", "ULSD"])
def test_front_month_from_data_matches_the_exchange_calendar(changes, commodity):
    idx = changes.index
    for d, m in zip(idx, front_months(commodity, idx)):
        if d >= pd.Timestamp("2024-02-01"):
            assert f"{(m - 1) // 12}-{(m - 1) % 12 + 1:02d}" == front_month(commodity, str(d.date()))


def test_a_roll_is_not_a_price_move():
    idx = pd.to_datetime(["2023-01-02", "2023-01-03"])
    prices = pd.DataFrame({"n1": [100.0, 90.0], "n2": [90.0, 80.0]}, index=idx)     # contracts never moved, only rolled
    front = np.array([10, 11])
    out = _changes(by_month(prices, front), front, 2, "X")
    assert out.iloc[1].tolist() == [0.0, 0.0]


def test_history_is_long_enough_and_complete(changes):
    assert changes.index[0].year == 2007 and changes.index[-1] == pd.Timestamp("2024-04-05")
    assert not changes.isna().any().any()


# ---- VaR
def test_var_and_es_by_hand():
    pnl = np.r_[[-1.1, -1.3, -1.6, -2.0, -4.0], np.ones(95)]
    assert var.var(pnl, 0.95) == pytest.approx(1.1)
    assert var.es(pnl, 0.95) == pytest.approx(2.0)
    assert [var.n_worst(500, x) for x in (0.95, 0.975, 0.99)] == [25, 12, 5]


def test_dollar_exposure_agrees_with_a_revaluation(market, trades):
    exp = var.dollar_exposure(trades, market, AS_OF).drop(columns="RBOB_US_GULF")
    pct = dict.fromkeys(["WTI", "BRENT", "RBOB", "ULSD"], 0.10)
    assert exp.sum().sum() * 0.10 == pytest.approx(stress.shock_pnl(trades, market, AS_OF, pct=pct), abs=1)


def test_unpriced_cargo_has_no_var_but_has_premium_risk(market, trades):
    assert var.dollar_exposure(trades, market, AS_OF).loc["T003"].abs().sum() == 0
    loss = stress.shock_pnl(trades, market, AS_OF, location={("BRENT", "US GULF"): -1})
    assert -500_000 < loss < -490_000


def test_var_sees_that_a_future_expiring_tonight_is_gone_tomorrow(market, store):
    before = var.dollar_exposure(store.trades_on("2024-03-27"), market, "2024-03-27")
    expiry_night = var.dollar_exposure(store.trades_on("2024-03-28"), market, "2024-03-28")
    assert before.loc["T008"].sum() > 5_000_000
    assert expiry_night.loc["T008"].abs().sum() == 0
    assert expiry_night.loc["T007", "ULSD_1"] < -5_000_000


def test_books_do_not_add_up(market, trades, changes):
    s = var.simulate(var.dollar_exposure(trades, market, AS_OF), changes.loc[:AS_OF].iloc[-500:])
    assert var.var(s.sum(axis=1)) < sum(var.var(s[t]) for t in s)


def test_backtest_never_looks_ahead(changes):
    x = changes.WTI_2.iloc[:700].copy()
    a = var.backtest(x)
    x.iloc[-1] = -5.0
    b = var.backtest(x)
    cols = ["historical", "normal", "filtered"]
    pd.testing.assert_frame_equal(a[cols], b[cols])


def test_coverage_tests():
    right = np.zeros(1000, int)
    right[::100] = 1
    assert var.coverage_tests(right)["kupiec_p"] == pytest.approx(1.0)
    many = np.zeros(250, int)
    many[::32] = 1                                                    # 8 breaches where 2.5 are expected
    assert many.sum() == 8 and var.coverage_tests(many)["kupiec_p"] == pytest.approx(0.0054, abs=2e-4)
    cluster = np.zeros(1000, int)
    cluster[500:510] = 1                                              # right number, all in a row
    out = var.coverage_tests(cluster)
    assert out["kupiec_p"] == pytest.approx(1.0) and out["independence_p"] < 0.001


# ---- limits
def test_limit_status_and_missing_measurement():
    assert [limits.status(v, 100) for v in (79, -80, 100, -101)] == ["OK", "WARNING", "WARNING", "BREACH"]
    with pytest.raises(ValueError, match="do not match"):
        limits.check({"VAR99_DESK": 1.0}, limits.load(), AS_OF)


def test_brent_limit_will_be_broken_on_the_third_pricing_day(market, trades):
    path = risk.exposure_path(trades, pricing_days(AS_OF, "2024-04-30"))
    assert limits.first_breach(path.BRENT, 300_000) == "2024-04-17"    # 50,000 + 3 x 100,000
    assert limits.first_breach(path.WTI, 300_000) is None


# ---- credit
def test_simulation_starts_at_the_real_value(market, trades, sim):
    from barreliq.valuation import value
    for t in trades:
        if t["deal_type"] != "FUTURE":
            assert sim.value(t, AS_OF).mean() == pytest.approx(value(t, market, AS_OF), abs=0.01)


def test_netting():
    a, b = np.array([31_067.0]), np.array([-69_418.0])
    assert credit.net([a, b], True)[0] == 0 and credit.net([a, b], False)[0] == 31_067


def test_delivered_cargo_leaves_the_whole_invoice(trades, sim, market):
    t = pick(trades, "T007")                                          # sold 2.1m gal at 2.70, paid 20 May
    invoice = 2_100_000 * 2.70 * market.discount_factor("2024-05-03", "2024-05-20", AS_OF)
    assert sim.value(t, "2024-05-03") == pytest.approx(np.full(sim.paths, invoice))
    assert not sim.value(t, "2024-05-21").any()
    assert (sim.value(pick(trades, "T009"), "2024-05-03") < 0).all()  # we bought: we owe them


def test_cva_by_hand(market):
    p = pd.DataFrame({"date": ["2024-03-08", "2025-03-08"], "expected": [2e6, 2e6]})
    flat = credit.cva(p, 0.03, 0.60, market, "2024-03-08")
    assert 33_000 < flat < 36_000                                     # 2m x 3% x 60% = 36,000 before discounting


# ---- refinery
def test_crack_spread_by_hand():
    assert refinery.crack(106.13 / 42, 110.92 / 42, 78.01) == pytest.approx(29.72, abs=0.01)


def test_hedge_study(market):
    s = refinery.monthly_study(market)
    e = refinery.effectiveness(s).set_index("hedge").variance_removed
    assert len(s) > 200 and e["none"] == 0
    assert e["3-2-1 futures"] > 0.5 and e["crude only"] < 0
    r = s.set_index("month").loc["2008-10"]
    assert r.left_3_2_1 == pytest.approx(r.realised - r.expected + r.hedge_3_2_1)
