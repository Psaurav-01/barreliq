"""Price exposure by contract month, the futures hedge that removes it, and how it will change as prices get fixed."""
import pandas as pd

from .contracts import CONTRACTS
from .valuation import legs


def exposure(trades: list[dict], settle, day: str) -> pd.DataFrame:
    """Barrels whose value moves one-for-one with each futures price ('FLAT') or location differential ('BASIS').

    Long is positive. `bucket` is the contract month for FLAT rows and the location for BASIS rows.
    """
    rows = []
    for t in trades:
        l = legs(t, day, settle)
        base = {"trade_id": t["trade_id"], "book": t["book"], "commodity": l.commodity,
                "source": "PHYSICAL" if t["deal_type"] == "PHYSICAL" else "PAPER"}
        rows += [base | {"kind": "FLAT", "bucket": m, "bbl": q} for m, q in l.flat.items()]
        if l.basis_bbl and l.location not in ("CUSHING", "NY HARBOR", "NORTH SEA"):
            rows.append(base | {"kind": "BASIS", "bucket": l.location, "bbl": l.basis_bbl})
    return pd.DataFrame(rows, columns=["trade_id", "book", "commodity", "source", "kind", "bucket", "bbl"])


def net_position(exp: pd.DataFrame) -> pd.DataFrame:
    """Physical, paper and net flat-price barrels per book, commodity and contract month."""
    flat = exp[exp.kind == "FLAT"]
    p = flat.pivot_table(index=["book", "commodity", "bucket"], columns="source", values="bbl", aggfunc="sum",
                         fill_value=0.0).reindex(columns=["PHYSICAL", "PAPER"], fill_value=0.0)
    p["NET"] = p.PHYSICAL + p.PAPER
    return p.reset_index().rename(columns={"bucket": "contract_month"}).rename_axis(columns=None)


def hedge(net: pd.DataFrame) -> pd.DataFrame:
    """Whole futures lots that bring each contract month closest to zero, and what is left over."""
    out = net[["book", "commodity", "contract_month", "NET"]].copy()
    per_lot = out.commodity.map(lambda c: CONTRACTS[c].bbl_per_lot)
    out["hedge_lots"] = (-out.NET / per_lot).round().astype(int)
    out["left_over_bbl"] = out.NET + out.hedge_lots * per_lot
    return out


def exposure_path(trades: list[dict], days: list[str]) -> pd.DataFrame:
    """Flat-price barrels per commodity on future days if nothing else is traded.

    Only the calendar matters here: which pricing days have passed and which contracts have expired.
    """
    unknown = lambda commodity, month, day: 0.0          # noqa: E731  future settlements do not affect barrels
    rows = {d: exposure(trades, unknown, d).query("kind == 'FLAT'").groupby("commodity").bbl.sum() for d in days}
    return pd.DataFrame(rows).T.fillna(0.0).rename_axis(index="day", columns=None)
