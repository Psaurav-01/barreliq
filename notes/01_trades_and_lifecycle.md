# Lesson 1. How an oil trade lives inside an ETRM system

This lesson assumes no trading knowledge. Every term is explained where it first appears, and there is a glossary at
the end. The examples use the 13 trades already in BarrelIQ. Those trades are invented, and where an example needs a
later market price, that price is invented too, to keep the arithmetic easy. When you've finished, continue with
[Lesson 1b, Trading in practice](01b_trading_in_practice.md).

**Contents**

1. The desk and what it trades
2. Long and short: who gains when prices move
3. Physical deals
4. Futures
5. Swaps
6. Hedging, with a full example
7. Fixed price and index price
8. Spreads and basis: why a hedge is rarely perfect
9. What an ETRM system is
10. The life of one trade, step by step
11. Amending and cancelling
12. How BarrelIQ stores all this
13. Reading the position report line by line
14. Exceptions and interview traps
15. Glossary

---

## 1. The desk and what it trades

Crude oil is pumped from the ground, moved by pipeline or ship to a refinery, and turned into products such as petrol
(called *gasoline* in the US), diesel and jet fuel. The products then go to terminals and customers. At each step
somebody buys and somebody sells.

A **trading desk** is a team that does this buying and selling for a company. Our desk is fictional. It keeps its trades
in two **books**. A book is simply a named group of trades whose results are measured together. Ours are `CRUDE` and
`PRODUCTS`.

### The four markets

There are hundreds of grades of oil. It would be hard to agree a price for each one from nothing, so the industry uses a
few well-known grades as reference prices, called **benchmarks**. Other grades are priced as "benchmark plus or minus
something".

| Name in BarrelIQ | What it is | Where the price applies | Quoted in |
|---|---|---|---|
| `WTI` | West Texas Intermediate, the main US crude benchmark. It is *light* (flows easily and gives plenty of petrol and diesel) and *sweet* (low in sulphur) | Cushing, Oklahoma, a large inland hub of pipelines and storage tanks | $ per barrel |
| `BRENT` | The main international crude benchmark, based on North Sea oil that is loaded onto ships | North Sea | $ per barrel |
| `RBOB` | US gasoline before ethanol is added. The letters stand for *Reformulated Blendstock for Oxygenate Blending* | New York Harbor | $ per gallon |
| `ULSD` | Ultra-low-sulphur diesel. Heating oil and diesel are close relatives, so you will also see this market called heating oil, or HO | New York Harbor | $ per gallon |

### Barrels and gallons

US crude is priced per **barrel** (bbl), but US products are priced per **gallon** (gal). One barrel is **42 US gallons**.

So diesel at $2.70 per gallon is 2.70 × 42 = **$113.40 per barrel**. You must convert before you compare products with
crude or add them together. Mixing the two units is one of the most common errors in this business, so BarrelIQ refuses
a diesel trade that is priced per barrel.

---

## 2. Long and short: who gains when prices move

These two words appear everywhere.

* **Long** means you gain if the price rises and lose if it falls. If you have bought something at a fixed price, you
  are long.
* **Short** means you gain if the price falls and lose if it rises. If you have agreed to sell something at a fixed
  price and haven't bought it yet, you are short.

Example: you agree today to buy oil at $78.50. Tomorrow the market is at $80. You still pay only $78.50 for something
worth $80, so you are $1.50 a barrel better off. If the market falls to $77, you must still pay $78.50, so you are $1.50
worse off. That is a long position.

In BarrelIQ, long quantities are positive and short quantities are negative. "+100,000" means long 100,000 barrels, and
"−50,000" means short 50,000 barrels.

Your **position** is the total of what you are long and short. Your **exposure** is how much money you gain or lose when
a price moves. If you are long 100,000 barrels, a $1 rise earns $100,000 and a $1 fall costs $100,000.

If your longs and shorts cancel out, you are **flat**.

---

## 3. Physical deals

In a **physical deal**, real oil changes hands. The two sides must agree on:

* the grade, the quantity and the place;
* the month of delivery;
* the price, or a formula for working it out;
* the **tolerance**: how far the delivered quantity may differ from the agreed quantity. Ships and pipelines never load
  the exact number, so contracts allow, for example, plus or minus 5%.

The other party in a deal is called the **counterparty**.

Our first trade is physical:

> **T001:** buy 100,000 barrels of WTI from Prairie Producers, delivered at Cushing in May 2024, at $78.50 a barrel.

The total cost is 100,000 × 78.50 = $7,850,000. The deal was made on 1 March and the oil arrives in May. For those two
months the desk is long 100,000 barrels, although it has received nothing yet. **The risk starts when the deal is
agreed, not when the oil arrives.** This is why trades must be recorded immediately.

You have seen the operational side of this at HPCL, with inventory, dispatch and coordination with the refinery. What
trading adds is the question "what is this commitment worth today, and what happens to us if the price moves?"

---

## 4. Futures

A **futures contract** is a standard agreement, traded on an exchange, to buy or sell a fixed amount of something in a
given month at a price agreed today. An **exchange** is an organised marketplace. WTI, RBOB and ULSD futures trade on
**NYMEX**, which belongs to CME Group. Brent futures trade on **ICE**.

Futures differ from physical deals in four ways.

**1. The size is fixed.** You trade in whole contracts, called **lots**. One lot of WTI or Brent is 1,000 barrels. One
lot of RBOB or ULSD is 42,000 gallons, which is also 1,000 barrels. To cover 100,000 barrels you need 100 lots.

**2. You don't face the other trader directly.** A **clearing house** stands in the middle. It becomes the buyer to
every seller and the seller to every buyer. If one trader fails to pay, the clearing house deals with it.

**3. Gains and losses are paid in cash every day.** At the end of each day the exchange publishes an official price, the
**settlement price**. If the price moved in your favour, cash is added to your account. If it moved against you, cash is
taken out. This daily payment is **variation margin**. You also leave a deposit, called **initial margin**, as security.

Suppose you *sell* one lot of WTI at $78.60. One lot is 1,000 barrels, so each $1 move is worth $1,000.

| Day | Settlement price | Move | Cash to you, because you are short |
|---|---|---|---|
| 1 | $78.00 | 78.60 → 78.00, down 0.60 | +$600 |
| 2 | $79.00 | 78.00 → 79.00, up 1.00 | −$1,000 |
| 3 | $77.10 | 79.00 → 77.10, down 1.90 | +$1,900 |
| **Total** | | 78.60 → 77.10, down 1.50 | **+$1,500** |

The daily payments add up to exactly the total move: 1.50 × 1,000 = $1,500. Remember this for the profit and loss lesson. Once the
cash has been paid, it must not be counted again as a gain you are still owed.

**4. They expire.** Each contract has a last trading day, its **expiry**. The May 2024 WTI contract stopped trading on
22 April 2024, *before* May began. A trader who doesn't want to deliver or receive oil must close the position before
then, by making the opposite trade. If you sold 100 lots, you buy 100 lots back.

BarrelIQ calculates the expiry date and refuses a futures trade dated after it.

Futures matter because they are quick and cheap to trade. You can change your price risk in seconds without finding
anybody who wants physical oil. Traders call futures and swaps **paper**, to distinguish them from physical barrels.

---

## 5. Swaps

A **swap** is a private contract between two parties, often a company and a bank. One side pays a **fixed** price. The
other pays the **floating** price, which is the average market price over an agreed period. No oil moves. At the end,
only the difference is paid.

* **Buying** a swap means you pay fixed and receive floating. You gain if prices rise, so you are long.
* **Selling** a swap means you receive fixed and pay floating. You gain if prices fall, so you are short.

> **T011:** buy a swap on 1,050,000 gallons of ULSD (25,000 barrels) at a fixed price of $2.62, averaged over May 2024.

| Average ULSD price in May | Difference from 2.62 | Result |
|---|---|---|
| $2.70 | +0.08 | The bank pays us 0.08 × 1,050,000 = **$84,000** |
| $2.55 | −0.07 | We pay the bank 0.07 × 1,050,000 = **$73,500** |

Why use a swap when futures exist? Many physical deals are priced on a monthly average, and a swap that pays the
monthly average matches them well. A swap can also be any size. The drawback is that no clearing house stands in the
middle of a private swap like this one, so if the bank fails, you may not be paid. That is **credit risk**, and we add
it in Stage 4. Some swaps do go through a clearing house; section 14 covers those.

---

## 6. Hedging, with a full example

To **hedge** is to take a second position that gains when your first one loses. You give up possible profit in return
for less risk.

After buying the 100,000 barrels in T001, the desk is long and worried about a fall in price. So on the same day it did
this:

> **T002:** sell 100 lots of May 2024 WTI futures at $78.60.

100 lots × 1,000 = 100,000 barrels, the same size, place and month as T001. Now look at what happens if the market goes
to $83.50 or to $73.50. For now, assume the physical oil and the futures end at the same price.

| Final price | T001: bought at 78.50 | T002: sold at 78.60 | Total |
|---|---|---|---|
| $83.50 | (83.50 − 78.50) × 100,000 = +$500,000 | (78.60 − 83.50) × 100,000 = −$490,000 | **+$10,000** |
| $73.50 | (73.50 − 78.50) × 100,000 = −$500,000 | (78.60 − 73.50) × 100,000 = +$510,000 | **+$10,000** |

The result is the same both times. By buying at 78.50 and selling at 78.60, the desk locked in 10 cents a barrel, and
the direction of the market no longer matters. Without the hedge the result would have been half a million dollars
either way.

---

## 7. Fixed price and index price

This is the most important idea in the lesson.

A physical deal can be priced in two ways.

**Fixed price.** The number is agreed today. T001 is fixed at $78.50. You are exposed to the market immediately.

**Index price**, also called *floating*. The two sides agree a *formula*, and the number is worked out later:

> **T003:** buy a 500,000 barrel cargo from North Sea Trading, delivered to the US Gulf in May 2024, priced at the
> average Brent price from 15 to 19 April 2024, plus $1.20 a barrel.

Two new terms:

* The days 15 to 19 April are the **pricing window**, also called the pricing period.
* The $1.20 is the **differential**. It covers the differences between this cargo and the benchmark, such as quality,
  location and freight.

### How the price is worked out

Suppose Brent settles like this in the window:

| Mon 15 | Tue 16 | Wed 17 | Thu 18 | Fri 19 | Average |
|---|---|---|---|---|---|
| 82.00 | 82.60 | 81.90 | 82.50 | 83.00 | **82.40** |

The price is 82.40 + 1.20 = $83.60. The bill is 83.60 × 500,000 = $41,800,000.

### Why the price exposure is zero before the window

Look at the desk on 8 March, more than a month before the window. Suppose Brent jumps by $5 that day.

* The cargo will be worth $5 more when it arrives.
* The desk will also *pay* about $5 more for it, because the formula follows Brent.

The two cancel. The desk has neither gained nor lost. It is due to receive 500,000 barrels, but it has **no exposure to
the overall level of the Brent price**. Traders call that overall level the **flat price** or *outright price*.

Compare T001. If WTI jumps $5, the oil is worth $5 more but the desk still pays $78.50, so it gains. That is the
difference between a fixed price and an index price.

### What happens during the window

Each day of the window fixes one fifth of the price. After Monday, 100,000 of the 500,000 barrels have a known cost. For
those barrels the desk now behaves like T001: if Brent rises on Tuesday, it gains on them. So the flat-price exposure
builds up:

| After | Barrels with a fixed cost | Flat-price exposure |
|---|---|---|
| Before 15 April | 0 | 0 |
| Mon 15 | 100,000 | long 100,000 |
| Tue 16 | 200,000 | long 200,000 |
| Wed 17 | 300,000 | long 300,000 |
| Thu 18 | 400,000 | long 400,000 |
| Fri 19 | 500,000 | long 500,000 |

A desk that doesn't want this risk sells about 100 lots of Brent futures on each day of the window.

### What risk is there before the window?

The differential. The desk has promised to pay Brent **plus $1.20**. If similar cargoes later trade at Brent plus only
$0.70, the desk is paying $0.50 too much: 0.50 × 500,000 = **$250,000** lost, whatever Brent itself did.

### Why the system needs two numbers

"How many barrels are we long?" therefore has two correct answers:

* `physical_bbl`: barrels we will receive or deliver. Operations need this to arrange ships and tanks. For T003 it is
  +500,000.
* `flat_price_bbl`: barrels whose value moves with the market price. Risk managers need this. For T003 it is 0 on 8
  March.

If a system showed only the first number, a trader might "hedge" T003 by selling 500 lots of Brent. There was no
flat-price risk to remove, so that trade would create a new short position of 500,000 barrels.

---

## 8. Spreads and basis: why a hedge is rarely perfect

A **spread** is the difference between two prices. Much of oil trading is about spreads, not the overall price level.

### Spread between two benchmarks

> **T005:** buy 50 lots of June Brent at $81.90. **T006:** sell 50 lots of June WTI at $77.60.

The spread is 81.90 − 77.60 = **$4.30**. The desk is betting that the gap widens. Say Brent rises to $83.40 and WTI to
$78.40:

* Brent: +1.50 × 50,000 barrels = +$75,000
* WTI, sold: −0.80 × 50,000 barrels = −$40,000
* Total: **+$35,000**

Check it with the spread. The gap is now 83.40 − 78.40 = $5.00, which is $0.70 wider, and 0.70 × 50,000 = $35,000.

### Spread between two months

The same oil has a different price for each delivery month. The list of prices by month is the **forward curve**.

* If later months cost *more* than nearer ones, the curve is in **contango**. This often happens when there is plenty of
  oil now, and the higher later price helps pay for storage.
* If nearer months cost *more*, the curve is in **backwardation**. This often happens when oil is scarce now and buyers
  pay extra for quick delivery.

The difference between two months is a **calendar spread** or *time spread*.

### Spread between crude and products

A refinery buys crude and sells products, so it cares about the gap between them, the **crack spread**. "Cracking" is
the refinery process that breaks large oil molecules into smaller ones.

The usual version is **3:2:1**: 3 barrels of crude make about 2 of gasoline and 1 of diesel. Using the desk's futures
prices (WTI 78.60, RBOB 2.56, ULSD 2.66):

1. Gasoline: 2.56 × 42 = $107.52 a barrel. Two barrels bring in $215.04.
2. Diesel: 2.66 × 42 = $111.72. One barrel brings in $111.72.
3. Total sales: $326.76.
4. Crude cost: 3 × 78.60 = $235.80.
5. Margin: 326.76 − 235.80 = $90.96 for 3 barrels, or **$30.32 per barrel of crude**.

This is only practice in the arithmetic, because these three futures have different delivery months. A real crack spread
compares matching months.

### Basis

**Basis** is the difference between the price of the thing you actually have and the price of the futures you hedge it
with. In section 6 we assumed they were equal. Now suppose WTI futures end at $83.50 but our physical oil is worth only
$83.20:

* Physical: (83.20 − 78.50) × 100,000 = +$470,000
* Futures: (78.60 − 83.50) × 100,000 = −$490,000
* Total: **−$20,000**, not +$10,000.

A 30 cent basis move changed the result by $30,000. The risk that basis moves is **basis risk**, and futures can't
remove it.

### A hedge that nets to zero and still loses

> **T009:** buy 1,050,000 gallons of gasoline (25,000 barrels), delivered in the **US Gulf** in **April**, at $2.48.
> **T010:** sell 25 lots of RBOB futures (25,000 barrels), which means **New York Harbor**, in **May**, at $2.56.

+25,000 and −25,000 add up to zero, so this looks fully hedged. But the two legs differ in place and in month. Suppose a
Gulf refinery restarts and fills the local market. Gulf April gasoline falls 8 cents, while New York May falls only 3
cents:

* T009: −0.08 × 1,050,000 = −$84,000
* T010: +0.03 × 1,050,000 = +$31,500
* Total: **−$52,500**

The desk lost money with a total position of zero. There are two remaining risks. One is the price gap between the Gulf
and New York (**location basis**). The other is the gap between April and May (**time spread**). So a position report
must never add up different places and months without showing them separately.

---

## 9. What an ETRM system is

**ETRM** stands for *energy trading and risk management*. It is the software in which an energy company records its
trades and follows them until the last payment. Each day it must answer four questions:

1. **What have we agreed?** Every trade, with its exact terms.
2. **What are we exposed to?** Positions by product, place and month.
3. **What is it worth?** The value of each trade at today's prices, and today's profit or loss.
4. **Who owes whom?** Deliveries, invoices and payments.

Stage 1 answers the first and begins the second. The later stages cover the rest.

Three groups use it, and they are kept separate on purpose:

| Group | What they do | What they do in the system |
|---|---|---|
| **Front office** | Traders, who make the deals | Enter trades |
| **Middle office** | Risk and control staff, independent of the traders | Check trades, measure risk, calculate profit and loss |
| **Back office** | Settlement and accounting staff | Send invoices, match payments |

They are separate because a trader who could also approve their own trades and calculate their own profit could hide a
loss. A fourth group, **operations** or *schedulers*, arranges ships, pipelines and tanks.

---

## 10. The life of one trade, step by step

A trade's current stage is its **status**. We follow T007 from start to finish:

> **T007:** sell 2,100,000 gallons of ULSD (50,000 barrels) to Harbor Fuels, delivered at New York Harbor in April 2024,
> at $2.70 a gallon, with 5% tolerance.

In our data T007 has reached *Scheduled*. The later steps below show what would happen next.

**1. Captured.** The trader agrees the deal on 5 March and types it into the system. This is **trade capture**. From
now on the trade counts in positions, because the risk already exists.

**2. Confirmed.** The middle office sends the terms to Harbor Fuels, and both sides check that they recorded the same
deal. If we wrote $2.70 and they wrote $2.07, it is much better to find out now than after delivery.

**3. Scheduled.** Operations books the terminal, the barge or pipeline space, and the dates.

**4. Actualized.** The diesel is delivered and measured. **Actualization** means replacing the planned quantity with
the real one. Suppose 2,058,000 gallons were delivered, 2% less than planned. The 5% tolerance allows anything from
1,995,000 to 2,205,000 gallons, so this is within the contract.

This also changes the hedge. T008 bought 50 lots of ULSD futures to cover 50,000 barrels, but only 49,000 were
delivered. The desk now holds 1 lot too many and should sell it. Operations and risk need the same system so that
somebody notices this.

**5. Invoiced.** The back office bills the *actual* quantity: 2,058,000 × 2.70 = **$5,556,600**. The planned quantity
would have given $5,670,000, which is $113,400 too much.

**6. Settled.** Harbor Fuels pays, the back office matches the payment to the invoice, and the trade is finished.

**Futures and swaps take a shorter path:** Captured, Confirmed, Settled. No oil moves, so there is nothing to schedule
or measure.

The full set of allowed moves:

| Current status | Physical deal can move to | Future or swap can move to |
|---|---|---|
| Captured | Confirmed, Cancelled | Confirmed, Cancelled |
| Confirmed | Scheduled, Cancelled, or back to Captured if amended | Settled, Cancelled, or back to Captured if amended |
| Scheduled | Actualized, Cancelled, or back to Captured if amended | – |
| Actualized | Invoiced | – |
| Invoiced | Settled | – |
| Settled or Cancelled | Nothing. The trade is closed | Nothing. The trade is closed |

A captured trade can also be amended, and it then stays Captured. BarrelIQ refuses anything not in this table. For
example, you can't invoice oil that hasn't been delivered.

---

## 11. Amending and cancelling

**Amending** means changing the terms. T012 is a swap in which we sell WTI at $77.40 for June. It was captured on 7
March for 25,000 barrels and confirmed. On 8 March both sides agreed on 30,000. Its history now reads:

| Version | Time | What happened | Status after | Who |
|---|---|---|---|---|
| 1 | 7 March 10:00 | Captured, 25,000 barrels | Captured | trader1 |
| 1 | 7 March 16:00 | Confirmed | Confirmed | middle_office |
| 2 | 8 March 11:00 | Amended to 30,000 barrels | **Captured** | trader1 |
| 2 | 8 March 15:00 | Confirmed again | Confirmed | middle_office |

Two points matter here.

**The old version is kept.** The risk report for 7 March was calculated on 25,000 barrels. If we overwrote the number,
nobody could reproduce or explain that report.

**The status goes back to Captured.** The counterparty confirmed 25,000 barrels. It has not yet confirmed 30,000. If the
system left the trade as Confirmed, it would claim an agreement that nobody has checked. A dishonest trader could also
get a small trade confirmed and then quietly make it bigger.

**Cancelling** means the trade should not exist. T013 was a **fat finger**, which is a typing error: 4,200,000 gallons
instead of 420,000, or 100,000 barrels instead of 10,000. It was cancelled 20 minutes later. It no longer counts in
positions, but it stays in the records with the reason. Someone reviewing the desk should be able to see that it
happened.

---

## 12. How BarrelIQ stores all this

The trades are in a **database**, a file organised into tables of rows and columns. We use **SQLite**, a small free
database that comes with Python. We ask it questions in **SQL**, the standard language for databases.

| Table | What one row is |
|---|---|
| `counterparties` | One company we trade with |
| `contracts` | One market: its exchange, lot size and unit |
| `trades` | One *version* of one trade. T012 has two rows |
| `trade_events` | One thing that happened to a trade: what, when, who and why |

The database also has two **views**. A view is a saved question that looks like a table and is worked out fresh each
time you open it.

* `blotter` shows the latest version of every trade with its current status. **Blotter** is the trading word for the
  list of trades.
* `positions` adds up the open trades by book, product, place and month. Cancelled and delivered trades are left out.

### The controls

A **control** is a rule that prevents a mistake or a fraud, or makes it visible.

| What could go wrong | What BarrelIQ does |
|---|---|
| Someone secretly changes or deletes a trade | The database refuses to edit or delete rows in `trades` and `trade_events`. You can only add rows. This is called **append-only** |
| A trader approves their own trade | The person who entered a version can't confirm it. This is the **maker-checker** or *four-eyes* rule |
| Terms change after confirmation | The amended trade must be confirmed again |
| The same trade is entered twice | Every trade carries the broker's or exchange's reference number, and a repeated number is refused |
| The wrong price unit is used | The price unit must match the market's unit |
| A future is booked after it expired | The expiry date is calculated and checked |

The full history of who did what and when is the **audit trail**.

### Where the code is

| File | What it does |
|---|---|
| `src/barreliq/contracts.py` | Lot sizes, unit conversion and expiry dates |
| `src/barreliq/schema.sql` | The tables, the views and the rules the database enforces |
| `src/barreliq/lifecycle.py` | The table of allowed moves from section 10 |
| `src/barreliq/store.py` | Capture, amend, confirm, cancel and the reports |
| `src/barreliq/seed.py` | The 13 invented trades |
| `tests/test_stage1.py` | 30 automatic checks. Each runs a piece of the system and compares it with a known answer |

To run it, open a terminal in `C:\Quant_Projects\barreliq` and type these one at a time:

```
pip install -r requirements.txt
python scripts/init_db.py
python -m pytest
```

The first line installs the Python packages the project needs. The second builds the database and prints the blotter,
the positions and the history of T012. The third runs the checks and should end with `30 passed`.

---

## 13. Reading the position report line by line

This is the desk on 8 March 2024, in barrels. "Paper" means futures and swaps.

| Book | Product | Place | Month | Physical | Paper | Flat price | Trades |
|---|---|---|---|---|---|---|---|
| CRUDE | WTI | Cushing | May | +100,000 | −100,000 | **0** | T001, T002 |
| CRUDE | BRENT | US Gulf | May | +500,000 | 0 | **0** | T003 |
| CRUDE | WTI | Houston | April | −50,000 | 0 | **0** | T004 |
| CRUDE | BRENT | North Sea | June | 0 | +50,000 | **+50,000** | T005 |
| CRUDE | WTI | Cushing | June | 0 | −80,000 | **−80,000** | T006, T012 |
| PRODUCTS | ULSD | NY Harbor | April | −50,000 | +50,000 | **0** | T007, T008 |
| PRODUCTS | RBOB | US Gulf | April | +25,000 | 0 | **+25,000** | T009 |
| PRODUCTS | RBOB | NY Harbor | May | 0 | −25,000 | **−25,000** | T010 |
| PRODUCTS | ULSD | NY Harbor | May | 0 | +25,000 | **+25,000** | T011 |

* **Line 1** is the hedge from section 6. The physical purchase and the futures sale cancel.
* **Line 2** is the index-priced cargo from section 7. Many barrels, but no flat-price exposure yet.
* **Line 3** is also index-priced. T004 sells 50,000 barrels at the average April WTI price plus $1.50. The desk must
  find and deliver that oil, but the price it receives will follow the market.
* **Lines 4 and 5** contain the Brent-WTI spread from section 8. The WTI line has 50,000 barrels from T006 and 30,000
  from the amended swap T012. If T012 still used the old version, this line would be wrong by 5,000 barrels.
* **Line 6** is the diesel sale and its hedge. Same place, same month, fully cancelled.
* **Lines 7 and 8** are the imperfect gasoline hedge. They add up to zero, but the report keeps them apart because the
  place and the month differ.
* **Line 9** is the ULSD swap from section 5. It is still only Captured, because nobody has confirmed it. It counts
  anyway, because the risk exists from the moment the deal is agreed.
* **T013** doesn't appear, because it was cancelled.

The CSV report has one more column, `physical_fixed_bbl`: the part of the physical barrels that has a fixed price. In
this data, flat price equals `physical_fixed_bbl` plus paper.

### What Stage 1 can't do yet

* It can't say what a trade is worth. That needs market prices, which come in Stage 2.
* It can't handle a pricing window that has opened, like the table for 15 to 19 April in section 7. The report stops with
  an error rather than show a wrong number. Stage 3 adds this.
* User names are plain text. A real system would have logins and permissions.
* The expiry dates know US holidays for 2024 only.

---

## 14. Exceptions and interview traps

The earlier sections give the general rules. This one collects the places where a simple rule breaks. Interviewers like
these, because they show who has understood the rule and who has only memorised it.

### "I'd always choose a swap over a future"

Two reasons are often given, and both have a catch.

**"With a swap, the notional isn't exchanged."** The *notional* is the full value of the oil behind the contract. It's
true that a commodity swap pays only the difference. But a future doesn't force you to exchange the full value either.
Nearly everyone closes out before expiry and pays or receives only the gain or loss. The catch is that you must
remember to close. If you still hold WTI futures when they expire, you must deliver or receive real oil at Cushing.

**"With a swap, I don't have to manage margin."** This is only true for some swaps:

| Type of swap | Daily margin? |
|---|---|
| Private, with no collateral agreement | No, but you carry the full credit risk of the other side |
| Private, with a collateral agreement (often called a CSA, *credit support annex*) | Often yes. When one side owes more than an agreed limit, it must post cash or other security |
| Cleared through a clearing house | Yes, just like futures |

One more detail: in October 2012, the ICE exchange turned its cleared energy swaps, oil included, into futures. So many contracts that
*behave* like swaps, paying a monthly average in cash, are legally futures today and carry futures margin.

**How a desk really chooses**

| | Swap | Future |
|---|---|---|
| Fit | Can match your place, dates, size and averaging period, so there is less basis risk | Standard place, month and size |
| Getting in and out | Slower. You ask a bank or broker for a price, and leaving early means negotiating | Fast and cheap in the busy months |
| Price | Agreed privately | Visible to everyone |
| Best for | A cargo priced on an average, like T003 or T004 | A quick hedge of a fixed-price deal, like T001 |

Many desks use both: futures first, to remove most of the risk immediately, then a swap that fits better.

**Say in an interview:** "Neither is better by default. I'd use futures for speed and liquidity, and a swap when I need
to match an averaging period or a location. And I wouldn't assume a swap means no margin."

### "Forwards are paper"

In oil, a forward usually belongs on the *physical* side, because it normally ends in delivery. A forward that is
settled in cash is handled much like a swap.

The exception is the forward market for Brent, called **cash BFOE** after the North Sea grades it began with (Brent,
Forties, Oseberg and Ekofisk). These are contracts for real cargoes, now 700,000 barrels each. But the same cargo can be
sold from A to B to C to D, which forms a *chain*. The companies in the middle often agree to cancel their deals against
each other and pay only the price differences. This is a **book-out**. So the contract is physical, but many traders use
it like paper.

### "WTI is better quality, so it costs more than Brent"

The first half is right. WTI is slightly lighter and sweeter than Brent, so on quality alone it should cost a little
more. Before 2011 it usually did.

Then US shale production grew faster than the pipelines out of Cushing could carry it. Oil piled up inland and WTI fell
below Brent, where it has mostly stayed. Brent is loaded at sea and can go anywhere. WTI at Cushing must first pay to
reach the coast. **Location can matter more than quality.**

### "A hedge in a different month must be rolled"

To **roll** a hedge is to close it in one month and reopen it in a later one. You need this only when the futures expire
*before* your physical risk ends.

| Case | Roll? |
|---|---|
| Physical risk ends in July, hedge is in May | Yes. Before May expires, buy back May and sell June. Later do the same from June to July |
| T009 and T010: April cargo, May hedge | No. The hedge lasts longer than the cargo. Close it when the cargo is priced or sold |

Both cases carry time spread risk. Rolling adds more, because each roll happens at whatever the gap between the two
months is that day. If you are short futures and the curve is in backwardation, you buy back the dearer month and sell
the cheaper one, so repeated rolls tend to cost money. In contango they tend to earn it.

### "The price isn't decided yet, so that part is the risk"

For an index deal it's the other way round. In T003, the barrels already priced are the exposed ones, because their cost
is locked while their value still moves. The unpriced barrels follow the market on both sides, so they cancel.

Before you answer a gain-or-loss question, also ask **which side we are on**. T003 is a *purchase*, so the priced
barrels make us long, and a fall in Brent is a loss. If we had *sold* that cargo on the same formula, the priced barrels
would make us short, and a fall would be a gain.

---

## 15. Glossary

| Term | Meaning |
|---|---|
| Actualization | Replacing the planned quantity with the measured one after delivery |
| Audit trail | The full record of who did what, when and why |
| Backwardation | Nearer months cost more than later months |
| Basis | The price of what you actually have minus the price of the futures you hedge it with |
| Benchmark | A well-known grade used as the reference price for others |
| Blotter | The list of all trades |
| Book-out | Cancelling matching physical deals against each other and paying only the difference |
| Book | A named group of trades measured together |
| Calendar spread | The price difference between two delivery months |
| Clearing house | The body that stands between buyer and seller in futures |
| Contango | Later months cost more than nearer months |
| Counterparty | The other side of a deal |
| Crack spread | Product prices minus crude price, a rough refinery margin |
| Credit risk | The risk that the other side doesn't pay |
| Differential | The amount added to or taken from the benchmark in an index price |
| Expiry | The last day a futures contract trades |
| Exposure | How much you gain or lose when a price moves |
| Flat price | The overall price level, as opposed to a spread or differential |
| Forward curve | Prices for each future delivery month |
| Hedge | A second position that offsets the risk of the first |
| Index price | A price set later by a formula based on a benchmark |
| Initial margin | The security deposit for holding futures |
| Long / short | You gain when prices rise / you gain when prices fall |
| Lot | One futures contract: 1,000 barrels, or 42,000 gallons |
| Notional | The full value of the oil behind a contract |
| Paper | Futures and swaps, as opposed to physical oil |
| Pricing window | The days whose average sets an index price |
| Roll | Closing a hedge in one month and reopening it in a later month |
| Settlement price | The exchange's official end-of-day price |
| Swap | An exchange of a fixed price for an average market price, with no oil moving |
| Tolerance | How far the delivered quantity may differ from the agreed one |
| Variation margin | The daily cash payment of futures gains and losses |
