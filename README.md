# BarrelIQ

A small energy trading and risk management (ETRM) system in Python and SQL. It follows the deals of a fictional oil desk from trade entry to the last payment: positions, valuation, daily P&L, VaR, limits, credit, delivery,
invoices and cash.

The companies and deals are invented. The futures, spot prices and interest rates are real. It is a learning project and not a production system.

**Open it in a browser:** [Trading desk](https://psaurav-01.github.io/Crack-spread-monitor/desk.html). It shares one site with my [crack spread monitor](https://psaurav-01.github.io/Crack-spread-monitor/), which follows today's refining margins.

![Trading desk page](docs/screenshots/site.png)

## What it shows

| | |
|---|---|
| Book value on 8 March 2024 | $144,690 across 12 open deals |
| Daily P&L explained, 1 March to 5 April 2024 | largest unexplained amount on any trade and day: $4.14 |
| One-day 99% VaR | $283,579, more than half of it from one gasoline location gap |
| VaR backtest, 3,541 days from November 2009 to April 2024 | 45 breaches against 35 expected with historical simulation, 90 with a normal distribution |
| Limits and credit | 2 breaches found: a cargo premium position and one customer's unpaid invoice |
| 3-2-1 refinery margin hedge, 212 months from August 2006 | removes 68% of the variance. Hedging only the crude makes it almost four times as large |
| Run to the last payment, 8 July 2024 | the calculated result, -$1,072,717, equals the bank balance to the cent |
| A cargo hedged with futures | still lost $1.08 million, $765,000 of it from the price step between June and July |

![Money in the bank against the result](figures/stage5_cash_vs_result.png)

The bank balance and the result are millions of dollars apart while bills are open. They meet when the last one is paid.

## Run it

```
pip install -r requirements.txt
streamlit run app.py
```

The web page needs no installation and shows the main results. This local dashboard goes deeper. It has nine pages, a date slider that shows any evening as it was known then, filters by book and commodity, and a CSV download for each table.

| Script | What it prints and saves |
|---|---|
| `python scripts/init_db.py` | trades, audit trail, positions |
| `python scripts/run_valuation.py` | curves and marks for 8 March 2024 |
| `python scripts/run_risk_pnl.py` | exposure, hedge, daily P&L explain |
| `python scripts/run_risk_limits.py` | VaR, stress, limits, credit, refinery hedge |
| `python scripts/run_settlement.py` | deliveries, invoices, cash, reconciliation |
| `python scripts/build_site.py` | `site/desk.json`, the data behind the web page |
| `python -m pytest` | 148 tests |

## How it is built

| Part | What it does |
|---|---|
| Trade record | versions, status rules, and a log that can't be edited. The person who enters a trade can't confirm it |
| Market data | forward curves in which every point carries a quality flag |
| Valuation and exposure | both come from the same formula, so they always agree |
| Risk | P&L explain, historical VaR and expected shortfall, stress tests, limits, simulated credit exposure |
| Settlement | measured quantity, provisional and final invoices, disputes, variation margin, reconciliation with the bank |

More detail: [architecture](docs/architecture.md), [data dictionary](docs/data_dictionary.md).

![Settlement page with a disputed invoice](docs/screenshots/settlement.png)

## Data

| Data | Source | Period used |
|---|---|---|
| WTI, RBOB and ULSD futures, contract months 1 to 4 | EIA (NYMEX settlements) | 2006 to 5 April 2024 |
| Nearest WTI, RBOB and ULSD future | Yahoo Finance | 8 April to 8 July 2024 |
| Nearest Brent future | Yahoo Finance BZ=F | 31 July 2007 to 8 July 2024 |
| Spot prices | EIA | 2006 to 8 July 2024 |
| SOFR | FRED | February to July 2024 |
| Two settlements on contract expiry days | news reports named in the file | 22 and 30 April 2024 |

EIA stopped publishing futures settlements after 5 April 2024, so the desk starts in March 2024. Yahoo and EIA agree up to rounding on all 316 trading days compared, January 2023 to 5 April 2024.

## Limits of the model

- Brent months after the nearest one are derived: WTI for that month plus the day's Brent-WTI gap. After 5 April 2024 the later months of WTI, gasoline and diesel are derived too.
- The crude premiums at Houston and the US Gulf, the limits, the credit terms, and all quantities, delays and mistakes are invented. They are kept in `data/assumptions` and `src/barreliq/replay.py`.
- Freight, demurrage, quality adjustments, taxes, payment netting and brokerage fees are left out.
- Dates cover 2024 only.

## Notes

Each stage has a lesson that explains the ideas from the start, with numbers from this desk.

1. [How an oil trade lives inside an ETRM system](notes/01_trades_and_lifecycle.md), and [trading in practice](notes/01b_trading_in_practice.md)
2. [Market data, forward curves and what a trade is worth](notes/02_market_data_and_valuation.md)
3. [Exposure, hedging and daily P&L](notes/03_exposure_hedging_pnl.md), and [options, credit, contracts and shipping](notes/03b_quiz_notes.md)
4. [VaR, stress tests, limits, credit and the refinery hedge](notes/04_risk_limits_and_credit.md), and [quiz notes](notes/04b_quiz_notes.md)
5. [Delivery, invoices, payment and the dashboard](notes/05_delivery_invoicing_settlement.md), and [quiz notes](notes/05b_quiz_notes.md)

## Licence

MIT
