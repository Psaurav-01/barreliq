"""Compare risk numbers with the desk's limits. Limits live in data/assumptions/limits.csv, not in code."""
from pathlib import Path

import pandas as pd

from .market import ROOT

WARN_AT = 0.80


def load(path: Path = ROOT / "data" / "assumptions" / "limits.csv") -> pd.DataFrame:
    return pd.read_csv(path)


def status(value: float, limit: float) -> str:
    used = abs(value) / limit
    return "BREACH" if used > 1 else "WARNING" if used >= WARN_AT else "OK"


def check(values: dict[str, float], limits: pd.DataFrame, as_of: str) -> pd.DataFrame:
    """One row per limit. A limit with no measured value is an error: a silent gap looks like a pass."""
    missing = set(limits.limit_id) ^ set(values)
    if missing:
        raise ValueError(f"limits and measurements do not match: {sorted(missing)}")
    out = limits.assign(as_of=as_of, value=limits.limit_id.map(values))
    out["used_pct"] = 100 * out.value.abs() / out["limit"]
    out["status"] = [status(v, l) for v, l in zip(out.value, out["limit"])]
    return out


def first_breach(path: pd.Series, limit: float) -> str | None:
    """First future day on which a position path goes over its limit if nobody trades."""
    over = path[path.abs() > limit]
    return None if over.empty else str(over.index[0])
