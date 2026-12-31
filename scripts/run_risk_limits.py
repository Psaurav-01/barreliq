"""Stage 4: VaR and expected shortfall with a backtest, stress tests, limits, credit exposure and the refinery hedge."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from barreliq import credit, limits, pnl, refinery, risk, stress, var  # noqa: E402
from barreliq.market import Market, pricing_days  # noqa: E402
from barreliq.scenarios import daily_changes  # noqa: E402
from barreliq.seed import AS_OF, build  # noqa: E402

LAST = "2024-04-05"                                          # EIA futures stop here
OUT, FIG = ROOT / "results", ROOT / "figures"
BLUE, RED, GREY, INK = "#257de0", "#d0402b", "#8a8a8a", "#191919"
market, store = Market(), build()
trades, changes = store.trades_on(AS_OF), daily_changes(market)
book_of = {t["trade_id"]: t["book"] for t in trades}

# ---- VaR on 8 March
exp = var.dollar_exposure(trades, market, AS_OF)
window = changes.loc[:AS_OF].iloc[-var.WINDOW:]
sim = var.simulate(exp, window)
desk = sim.sum(axis=1)
groups = {"Desk": list(sim), "Crude book": [t for t in sim if book_of[t] == "CRUDE"],
          "Products book": [t for t in sim if book_of[t] == "PRODUCTS"],
          "T001+T002 WTI hedge": ["T001", "T002"], "T005+T006 Brent-WTI spread": ["T005", "T006"],
          "T007+T008 diesel hedge": ["T007", "T008"], "T009+T010 gasoline hedge": ["T009", "T010"],
          "T011 diesel swap": ["T011"], "T012 WTI swap": ["T012"], "T003 unpriced cargo": ["T003"]}
tail = desk.nsmallest(var.n_worst(len(desk), 0.975)).index
rows = [{"group": g, "var95": var.var(sim[ids].sum(axis=1), 0.95), "var99": var.var(sim[ids].sum(axis=1)),
         "es975": var.es(sim[ids].sum(axis=1)), "share_of_desk_es": 0.0 - sim.loc[tail, ids].sum(axis=1).mean()}
        for g, ids in groups.items()]
table = pd.DataFrame(rows)
table.round(0).to_csv(OUT / "stage4_var.csv", index=False)
print(f"VaR on {AS_OF}, prices from {window.index[0].date()} to {window.index[-1].date()}, USD\n",
      table.round(0).to_string(index=False))
flat_only = var.simulate(exp.drop(columns="RBOB_US_GULF"), window).sum(axis=1)
print(f"Without the Gulf gasoline gap the desk VaR would be {var.var(flat_only):,.0f}")
worst = desk.nsmallest(10)
first_days = {d for _, d in pd.Series(changes.index, index=changes.index).groupby(changes.index.to_period("M")).min().items()}
print("Ten worst days\n", pd.DataFrame({"pnl": worst.round(0), "gulf_gap_move": window.RBOB_US_GULF[worst.index].round(2),
                                        "first_trading_day_of_month": worst.index.isin(first_days)}).to_string())
priced = exp.copy()
priced.loc["T003", "BRENT_2"] = 500_000 * market.curve("BRENT", AS_OF).price("2024-06")
priced = priced.fillna(0.0)
priced_var = var.var(var.simulate(priced, window).sum(axis=1))
print(f"Desk VaR if T003 were already fully priced and unhedged: {priced_var:,.0f}")

# ---- Backtest: tonight's book held fixed through history
bt = var.backtest(var.simulate(exp, changes.loc[:LAST]).sum(axis=1))
tests = pd.DataFrame({m: var.coverage_tests(bt.pnl < -bt[m]) | {"average_var": bt[m].mean()}
                      for m in ("historical", "normal", "filtered")}).T
tests.round(4).to_csv(OUT / "stage4_backtest.csv")
print(f"\nBacktest of 99% VaR, {bt.index[0].date()} to {bt.index[-1].date()}\n", tests.round(3).to_string())

# ---- The desk's own days, 8 March to 5 April
days = pricing_days(AS_OF, LAST)
hist = pnl.history(store, market, days)
hist = hist[hist["from"] != hist["to"]]
hist["market_pnl"] = hist.actual - hist.new_trades - hist.amendments
actual = hist.groupby("to").market_pnl.sum()
line = {}
for a, b in zip(days, days[1:]):
    e = var.dollar_exposure(store.trades_on(a), market, a)
    line[b] = var.var(var.simulate(e, changes.loc[:a].iloc[-var.WINDOW:]).sum(axis=1))
daily = pd.DataFrame({"pnl": actual, "var99": pd.Series(line)})
daily["breach"] = daily.pnl < -daily.var99
daily.round(0).to_csv(OUT / "stage4_var_vs_pnl.csv", index_label="day")
print("\nDaily P&L against the VaR set the evening before\n", daily.round(0).to_string())

# ---- Stress
rows = []
for name, (a, b) in stress.EVENTS.items():
    mv = stress.event_moves(changes, a, b)
    rows.append((name, "real", stress.event_pnl(exp, mv), stress.event_pnl(priced, mv)))
alls = ("WTI", "BRENT", "RBOB", "ULSD")
JUNE = market.curve("BRENT", AS_OF).price("2024-06")
SHOCKS = {
    "All prices down 10%": ({"pct": dict.fromkeys(alls, -0.10)}, -0.10 * JUNE),
    "All prices up 10%": ({"pct": dict.fromkeys(alls, 0.10)}, 0.10 * JUNE),
    "Brent falls $3 against WTI": ({"usd": {"BRENT": -3}}, -3),
    "WTI rises $5, nothing else moves": ({"usd": {"WTI": 5}}, 0),
    "Products fall $10, crude unchanged": ({"usd": {"RBOB": -10, "ULSD": -10}}, 0),
    "Nearest month falls $5, rest unchanged": ({"front_usd": dict.fromkeys(alls, -5)}, 0),
    "Gulf gasoline falls $8 against New York": ({"location": {("RBOB", "US GULF"): -8}}, 0),
    "Gulf Brent cargo premium falls $1": ({"location": {("BRENT", "US GULF"): -1}}, 0),
}
for name, (kw, brent_move) in SHOCKS.items():
    p = stress.shock_pnl(trades, market, AS_OF, **kw)
    rows.append((name, "invented", p, p + 500_000 * brent_move))
st = pd.DataFrame(rows, columns=["scenario", "kind", "book_today", "if_T003_priced"])
st.round(0).to_csv(OUT / "stage4_stress.csv", index=False)
print("\nStress tests, USD\n", st.round(0).to_string(index=False))

# ---- Credit
terms, end = credit.load_terms(), "2024-07-08"
simm = credit.SimulatedMarket(market, window, AS_OF, end)
prof = credit.profile(trades, simm, terms, credit.weekly(AS_OF, end))
cred = credit.summary(trades, prof, terms, market, AS_OF)
prof.round(0).to_csv(OUT / "stage4_credit_profile.csv", index=False)
cred.round(1).to_csv(OUT / "stage4_credit.csv", index=False)
print("\nCredit, USD\n", cred.round(0).to_string(index=False))
own = [t for t in trades if t["counterparty"] in ("Union Bank", "Bayou Refining")]
for c in ("Union Bank", "Bayou Refining"):
    v = [simm.value(t, AS_OF) for t in own if t["counterparty"] == c]
    after = [simm.value(t, "2024-05-17") for t in own if t["counterparty"] == c]
    print(f"{c}: today gross {credit.net(v, False).mean():,.0f}, net {credit.net(v, True).mean():,.0f}; "
          f"17 May average gross {credit.net(after, False).mean():,.0f}, net {credit.net(after, True).mean():,.0f}")

# ---- Limits
net = risk.net_position(risk.exposure(trades, market.settle, AS_OF))
by_c = net.groupby("commodity").NET.sum()
by_month = net.groupby(["commodity", "contract_month"]).NET.sum()
loc = stress.location_barrels(trades, market, AS_OF)
v99 = table.set_index("group").var99
measured = {"VAR99_DESK": v99["Desk"], "VAR99_CRUDE": v99["Crude book"], "VAR99_PRODUCTS": v99["Products book"],
            "STRESS_WORST": min(st.book_today.min(), 0.0), "ONE_MONTH": by_month[by_month.abs().idxmax()],
            "LOCATION": loc[loc.abs().idxmax()]} | {f"NET_{c}": by_c.get(c, 0.0) for c in alls}
chk = limits.check(measured, limits.load(), AS_OF)
extra = cred.assign(limit_id="CREDIT_" + cred.counterparty.str.upper().str.replace(" ", "_"), unit="USD", as_of=AS_OF,
                    description="Peak 95% future exposure, " + cred.counterparty, value=cred.peak_pfe95,
                    status=[limits.status(v, l) for v, l in zip(cred.peak_pfe95, cred["limit"])])
chk = pd.concat([chk, extra[chk.columns]], ignore_index=True)
chk.round(1).to_csv(OUT / "stage4_limits.csv", index=False)
print("\nLimits\n", chk[["limit_id", "value", "limit", "used_pct", "status"]].round(0).to_string(index=False))
path = risk.exposure_path(trades, pricing_days(AS_OF, "2024-04-30"))
lim = limits.load().set_index("limit_id")["limit"]
for c in alls:
    print(f"{c}: first future breach if nobody trades: {limits.first_breach(path[c], lim['NET_' + c])}")

# ---- Refinery
study = refinery.monthly_study(market)
eff = refinery.effectiveness(study)
study.round(3).to_csv(OUT / "stage4_refinery_months.csv", index=False)
eff.round(3).to_csv(OUT / "stage4_refinery.csv", index=False)
print(f"\nRefinery margin hedge, {study.month.iloc[0]} to {study.month.iloc[-1]}, {len(study)} months\n", eff.round(2).to_string(index=False))
print("Months in which the 3-2-1 hedge reduced the surprise:", int((study.left_3_2_1.abs() < study.surprise.abs()).sum()))
print("Five worst left after hedging\n", study.nsmallest(5, "left_3_2_1").round(1).to_string(index=False))
q = lambda c, m, d: market.settle(c, m, d)                   # noqa: E731
lock = {d: refinery.crack(q("RBOB", "2024-05", d), q("ULSD", "2024-05", d), q("WTI", "2024-05", d)) for d in (AS_OF, LAST)}
print("May futures:", {d: [q(c, "2024-05", d) for c in ("RBOB", "ULSD", "WTI")] + [round(v, 2)] for d, v in lock.items()})


# ---- Charts
def style(ax, title):
    ax.set_title(title, loc="left", fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8), ax.set_axisbelow(True)


def save(fig, name):
    fig.tight_layout(), fig.savefig(FIG / name, dpi=160)


fig, ax = plt.subplots(figsize=(8, 4.3))
x = range(len(daily))
ax.bar(x, daily.pnl / 1000, color=[RED if b else BLUE for b in daily.breach], width=0.65, label="Daily P&L")
ax.step(x, -daily.var99 / 1000, where="mid", color=INK, lw=1.6, label="99% VaR from the evening before (as a loss)")
ax.axhline(0, color=GREY, lw=0.8)
ax.set_xticks(list(x)[::3], [pd.Timestamp(d).strftime("%d %b") for d in daily.index[::3]])
ax.set_ylabel("USD thousand"), ax.legend(frameon=False, fontsize=9, loc="lower left")
style(ax, "Daily P&L against VaR, 11 March to 5 April 2024")
save(fig, "stage4_var_daily.png")

fig, ax = plt.subplots(figsize=(8.6, 5.2))
s = st.iloc[::-1]
ax.barh(range(len(s)), s.book_today / 1e6, color=[RED if v < 0 else BLUE for v in s.book_today], height=0.62)
for i, v in enumerate(s.book_today / 1e6):
    ax.annotate(f"{v:+.2f}", (v, i), xytext=(4 if v >= 0 else -4, 0), textcoords="offset points", va="center",
                ha="left" if v >= 0 else "right", fontsize=9)
ax.set_yticks(range(len(s)), s.scenario, fontsize=9), ax.margins(x=0.14)
ax.axvline(0, color=GREY, lw=0.8), ax.set_xlabel("USD million")
style(ax, "What the 8 March book would make or lose (top six: real events)")
ax.grid(axis="y", visible=False), ax.grid(axis="x", color="#e6e6e6", lw=0.8)
save(fig, "stage4_stress.png")

fig, axes = plt.subplots(1, 5, figsize=(12, 3.5), sharey=True)
for ax, (c, p) in zip(axes, prof.groupby("counterparty")):
    ax.plot(pd.to_datetime(p.date), p.pfe95 / 1e6, color=BLUE, lw=2)
    ax.axhline(terms.at[c, "limit"] / 1e6, color=RED, lw=1.2, ls="--")
    style(ax, c)
    ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator())
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b")), ax.tick_params(labelsize=9)
axes[0].set_ylabel("USD million")
axes[0].annotate("limit", (pd.Timestamp("2024-03-10"), 5.15), color=RED, fontsize=9)
fig.suptitle("What each counterparty could owe us: 95% potential future exposure", x=0.01, ha="left", fontsize=11)
save(fig, "stage4_credit.png")

fig, axes = plt.subplots(1, 2, figsize=(9, 4.2), sharey=True)
xs = pd.to_datetime(study.month)
for ax, col, title in ((axes[0], "surprise", "No hedge"), (axes[1], "left_3_2_1", "With the 3-2-1 futures hedge")):
    ax.bar(xs, study[col], width=28, color=BLUE)
    ax.axhline(0, color=GREY, lw=0.8)
    style(ax, f"{title}: standard deviation ${study[col].std():.2f}")
axes[0].set_ylabel("Margin surprise, USD per barrel")
save(fig, "stage4_refinery.png")
