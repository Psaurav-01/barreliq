# Lesson 3. Exposure, hedging and daily P&L

Lesson 2 answered "what is each trade worth tonight?". This lesson answers the next three questions a desk asks every
day: **what could change that value, how do we protect it, and why did it change since yesterday?** Every term is explained where it
first appears, and there is a glossary at the end. Prices are real unless marked otherwise. Deals are invented.

**Contents**

1. What exposure means
2. Exposure sits in the month of the contract, not the month of delivery
3. The position report on 8 March
4. Exposure that appears by itself: the index cargo
5. Exposure that disappears by itself: the swap
6. Choosing the hedge
7. Did the hedge work? A test on real prices
8. What a futures hedge can't remove
9. The hedge that expired too early: a $315,000 lesson
10. P&L: realised, unrealised, daily, total
11. Explaining the P&L
12. One day explained line by line: 8 March
13. Five weeks explained trade by trade
14. The unexplained part
15. How BarrelIQ does it
16. Exceptions and interview traps
17. What this model leaves out
18. Glossary

---

## 1. What exposure means

**Exposure** is how much your result changes when a price moves. If May WTI rises by $1 and your value rises by
$100,000, you have an exposure of 100,000 barrels to May WTI. You are **long** those barrels. If the value falls when the price rises, you
are **short**, and the number has a minus sign.

Exposure in barrels is useful because you can turn it into dollars in your head: barrels × price move = gain or loss.

There are two kinds on this desk:

- **Flat price exposure**: sensitivity to the general price of oil, meaning the futures price.
- **Basis exposure**: sensitivity to the gap between a local price and the futures price, such as US Gulf gasoline against New
  York gasoline.

They must be reported separately, because a future removes the first and does nothing about the second.

---

## 2. Exposure sits in the month of the contract, not the month of delivery

The Stage 1 report put each trade in its delivery month. That is right for moving barrels, but wrong for price risk.

T012 is a swap on the average WTI price in **June**: the desk receives a fixed price and pays the average on 30,000 barrels. The Stage 1 report shows −30,000
in June. But Lesson 2 showed that during June the published price comes from the July contract for 13 days and the August
contract for 6 days. So the value of T012 doesn't react to the June contract at all. Its real exposure is:

| Contract | Calculation | Barrels |
|---|---|---|
| July WTI | −30,000 × 13 ÷ 19 | −20,526 |
| August WTI | −30,000 × 6 ÷ 19 | −9,474 |

If you hedged it by buying June futures, you would own June and be short July and August. You would have swapped one risk for
another: the difference between months. The diesel swap T011 works the same way: it averages May, but its exposure
sits in the **June** contract.

This is why Stage 3 has its own report, called exposure by contract month. Schedulers use the first report and risk managers use
the second.

---

## 3. The position report on 8 March

| Book | Product | Contract | Physical | Paper | Net | Where it comes from |
|---|---|---|---|---|---|---|
| Crude | Brent | June | 0 | +50,000 | **+50,000** | T005 |
| Crude | WTI | May | +100,000 | −100,000 | **0** | T001 hedged by T002 |
| Crude | WTI | June | 0 | −50,000 | **−50,000** | T006 |
| Crude | WTI | July | 0 | −20,526 | **−20,526** | T012 |
| Crude | WTI | August | 0 | −9,474 | **−9,474** | T012 |
| Products | Gasoline | April | +25,000 | 0 | **+25,000** | T009 |
| Products | Gasoline | May | 0 | −25,000 | **−25,000** | T010 |
| Products | Diesel | April | −50,000 | +50,000 | **0** | T007 hedged by T008 |
| Products | Diesel | June | 0 | +25,000 | **+25,000** | T011 |

And the basis exposure:

| Trade | Place | Barrels | A move of 10 cents a barrel is worth |
|---|---|---|---|
| T003 | Brent cargo delivered to the US Gulf | +500,000 | $50,000 |
| T004 | WTI at Houston | −50,000 | $5,000 |
| T009 | Gasoline on the US Gulf | +25,000 | $2,500 |

Three things to read from this:

1. **The cargo T003, the biggest deal, has no flat price exposure yet.** It appears only in the second table.
2. **T005 and T006 together are a spread.** Long 50,000 Brent, short 50,000 WTI. If all oil rises by $5, nothing much happens. If Brent
   rises more than WTI, the desk gains. That position is a deliberate bet, so a system shouldn't automatically "hedge" it
   away. A person must say which positions are bets and which are accidents.
3. **Gasoline nets to zero across months, but not within them.** Long April, short May is a bet on the April-May difference that
   probably nobody wanted.

---

## 4. Exposure that appears by itself: the index cargo

T003 is priced on the average of Brent over five days, 15 to 19 April. Before the 15th, the desk will pay whatever the
market is, so a price move changes what it pays and what the cargo is worth by the same amount. Exposure: zero.

At the close on 15 April, one fifth of the price becomes a fixed number. For 100,000 barrels the desk now owes a known price,
while the value of those barrels still moves with the market. That is exactly like having bought 100,000 barrels at a fixed price.

![Brent exposure](../figures/stage3_brent_exposure_path.png)

| Close of | Days fixed | Cargo exposure | With T005's 50,000 |
|---|---|---|---|
| 12 April | 0 | 0 | 50,000 |
| 15 April | 1 | 100,000 | 150,000 |
| 16 April | 2 | 200,000 | 250,000 |
| 17 April | 3 | 300,000 | 350,000 |
| 18 April | 4 | 400,000 | 450,000 |
| 19 April | 5 | 500,000 | 550,000 |

No trade happens in that week. The exposure grows eleven times just because the calendar moves. A report that shows only
tonight's position would say "50,000 barrels" on Friday the 12th and give no warning. So BarrelIQ also produces an
**exposure path**: the position on each future day if nobody does anything.

**How to hedge it.** Sell 100 lots (100,000 barrels) of June Brent near the close on each of the five days. Each sale fixes the selling
price for the barrels whose buying price was fixed that day. Selling all 500 lots on the 12th would be a mistake: the
desk would be short 500,000 barrels before it owned any price exposure.

T004 is the mirror image, a sale priced on the April average. Its exposure grows by −2,273 barrels per day (50,000 ÷ 22) through April.

---

## 5. Exposure that disappears by itself: the swap

A swap works the other way round. T011 pays a fixed price and receives the May average on 25,000 barrels of diesel.

- **Before May** the whole average is unknown, so all 25,000 barrels are exposed.
- **Each day in May** one of the 22 prices becomes known. That part of the payment can't change any more.
- **On 31 May** everything is known, and the exposure is zero.

| Close of | Days fixed | Exposure left |
|---|---|---|
| 30 April | 0 of 22 | 25,000 |
| 1 May | 1 of 22 | 23,864 |
| 15 May | 11 of 22 | 12,500 |
| 31 May | 22 of 22 | 0 |

Why the opposite direction? **Ask what is left after the day is fixed.** For the cargo, a fixed purchase price plus real barrels
that still have a market value: exposure is created. For the swap, there are no barrels. Once a price is fixed, only a known
cash amount is left, so exposure is removed.

This is also why a swap can hedge an index-priced cargo so well. As one gains exposure, the other can be built to lose it on
the same days, with no need to trade futures every evening.

---

## 6. Choosing the hedge

The simplest rule: for each contract month, trade enough futures to bring the net position to zero. One lot is 1,000 barrels,
and you can't trade part of a lot, so round to the nearest whole number.

| Contract | Net barrels | Hedge | Left over |
|---|---|---|---|
| Brent June | +50,000 | Sell 50 | 0 |
| WTI June | −50,000 | Buy 50 | 0 |
| WTI July | −20,526 | Buy 21 | +474 |
| WTI August | −9,474 | Buy 9 | −474 |
| Gasoline April | +25,000 | Sell 25 | 0 |
| Gasoline May | −25,000 | Buy 25 | 0 |
| Diesel June | +25,000 | Sell 25 | 0 |

These are calculations, not instructions. The first two lines would close the Brent-WTI spread, which may be intended. A real desk would tag that spread
as a strategy and hedge only the rest.

**Is it always worth hedging everything?** No. Each trade costs a commission and the gap between buying and selling prices. A far
month such as August may have fewer buyers and sellers. Many desks would hedge T012 by buying 30 July lots and accept the small
difference between July and August, because one trade is cheaper and simpler than two.

---

## 7. Did the hedge work? A test on real prices

Suppose the desk had put on every hedge in that table at the close on 8 March and held it until 28 March, the last day on which all
those contracts were still trading. Real prices moved a lot in those weeks: May WTI went from 77.50 to 83.17.

| | $ |
|---|---|
| Change in value from futures prices, without the extra hedge | −68,529 |
| Gain on the hedge | +59,910 |
| **Left over** | **−8,619** |

The hedge removed 87% of the damage. Why not all of it? Almost all of the rest, −$7,709, comes from T001 and T002, the pair that looked perfect:

- May WTI rose by $5.67.
- T001 (physical, paid on 20 June) gained about 98.5 cents of today's money per dollar: **+$559,291**.
- T002 (future, paid every day) lost the full amount: **−$567,000**.

The report shows them as a net zero in barrels, but the timing of the cash is different. Selling 98 or 99 lots would have been a
closer hedge. The remaining $900 or so comes from the same discounting effect on other deals and from rounding to whole lots.

---

## 8. What a futures hedge can't remove

Follow the gasoline deals from 6 March, when they were made, to 5 April, leaving out the value they had on the first evening:

| | T009: physical, Gulf, April | T010: future, New York, May |
|---|---|---|
| Futures prices moved | +286,182 | −256,200 |
| Switch from April to May contract | −40,467 | 0 |
| Gulf price fell against New York | −99,608 | 0 |
| **Total** | **+146,107** | **−256,200** |

(Small discounting effects are inside the rows.)

The hedge did its job on the general price level: +286,000 against −256,000. But the desk still lost about $110,000 on the pair.
Two gaps caused it:

- **Location, −$99,608.** On 6 March Gulf gasoline was slightly more expensive than New York gasoline. By 5 April it was 14 cents a gallon
  cheaper on the day, and 6 cents cheaper on the 10-day average that the system uses.
  The desk owned barrels in the place that became cheaper. Part of that move is probably the yearly change to summer-grade gasoline, which
  reaches the two price series at different times.
- **Month, −$40,467.** April gasoline was worth more than May. When the April contract expired, the physical barrels had to be valued against May,
  the next contract. That gap was lost.

The remaining differences come from April and May futures moving by different amounts.

In Lesson 1, this pair was the example of "a hedge that nets to zero and still loses", with invented numbers. Here it is with
real ones. To remove the location risk you would need something priced on the Gulf itself, such as a Gulf gasoline swap.

---

## 9. The hedge that expired too early: a $315,000 lesson

![Total P&L](../figures/stage3_pnl.png)

The desk was up $86,263 on 28 March. Five trading days later it was down $330,969. What happened?

T007 is a sale of 50,000 barrels of diesel for **April** delivery, at a fixed price. T008 is its hedge: 50 lots of **April** diesel
futures. The months match, so it looks right. But the April future stops trading on the last business day of **March**. That was 28
March, before the first April barrel is delivered.

From that evening the futures were gone and the physical sale was still open. The desk was short 50,000 barrels with no protection.
Diesel then rose from 2.623 to 2.773 a gallon:

> −2,100,000 gallons × 0.150 = **−$315,000** before discounting

**The fix is to roll the hedge.** Before expiry, sell the 50 April lots and buy 50 May lots. The cost on 28 March was tiny: April settled at
2.616 and May at 2.623. With that roll, the desk's total on 5 April would have been **−$15,969** instead of −$330,969.

The exposure path from section 4 shows this problem weeks ahead. On 8 March it already says that the diesel position will go
from +25,000 on 28 March to −25,000 on 1 April. (The +25,000 is T011. Losing T008 moves the total by −50,000.) A position that
changes sign with no trade is a warning that a hedge is about to vanish.

Which month to use depends on when the physical price risk really ends. Product desks usually hedge April barrels with the May
contract from late March on, for exactly this reason.

---

## 10. P&L: realised, unrealised, daily, total

**P&L** means profit and loss. People use the word for several different things:

| Term | Meaning | Example |
|---|---|---|
| **Unrealised** | A gain or loss that exists only as today's valuation. It can still change | T001 is worth −$98,489 on 8 March |
| **Realised** | Locked in: settled, closed out or paid | T008 after expiry: −$92,400, final |
| **Daily** | Today's total value minus yesterday's | 8 March: −$21,945 |
| **Total** (or cumulative) | Everything since the start | 8 March: +$144,690 |

The daily number tells you what happened today. The total tells you whether the business is making money. A desk can have a bad day and
a good year.

**Futures need care.** Variation margin moves cash every day, even though the position is still open. Is that realised? Companies differ:
some call it realised because the cash moved, others wait until the position is closed. Ask which convention is used before
comparing reports. The total is the same in both cases, only the split changes.

---

## 11. Explaining the P&L

"We lost $21,945 today" is not enough. The next question is always "why?". A **P&L explain** (also called P&L attribution) splits the daily change into causes.
It matters for three reasons:

- It shows whether the money came from the risks the desk meant to take.
- It catches errors. A wrong price or a badly entered trade shows up as a cause that makes no sense.
- It tests the risk report. If exposure × price move doesn't match the actual result, the exposure is wrong or something is missing.

BarrelIQ moves from yesterday to today one step at a time and measures each step:

| Step | Question | Method |
|---|---|---|
| 1. New trades | What did today's deals add? | Tonight's value of deals done today |
| 2. Time and roll | What changed just because a day passed? | Yesterday's prices, today's date. Payment is one day closer, and expired contracts are replaced by the next month |
| 3. Amendments | What did changed or cancelled deals do? | New terms minus old terms, at yesterday's prices |
| 4. Flat price | What did futures prices do? | Yesterday's barrels × change in each contract's price |
| 5. Basis | What did local prices do? | Physical barrels × change in the location gap |
| 6. Rates | What did interest rates do? | Same prices, today's SOFR |
| 7. Unexplained | What is left? | Actual change minus steps 1 to 6 |

The key point is step 4: it uses **yesterday's** exposure. The barrels you held when the market opened are what earned today's result. New trades
are kept apart in step 1, because they weren't there when prices started to move.

---

## 12. One day explained line by line: 8 March

| Trade | Calculation | $ |
|---|---|---|
| T001 | +100,000 × (77.50 − 78.32) × 0.985 | −80,761 |
| T002 | −100,000 × (77.50 − 78.32) | +82,000 |
| T005 | +50,000 × (81.61 − 82.42) | −40,500 |
| T006 | −50,000 × (77.03 − 77.78) | +37,500 |
| T007 | −2,100,000 × (2.641 − 2.695) × 0.989 | +112,192 |
| T008 | +2,100,000 × (2.641 − 2.695) | −113,400 |
| T009 | +1,050,000 × (2.527 − 2.555) × 0.989 | −29,087 |
| T010 | −1,050,000 × (2.521 − 2.547) | +27,300 |
| T011 | +1,050,000 × (2.553 − 2.591) × 0.987 | −39,372 |
| T012 | −30,000 × (76.35 − 77.02) × 0.982 | +19,776 |
| **Flat price total** | | **−24,352** |
| Amendment of T012, 25,000 to 30,000 barrels | extra −5,000 × (77.02 − 77.40), discounted | +1,882 |
| Basis, T009 | 10-day average gap moved up slightly | +519 |
| Time | one day less discounting | +5 |
| **Daily P&L** | | **−21,945** |

(The lines add up to within a dollar because of rounding.)

**In one sentence, the way you would say it in the morning meeting:** "We lost about $22,000. Oil fell across the board, our crude and diesel
hedges worked, and the loss is the diesel swap, T011, which is unhedged, partly offset by the WTI swap."

Look at that sentence again. Ten large numbers cancel in pairs, and the real story is one unhedged deal. Finding that is the whole purpose of the
report.

The amendment line deserves a word. T012 receives a fixed 77.40 while the expected average was 77.02 the day before. Five thousand more barrels at a
favourable price are worth $1,882 at once. That gain has nothing to do with the market moving, so it must not be mixed into flat
price. A large amendment gain is something middle office will ask about.

---

## 13. Five weeks explained trade by trade

1 March to 5 April 2024, in dollars. The rates column is left out because it never exceeds $10.

| Trade | First day | Amend | Time and roll | Flat price | Basis | Total |
|---|---|---|---|---|---|---|
| T001 buy WTI | 58,050 | 0 | 1,136 | 772,466 | 0 | 831,660 |
| T002 its hedge | −49,000 | 0 | 0 | −782,000 | 0 | −831,000 |
| T003 Brent cargo | −49,216 | 0 | −230 | 0 | 0 | −49,445 |
| T004 WTI index sale | −4,944 | 0 | −26 | −15,259 | 0 | −20,229 |
| T005 buy Brent | −22,500 | 0 | 0 | 486,000 | 0 | 463,500 |
| T006 sell WTI | 39,000 | 0 | 0 | −464,000 | 0 | −425,000 |
| T007 sell diesel | 193,135 | 0 | −14,313 | −331,097 | 0 | −152,287 |
| T008 its hedge | −111,300 | 0 | 0 | 18,900 | 0 | −92,400 |
| T009 buy Gulf gasoline | 111,640 | 0 | −40,467 | 286,182 | −99,608 | 257,741 |
| T010 its hedge | 15,750 | 0 | 0 | −256,200 | 0 | −240,450 |
| T011 diesel swap | −30,042 | 0 | 61 | 178,740 | 0 | 148,765 |
| T012 WTI swap | 9,408 | 1,882 | −299 | −232,812 | 0 | −221,824 |
| **Total** | **159,981** | **1,882** | **−54,138** | **−339,079** | **−99,608** | **−330,969** |

What a risk manager would take from this:

- **T001 and T002** each moved by more than $830,000 and finished $660 apart. That is what a good hedge looks like.
- **T007 and T008** should look the same and don't. The hedge ended on 28 March.
- **T012** lost $232,812 because it was a one-way position on falling prices, and WTI rose by about $8.
- **T003** has shown no price result at all. Its risk starts on 15 April, after this table ends.
- **First-day value of $159,981** comes from deal prices I invented before I had market data, so it isn't evidence of anything.

---

## 14. The unexplained part

Across all trades and days, the largest unexplained amount is **$4.14**. That is what you'd expect here: every deal is a straight line in price (each
dollar move is worth the same), so exposure × price move is almost exact. The $4 appears on days when interest rates and prices moved together.

On a real desk the number is larger, and people watch it closely. Common reasons:

- **Options.** Their exposure changes as the price moves, so yesterday's exposure × price move is only an approximation. This is
  called **gamma**.
- **Different sources.** The front office used one price and the risk system another.
- **Late or corrected trades** that were done yesterday and entered today.
- **A missing cause.** One test removes the basis step for T009. The hole that appears is over $10,000, the exact size of the location move.

A tiny unexplained number is good, but it doesn't prove that the prices are right. If the curve itself is wrong, value and explanation
are wrong together, and they still agree perfectly. That is why prices are checked independently as well.

---

## 15. How BarrelIQ does it

| File | Job |
|---|---|
| `src/barreliq/risk.py` | Exposure by contract month, hedge in whole lots, exposure path |
| `src/barreliq/pnl.py` | Daily P&L and the explanation |
| `scripts/run_risk_pnl.py` | Runs the whole period, saves the tables and charts |
| `tests/test_stage3.py` | Hand-calculated checks |

The most useful tests:

- **Bump test.** Raise the whole WTI curve by exactly $1, value everything again, and check that the change equals the reported exposure.
- **Adding up.** The daily results from 1 March to 5 April must sum to the closing value.
- **Running exposure.** The cargo must show 0, 100,000, 300,000 and 500,000 barrels on the right days, and the swap must run down to 0.

---

## 16. Exceptions and interview traps

**"Net position is zero, so there is no risk."** Check four things behind the zero: month, place, grade and cash timing. This desk's zeros hide
examples of all but grade.

**"The hedge month should match the delivery month."** Match it to when the price risk ends and when the contract expires. An April
product future is gone before April starts.

**"Hedge an index cargo when you sign the deal."** You would create a risk, not remove one. Hedge as the price gets fixed. The premium
(differential) is a risk from day one, but a futures contract doesn't cover it.

**"The futures leg lost $567,000, so the hedge was bad."** Judge the pair. The physical leg gained $559,291. A hedge that loses money while
the thing it protects gains is doing its job. It does create a cash problem, though: the loss is paid daily, and the physical gain arrives in June. Companies
have run short of cash on hedges that were correct.

**"A swap and a cargo priced over the same days have the same risk."** They run in opposite directions: the cargo's flat price exposure builds up, the
swap's runs down.

**"P&L explain and P&L are the same report."** P&L says how much. Explain says why, and checks that the risk numbers predict the result.

**"Zero unexplained means the P&L is right."** It means that the calculation agrees with itself. Wrong input prices pass this test.

**"A big profit on the first day is good news."** It may be a real margin, or a typing mistake, a wrong curve or a wrong location. It is checked first.

**"Refiners hedge by buying crude and selling products."** That is the right direction for protecting a future refining margin: they need to buy crude and will
have products to sell, so they buy crude futures and sell product futures today. It reverses for someone with the opposite position. Stage 4 builds this.

---

## 17. What this model leaves out

- **Delivery.** April barrels stay open through April until Stage 5 adds actual delivery and invoicing. In reality the exposure of T007 ends as the diesel is
  delivered.
- **Trading costs.** Hedge results assume you trade exactly at the settlement price.
- **Options.** All deals here are straight lines in price.
- **Brent months.** The June Brent price is derived until 28 March and real from 1 April. About $15,000 of T005's result on 1 April comes from that switch.
- **Constant crude premiums.** Houston and Gulf crude premiums don't move, so T003 and T004 show no basis P&L. In reality they would.
- **Same-day interest rate.** SOFR for a day is published the next morning. The model uses it the same evening.

---

## 18. Glossary

| Term | Meaning |
|---|---|
| Amendment P&L | Value change caused by changed deal terms |
| Attribution / explain | Splitting P&L into causes |
| Basis exposure | Sensitivity to the gap between local and futures prices |
| Bump test | Moving a price by a small amount and valuing again to check exposure |
| Daily P&L | Today's value minus yesterday's |
| Exposure | How much the result changes when a price moves |
| Exposure path | The position on each future day if nobody trades |
| Fixing | A pricing day whose price is now known and locked |
| Flat price | The general price level, as opposed to a spread or premium |
| Gamma | How quickly an option's exposure changes as the price moves |
| Naked position | A position with no hedge |
| Net position | Long minus short |
| Realised / unrealised | Locked in / still only a valuation |
| Roll | Closing a hedge in one month and reopening it in a later one |
| Strategy tag | A label that marks a position as a deliberate bet |
| Unexplained | The part of P&L that no known cause accounts for |

Previous: [Lesson 2, market data and valuation](02_market_data_and_valuation.md). Next: [Lesson 3b, options, credit, contracts and shipping](03b_quiz_notes.md).
