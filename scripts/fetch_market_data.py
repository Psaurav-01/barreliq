"""Download the real prices BarrelIQ uses and save dated snapshots in data/raw/.

1. EIA daily NYMEX settlements for contract months 1 to 4 (published only up to 5 April 2024):
     WTI  RCLC1..4 ($/bbl), RBOB EER_EPMRR_PE1..4_Y35NY_DPG ($/gal), heating oil/ULSD EER_EPD2F_PE1..4_Y35NY_DPG ($/gal)
2. EIA daily spot prices: WTI, Brent ($/bbl); Gulf Coast and New York gasoline and ULSD ($/gal)
3. Yahoo Finance: CL=F, RB=F, HO=F, the nearest WTI, RBOB and ULSD futures, which go on after EIA stops
4. Yahoo Finance: BZ=F, the nearest Brent future ($/bbl), plus the individual 2024 Brent months if Yahoo still has them

Run:  python scripts/fetch_market_data.py
Needs requests, xlrd and yfinance. The rest of BarrelIQ only reads the saved files.
"""
import io
import json
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd
import requests

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
START = "2006-01-01"
URL = "https://www.eia.gov/dnav/pet/hist_xls/{}d.xls"
FUTURES = {f"{c}_{n}": code.format(n=n) for n in range(1, 5) for c, code in
           {"WTI": "RCLC{n}", "RBOB": "EER_EPMRR_PE{n}_Y35NY_DPG", "ULSD": "EER_EPD2F_PE{n}_Y35NY_DPG"}.items()}
SPOT = {"WTI": "RWTC", "BRENT": "RBRTE",
        "GASOLINE_USGC": "EER_EPMRU_PF4_RGC_DPG", "GASOLINE_NYH": "EER_EPMRU_PF4_Y35NY_DPG",
        "ULSD_USGC": "EER_EPD2DXL0_PF4_RGC_DPG", "ULSD_NYH": "EER_EPD2DXL0_PF4_Y35NY_DPG"}
YAHOO = {"BRENT_FRONT": "BZ=F", "BRENT_2024-05": "BZK24.NYM", "BRENT_2024-06": "BZM24.NYM",
         "BRENT_2024-07": "BZN24.NYM", "BRENT_2024-08": "BZQ24.NYM"}

YAHOO_FRONT = {"WTI": "CL=F", "RBOB": "RB=F", "HO": "HO=F"}


def eia(code: str) -> pd.Series:
    r = requests.get(URL.format(code), headers={"User-Agent": "Mozilla/5.0 (research script)"}, timeout=60)
    r.raise_for_status()
    df = pd.read_excel(io.BytesIO(r.content), sheet_name="Data 1", skiprows=2).iloc[:, :2]
    s = pd.Series(pd.to_numeric(df.iloc[:, 1], errors="coerce").values, index=pd.to_datetime(df.iloc[:, 0])).dropna()
    return s[s.index >= START].sort_index()


def yahoo(ticker: str) -> pd.Series:
    import yfinance as yf
    df = yf.download(ticker, start=START, interval="1d", progress=False, auto_adjust=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    s = df["Close"].dropna()
    if s.empty:
        raise ValueError("no data returned")
    return s


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    stamp = date.today().isoformat()
    meta = {"fetched_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    for group, codes, get in [("eia_futures", FUTURES, eia), ("eia_spot", SPOT, eia), ("yahoo_brent", YAHOO, yahoo),
                             ("yahoo_front", YAHOO_FRONT, yahoo)]:
        got, meta[group] = {}, {}
        for name, code in codes.items():
            try:
                s = got[name] = get(code)
                meta[group][name] = {"code": code, "first": str(s.index[0].date()), "last": str(s.index[-1].date()),
                                     "rows": len(s)}
            except Exception as e:                      # report it and carry on
                meta[group][name] = {"code": code, "error": repr(e)}
        if got:
            pd.DataFrame(got).sort_index().rename_axis("date").to_csv(RAW / f"{group}_{stamp}.csv")
    (RAW / f"snapshot_{stamp}.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
