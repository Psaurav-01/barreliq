"""Stage 2: build the curves for the valuation date, mark every open trade, save tables and the curve chart."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from barreliq.contracts import CONTRACTS  # noqa: E402
from barreliq.market import Market, bbl_factor, next_month  # noqa: E402
from barreliq.seed import AS_OF, build  # noqa: E402
from barreliq.valuation import mark_book  # noqa: E402

OUT, FIG = ROOT / "results", ROOT / "figures"
OUT.mkdir(exist_ok=True), FIG.mkdir(exist_ok=True)
market, path = Market(), ROOT / "barreliq.db"
path.unlink(missing_ok=True)
store = build(str(path))

curves = {c: market.curve(c, AS_OF) for c in CONTRACTS}
for c in curves.values():
    store.save_curve(c)
marks = mark_book(store.trades_on(AS_OF), market, AS_OF)
store.save_marks(marks)
marks.round(4).to_csv(OUT / "stage2_marks.csv", index=False)
pd.concat([c.points.rename_axis("month").reset_index().assign(commodity=n) for n, c in curves.items()]) \
    [["commodity", "month", "price", "quality", "source"]].round(4).to_csv(OUT / "stage2_curves.csv", index=False)

print(marks[["trade_id", "deal_type", "side", "commodity", "contract_months", "forward", "contract_price",
             "discount_factor", "value_usd", "quality"]].round(4).to_string(index=False))
print("\nBook value, USD\n" + marks.groupby("book").value_usd.sum().round(0).to_string())
print(f"Total {marks.value_usd.sum():,.0f}")

names = {"BRENT": "Brent (May real, later months derived)", "RBOB": "Gasoline (RBOB)", "ULSD": "Diesel (ULSD)", "WTI": "WTI crude"}
color = {"WTI": "#257de0", "BRENT": "#f47230", "RBOB": "#00b894", "ULSD": "#f2a600"}
fig, ax = plt.subplots(figsize=(8, 4.6))
months = [next_month(AS_OF[:7], n) for n in range(1, 5)]
for c, curve in curves.items():
    y = curve.points.price * bbl_factor(c)
    x = [months.index(m) for m in y.index]
    ax.plot(x, y, color=color[c], lw=2, ls="--" if c == "BRENT" else "-", marker="o", ms=7, mec="white", mew=1.5)
    ax.annotate(names[c], (x[-1], y.iloc[-1]), xytext=(0, 10), textcoords="offset points", ha="right", color="#191919", fontsize=9)
    ax.annotate(f"{y.iloc[0]:.2f}", (x[0], y.iloc[0]), xytext=(-8, 0), textcoords="offset points", ha="right", va="center", color="#666666", fontsize=8)
ax.set(xticks=range(4), xticklabels=[pd.Timestamp(m).strftime("%b %Y") for m in months], ylabel="USD per barrel", xlim=(-0.45, 3.15))
ax.set_title(f"Forward curves on {AS_OF}: later months are cheaper", loc="left", fontsize=11)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#e6e6e6", lw=0.8), ax.set_axisbelow(True)
fig.text(0.01, 0.01, "Source: EIA NYMEX settlements; Yahoo BZ=F for front-month Brent. Products converted at 42 gallons per barrel.", fontsize=7.5, color="#666666")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(FIG / "stage2_curves.png", dpi=160)
