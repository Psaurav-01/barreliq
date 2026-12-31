# Lesson 1b. Trading in practice

This is a companion to [Lesson 1](01_trades_and_lifecycle.md). It covers who hedges what, how storage and shipping
make money, how profit and risk are reported, and which controls keep a desk honest. Example prices are invented.

**Contents**

1. Who is naturally long, and who is short
2. The refinery and the crack spread
3. Contango, backwardation and storage
4. Options: puts and collars
5. Shipping: FOB, CIF and demurrage
6. Position by delivery month
7. Daily and total P&L
8. Realised and unrealised P&L, and why cash can still run short
9. P&L explain
10. Mark to market and mark to model
11. VaR and what it leaves out
12. Credit exposure
13. Front, middle and back office
14. Confirmations, amendments and rebooking
15. Book hierarchy

---

## 1. Who is naturally long, and who is short

A company's **natural position** is the price risk it has from its ordinary business, before any hedging.

| Company | Natural position | What hurts it | Usual hedge |
|---|---|---|---|
| Oil producer | Long crude. It owns oil it will sell later | Falling prices | *Sell* futures or swaps, or buy puts |
| Airline | Short jet fuel. It must buy fuel later | Rising prices | *Buy* futures or swaps, or buy calls |
| Refinery | Short crude and long products | Crude rising, or products falling | Buy crude futures and sell product futures |

The common mistake is to call a producer "short" because it sells oil. Its *hedge* is short. The producer itself is
long, which is exactly why the hedge has to be short.

**Exceptions**

* Producers don't always hedge. Many hedge only part of their output. Several of the largest oil companies hedge little
  of their production, because their shareholders want exposure to oil prices.
* The hedge isn't always futures. Many producers buy puts or use collars (section 4), to keep some of the gain if prices
  rise.
* Hedging 100% of planned output can go wrong. If production falls short, the company has sold more futures than it has
  oil, and the extra part is a bet on falling prices.

---

## 2. The refinery and the crack spread

A refinery earns the difference between product prices and the crude price, the crack spread. The overall oil price
matters much less to it.

To lock in the margin it **buys crude futures and sells gasoline and diesel futures**. Traders call this **selling the
crack**. To remember the direction, copy what the refinery will do physically: it *will buy* crude and *will sell*
products, so it does the same on paper now.

**Example.** The refinery will buy 3,000 barrels of crude and sell 2,000 of gasoline and 1,000 of diesel. It buys 3 WTI
lots, sells 2 RBOB lots and sells 1 ULSD lot. Then crude rises $5 a barrel, gasoline falls 10 cents a gallon and diesel
rises 5 cents a gallon:

| | Physical margin | Futures hedge |
|---|---|---|
| Crude, +$5.00 on 3,000 bbl | −$15,000 | +$15,000 |
| Gasoline, −$0.10 on 84,000 gal | −$8,400 | +$8,400 |
| Diesel, +$0.05 on 42,000 gal | +$2,100 | −$2,100 |
| **Total** | **−$21,300** | **+$21,300** |

It balances exactly only because the example has no basis risk and the yields match the hedge perfectly.

### Which ratio?

The numbers are crude : gasoline : diesel.

| Ratio | Split of products | Used for |
|---|---|---|
| 3:2:1 | 67% gasoline, 33% diesel | The usual US benchmark |
| 5:3:2 | 60% gasoline, 40% diesel | A refinery making somewhat more diesel |
| 2:1:1 | 50% each | A more diesel-heavy refinery, as is common in Europe |

These are only benchmarks. The real ratio depends on the refinery's equipment, the crude it runs and what its market
wants. The share of each product that comes out is the **yield**.

A refinery estimates future yields with a **planning model**, usually a *linear programme*, which is a calculation that
finds the most profitable plan within given limits. Its inputs are:

* the **crude assay**, a laboratory report on what each crude contains;
* the capacity of each unit, and any planned maintenance;
* expected prices.

Past yields are used to check the plan. They aren't enough alone, because next month may use a different crude or have a
unit shut down.

When a refinery shuts down, customers still need fuel, so the company imports products. Its exposure changes as well.
It no longer needs the crude hedge for that period, and it has new price risk on the imported cargoes.

---

## 3. Contango, backwardation and storage

### Contango: being paid to store oil

Say April crude is $80 and June is $83. A trader with a tank can:

1. buy April oil and take delivery;
2. sell June futures today at $83, which fixes the selling price;
3. store the oil and deliver it in June.

This is a **cash and carry** trade. The $3 is not all profit:

| Cost per barrel, two months | |
|---|---|
| Tank rental | $1.20 |
| Interest on $80 at 6% for two months | $0.80 |
| Insurance and moving the oil in and out | $0.30 |
| Small losses such as evaporation | $0.10 |
| **Total** | **$2.40** |

Profit is 3.00 − 2.40 = $0.60 a barrel, or $60,000 on 100,000 barrels.

When the gap equals the full cost of storing, the market is at **full carry**. The gap is normally limited to about
that level. If it were wider, traders would buy near oil and sell later oil until it narrowed.

**What causes a wide contango?** Too much oil now. Near prices fall, more people want to store, tanks fill up and tank
rents rise. So high storage cost and wide contango appear together, but oversupply is what starts it.

**Exception: when tanks are full, the limit breaks.** On 20 April 2020, the day before it expired, the May WTI contract
settled at **−$37.63**. Anyone still holding it had to receive oil at Cushing, where storage was full or already
rented. They paid others to take the contract. The June contract settled at about +$20. A futures contract is a promise
to take oil *at a place*, and that promise can be worth less than nothing.

### Backwardation: being paid not to store

If April is $83 and June is $80, oil is scarce now. It's natural to think people would want to store something scarce.
They do the opposite. Storing means giving up $83 today to receive $80 later, and paying for the tank as well. So
holders empty their tanks and sell, and stocks usually fall.

**Exception:** some companies keep stocks anyway, because a refinery or a national reserve can't risk running out.

**A difference worth knowing:** contango is limited by the cost of storage. Backwardation has no similar limit, because
you can't bring oil back from the future to sell it today.

---

## 4. Options: puts and collars

A **put** gives the right, but not the obligation, to sell at a set price, the **strike**. You pay a **premium** for it.

### Buying a put

A producer buys a $70 put for $3 a barrel. Always work out two things: the result of the option alone, and the price the
producer really receives.

| Oil at expiry | Option alone | Oil sold at | **Effective price** |
|---|---|---|---|
| $60 | 70 − 60 − 3 = +$7 | $60 | **$67** |
| $90 | −$3, not used | $90 | **$87** |

The producer never gets less than $67, and keeps any rise, less the $3.

### The collar

To avoid the premium, the producer buys the $70 put and *sells* an $85 **call**. A call gives its buyer the right to buy
at the strike. The money received for the call pays for the put. This is a **collar**, and if the two premiums are equal
it's a **zero-cost collar**.

| Oil at expiry | Effective price | Why |
|---|---|---|
| $60 | **$70** | The put protects |
| $78 | **$78** | Neither option is used |
| $100 | **$85** | The buyer of the call takes everything above $85 |

At $100, has the producer lost $15? The call does cost $15. But its oil gained too, and it still sells at $85, as
planned. The $15 is an **opportunity cost**: a gain given up, not a loss against the plan.

**Exceptions**

* "Zero-cost" means no premium at the start. You pay with the upside you give up.
* That call is a real obligation. If the producer has no oil to sell, for example after an outage, the $15 becomes a real
  loss.
* If the call is traded on an exchange, or the contract requires collateral, rising prices can demand cash before the oil
  is sold.

---

## 5. Shipping: FOB, CIF and demurrage

Standard delivery terms, called **Incoterms**, say who pays for the ship and who carries the risk.

| | FOB, *Free On Board* | CIF, *Cost, Insurance and Freight* |
|---|---|---|
| Who hires and pays for the ship | Buyer | Seller, to the destination port |
| Who arranges insurance | Buyer, if it wants it | Seller |
| When the risk passes to the buyer | When the oil is loaded | **Also when the oil is loaded** |

The last line surprises people. Under CIF the seller pays for the voyage, but the buyer carries the risk of loss during
it and would claim on the insurance.

### Buying FOB and selling CIF

A trader buys at the loading port, hires a ship and sells at the destination:

| Per barrel | |
|---|---|
| Sale price, CIF | $83.50 |
| Purchase price, FOB | −$80.00 |
| Freight | −$2.20 |
| Insurance | −$0.05 |
| Oil lost on the voyage, 0.3% | −$0.24 |
| **Margin** | **$1.01** |

On 500,000 barrels that is $505,000. What can go wrong:

* **Location spread:** the price gap between the two ports may shrink.
* **Freight:** if the ship isn't booked yet, the rate may rise.
* **Pricing dates:** if the purchase and sale are priced on different days, the market can move in between.
* **Transit loss:** more oil may be lost or measured short.
* **Demurrage:** the ship may be delayed.

### Demurrage

The contract with the shipowner allows a fixed time for loading and unloading, called **laytime**. If the ship is kept
longer, the owner charges **demurrage**, a daily fee.

Three extra days at $40,000 a day is $120,000, or $0.24 a barrel. The margin above drops from $1.01 to $0.77.

**Who pays?** The shipowner always bills the company that hired the ship (the *charterer*). Here that is our trader. The
trader then claims it back from whoever caused the delay: the supplier for a delay at loading, or the customer for a
delay at unloading.

**Exception:** the trader may not recover all of it. The sales contract might allow 48 hours and the ship contract only
36, or the daily rates may differ. So traders try to make the terms match, which is called **back to back**.

---

## 6. Position by delivery month

The **trade date** is when the deal is agreed. The **delivery date** is when the oil moves.

* The trade date tells you *when the risk starts*.
* The delivery month tells you *which price the risk depends on*, because each month has its own price on the curve.

So positions are reported in monthly groups, called **buckets**. A desk that is long 50,000 barrels in April and short
50,000 in June has a total of zero, but it still loses if April falls compared with June.

---

## 7. Daily and total P&L

**P&L** means profit and loss. Suppose the desk bought 100,000 barrels of May WTI futures some days ago at $78.50.
Yesterday's settlement was $79.00 and today's is $78.20.

| | Compare | Result |
|---|---|---|
| **Today's P&L** | Today with *yesterday* | (78.20 − 79.00) × 100,000 = **−$80,000** |
| **Total P&L** | Today with the *trade price* | (78.20 − 78.50) × 100,000 = **−$30,000** |

Check: the total as of yesterday was (79.00 − 78.50) × 100,000 = +$50,000, and 50,000 − 80,000 = −30,000.

**A trap about cash.** The +$50,000 is the *total* up to yesterday. It isn't necessarily the cash received yesterday.
Yesterday's payment depends on the settlement the day before. If that was $78.80, yesterday's cash was only (79.00 −
78.80) × 100,000 = $20,000, and the other $30,000 arrived on earlier days.

---

## 8. Realised and unrealised P&L, and why cash can still run short

* **Unrealised P&L** is the gain or loss on positions that are still open, at today's prices. It changes every day.
* **Realised P&L** is final. It becomes final when the position is closed or settled: a cargo delivered and invoiced, a
  futures position closed, or a swap period paid.

Realised doesn't mean "physical". A swap with no oil at all has realised P&L once it pays.

Both can come from the same trading book. The terms *trading book* and *banking book* are something else. They come from
bank regulation: roughly, positions held to trade, and loans and other assets held for the long term.

**Exception: futures blur the line.** Variation margin is paid in cash every day, even while the position is open. Firms
differ in how they report this, so ask which convention is used.

### Profitable, hedged and short of cash

The desk holds a physical cargo and has sold futures against it. Prices rise $10 on 500,000 barrels.

* The cargo gains $5,000,000, but nobody pays until it is delivered.
* The futures lose $5,000,000, and that must be paid in cash **now**.

The desk has lost nothing overall, yet it must find $5,000,000 today. This is a **liquidity squeeze**. In 2022, when
energy prices jumped, margin calls put great pressure on many European energy companies, including well-hedged ones. A
hedge removes price risk but can create cash risk.

---

## 9. P&L explain

Daily P&L is one number. **P&L explain**, also called *P&L attribution*, breaks it into causes:

| Cause | Amount |
|---|---|
| Price moves on positions held overnight | +$200,000 |
| New trades booked today | +$50,000 |
| Amended trades | −$30,000 |
| Unexplained | +$2,000 |
| **Today's P&L** | **+$222,000** |

The line to watch is **unexplained**. A small amount is normal. A large one is a warning: a booking error, a wrong price
or a fault in the model. Checking every day finds the problem while it is still small.

**Exception:** a small unexplained total isn't proof that all is well. Two large errors can cancel each other, so the
check is also made for each book, not only for the whole company.

---

## 10. Mark to market and mark to model

To **mark** a position is to value it at today's price.

* **Mark to market:** use a price you can see in the market, such as a WTI futures settlement.
* **Mark to model:** no such price exists, so you calculate one.

A desk needs a model for a cargo at a port with few trades, a month so far ahead that nobody trades it, or many options.
A common formula for options on futures is **Black-76**, a version of Black-Scholes that uses the futures price.

Model values are less certain and easier to influence, so the middle office checks them more closely.

**BarrelIQ has an example of its own.** WTI, gasoline and diesel will be marked to real futures prices. The Brent curve
will be estimated from WTI plus a price gap, so Brent trades will be partly marked to model.

---

## 11. VaR and what it leaves out

**VaR**, or value at risk, is a loss that should be exceeded only rarely. "One-day 95% VaR of $400,000" means: on about
1 day in 20, expect to lose *more* than $400,000.

It doesn't say:

* **how much more.** For that, use **expected shortfall**, also called CVaR: the average loss on those worst days;
* **what happens in conditions not seen in the data.** VaR usually relies on past prices. **Stress tests** ask directly:
  "What if WTI falls $20 tomorrow?"
* **what happens if you can't get out.** A one-day VaR assumes you could close the position in a day. A large physical
  position can take weeks.

---

## 12. Credit exposure

**Credit exposure** is what you could lose if the other side fails. There are two kinds.

**Settlement exposure.** You delivered and haven't been paid. If diesel worth $5,556,600 has been delivered (T007 in
Lesson 1) and the buyer fails, the whole invoice is at risk.

**Replacement exposure.** The other side fails *before* delivery, and you must replace the deal at today's price. In
T001 the desk buys 100,000 barrels at $78.50. If the market is at $83.50 when the seller fails, replacing the oil costs
an extra 5.00 × 100,000 = $500,000.

**Exception:** replacement exposure exists only when the deal is in your favour. If the market had fallen to $73.50, you
could replace the oil more cheaply. The risk also changes daily with the price, even if the counterparty hasn't changed.

| Protection | How it works |
|---|---|
| Credit limit | A maximum exposure for each counterparty |
| Letter of credit | The buyer's bank promises to pay |
| Parent company guarantee | A stronger parent promises to pay |
| Prepayment | The buyer pays before delivery |
| Netting agreement | Amounts owed in both directions are offset, so only the difference is at risk |

---

## 13. Front, middle and back office

| Group | Main work |
|---|---|
| Front office | *Decides and makes* the trades, and enters them |
| Middle office | Official P&L, risk, limits and independent price checks |
| Operations | Schedules ships, pipelines, tanks and dispatch |
| Back office | Confirmations, invoices, payments and accounting |

**Exception:** firms draw these lines differently. Confirmations are often in the back office, but some firms put them
in the middle office. BarrelIQ does the second. What matters is that the trader doesn't do them.

### Why traders don't set their own closing prices

Traders are partly paid on their P&L. If they also chose the prices, they could hide losses or raise their bonus. That
is called **mismarking**. So the middle office checks prices against exchanges, brokers and price agencies.

The middle office doesn't decide bonuses. Senior management does. But it produces the official P&L those decisions rely
on, which is why it must be independent. Traders usually keep their own estimate, and any gap between the two is
investigated each day.

---

## 14. Confirmations, amendments and rebooking

### The numbers don't match

A trader books 25,000 barrels and the counterparty's confirmation says 20,000. The confirmations team:

1. marks the trade as mismatched and doesn't confirm it;
2. asks the trader and the counterparty, and checks the evidence, such as messages or recorded calls;
3. has the wrong side corrected. If it's ours, the trade is amended, which creates a new version;
4. confirms the corrected trade.

Until this is settled, the position and the hedge may be wrong by 5,000 barrels, so it's urgent.

### The delivery doesn't match

This is a different case. The contract was right, but the delivered quantity differed. You don't amend the deal. You
**actualize** it and invoice the actual quantity, if it is within the tolerance.

**Check the tolerance.** With 800 kilolitres contracted and 750 delivered, the shortfall is 50 ÷ 800 = 6.25%. A 5%
tolerance allows 760 to 840, so 750 is *outside* it. You still invoice only what was delivered, but the contract then
decides what happens about the missing 10: deliver later, agree to a change, or pay compensation.

### Why keep the old version of an amended trade?

1. **Audit trail:** you can see who changed what, when and why.
2. **P&L explain:** yesterday's P&L used the old terms, so you need both versions to explain the change.
3. **Confirmation:** the counterparty agreed to the old terms. The new ones must be confirmed again.

### Amend, or cancel and rebook?

| What was wrong | Usual action |
|---|---|
| Quantity, price or date, on a deal that is otherwise right | Amend |
| **Counterparty** | Cancel and rebook |

A different counterparty means a different legal contract, credit limit, confirmation and invoice. It's really a
different deal, so most firms cancel the wrong one and enter a new one.

Cancelling matters as much as rebooking. If the wrong trade stays open, its barrels stay in the position, its value stays
in the P&L, and it uses up the credit limit of a company you never dealt with.

**Exception:** a company that legally changes its name or merges may be handled by an update to the counterparty record,
or by a **novation**, a formal agreement to transfer the contract. That isn't a booking error.

---

## 15. Book hierarchy

A **book hierarchy** is a tree that organises every trade:

```
Company
├── Crude
│   ├── Crude Physical
│   └── Crude Futures
└── Products
    ├── Gasoline
    └── Diesel
```

Each trade sits in one book at the bottom. Positions, P&L, limits and VaR are reported at every level, so a trader sees
one book, a desk head sees the desk, and management sees the company.

**Exception: not everything can be added up.** Barrels and P&L add. VaR doesn't, because different books rarely have
their worst day together. The company's VaR is usually less than the sum of its books' VaRs, and the difference is the
**diversification benefit**.

BarrelIQ has two books, `CRUDE` and `PRODUCTS`, with the company as the total.
