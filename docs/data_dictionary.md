# Data dictionary

Dates are `YYYY-MM-DD`, months are `YYYY-MM`. Money is in US dollars, and a plus sign means the desk receives it. One barrel (bbl) is 42 gallons.

## Database tables (`src/barreliq/schema.sql`)

### trades: one row per version of a deal

| Column | Meaning |
|---|---|
| trade_id, version | the deal and its version. An amendment adds a version |
| source_ref | broker or exchange reference, used to catch duplicates |
| book | CRUDE or PRODUCTS |
| counterparty | who the deal is with |
| deal_type | PHYSICAL, FUTURE or SWAP |
| side | BUY or SELL. A swap BUY pays fixed and receives the average |
| commodity, location | what and where |
| quantity, unit | always positive, in BBL, GAL or LOT |
| delivery_month | month of delivery, or the futures contract month |
| price_type | FIXED or INDEX (average of a benchmark plus a differential) |
| fixed_price, differential, price_unit | the price terms, per BBL or GAL |
| pricing_start, pricing_end | averaging window |
| tolerance_pct | how far the delivered quantity may differ from the contract |

### trade_events: every status change

`event_time`, `action`, `prior_status`, `new_status`, `user`, `reason`. The status of a trade is the one in its latest event.

### deliveries: plans and measured results

| Column | Meaning |
|---|---|
| kind | PLAN (a date) or ACTUAL (measured) |
| recorded_on, delivery_date | when it was entered, and the delivery day |
| loaded_bbl | quantity at loading, on the bill of lading or meter ticket |
| outturn_bbl | quantity measured on arrival |
| pay_bbl | quantity the contract says is paid for |

### invoices: every bill sent or received

| Column | Meaning |
|---|---|
| kind | PROVISIONAL, FINAL or SWAP |
| quantity, unit, price | as written on the bill |
| gross_usd, already_paid_usd, amount_usd | full amount, earlier payments, what is still to pay |
| status, note | MATCHED or DISPUTED, and the reason |
| replaces | the invoice this one corrects |

### cash_ledger: money at the bank

| Column | Meaning |
|---|---|
| kind | VARIATION_MARGIN, INVOICE or WRITE_OFF |
| cash_usd | money that moved |
| clears_usd | how much of the open amount this row closes. It differs from cash_usd only for a write-off |
| bank_ref | unique reference |

### market_prices, daily_marks, counterparties, contracts

Saved curve points with quality and source, saved daily values with the model version, the companies, and futures lot sizes.

## Input files

| File | Content | Source |
|---|---|---|
| `data/raw/eia_futures_*.csv` | WTI, RBOB, ULSD futures, months 1 to 4, to 5 April 2024 | EIA |
| `data/raw/eia_spot_*.csv` | daily spot prices | EIA |
| `data/raw/yahoo_brent_*.csv` | nearest Brent future | Yahoo Finance, BZ=F |
| `data/raw/yahoo_front_*.csv` | nearest WTI, RBOB and ULSD (column HO) future | Yahoo Finance, CL=F, RB=F, HO=F |
| `data/raw/roll_settlements_*.csv` | two next-month settlements on expiry days | news reports, named in the file |
| `data/raw/sofr_*.csv` | overnight rate, percent, to July 2024 | FRED |
| `data/assumptions/market_differentials.csv` | Houston and US Gulf crude premiums | invented |
| `data/assumptions/limits.csv`, `counterparties.csv` | risk limits, credit limits and default chances | invented |
| `data/assumptions/delivery_terms.csv` | loss allowance of the cargo | invented |

## Web page file

`site/desk.json`, written by `scripts/build_site.py`. Lists inside it have no column names, to keep the file small.

| Part | Content, in order |
|---|---|
| days[].day, total, bank, margin | the evening, the result so far, the bank balance, and the part of it from futures margin |
| days[].deals | trade, status, company, type, side, product, place, quantity, unit, month, value, price quality |
| days[].positions | product, futures month, net barrels |
| days[].problems | trade, problem, detail |
| days[].invoices | invoice, trade, kind, due date, invoiced, bank, open, status |
| days[].risk, pnl | VaR and expected shortfall, and P&L by cause since 8 March. Only until 5 April 2024 |
| limits, cargo, refinery | the saved tables of stages 4 and 5 |

## Quality flags

EXCHANGE, STALE, DERIVED, EXTRAPOLATED, ASSUMPTION and NOT NEEDED (the price is already fixed). See [the architecture note](architecture.md).
