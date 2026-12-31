# Architecture

```mermaid
flowchart TB
    subgraph data[Data]
        raw[data/raw<br/>EIA, Yahoo Finance, FRED]
        ass[data/assumptions<br/>invented limits, credit terms, premiums]
    end
    subgraph record[Trade record]
        store[store.py + lifecycle.py<br/>capture, amend, confirm]
        db[(SQLite<br/>schema.sql)]
    end
    market[market.py<br/>curves and quality flags]
    val[valuation.py<br/>value and exposure from one formula]
    subgraph out[What the desk reads]
        risk[risk.py, pnl.py<br/>positions, hedge, P&L explain]
        limits[var.py, stress.py, limits.py, credit.py]
        ref[refinery.py<br/>margin hedge study]
        settle[settlement.py<br/>delivery, invoice, cash, reconciliation]
    end
    app[app.py<br/>Streamlit dashboard, local]
    site[build_site.py<br/>site/desk.json]
    web[desk.html<br/>Trading desk web page]
    mon[Crack spread monitor<br/>Live margins web page]

    raw --> market
    ass --> market
    ass --> limits
    store <--> db
    market --> val
    db --> val
    val --> risk
    val --> limits
    market --> ref
    val --> settle
    db <--> settle
    risk --> app
    limits --> app
    ref --> app
    settle --> app
    risk --> site
    limits --> site
    ref --> site
    settle --> site
    site --> web
    web <-->|page links| mon
```

`seed.py` holds the first 13 deals. `replay.py` runs the desk from 8 March to 8 July 2024 through the same functions a user would call.

## Two ways to see it

`app.py` runs the full system on your own computer. `scripts/build_site.py` runs the same functions once, saves the answer for each evening in `site/desk.json`, and `site/desk.html` displays it. A browser can't run the Python code, and
the desk's dates are in the past, so nothing has to be calculated again when someone opens the page.

The web page is published from the crack spread monitor's repository, next to its own page. `site/desk.html` and `site/desk.json` are the originals. After a change here, run `build_site.py` and copy both files to `docs/` there. The two
pages share an address and a menu but no data: the monitor refreshes every trading day, and the desk is a replay of March to July 2024.

## Four decisions

**Records are never changed.** An amendment is a new version, a status is the latest event, and a wrong invoice is replaced. Database triggers refuse updates and deletes. That is why the dashboard can
show any past evening as it was known then.

**Value and exposure come from one place.** Every deal is written as cash plus barrels per futures month plus barrels per location. Value and exposure both read that form, so they can't disagree.

**Every price says how good it is.** EXCHANGE is a real settlement, STALE is an older one, DERIVED is calculated from real prices, EXTRAPOLATED is beyond the last month. A mark takes the weakest quality it uses, and ASSUMPTION if it
needs an invented premium.

**The model refuses instead of guessing.** Missing prices, quantities outside tolerance, payments without a matched invoice and trades that are not confirmed raise an error.

## The check that ties it together

    result = money in the bank + value of what is still open + oil in the tank

On the last day nothing is open, so the result has to equal the bank balance. It does, to the cent. `tests/test_stage5.py` checks it.
