"""Rebuild barreliq.db from the seed deals and print the blotter and positions."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from barreliq.seed import AS_OF, build  # noqa: E402

path = ROOT / "barreliq.db"
path.unlink(missing_ok=True)
store = build(str(path))
blotter, pos = store.blotter(), store.positions(AS_OF)
(ROOT / "results").mkdir(exist_ok=True)
blotter.to_csv(ROOT / "results" / "stage1_blotter.csv", index=False)
pos.to_csv(ROOT / "results" / "stage1_positions.csv", index=False)
print(blotter[["trade_id", "version", "book", "deal_type", "side", "commodity", "location", "delivery_month",
               "price_type", "signed_bbl", "status"]].to_string(index=False))
print(f"\nOpen positions as of {AS_OF} (barrels)\n" + pos.to_string(index=False))
print("\nAudit trail of T012\n" + store.history("T012").to_string(index=False))
