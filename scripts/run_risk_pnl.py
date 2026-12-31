"""Stage 3: exposure, hedge, future exposure from price fixing, and daily P&L with its explanation."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from barreliq import pnl, risk  # noqa: E402
from barreliq.contracts import CONTRACTS  # noqa: E402
from barreliq.market import Market, bbl_factor, pricing_days  # noqa: E402
from barreliq.seed import AS_OF, build  # noqa: E402

START, END, HEDGE_END = "2024-03-01", "2024-04-05", "2024-03-28"    # EIA futures stop on 5 April 2024
OUT, FIG = ROOT / "results", ROOT / "figures"
OUT.mkdir(exist_ok=True), FIG.mkdir(exist_ok=True)
market, store = Market(), build()
trades = store.trades_on(AS_OF)

exp = risk.exposure(trades, market.settle, AS_OF)
hedge = risk.hedge(risk.net_position(exp))
risk.net_position(exp).merge(hedge.drop(columns="NET")).round(1).to_csv(OUT / "stage3_exposure_and_hedge.csv", index=False)
path = risk.exposure_path(trades, pricing_days(AS_OF, "2024-04-30"))
path.round(0).to_csv(OUT / "stage3_exposure_path.csv")
print(hedge.round(1).to_string(index=False), "\n\nLocation exposure\n", exp[exp.kind == "BASIS"].to_string(index=False))

hist = pnl.history(store, market, pricing_days(START, END))
hist.round(2).to_csv(OUT / "stage3_pnl_by_trade.csv", index=False)
daily = hist.groupby("to")[pnl.CAUSES + ["actual", "unexplained"]].sum()
daily.round(2).to_csv(OUT / "stage3_pnl_daily.csv")
print("\nDaily P&L, USD\n" + daily.round(0).astype(int).assign(total=daily.actual.cumsum().round(0).astype(int)).to_string())
print("\nLargest unexplained amount on any trade and day: $%.2f" % hist.unexplained.abs().max())
print("\nP&L by trade and cause, USD\n" + hist.groupby("trade_id")[pnl.CAUSES + ["actual"]].sum().round(0).astype(int).to_string())

# Would the 8 March hedge have worked? Hold it to 28 March, the last day every hedged contract still trades.
gain = sum(r.hedge_lots * CONTRACTS[r.commodity].bbl_per_lot * bbl_factor(r.commodity)
           * (market.settle(r.commodity, r.contract_month, HEDGE_END) - market.settle(r.commodity, r.contract_month, AS_OF))
           for r in hedge.itertuples())
later = hist[(hist.to > AS_OF) & (hist.to <= HEDGE_END)]
print(f"\n{AS_OF} to {HEDGE_END}: flat price P&L {later.flat_price.sum():,.0f}, hedge {gain:,.0f}, "
      f"left {later.flat_price.sum() + gain:,.0f}. Location P&L {later.basis.sum():,.0f} is untouched by the hedge.")

rolled = 2_100_000 * (market.settle("ULSD", "2024-05", END) - market.settle("ULSD", "2024-05", HEDGE_END))
print(f"Rolling T008 into May on {HEDGE_END} would have made {rolled:,.0f} by {END}: total P&L "
      f"{daily.actual.sum() + rolled:,.0f} instead of {daily.actual.sum():,.0f}.")


def style(ax, title):
    ax.set_title(title, loc="left", fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8), ax.set_axisbelow(True)


fig, ax = plt.subplots(figsize=(8, 4.4))
x = pd.to_datetime(daily.index)
total = daily.actual.cumsum() / 1000
ax.plot(x, total, color="#257de0", lw=2)
ax.axhline(0, color="#666666", lw=0.8)
ax.axvline(pd.Timestamp(HEDGE_END), color="#666666", lw=0.8, ls=":")
ax.annotate("28 March: the April diesel hedge\nexpires, the physical sale stays open", (pd.Timestamp(HEDGE_END), -200), xytext=(-8, 0),
            textcoords="offset points", ha="right", fontsize=9, color="#191919")
ax.annotate(f"{total.iloc[-1]:,.0f}", (x[-1], total.iloc[-1]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=9)
ax.set_ylabel("USD thousand")
ax.set_xticks(pd.to_datetime(["2024-03-01", "2024-03-08", "2024-03-15", "2024-03-22", "2024-03-28", "2024-04-05"]))
ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d %b"))
style(ax, "Total P&L since 1 March 2024 (unrealised value plus futures cash)")
fig.tight_layout()
fig.savefig(FIG / "stage3_pnl.png", dpi=160)

fig, ax = plt.subplots(figsize=(8, 4.2))
brent = path["BRENT"] / 1000
ax.bar(range(len(brent)), brent, color="#257de0", width=0.75)
ticks = [i for i, d in enumerate(brent.index) if d in (AS_OF, "2024-03-28", "2024-04-15", "2024-04-19", "2024-04-30")]
ax.set_xticks(ticks, [pd.Timestamp(brent.index[i]).strftime("%d %b") for i in ticks])
for d in (AS_OF, "2024-04-15", "2024-04-19"):
    i = list(brent.index).index(d)
    ax.annotate(f"{brent.iloc[i]:,.0f}", (i, brent.iloc[i]), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=9)
ax.set_ylabel("Thousand barrels")
style(ax, "Brent price exposure if nothing is hedged: the cargo adds 100,000 barrels a day")
fig.tight_layout()
fig.savefig(FIG / "stage3_brent_exposure_path.png", dpi=160)
