"""The public page must show the same numbers as the system, for the evening each number belongs to."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402


@pytest.fixture(scope="module")
def saved():
    return json.loads((ROOT / "site" / "desk.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def by_day(saved):
    return {d["day"]: d for d in saved["days"]}


def test_saved_file_is_up_to_date(saved):
    fresh = json.loads(json.dumps(build_site.build_site()))
    assert len(fresh["days"]) == len(saved["days"])
    for new, old in zip(fresh.pop("days"), saved["days"]):
        assert _same(new, old), new["day"]
    assert _same(fresh, {k: v for k, v in saved.items() if k != "days"})


def _same(a, b) -> bool:
    """Equal, allowing a cent of rounding between computers."""
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(map(_same, a, b))
    if isinstance(a, float) or isinstance(b, float):
        return a == pytest.approx(b, abs=1.01 if abs(b) > 1000 else 0.011)
    return a == b


def test_known_results(by_day):
    assert by_day["2024-03-08"]["total"] == 144690.12
    assert by_day["2024-04-26"]["margin"] == min(d["margin"] for d in by_day.values()) == -1345570.0
    assert by_day["2024-03-08"]["risk"]["var99"] == 283579
    last = by_day["2024-07-08"]
    assert last["total"] == last["bank"] == -1072716.92 and last["deals"] == []


def test_no_evening_shows_the_future(by_day):
    """No evening may show something that happened later."""
    assert not any(i[0].startswith("NST") for i in by_day["2024-05-13"]["invoices"])           # still disputed
    assert any(p[1] == "INVOICE DISPUTED" for p in by_day["2024-05-13"]["problems"])
    assert [i[0] for i in by_day["2024-05-14"]["invoices"] if i[0].startswith("NST")] == ["NST-88R"]


def test_causes_add_up_to_the_change_in_result(by_day):
    first, last = by_day["2024-03-08"], by_day["2024-04-05"]
    assert sum(last["pnl"].values()) == pytest.approx(last["total"] - first["total"], abs=0.5)
    assert "risk" not in by_day["2024-04-08"] and "pnl" not in by_day["2024-04-08"]


def test_page_buttons_point_at_real_evenings(by_day):
    page = (ROOT / "site" / "desk.html").read_text(encoding="utf-8")
    moments = re.search(r"const MOMENTS = (.*);", page).group(1)
    days = re.findall(r"'(\d{4}-\d\d-\d\d)'", moments)
    assert len(days) == 5 and set(days) <= by_day.keys()
