# Lesson 2. Market data, forward curves and what a trade is worth

Lesson 1 recorded the trades. This lesson puts a dollar value on each one. Every term is explained where it first
appears, and there is a glossary at the end. The deals are invented, but nearly all the prices here are real market
prices from March 2024. The few that are not are clearly marked.

**Contents**

1. The question: what is this trade worth tonight?
2. Where the prices come from
3. Turning "contract 1, 2, 3, 4" into real months
4. The forward curve, and what its shape says
5. Brent: building a curve from one real price
6. Prices the data doesn't have
7. Location prices
8. Discounting: money later is worth less
9. Valuing a future
10. Valuing a fixed-price physical deal
11. Valuing an index-priced cargo
12. Valuing a swap
13. The whole book on 8 March 2024
14. How BarrelIQ stores prices and marks
15. Exceptions and interview traps
16. What this model leaves out
17. Glossary

---

## 1. The question: what is this trade worth tonight?

On 1 March the desk agreed to buy 100,000 barrels of WTI crude for delivery in May, at $78.50 a barrel (trade T001). A
week later, on 8 March, the market price of May WTI is $77.50. The desk is committed to paying $78.50 for something the
market now sells for $77.50. The deal has lost about $1.00 on each of 100,000 barrels, or $100,000.

Nothing has been delivered and nothing has been paid. The loss exists only as a comparison between the agreed price and
tonight's market price. Making that comparison every evening is called **mark to market**. "Mark" means the value you
write against the trade.

A company does this every day for three reasons:

- **To know its result.** Waiting until delivery in May would hide a loss for two months.
- **To control risk.** If you don't know tonight's value, you can't say how much tomorrow's price move could cost.
- **To know what others owe.** If a deal is worth $100,000 to you and the other company goes bankrupt, that is roughly
  what you lose.

For every type of deal the idea is the same:

> value = (what the market says it is worth − what we agreed) × barrels × which side we are on × an adjustment for time

The side is +1 if we bought and −1 if we sold. The rest of this lesson is about finding each piece honestly.

---

## 2. Where the prices come from

A **settlement price** is the official end-of-day price that an exchange publishes for each futures contract. Everyone
uses the same number, and it comes from a third party. That matters: if traders chose their own prices, they could hide
losses.

| What | Source | Real? |
|---|---|---|
| WTI, gasoline (RBOB) and diesel (ULSD) futures, four nearest months | EIA, the statistics agency of the US energy department, which republishes NYMEX settlements | Yes |
| Brent futures, nearest month only | Yahoo Finance, ticker BZ=F | Yes |
| Physical gasoline in New York and on the US Gulf coast | EIA spot prices | Yes |
| Interest rate (SOFR) | Federal Reserve data (FRED) | Yes |
| Later Brent months | Calculated from WTI | Partly, see section 5 |
| Physical crude premiums at Houston and for Brent delivered to the US Gulf | My assumption | **No** |

A **spot price** is the price for oil delivered more or less now, as opposed to in a future month.

EIA stopped publishing futures prices after 5 April 2024. That is why the desk lives in March 2024: it is the latest
period for which I found free, real prices for four contract months.

**A detail about Yahoo's Brent.** BZ=F is the Brent contract listed on NYMEX in New York. The main Brent contract trades on
ICE in London. The NYMEX one is settled in cash against the ICE Brent price, so the two follow each other very closely, but they
are different contracts.

---

## 3. Turning "contract 1, 2, 3, 4" into real months

EIA doesn't label its columns "April", "May", "June". It calls them contract 1, contract 2 and so on. Contract 1 is
whichever month is nearest to expiry on that day. These are called **continuous** series, because the label stays while
the actual contract behind it changes.

Here are the real WTI prices around the April contract's last day:

| Date | Contract 1 | Contract 2 | What contract 1 really is |
|---|---|---|---|
| 19 March | 83.47 | 82.73 | April |
| 20 March | 81.68 | 81.27 | April, on its last trading day |
| 21 March | 81.07 | 80.64 | May |

Reading down the first column, WTI seems to fall from 81.68 to 81.07, a drop of 61 cents. But those are two different
contracts. The May contract was 81.27 on the 20th (it was contract 2 that day) and 81.07 on the 21st. The real move was
20 cents.

If the system used contract 1 as if it were one instrument, our May deal would be marked against the April price until
20 March and then jump. So BarrelIQ uses the expiry calendar from Stage 1 to translate every number into a delivery
month. The rule is short: **contract 1 is the first month that has not yet expired on that date.** The expiry day itself
still counts as trading.

On 8 March that gives April, May, June and July for WTI, gasoline and diesel.

The expiry rules differ by product, which matters for hedges:

| Contract for April 2024 delivery | Last trading day |
|---|---|
| WTI | 20 March |
| Gasoline and diesel | 28 March (29 March was Good Friday, a holiday) |
| Brent | 29 February |

Brent stops trading a full month before its delivery month begins. So on 8 March the nearest Brent contract is **May**, while the
nearest WTI contract is April.

---

## 4. The forward curve, and what its shape says

A **forward curve** is the list of prices for each future delivery month, all taken on the same evening. These are the real
curves for 8 March 2024:

| Delivery month | WTI, $/barrel | Gasoline, $/gallon | Diesel, $/gallon |
|---|---|---|---|
| April | 78.01 | 2.527 | 2.641 |
| May | 77.50 | 2.521 | 2.590 |
| June | 77.03 | 2.497 | 2.553 |
| July | 76.51 | 2.461 | 2.538 |

![Forward curves](../figures/stage2_curves.png)

Each month is cheaper than the one before. This shape is called **backwardation**. It usually means that oil is wanted
now: buyers pay extra for early delivery, and nobody is rewarded for storing it. The opposite shape, with later months
costing more, is **contango**. It usually appears when there is plenty of oil and storage has to be paid for.

The curve is not a forecast. It doesn't say that WTI will be $76.51 in July. It says that tonight you could agree to
trade July oil at $76.51. That is exactly why it is the right price for valuing a July deal: it is the price at which
you could get out.

**Always use the price of the matching month.** T001 delivers in May, so it is marked at 77.50, not at the April price of
78.01. Using the front month by mistake would hide $51,000 of the loss on 100,000 barrels.

---

## 5. Brent: building a curve from one real price

I could find a real, free price for only one Brent month at a time: the nearest. On 8 March that is May, at $82.08. But T005 is
a June Brent future, and the T003 cargo also depends on June Brent. So June has to be built.

The method uses the gap between Brent and WTI:

1. May Brent is 82.08 and May WTI is 77.50, both real. The gap is **4.58**.
2. Assume that the gap is the same for later months.
3. June Brent = June WTI + gap = 77.03 + 4.58 = **81.61**.
4. July Brent = 76.51 + 4.58 = 81.09.

This works reasonably well because the two crudes react to the same world news, so their curves tend to have similar
shapes. The size of the gap comes from the market. Only the assumption that it is constant across months is ours.

These prices carry the label **DERIVED**, so nobody mistakes them for exchange prices.

**How wrong can it be?** The data gives us one check. The May contract expired on 28 March, and on 1 April the real June
price became visible for the first time. On 28 March the gap was 4.31 (using May). On 1 April it was 4.60 (using June). So
the estimate for June was probably around 30 cents too low just before the switch. On the 50,000 barrels of T005 that is
about $15,000. It is large enough to mention next to the number and small enough that the mark is still useful.

---

## 6. Prices the data doesn't have

Real market data has holes. A system should fill them by a stated rule and say that it did so. BarrelIQ gives every price a
**quality flag**:

| Flag | Meaning | Example on the desk |
|---|---|---|
| EXCHANGE | A real settlement for that day | WTI May on 8 March |
| STALE | No price today, so the last one is used | Good Friday, 29 March: uses the price from the 28th |
| DERIVED | Built from another market | Brent June |
| EXTRAPOLATED | Beyond the last month we have | WTI August |

**Extrapolating** means extending a pattern past the last known point. EIA gives four months, so on 8 March the last is July
at 76.51. The step from June to July was 76.51 − 77.03 = −0.52. For August the system repeats that step: 76.51 − 0.52 =
75.99.

**Stale prices have a limit.** Reusing Thursday's price on a holiday Friday is normal. Reusing it for two weeks is not: a
frozen price makes a risky position look perfectly calm. BarrelIQ accepts a price up to four days old, enough for a long
weekend, and refuses anything older with an error.

**No looking ahead.** To value a trade on 8 March the system may only use prices published by 8 March. Using a later price is
called **look-ahead bias**, and it makes any test of a strategy or model look better than it really was. One of the tests
deletes every futures price after 8 March and checks that the curves don't change.

---

## 7. Location prices

The gasoline future is priced for New York Harbor. T009 is gasoline on the US Gulf coast. The two places have different
prices, and the difference between the local price and the futures price is the **basis**.

For gasoline there is real data. EIA publishes daily spot prices for both places, so the system takes the Gulf price minus
the New York price, averaged over the last 10 trading days. On 8 March that average is **+$0.0378 a gallon**, which is
$1.59 a barrel. So Gulf gasoline for April is valued at 2.527 + 0.0378 = $2.5648.

Why an average and not just the last day? Daily spot prices are noisy. On 8 March alone the gap was −$0.003, and one
trading day later it was +$0.12. An average is calmer, but it reacts late. Any choice here is a trade-off, and it should be
written down.

For crude there is no free source for two premiums the desk needs. So these are **invented**, and kept in one small file
(`data/assumptions/market_differentials.csv`) where anyone can see and change them:

| Assumption | Value |
|---|---|
| Brent-priced cargo delivered to the US Gulf | benchmark + $1.10 |
| WTI delivered at Houston | benchmark + $1.60 |

Every mark that depends on them is flagged **ASSUMPTION**. In a real company, these numbers would come from a price reporting agency.
Those agencies (Platts and Argus are the best known) survey physical deals and sell the results.

---

## 8. Discounting: money later is worth less

If somebody owes you $100 in a year, you would accept a little less today, because money you have now can earn interest.
Turning a future amount into today's value is called **discounting**, and the result is the **present value** (PV).

The number you multiply by is the **discount factor**:

> discount factor = 1 ÷ (1 + interest rate × days ÷ 360)

The rate used is **SOFR** (Secured Overnight Financing Rate), the average rate at which US banks and funds lend dollars
overnight against government bonds. It was 5.31% on 8 March 2024. The 360 is a money-market convention: interest is
counted on actual days, but a year is treated as 360 days.

**Example, T001.** Delivery is in May and payment for physical oil is assumed to fall on the 20th of the following month, so 20 June. That is
104 days after 8 March.

> 1 ÷ (1 + 0.0531 × 104 ÷ 360) = 1 ÷ 1.01534 = **0.9849**

So a $100,000 loss that is paid in June is worth a $98,489 loss today. Over a few months the effect is about 1.5%. That is
small beside price moves, but on large deals it is real money.

For swaps, payment is assumed five business days after the averaging window ends.

---

## 9. Valuing a future

T002: the desk sold 100 lots of May WTI at 78.60. Tonight's settlement is 77.50.

> −100,000 barrels × (77.50 − 78.60) = −100,000 × (−1.10) = **+$110,000**

It sold high and the price fell, so it gains.

**Why there is no discounting here.** With a future, the gain or loss is paid in cash every evening. This is **variation
margin**. The $110,000 has already arrived in the desk's account, so it isn't a promise about June. There is nothing to
discount.

This leads to a point that causes real accounting errors. Because the money has already been received, the future isn't an
asset still worth $110,000. Tonight its remaining value is zero, and it starts again tomorrow from 77.50. If a report shows
$110,000 of cash received **and** $110,000 of open value, it counts the same gain twice. In BarrelIQ the value shown for a
future means "variation margin since the trade was done", and it is counted once.

**After expiry** the last settlement is final and the result stops moving. T008 bought April diesel at 2.66, and the
contract settled at 2.616 on its last day. Its result is frozen at 2,100,000 × (2.616 − 2.66) = −$92,400.

---

## 10. Valuing a fixed-price physical deal

T001 again, step by step:

| Step | Number |
|---|---|
| Market price, WTI May | 77.50 |
| Location adjustment (delivered at Cushing, the contract's own location) | 0.00 |
| Agreed price | 78.50 |
| Difference | −1.00 |
| × barrels bought | × 100,000 |
| × discount factor | × 0.9849 |
| **Value** | **−$98,489** |

Now a sale in gallons. T007 sold 2,100,000 gallons of diesel in New York for April at 2.70. The April price is 2.641.

> −2,100,000 × (2.641 − 2.70) × 0.9893 = **+$122,580**

It agreed to sell above tonight's market price, so the deal is worth money. Watch the units: diesel is quoted per gallon, and
mixing gallons with barrels gives an answer that is wrong by a factor of 42.

And one with a location. T009 bought 1,050,000 gallons of gasoline on the Gulf coast at 2.48:

> 1,050,000 × (2.527 + 0.0378 − 2.48) × 0.9893 = **+$88,091**

About $39,000 of that comes only from the location adjustment. If you marked Gulf gasoline at the New York price, you would
report the wrong value without any warning.

---

## 11. Valuing an index-priced cargo

T003 buys 500,000 barrels at "average Brent over 15 to 19 April, plus $1.20". On 8 March nobody knows that average. How can
the deal have a value?

Compare the two sides:

- **What the desk will pay:** the Brent average + 1.20
- **What the cargo will be worth:** about the same Brent price + the market's premium for this delivery, 1.10

The Brent part is on both sides, so it cancels. Only the difference in premiums is left:

> 500,000 × (1.10 − 1.20) × 0.9849 = **−$49,245**

The desk agreed to pay 10 cents more than the market premium. Brent could jump by $5 tomorrow and this value wouldn't
change. (Remember that 1.10 is my invented number, so this result shows the method, not a market fact.)

**Once pricing days have passed, that changes.** Each past day locks part of the price. T004 is a sale of 50,000 barrels
priced on the average of April. By 5 April, five of April's 22 trading days are fixed, at the real settlements 83.71, 85.15,
85.43, 86.59 and 86.91. Those barrels, 5/22 of the cargo, are now sold at known prices while the market is at 86.91:

| | $ per barrel |
|---|---|
| Sum of (86.91 − each fixed price) | 6.76 |
| Divided by all 22 days | 0.307 |
| Plus the premium gap, 1.60 − 1.50 | 0.100 |
| Total gap between market value and contract price | 0.407 |

> −50,000 × 0.407 × 0.9934 = **−$20,229**

The desk is the seller, and part of its selling price was locked before the market rose. Lesson 3 returns to this,
because it creates a price risk that didn't exist in March.

---

## 12. Valuing a swap

T012: the desk receives a fixed $77.40 and pays the average WTI settlement in June, on 30,000 barrels.

The value depends on the expected June average. **The trap is choosing the contract.** Lots of people take the "June"
price, 77.03. But during June, the nearest WTI contract is not the June one. June WTI expired on 21 May. The published daily
price in June comes from the **July** contract until its last day, 20 June, and from the **August** contract after that.

June 2024 has 19 trading days (19 June is a holiday):

| Days | Contract | Price tonight |
|---|---|---|
| 13 days, 3 to 20 June | July | 76.51 (real) |
| 6 days, 21 to 28 June | August | 75.99 (extrapolated) |

> expected average = (13 × 76.51 + 6 × 75.99) ÷ 19 = **76.35**
>
> value = −30,000 × (76.35 − 77.40) × 0.9823 = **+$31,067**

Using the June contract by mistake would give about +$10,900. The mark would be wrong by two thirds, and nobody would see an
error message.

For diesel in May the case is simpler: the June diesel contract is the nearest one for the whole of May, so T011 uses 2.553
on all days. The desk pays a fixed 2.62 and receives the average:

> 1,050,000 × (2.553 − 2.62) × 0.9868 = **−$69,418**

---

## 13. The whole book on 8 March 2024

| Trade | What it is | Market price used | Agreed | Value, $ | Quality |
|---|---|---|---|---|---|
| T001 | Buy 100,000 bbl WTI, May | 77.50 | 78.50 | −98,489 | EXCHANGE |
| T002 | Sell 100 lots WTI, May | 77.50 | 78.60 | +110,000 | EXCHANGE |
| T003 | Buy 500,000 bbl on Brent index | premium 1.10 | premium 1.20 | −49,245 | ASSUMPTION |
| T004 | Sell 50,000 bbl on WTI index | premium 1.60 | premium 1.50 | −4,947 | ASSUMPTION |
| T005 | Buy 50 lots Brent, June | 81.61 | 81.90 | −14,500 | DERIVED |
| T006 | Sell 50 lots WTI, June | 77.03 | 77.60 | +28,500 | EXCHANGE |
| T007 | Sell 2.1m gal diesel, April | 2.641 | 2.70 | +122,580 | EXCHANGE |
| T008 | Buy 50 lots diesel, April | 2.641 | 2.66 | −39,900 | EXCHANGE |
| T009 | Buy 1.05m gal Gulf gasoline, April | 2.527 + 0.038 | 2.48 | +88,091 | EXCHANGE |
| T010 | Sell 25 lots gasoline, May | 2.521 | 2.56 | +40,950 | EXCHANGE |
| T011 | Diesel swap, pay fixed, May | 2.553 | 2.62 | −69,418 | EXCHANGE |
| T012 | WTI swap, receive fixed, June | 76.35 | 77.40 | +31,067 | EXTRAPOLATED |
| **Total** | | | | **+144,690** | |

The crude book is worth about $2,400 and the products book about $142,300. T013 was cancelled, so it isn't there.

**Read the total with care.** Most of the products profit comes from T007, a sale at $2.70 on a day when April diesel settled at
$2.607. That gap was there the moment the deal was entered. I invented the deal prices before I had the market data, so this
"profit" says nothing about skill. On a real desk it would trigger a question from **middle office**, the team that checks
the traders' numbers: who pays 9 cents a gallon above the market, and why? It could be a premium for quality or timing, a typing mistake, or something worse.
Profit booked on the first day is one of the first things a controller looks at.

---

## 14. How BarrelIQ stores prices and marks

Two tables were added to the database:

- **`market_prices`** keeps each curve point with its date, unit, source and quality flag.
- **`daily_marks`** keeps each trade's value with the trade **version**, the date and the **model version**.

Saved marks can't be edited or deleted, just like trades. If a mark turns out to be wrong, you publish a new one under a new model
version, and both remain visible. This way you can always answer: "Why did we report this number on 8 March?"

The system can also look at trades **as they stood on a past day**. T012 was 25,000 barrels on 7 March and 30,000 on 8 March.
Valuing the 7 March book uses 25,000, even though the database now knows better.

One rule was added to amending: you can't change the counterparty of a trade. A different company means a different legal contract, so
you cancel the old deal and book a new one.

| File | Job |
|---|---|
| `src/barreliq/market.py` | Reads prices, builds curves, location gaps and discount factors |
| `src/barreliq/valuation.py` | Values each trade |
| `scripts/run_valuation.py` | Prints and saves the table in section 13 |
| `tests/test_stage2.py` | Compares ten marks with hand calculations, plus the edge cases |

Internally, every trade is reduced to three things: cash that is certain, barrels linked to each contract month, and
barrels linked to a location. Value is those pieces multiplied by today's prices. The same barrels are the trade's
exposure, so the value report and the risk report can't disagree. That is what Lesson 3 is built on.

---

## 15. Exceptions and interview traps

**"The value of a futures position is price minus entry."** That is the total gain since the trade. After tonight's variation
margin is paid, the remaining value is zero. Adding both together counts the gain twice.

**"A hedged deal nets to exactly zero."** T001 and T002 have the same barrels and the same month, but the physical leg is discounted (paid in
June) and the future is not (paid daily). When May WTI moves by $1, T001 moves by $98,489 and T002 by
$100,000. To balance them exactly you would sell about 98.5 lots instead of 100. Adjusting a futures hedge this way is called
**tailing the hedge**.

**"The June swap is priced with the June contract."** Usually not. Check which contract is nearest on each averaging day.
For WTI, a calendar-month average uses the next two contracts.

**"An index deal has no value until it prices."** Its Brent part has none, but the premium gap does. On 500,000 barrels, every 10
cents in the premium is $50,000.

**"Futures and forwards have the same price."** Very nearly. A future pays its gains daily, and if interest rates tend to move
together with oil prices, that timing has a small value. Over a few months in oil it is normally ignored, and this
model ignores it.

**"Backwardation means the market expects prices to fall."** Not necessarily. It shows that oil today is worth more than oil later,
often because stocks are low. Expectations and a reward for taking risk are both mixed into the curve.

**"More precise data is always better."** A daily location price is more current than a 10-day average, but also noisier.
Neither is simply right. What matters is that the choice is stated and applied in the same way every day.

**"Discount from the delivery date."** Discount from the **payment** date. Oil delivered in early May may be paid for in June.

---

## 16. What this model leaves out

- **One flat interest rate.** Real systems use a curve with a different rate for each date.
- **No credit adjustment.** The value assumes that the other company will pay. Stage 4 looks at this.
- **Constant premiums.** The Gulf and Houston gaps are the same for every future month. Real ones vary by season. Gasoline especially, because
  summer gasoline has a different recipe from winter gasoline.
- **Tolerance is ignored.** T003 allows the quantity to vary by 5%. Whoever chooses the final amount holds a small option,
  and it isn't valued.
- **Assumed payment dates.** Each real contract states its own.
- **No transaction cost.** The settlement price is a middle price. Actually closing a position costs a little more.

---

## 17. Glossary

| Term | Meaning |
|---|---|
| Backwardation | Later months cost less than nearer months |
| Basis | Local physical price minus the futures price |
| Contango | Later months cost more than nearer months |
| Continuous contract | A price series that always follows the nearest (or second nearest) contract |
| Day-one profit | Value shown on the day a trade is entered |
| Derived price | A price calculated from another market |
| Discount factor | The number that turns a future payment into today's value |
| Extrapolation | Extending a pattern past the last known point |
| Fixing | A pricing day whose price is now known and locked |
| Forward curve | Prices for each delivery month, taken on one day |
| Front month | The nearest contract that has not expired |
| Look-ahead bias | Using information that wasn't available yet |
| Mark to market | Valuing a trade at tonight's market price |
| Middle office | The team that independently checks prices, P&L and risk |
| Present value (PV) | What a future payment is worth today |
| Price reporting agency | A company that surveys and publishes physical prices |
| Quality flag | A label that says how a price was obtained |
| Settlement price | The exchange's official end-of-day price |
| SOFR | The US overnight secured lending rate |
| Spot price | Price for oil delivered more or less now |
| Stale price | An old price used because today's is missing |
| Tailing the hedge | Slightly reducing a futures hedge to allow for daily cash payment |
| Variation margin | The daily cash payment of futures gains and losses |

Next: [Lesson 3, exposure, hedging and daily P&L](03_exposure_hedging_pnl.md).
