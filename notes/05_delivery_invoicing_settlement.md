# Lesson 5: delivery, invoices, payment and the dashboard

Lessons 1 to 4 followed a trade while it was a promise: what it is worth, how it can lose money, and who might not pay. This lesson follows it
to the end. The oil arrives, somebody measures it, somebody sends a bill, somebody checks the bill, and money moves.

This part of the work is called **settlement**: turning a deal into measured barrels and then into money in the bank. The team that does it
is usually called settlements, back office or commercial operations.

The project runs the desk from 8 March to 8 July 2024, until every deal is closed. The desk ends with a loss of **$1,072,717**, and the bank
account shows the same number. How the two came to agree is the main idea of the lesson.

## 1. The five steps after a trade is confirmed

| Step | Question it answers | New status | Who does it |
|---|---|---|---|
| Schedule | When and where will the oil move? | SCHEDULED | scheduler |
| Actualize | How much really moved? | ACTUALIZED | scheduler, from measured documents |
| Invoice | How much money is that? | INVOICED | back office |
| Pay | Did the money arrive? | still INVOICED | bank, then a second person |
| Settle | Is anything still open? | SETTLED | system, only if nothing is |

Futures and swaps skip the first three. Nobody ships barrels for them, so they go from CONFIRMED to SETTLED.

The status only moves forward. Once oil is delivered, the trade can no longer be amended or cancelled. A mistake found later is corrected by a new
document, never by changing the old one.

## 2. Scheduling, and why a delay gets its own row

**Scheduling** (also called nomination) is telling the pipeline, terminal or ship the quantity, the grade, the place and the dates, so that they keep a
slot for you.

T007 is our sale of 2,100,000 gallons of diesel to Harbor Fuels. It was planned for 11 April. On 12 April the barge was held up by weather and the plan moved to
18 April. The system keeps both rows:

| recorded on | planned date | note |
|---|---|---|
| 3 April | 11 April | |
| 12 April | 18 April | barge held up by weather |

Why keep the old date? Because a delay costs money, and somebody will ask who caused it. On a ship that cost has a name, **demurrage**: a daily charge the
shipowner bills when loading or unloading takes longer than the contract allows. You can't argue about it without the original dates.

A delay can also break a hedge. T008, the diesel future that hedged this sale, expired on 28 March, three weeks before the diesel moved. After that day
nothing protected the sale.

## 3. Actualization: from the contract quantity to the measured quantity

**Actualization** means replacing the planned quantity with the measured one. Until this moment the system uses the contract quantity. After it, the
system uses the real barrels.

They are almost never equal. Nobody can load exactly 500,000 barrels on a ship. So the contract has a **tolerance**, a range both sides accept. T003 has 5%,
so anything from 475,000 to 525,000 barrels is a good delivery. The ship loaded 512,000. That is 2.4% more, and it is allowed.

A quantity outside the tolerance is refused by the system. The trade stays SCHEDULED and nothing is saved, because this is a question for the contract team
and not something to type in and hope.

A deal with **zero tolerance** must match exactly. That works for pipelines, where the operator moves an exact nominated quantity between accounts. T001, T004 and
T009 are deals like that.

## 4. Two measurements: bill of lading and outturn

A cargo is measured at least twice.

- The **bill of lading** (B/L) is the document signed when the ship is loaded. It shows the quantity loaded, and it is also the receipt and the title document
  for the oil.
- The **outturn** is the quantity measured in the shore tanks when the ship is unloaded.

For T003: loaded **512,000** barrels, received **508,400**. The difference is 3,600 barrels, or 0.703%.

Where did they go? Some evaporated. Some stuck to the walls and the bottom of the tanks. Some was water that was measured as oil. And two sets of
instruments never agree perfectly. Independent surveyors do the measuring at both ends, because buyer and seller each have a reason to prefer a different number.

## 5. Which quantity do we pay for?

The contract decides. There are two common answers.

1. **Pay on outturn.** You pay for what you received. The seller carries the loss at sea.
2. **Pay on the bill of lading.** You pay for what was loaded. The buyer carries the loss, but only up to an **allowance**. Above it, the buyer has a claim.

T003 pays on the bill of lading with a 0.5% allowance:

- allowed loss: 0.5% x 512,000 = 2,560 barrels
- actual loss: 3,600 barrels
- too much: 3,600 - 2,560 = **1,040 barrels**
- we pay for: 512,000 - 1,040 = **510,960 barrels**

We receive 508,400 barrels and pay for 510,960. The 2,560 barrels in between are a normal cost of moving oil by sea. Sold at $84.98, they cost us **$217,549**.

Some contracts are stricter: once the loss passes the allowance, the buyer may claim all of it, not only the part above. Read the clause before you calculate.

## 6. The price: fixed, or an average that is not ready yet

T007 has a fixed price, $2.70 a gallon. The bill is easy: 2,127,300 x 2.70 = $5,743,710.

T003 is an **index deal**: the price is the average Brent settlement over five days, plus $1.20.

| Day | Brent settlement |
|---|---|
| 15 April | 90.10 |
| 16 April | 90.02 |
| 17 April | 87.29 |
| 18 April | 87.11 |
| 19 April | 87.29 |
| Average | **88.362** |
| Plus 1.20 | **89.562** |

510,960 barrels x 89.562 = **$45,762,600**, to the nearest hundred dollars.

These are real settlements. On 8 March nobody knew this number. The contract fixed the rule and the market filled in the price.

## 7. Provisional and final invoices

T004 is our sale of 50,000 barrels of WTI in Houston. The oil was delivered on 10 April, but the price is the average of **all** of April plus $1.50. The price
is not known until 30 April.

The seller doesn't want to wait. So there are two bills.

A **provisional invoice** uses the prices known so far. On 11 April nine trading days had passed. Their average was 85.6311, so the price was 87.1311:

50,000 x 87.1311 = **$4,356,556**, paid on 18 April.

A **final invoice** uses the full average. All 22 days averaged 84.3941, so the price was 85.8941:

50,000 x 85.8941 = **$4,294,705**.

The buyer has already paid $4,356,556. So the final invoice is for the difference: **-$61,851**. The minus sign means we pay money back.

The trap: a provisional invoice is a payment on account. It is not the price. The system refuses to issue a final invoice while a pricing day is still missing, and
after the provisional payment the trade stays ACTUALIZED, not INVOICED.

## 8. Delivered does not mean risk-free

After 10 April the oil from T004 is gone. Is the price risk gone too? **No.** We are owed an April average, and on that day 14 of April's 22 trading days
were still open. So the bill still moved with the price of 50,000 x 14/22 = **31,818 barrels**.

It is easy to forget, because the deal looks finished: the oil is gone and the first bill is paid. The system keeps showing the exposure until the last pricing day.

The opposite happens with T003. Its price was fixed on 19 April and the oil arrived on 9 May. For three weeks we owned the price risk of a cargo at sea.

So ask two questions about any physical deal: **has the oil moved, and has the price been fixed?** They are separate, and either can come first.

| | Price not fixed | Price fixed |
|---|---|---|
| **Oil not delivered** | no flat price risk yet (T003 in March) | full price risk (T003 from 19 April to 9 May) |
| **Oil delivered** | the bill still moves (T004 from 10 to 30 April) | only the unpaid bill is left |

"Flat price" is the outright price of oil, as opposed to a difference between two prices.

## 9. Checking the bill

When we buy, the seller sends the invoice. We calculate our own number first and then compare. For T003 the first invoice was wrong twice:

| | Their invoice NST-88 | Our calculation |
|---|---|---|
| Quantity | 512,000 bbl | 510,960 bbl |
| Price | $89.8300 | $89.5620 |
| Amount | $45,992,960 | $45,762,600 |

They billed the full loaded quantity and ignored the loss clause. They also averaged four days and missed 19 April. Together: **$230,360 too much**.

The system stores the bill as **DISPUTED** with the reason written next to it. A disputed invoice can't be paid. On 14 May the seller sent a corrected one,
NST-88R, which points back to the one it replaces. Both stay in the records.

An invoice inside the tolerance range still has to match the measured quantity exactly. Tolerance is about what may be delivered. It is not a margin of error for the bill.

## 10. When the money is due

The contract sets the date. In this project physical deals are paid on the 20th of the month after delivery, which is common for US pipeline crude. If the 20th is not a
business day, payment moves to the next one. Swaps are paid five business days after the last pricing day.

International cargoes usually have their own rule, often 30 days after the bill of lading date. The project uses one rule for every physical deal to stay simple.

T003 and T027, the purchase of the cargo and its sale, were both due on 20 June. We paid $45.76m and received $43.20m the same day. If the customer had been late, we
would have needed $45.76m from somewhere else for those days. That is **liquidity risk**: having enough money overall, but not on the right day.

## 11. Reconciliation: does the bank agree with us?

**Reconciliation** means comparing two records of the same thing and explaining every difference. Here it is our invoices against the bank account.

| Status | Meaning | Example |
|---|---|---|
| PAID | full amount, on time | most of them |
| PAID SHORT | money came, but not all of it | BQ-104, $25 missing |
| OVERDUE | the date has passed and nothing came | BQ-105 on 21 May |
| PAID LATE | full amount, after the date | BQ-105 on 22 May |
| WRITTEN OFF PART | a tiny rest was closed as a cost | BQ-104 from 21 May |

**The missing $25.** Harbor Fuels paid $5,743,685 on a bill of $5,743,710. A bank on the way took a transfer fee. The trade can't be settled with $25 open. Nobody
will chase a customer for $25, so a second person approved a **write-off**: closing the difference as our own cost, with a reason. The system allows this only up
to $100. A gap of $25,000 is not a bank fee, and someone has to call the customer.

**The two late days.** Gulf Coast Marketing paid $2,649,150 two days late. At that week's overnight rate of 5.31% the delay was worth about 2,649,150 x 0.0531 x 2/360 =
**$781**. Contracts normally let you charge interest for that.

## 12. How each kind of trade turns into cash

| Trade | What is paid | When |
|---|---|---|
| Physical | the full value of the oil | once, about a month after delivery |
| Swap | only the difference between fixed and average price | once, after the pricing month |
| Future | the day's change in value | every day |

**Swap.** T011: we pay a fixed $2.62 for 1,050,000 gallons of diesel and receive the May average, which was $2.4411. So we lose $0.1789 a gallon: a single payment
of **$187,807**. Nobody ever pays 1,050,000 x 2.62 = $2.75m. That amount is the notional: a number used to calculate the payment, not a payment.

**Future.** The daily payment is the **variation margin**. T002 sold 100 lots of May WTI at 78.60. The contract's last settlement was 82.85. All its daily payments add
up to -(82.85 - 78.60) x 100,000 = **-$425,000**. There is no bill at the end, because it was paid piece by piece.

## 13. The hedge can empty your bank account before it helps you

By 26 April the desk had paid **$1,345,570** in margin. Was it losing that much? No. The result that day was a loss of $218,549. The other $1.1m was sitting in physical deals
that had gained value but would not pay until May or June.

The gain on the oil and the loss on the future have the same size but not the same date. The future takes money today. The oil pays next month. A company with good hedges
can run out of cash this way.

The best-known case is Metallgesellschaft in 1993. It had sold fuel to customers at fixed prices for years ahead and hedged with futures. When prices fell, the futures needed more than
a billion dollars in cash while the gains on the customer contracts were years away.

So "are we hedged?" and "can we pay the margin?" are two questions.

## 14. Counting everything once

What has the desk made on any day? Three things added together:

> result = **money in the bank** + **value of what is still open** + **oil in the tank**

The danger is counting something twice. Three rules prevent it.

1. **A delivered trade stops being valued as oil.** Before delivery, T007 is worth our price minus the market price, for 50,000 barrels. After delivery the diesel is no longer
   ours. Only the unpaid bill is left. When it is paid, that goes to zero too.
2. **A future counts only through its margin cash.** Its whole gain or loss is already in the bank. Adding a separate value for it would count it twice.
3. **A part payment reduces the bill.** After the provisional $4,356,556 for T004, only the rest counts as open.

The proof is 20 June. We paid $53.6m and received $51.2m on one day, so the bank balance fell by $2.4m. The result moved by about $7,000. Paying a bill you already knew about is not a loss.

![Money in the bank against the result](../figures/stage5_cash_vs_result.png)

The blue line is the result, the orange one the bank balance. They are millions apart in April and May, and they meet when the last bill is paid. That is a strong test of an ETRM
system. If valuation said one thing and the bank said another at the end, one of them was wrong all along.

## 15. The Brent cargo: hedged, and it still lost a million dollars

![Result by deal](../figures/stage5_result_by_deal.png)

This is the best story in the project, so take it slowly.

**The plan.** T003 has no price until 15 April. From then on, each day fixes one fifth of the price, 100,000 barrels. So each day the desk sells 100 lots of June Brent. By 19 April the
cargo is fully priced and fully hedged with 500 lots.

**The roll.** June Brent stops trading on 30 April and the ship arrives on 9 May. So on 30 April the desk buys back June and sells July instead. This is called **rolling** the hedge.

**The end.** On 9 May the oil is sold at the July price of 83.88 plus $1.10, and the July futures are bought back.

| | |
|---|---|
| Oil bought and sold, without a hedge | -$2,558,768 |
| Gain on the futures | +$1,476,000 |
| **Result with the hedge** | **-$1,082,768** |

The hedge did what it should: Brent fell and the futures paid $1.48m. So where did the remaining million go?

| Cause | USD | In words |
|---|---|---|
| June to July step | -765,000 | bought at June prices, sold at July prices |
| Oil paid for but not received | -217,549 | the 2,560 barrels of normal sea loss |
| Premium | -51,096 | we paid Brent + 1.20 and sold at Brent + 1.10 |
| Barrels above the hedge | -49,123 | the ship loaded 512,000, the hedge was for 500,000 |

**The big one.** On 30 April June Brent settled at 87.86 and July at 86.33. The later month was cheaper by $1.53. A market where later months are cheaper is in **backwardation** (Lesson 2). We bought against June and sold
against July. So we lost the $1.53 on 500,000 barrels: $765,000.

A futures hedge protects against the whole price level moving. It does not protect against the difference between two months. That is **calendar spread risk**, and in a backwardated market
an importer pays it on every slow ship.

How would a real desk handle it? It would put the expected step into the price it agrees to pay, price the purchase closer to arrival, or hedge with the month in which the oil will be sold.

One warning. The sale price rule, July Brent plus $1.10, is my assumption. In a strongly backwardated market a buyer in the Gulf might pay a higher premium for oil that is there today, and that would give part of the
loss back. The direction of the effect is real. The exact size depends on that assumption.

## 16. The other deals

| Deals | Result | Why |
|---|---|---|
| Diesel sale T007 | +301,126 | sold at 2.70, bought in the market at 2.515 when the price had fallen. The expired hedge cost 92,400 |
| Brent-WTI spread | +81,500 | Brent rose more than WTI. Both sides were closed on the same day |
| Fixed-price crude T001 | +75,000 | the hedge took away the price move. What is left comes from the gaps between spot, futures and months |
| WTI swap T012 | -38,953 | received 77.40 fixed, paid the June average of 78.70 |
| Gasoline T009 | -86,520 | oil in the Gulf gained 45,150, the New York hedge lost 131,670: the wrong place and the wrong month again |
| Houston crude T004 | -134,295 | sold at the April average, but bought the oil on one expensive day |
| Diesel swap T011 | -187,807 | no hedge. Diesel fell |

Look at the diesel sale. It made money **because** its hedge had expired. In Lesson 3 the same missing hedge had already cost $315,000 by 5 April, because diesel was rising. Then diesel fell, from 2.773 on 5 April to 2.534 on 18 April, and the gap paid off. That is luck, not skill. If diesel had gone up, the same mistake would have cost the same kind of money. Judge a hedge by the risk it removed and not by
whether it made money.

The physical deals also needed partners. The desk had sold diesel it did not own and bought crude it had no buyer for. So on each delivery day the project buys or sells the same barrels, mostly at that day's spot price published by EIA. After each day
the tanks are empty.

**Why close both sides of a spread together?** The Brent side of our spread expired on 30 April and the WTI side on 21 May. Leaving the WTI side open for three weeks would have turned a spread into a plain bet that WTI falls.

## 17. Who may do what

| Control | What it stops |
|---|---|
| The person who recorded an invoice can't release its payment | one person inventing a bill and paying it |
| Each bank reference can be used once | the same payment booked twice |
| A payment can't be larger than the open amount | typing errors and overpaying |
| Payments need a matched invoice | paying a wrong or disputed bill |
| Deliveries, invoices and cash rows can't be changed or deleted | rewriting history |
| Quantity and status are saved together | half-finished records after a crash |

The first one is called **segregation of duties**, and an auditor will ask about it first.

## 18. The daily worklist

Settlement people don't read every trade. They work from a list of exceptions: everything that is not as it should be. The run raised six:

| Deal | Problem | First day | Days on the list |
|---|---|---|---|
| T011 | UNCONFIRMED | 8 March | 2 |
| T007 | DELIVERY MOVED | 12 April | 4 |
| T003 | DELIVERY MOVED | 6 May | 3 |
| T003 | INVOICE DISPUTED | 10 May | 2 |
| T007 | PAID SHORT | 20 May | 1 |
| T021 | OVERDUE | 21 May | 1 |

This is called **management by exception**. It only works if the list is honest, which is why the rules in section 17 matter.

## 19. Prices after 5 April

EIA stopped publishing the futures curve on 5 April 2024. The deals run until July. So from 8 April:

- the **nearest month** is still a real settlement, from Yahoo Finance. I compared Yahoo and EIA on 316 trading days from January 2023 to 5 April 2024. They are the same up to rounding on every single day, for WTI, gasoline and diesel.
- **later months** are the real nearest month plus the month-to-month steps of 5 April. They are marked DERIVED.
- two **roll-day prices**, June WTI on 22 April (81.90) and July Brent on 30 April (86.33), come from news reports of the settlements.

How good is the derived part? On those two days we can check it. It gave 82.04 for WTI, 14 cents too high, and 87.05 for Brent, 72 cents too high. So derived months are fine for a daily estimate, and a poor base for a contract price. No
invoice, no margin payment on a closing trade and no deal price in the project uses one.

## 20. The dashboard

Run `streamlit run app.py`. **Streamlit** is a Python library that turns a script into a web page on your own computer.

| Page | Use it to answer |
|---|---|
| Overview | What have we made, what is in the bank, what needs fixing today? |
| Blotter | Which deals were open that evening, and what happened to each one? |
| Market data | What did the curve look like, and which points are real? |
| Positions | Where do we gain or lose if a price moves, and which futures would flatten it? |
| Valuation | What is each deal worth, and how good is the price behind it? |
| P&L | Why did the result change? |
| Risk and limits | How bad can tomorrow be, and which limits are broken? |
| Refinery hedge | How much of a refinery's margin risk can futures remove? |
| Settlement | What was delivered, billed, paid and disputed? |

Move the date slider and the whole system goes back to what it knew that evening. This is called an **as-of** view. It works because nothing was ever overwritten (Lesson 1). Try 13 May: the wrong invoice for the cargo is waiting on the worklist.

### The web page

The dashboard above needs Python on your computer. Most visitors will not install it. So the main results are also on a [web page](https://psaurav-01.github.io/Crack-spread-monitor/desk.html), beside the crack spread monitor.

It works in two steps:

1. **Python calculates.** `scripts/build_site.py` runs the desk from March to July and saves the answer for each of the 83 evenings in a text file, `desk.json`. **JSON** is a plain text format for data that every programming language can read.
2. **The browser displays.** `desk.html` reads that file and draws the tables and charts. **HTML** describes what is on a page, and **JavaScript** is the language a browser runs, here to react when you move the slider.

A page like this is called **static**: the server only hands over files and calculates nothing. It is free to host on GitHub Pages, and there is no program running that could stop. The price is that a visitor can't enter a deal or change a
model input. For that you need the Python version.

The two pages have different clocks. **Live margins** shows the latest close and refreshes every trading day. **Trading desk** is a replay of 2024. Say this first when you show it, because mixing the dates is the easiest way to confuse the
listener.

Move the slider to 5 April. The one-day 99% VaR is $450,886, above the desk's $300,000 limit. The limits table shows 95% used, because it is for 8 March. A limit report is only true for its date.

## 21. Exceptions and interview traps

1. **"Delivered means settled."** No. Delivered, priced, invoiced and paid are four separate facts.
2. **"The cargo is delivered, so there is no price risk."** Only if its price is fixed. T004 still moved after delivery.
3. **"A provisional invoice is an estimate, so nobody pays it."** It is paid in full. The final invoice corrects it, and the correction can go either way.
4. **"We pay for what we received."** Only under an outturn contract. Under a bill of lading contract, normal losses are ours.
5. **"The invoice is within tolerance."** Tolerance belongs to the delivery. The bill has to match exactly.
6. **"Cash went down, so we lost money."** On 20 June cash fell by $2.4m and the result hardly moved.
7. **"Cash went up, so we made money."** On 18 April $4.36m came in from a deal that ended with a loss.
8. **"The cargo was hedged, so it could not lose."** The hedge covered the price level. It did not cover the step between months, sea losses, the premium or the extra barrels.
9. **"The swap paid $2.75m."** That is the notional. Only the difference is paid.
10. **"Cancel the wrong invoice."** Mark it disputed and link the replacement. Deleting it destroys the evidence.
11. **"It is only $25."** Close it with a reason and a second person. Thousands of small open amounts hide the big one.
12. **"Futures are settled at delivery."** They are settled every day, and most are closed before expiry. A future kept to the end can mean real delivery. In April 2020 WTI traders who could not take the oil paid to get out, and the price went
    below zero.

## 22. What this model leaves out

- Demurrage, freight, insurance, customs duty and taxes.
- Quality adjustments. Real crude contracts change the price if the density or sulphur is different from the contract.
- Netting. Every bill is paid on its own here, even when both sides owe each other.
- Letters of credit and other payment security.
- Oil owned while it sits in a tank for weeks. The code can value it, but every cargo here is sold the same day.
- Initial margin and brokerage fees on futures.
- The daily P&L explanation by cause stops at the first delivery. After that the project shows the total and its parts.
- Two assumptions carry weight: the local premiums at Houston and the US Gulf, and all quantities, delays and mistakes. They are invented.

## 23. Words from this lesson

| Word | Meaning |
|---|---|
| Actualization | replacing the planned quantity with the measured one |
| As-of view | the records exactly as they stood on a chosen day |
| Bill of lading (B/L) | the signed loading document: quantity, receipt and title |
| Calendar spread | the price difference between two delivery months |
| Demurrage | the charge for keeping a ship longer than agreed |
| Disputed invoice | a bill that does not match our own numbers and is blocked |
| Final invoice | the bill at the final price, less what was already paid |
| Liquidity risk | not having the cash on the day it is needed |
| Notional | the amount a swap payment is calculated on. It is never paid |
| Outturn | the quantity measured at unloading |
| Provisional invoice | an early bill at the price known so far |
| Reconciliation | comparing two records and explaining every difference |
| Roll | closing a future in one month and opening it in a later one |
| Segregation of duties | no single person can create and approve the same thing |
| Settlement | turning a deal into money in the bank |
| Tolerance | the agreed range around the contract quantity |
| Variation margin | the daily cash payment on a future |
| Write-off | closing a small open amount as a cost |

## 24. Where to find it in the code

| Topic | File |
|---|---|
| Delivery, invoice, payment, reconciliation, worklist | `src/barreliq/settlement.py` |
| The run from March to July | `src/barreliq/replay.py` |
| Value of a delivered, unpaid trade | `src/barreliq/valuation.py`, function `legs` |
| Tables and locks | `src/barreliq/schema.sql` |
| The web page and its data | `site/desk.html`, `scripts/build_site.py` |
| Tests | `tests/test_stage5.py`, `tests/test_app.py`, `tests/test_site.py` |

`python scripts/run_settlement.py` prints every table in this lesson.

This was the last lesson. A short quiz on it is in [Lesson 5b](05b_quiz_notes.md). The full system is on one page in [the architecture note](../docs/architecture.md).
