"""Run the desk and save what the public web page needs:  python scripts/build_site.py

Writes site/desk.json, which site/desk.html reads. Both files are copied into docs/ of the crack spread monitor, so the
two projects open from one address. All numbers come from the same functions as app.py. The page itself calculates nothing.
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from barreliq import pnl, replay, risk, settlement, var  # noqa: E402
from barreliq.market import Market  # noqa: E402
from barreliq.scenarios import daily_changes  # noqa: E402
from barreliq.seed import build  # noqa: E402
from barreliq.valuation import mark_book  # noqa: E402

LAST_CURVE = "2024-04-05"                           # P&L explain and VaR need the full futures curve, which stops here
OUT = ROOT / "site" / "desk.json"


def records(df: pd.DataFrame, columns: list[str], digits: int = 2) -> list[list]:
    """Rows as plain lists, with empty cells as null."""
    df = df[columns].round(digits).astype(object)
    return df.where(df.notna(), None).values.tolist()


def risk_on(market: Market, changes: pd.DataFrame, day: str) -> dict:
    window = changes.loc[:day].iloc[-var.WINDOW:]
    total = var.simulate(var.dollar_exposure(build().trades_on(day), market, day), window).sum(axis=1)
    return {"var99": round(var.var(total)), "es975": round(var.es(total))}


def snapshot(store, market, day: str) -> dict:
    """Everything the page shows for one evening, as it was known that evening."""
    trades = store.trades_on(day)
    worth = settlement.desk_value(store, market, day)
    out = {"day": day, "total": round(worth["total"], 2), "bank": round(worth["margin_cash"] + worth["invoice_cash"], 2),
           "margin": round(worth["margin_cash"], 2), "deals": [], "positions": []}
    if trades:
        deals = pd.DataFrame(trades).merge(mark_book(trades, market, day)[["trade_id", "value_usd", "quality"]], on="trade_id")
        out["deals"] = records(deals, ["trade_id", "status", "counterparty", "deal_type", "side", "commodity", "location",
                                       "quantity", "unit", "delivery_month", "value_usd", "quality"], 0)
        exposure = risk.exposure(trades, market.settle, day)
        if len(exposure):
            net = risk.net_position(exposure)
            out["positions"] = records(net[net.NET.abs() >= 0.5], ["commodity", "contract_month", "NET"], 0)
    out["problems"] = records(settlement.exceptions(store, day), ["trade_id", "problem", "detail"])
    out["invoices"] = records(settlement.reconcile(store, day), ["invoice_id", "trade_id", "kind", "due_on", "invoiced_usd",
                                                                 "bank_usd", "open_usd", "status"])
    return out


def build_site() -> dict:
    store, market, days = replay.run()
    early = Market()
    changes = daily_changes(early)
    causes = pnl.history(build(), early, [d for d in days if d <= LAST_CURVE])
    out = []
    for day in days:
        row = snapshot(store, market, day)
        if day <= LAST_CURVE:
            row["risk"] = risk_on(early, changes, day)
            so_far = causes[(causes["to"] <= day) & (causes["from"] != causes["to"])]
            row["pnl"] = {c: round(float(so_far[c].sum()), 2) for c in [*pnl.CAUSES, "unexplained"]}
        out.append(row)
    saved = lambda name: pd.read_csv(ROOT / "results" / f"{name}.csv")              # noqa: E731
    return {"lastCurve": LAST_CURVE, "riskDay": "2024-03-08", "days": out,
            "limits": records(saved("stage4_limits"), ["description", "unit", "value", "limit", "used_pct", "status"], 1),
            "cargo": records(saved("stage5_cargo"), ["cargo", "usd"]),
            "refinery": records(saved("stage4_refinery"), ["hedge", "std", "worst_month", "variance_removed"], 3)}


if __name__ == "__main__":
    data = build_site()
    text = json.dumps(data, separators=(",", ":"), allow_nan=False)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text + "\n", encoding="utf-8")
    last = data["days"][-1]
    print(f"{OUT.relative_to(ROOT)}: {len(data['days'])} evenings, {len(text) / 1000:.0f} KB. "
          f"Final result {last['total']:,.2f}, bank {last['bank']:,.2f}")
