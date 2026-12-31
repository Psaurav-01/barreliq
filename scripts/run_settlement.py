"""Stage 5: run every deal to its last payment. Deliveries, invoices, cash, reconciliation and the final result."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from barreliq import replay, settlement as st  # noqa: E402

OUT, FIG = ROOT / "results", ROOT / "figures"
BLUE, ORANGE, GREY, INK = "#257de0", "#c4620a", "#8a8a8a", "#191919"
GROUPS = {"Brent cargo and its hedges": ["T003", *[f"T{n:03}" for n in (15, 16, 17, 18, 19, 24, 25, 27, 28)]],
          "Fixed-price crude and its hedges": ["T001", "T002", "T023", "T029", "T030"],
          "Houston crude sale": ["T004", "T014"], "Brent-WTI spread": ["T005", "T006", "T026"],
          "Diesel sale and its hedge": ["T007", "T008", "T020"], "Gasoline purchase and its hedge": ["T009", "T010", "T021", "T022"],
          "Diesel swap": ["T011"], "WTI swap": ["T012"]}

store, market, days = replay.run()
end = days[-1]
daily = pd.DataFrame([st.desk_value(store, market, d) for d in days])
daily.round(2).to_csv(OUT / "stage5_desk_value.csv", index=False)
for name in ("deliveries", "invoices", "cash_ledger"):
    st.table(store, name).round(4).to_csv(OUT / f"stage5_{name}.csv", index=False)
rec = st.reconcile(store, end)
rec.to_csv(OUT / "stage5_reconciliation.csv", index=False)
work = pd.concat([st.exceptions(store, d).assign(day=d) for d in days], ignore_index=True)
work = work.groupby(["trade_id", "problem", "detail"], sort=False).day.agg(first="min", last="max", days="count").reset_index()
work.to_csv(OUT / "stage5_worklist.csv", index=False)

cash = st.table(store, "cash_ledger").groupby("trade_id").cash_usd.sum()
result = pd.DataFrame([(g, cash[ids].sum()) for g, ids in GROUPS.items()], columns=["deals", "cash_usd"])
result.round(2).to_csv(OUT / "stage5_result_by_deal.csv", index=False)

print("Deliveries\n", st.table(store, "deliveries").query("kind == 'ACTUAL'")
      [["trade_id", "delivery_date", "loaded_bbl", "outturn_bbl", "pay_bbl", "note"]].round(1).to_string(index=False))
print("\nInvoices against the bank\n", rec.to_string(index=False))
print("\nProblems raised on the way\n", work.to_string(index=False))
print("\nCash result by group of deals\n", result.round(0).to_string(index=False))
print(f"\nAll cash {cash.sum():,.2f}; desk value on {end} {daily.total.iloc[-1]:,.2f}; "
      f"open deals {len(store.trades_on(end))}; oil left {st.inventory(store, end).bbl.abs().sum():.0f} bbl")
print(f"Most margin paid out: {daily.margin_cash.min():,.0f} on {daily.day[daily.margin_cash.idxmin()]}")

# ---- why the hedged cargo still lost money
d = st.table(store, "deliveries").query("trade_id == 'T003' and kind == 'ACTUAL'").iloc[0]
buy = -cash["T003"] / d.pay_bbl - 1.20
sell, roll = store.get("T027")["fixed_price"] - 1.10, store.get("T024")["fixed_price"] - store.get("T025")["fixed_price"]
walk = pd.DataFrame([
    ("Without any hedge", cash["T003"] + cash["T027"]),
    ("Futures hedge", cash[GROUPS["Brent cargo and its hedges"]].sum() - cash["T003"] - cash["T027"]),
    ("Result with the hedge", cash[GROUPS["Brent cargo and its hedges"]].sum()),
    ("  of which: June to July price step", -roll * 500_000),
    ("  of which: oil paid for but not received", -(d.pay_bbl - d.outturn_bbl) * (sell + 1.10)),
    ("  of which: premium paid 1.20, earned 1.10", -0.10 * d.pay_bbl),
    ("  of which: barrels above the hedge", -(d.pay_bbl - 500_000) * (buy - sell)),
], columns=["cargo", "usd"])
walk.round(0).to_csv(OUT / "stage5_cargo.csv", index=False)
print("\nThe Brent cargo\n", walk.round(0).to_string(index=False))
assert abs(walk.usd[3:].sum() - walk.usd[2]) < 5

# ---- charts
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#cccccc", "text.color": INK, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "axes.axisbelow": True, "grid.color": "#ededed"})
x = pd.to_datetime(daily.day)
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.plot(x, daily.total / 1e6, color=BLUE, lw=2, label="Result so far (cash plus what is still open)")
ax.step(x, (daily.margin_cash + daily.invoice_cash) / 1e6, where="post", color=ORANGE, lw=2, label="Money in the bank")
ax.axhline(0, color=GREY, lw=0.8)
ax.set_ylabel("USD million")
ax.set_title("The bank balance swings by millions, the result does not. They meet when the last bill is paid.", loc="left",
             fontsize=11, pad=12)
ax.legend(frameon=False, loc="upper right")
fig.text(0.01, 0.01, "8 March to 8 July 2024. Invented deals, real futures and spot prices.", color="#666666", fontsize=8.5)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(FIG / "stage5_cash_vs_result.png", dpi=150)

fig, ax = plt.subplots(figsize=(10, 3.8))
r = result.sort_values("cash_usd")
bars = ax.barh(r.deals, r.cash_usd / 1e3, color=[BLUE if v > 0 else ORANGE for v in r.cash_usd], height=0.6)
ax.bar_label(bars, labels=[f"{v / 1e3:+,.0f}" for v in r.cash_usd], padding=4)
ax.axvline(0, color=GREY, lw=0.8)
ax.margins(x=0.12)
ax.grid(axis="y", visible=False)
ax.set_xlabel("Cash made or lost, USD thousand")
ax.set_title("Most of the loss comes from one cargo, even though it was hedged", loc="left", fontsize=11, pad=12)
fig.tight_layout()
fig.savefig(FIG / "stage5_result_by_deal.png", dpi=150)
