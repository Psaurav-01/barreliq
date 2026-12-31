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
    app[app.py<br/>Streamlit dashboard]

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
```

`seed.py` holds the first 13 deals. `replay.py` runs the desk from 8 March to 8 July 2024 through the same functions a user would call.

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
