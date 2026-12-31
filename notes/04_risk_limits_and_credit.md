# Lesson 4. How much could the desk lose? VaR, stress tests, limits, credit and the refinery hedge

Lesson 3 explained what the desk made or lost, and why. This lesson looks forward. It answers five questions that a risk manager asks every
evening:

1. How much could we lose tomorrow on an ordinary bad day? (**VaR and expected shortfall**)
2. How much could we lose if something extraordinary happens? (**stress tests**)
3. Is that more than we agreed to risk? (**limits**)
4. What if a customer doesn't pay? (**credit exposure**)
5. How does a refinery protect its margin? (**the 3-2-1 hedge**)

All deals, companies, limits and credit ratings are invented. All prices are real: EIA futures and spot prices, and the front Brent future
from Yahoo Finance. The history runs from 31 July 2007 to 5 April 2024. The refinery study starts in August 2006.

**Contents**

1. The book on one evening · 2. What VaR means · 3. Calculating VaR by hand · 4. The desk's VaR · 5. Why VaRs don't add up ·
6. Expected shortfall · 7. The hidden problem in price history: rolls · 8. The expiring hedge · 9. What VaR can't see ·
10. Three ways to calculate VaR · 11. Testing VaR against history · 12. Stress tests · 13. Limits · 14. Credit exposure ·
15. Potential future exposure · 16. CVA on real numbers · 17. The refinery hedge · 18. Does the refinery hedge work? ·
19. How BarrelIQ does it · 20. Exceptions and interview traps · 21. What this model leaves out · 22. Glossary

---

## 1. The book on one evening

It is the evening of 8 March 2024. The desk has 12 open deals. You met them in Lessons 1 to 3. They fall into groups:

| Group | What it is |
|---|---|
| T001 + T002 | Bought 100,000 barrels of WTI at a fixed price, sold 100 futures as a hedge |
| T005 + T006 | Long 50,000 barrels of Brent, short 50,000 barrels of WTI: a **spread**, a bet on the gap between the two |
| T007 + T008 | Sold 50,000 barrels of diesel, bought 50 futures as a hedge |
| T009 + T010 | Bought 25,000 barrels of gasoline on the US Gulf, hedged with 25 New York futures |
| T011 | A diesel swap for 25,000 barrels, no hedge |
| T012 | A WTI swap for 30,000 barrels, no hedge |
| T003 | A 500,000-barrel Brent cargo whose price will be set from 15 to 19 April |
| T004 | A 50,000-barrel WTI sale priced on the April average |

If you add up all barrels whose value moves with prices today, the desk is short 5,000 barrels. That is almost nothing. It would be easy to say "we have no risk".
The rest of this lesson shows why that is wrong.

---

## 2. What VaR means

**Value at Risk (VaR)** is one number for the loss on a bad day. It always has three parts:

> **amount · probability · time**
>
> "Our one-day 99% VaR is $283,579."

Read it like this: *on 99 days out of 100, we expect to lose less than $283,579. On about 1 day in 100, we expect to lose that much or more.*

**What it doesn't say**

- It isn't the worst possible loss. It is the *start* of the worst 1%.
- It says nothing about how large the loss is once you pass it.
- It is about one day. If you can't get out of a position for ten days, one day is too short.

One bad day in 100 is about two or three days a year, because there are about 250 trading days in a year. So if VaR is *never* exceeded in several years,
that isn't good news. The number is probably too high, and the desk is using less of its capital than it could.

---

## 3. Calculating VaR by hand

BarrelIQ uses **historical simulation**. The idea is simple: *what would tonight's book have made or lost on each of the last 500 trading days?*

**Step 1. Take tonight's positions in dollars.** T006 is short 50,000 barrels of June WTI at $77.03. That is −$3,851,500.

**Step 2. Take one past day.** Suppose that the third-nearest WTI contract rose by 2% on that day.

**Step 3. Multiply.** −3,851,500 × 2% = −$77,030. That is what T006 would have lost.

**Step 4. Do the same for every deal, and add them up.** This gives one result for the whole desk on that day. All prices come from the *same* past day.
If Brent and WTI rose together then, they rise together in the calculation. You never have to estimate how they are connected.

**Step 5. Repeat for 500 days, and sort the results from worst to best.**

**Step 6. Count.** 1% of 500 days is 5 days, so the 99% VaR is the **5th worst** result. The ten worst here are:

| Rank | Day whose prices were used | Result |
|---|---|---|
| 1 | 1 Aug 2022 | −517,029 |
| 2 | 6 Nov 2023 | −347,368 |
| 3 | 28 Nov 2022 | −325,148 |
| 4 | 1 Nov 2022 | −292,291 |
| **5** | **1 Jun 2023** | **−283,579** |
| 6 | 1 Dec 2022 | −258,530 |
| 7 | 21 Mar 2023 | −238,763 |
| 8 | 23 Feb 2023 | −222,237 |
| 9 | 9 Mar 2022 | −192,971 |
| 10 | 1 Sep 2022 | −189,147 |

So the desk's one-day 99% VaR is **$283,579**.

**Why percentages and not dollars?** A $2 move meant more when crude was $40 than when it is $80. Percentages carry the history over to today's price level.
(The Gulf gasoline gap is the exception. A gap can be zero or negative, so its changes are used in dollars.)

**Why 500 days?** It is about two years. A longer history contains more crises but also old, quiet markets. A shorter one reacts faster but contains few bad
days: with 100 days, the 99% VaR would be the single worst day.

---

## 4. The desk's VaR

| | 95% VaR | 99% VaR | Expected shortfall 97.5% |
|---|---|---|---|
| **Whole desk** | **130,530** | **283,579** | **269,149** |
| Crude book | 89,987 | 144,380 | 148,962 |
| Products book | 158,716 | 265,580 | 279,856 |

And by group, with the 99% VaR of each group alone:

| Group | 99% VaR | Comment |
|---|---|---|
| T001 + T002 WTI hedge | 6,636 | Same crude, same month. Almost nothing left |
| T007 + T008 diesel hedge | 4,437 | Also well hedged, *for now* (section 8) |
| T005 + T006 Brent against WTI | 107,100 | The two prices usually move together, but not always |
| T009 + T010 gasoline hedge | **231,364** | A "hedge" that is the largest risk on the desk |
| T011 diesel swap | 142,776 | No hedge |
| T012 WTI swap | 119,981 | No hedge |
| T003 cargo | 0 | Not priced yet (section 9) |

**The surprise is T009 + T010.** The barrels match exactly: 25,000 bought and 25,000 sold. But the gasoline is on the US Gulf in April, and the futures are New York in May.
If the gap between those two places changes, the hedge doesn't help. This is **basis risk**, and you can now see it in dollars. Without the Gulf gap, the desk's VaR
would be $134,731, less than half.

**Say it in an interview:** "The desk is flat in barrels, but not in risk. Most of the VaR comes from one location basis."

---

## 5. Why VaRs don't add up

Add up the 99% VaR of each single deal, and you get about $2.93 million. The desk's VaR is $283,579, less than a tenth of it.

There are two reasons:

- **Hedging.** T001 alone has a VaR of $517,143 and T002 alone $439,259. They lose on *opposite* days, so together the VaR is $6,636.
- **Diversification.** The worst day for T011 isn't the worst day for T012.

You see the same thing one level up: crude 144,380 plus products 265,580 is 409,960, and the desk is at 283,579.

**So how do you say how much each group contributes?** Take the 12 worst days for the *desk*, and look at what each group lost on *those* days. These parts do add up
to the expected shortfall:

| Group | Share of the desk's $269,149 |
|---|---|
| T009 + T010 gasoline hedge | 212,075 (79%) |
| T011 diesel swap | 47,804 |
| T005 + T006 Brent against WTI | 27,455 |
| T007 + T008 | 1,406 |
| T001 + T002 | −987 |
| T012 WTI swap | **−18,604** |

T012 is negative: on the desk's worst days it *made* money. Alone, it is one of the riskier deals. Inside this book, it reduces the risk. If somebody told you to cut risk by closing
T012, the desk's expected shortfall would go *up*, from $269,149 to $301,735. The 99% VaR would fall, from $283,579 to $255,563. The two measures disagree here, because VaR looks at one single day in the ranking and ES at the average of
the worst 12. That is a good reason to look at both, and at contributions and not only at stand-alone numbers.

---

## 6. Expected shortfall

**Expected shortfall (ES)** is the average loss on the days beyond VaR. For 97.5% and 500 days, that is the average of the worst 12 days (2.5% of 500 is 12.5, rounded down).
For the desk it is **$269,149**.

**Why is ES at 97.5% used next to VaR at 99%?** If results followed a normal bell curve, the two would be almost the same number. Bank rules moved from the second to the
first for that reason: a similar size, but ES also looks at how bad the worst days are.

**Try this.** Suppose that 1 August 2022 had been −$2 million and not −$517,029. The VaR would still be $283,579, because the 5th worst day is the same. ES would rise by about $124,000.
VaR is blind to the size of the very worst days. ES isn't.

**Where ES is weak:** it depends on 12 days. One strange price in the data can move it a lot. Section 7 shows that this isn't just theory.

---

## 7. The hidden problem in price history: rolls

This section is about data, and it is where many risk projects go wrong.

Exchanges and websites publish a series called "front month" or "contract 1". It always shows the *nearest* contract. When that contract expires, the series
jumps to the next one. That switch is called a **roll**.

**Example.** April crude closes at $80 and expires. May crude closed at $78 on the same day and doesn't move the next day. The front-month series says 80, then 78. It looks like
a 2.5% fall. Nobody lost anything.

If you leave these jumps in, VaR is full of losses that never happened. BarrelIQ avoids it like this:

1. For every past day, work out which delivery month "contract 1" really was.
2. File each price under its own delivery month.
3. Compare today's price only with yesterday's price **of the same month**.

The expiry rules need care. Brent, for example, changed its rule with the March 2016 contract. A test checks the calculated months against the exchange calendar.

**Which past change goes with which position?** The desk's June WTI is the third-nearest contract tonight, so it gets the past changes of the *third-nearest* contract. This matters because contracts
that are close to delivery move more than distant ones. That pattern is called the **Samuelson effect**. In this data the yearly volatility of gasoline falls from about 41% for the nearest contract to 34% for the
fourth.

### A warning about the gasoline gap

Look again at the ten worst days in section 3. **Five of them are the first trading day of a month.** By chance you would expect about one in twenty.

The Gulf and New York gasoline prices are *spot* prices from EIA. A spot price is an assessment for prompt delivery. Around the change of a month, the delivery dates or the fuel specification behind the number may
change. Summer and winter gasoline are different products. So part of these jumps is probably a change in *what is being quoted*, and not a loss that a trader would have had. It is the roll problem again, in another form. I can't prove it with this data,
so the prices stay in, and the result is stated both ways:

> 99% VaR **$283,579** with the gap as published, and **$134,731** without any gap risk. The truth is probably between the two.

A good risk report says this openly. It doesn't silently delete the days that look bad.

---

## 8. The expiring hedge

VaR is about **tomorrow**. So the question is which positions will move tomorrow, not which ones moved today.

On the evening of 28 March, T008 (the diesel future) reached its last day. It still appears in the book that evening. But from the next day it can't gain or lose anything. The
physical sale T007 is still open, so it is unprotected from that moment.

The first version of this code used tonight's position, and reported a VaR of about $295,000 for the next trading day. That was wrong. The corrected version asks what is still alive tomorrow, and
reports **$424,130**, above the desk's $300,000 limit.

![Daily P&L against VaR](../figures/stage4_var_daily.png)

In the chart, the black line is the VaR from the evening before, shown as a loss. The step down is the evening of 28 March. The bars are the desk's real daily results. The largest loss was $155,358 on
2 April, and no day broke through the line.

Don't take comfort from that. 19 days are far too few to test a 99% VaR: you would expect 0.2 breaches. Section 11 uses 3,541 days.

**What the desk should have done:** on 28 March the VaR report shows a jump and a limit breach *before* any loss. Rolling the hedge into May would have avoided the $315,000 loss from Lesson 3.

---

## 9. What VaR can't see

**T003 has a VaR of zero.** It is a 500,000-barrel cargo worth about $40 million. How can that be right?

Its price is the average of Brent from 15 to 19 April. If Brent rises tomorrow, the desk will pay more, and the oil will be worth more. The two cancel. So the one-day price risk is really zero *tonight*.

But look at what happens in April:

- Each pricing day fixes 100,000 barrels of cost. From then on, those barrels gain or lose with Brent.
- When it is fully priced and if nobody hedges, the desk's VaR would be **$2.77 million** instead of $0.28 million.

**One-day VaR only looks one day ahead.** It can't tell you about a risk that starts in five weeks. The exposure path from Lesson 3 does.

**There is a second blind spot in the same deal.** The desk pays Brent *plus $1.20*, and the oil is valued at Brent *plus $1.10* on the Gulf. That $1.10 is an invented constant, because there is no
free public price. A constant never moves, so VaR sees no risk in it. But if the premium falls by just $1, the desk loses **$492,446**. That is more than the VaR of the whole desk.

This is called a **risk not in VaR**. Real banks keep a list of them. The rule: *a price that never moves in your system isn't safe. It is unmeasured.*

---

## 10. Three ways to calculate VaR

| Method | Idea | Strong | Weak |
|---|---|---|---|
| **Historical simulation** | Use past days as they were | No assumption about the shape of the results. Easy to explain | Slow to react. A quiet history gives a low VaR |
| **Normal, or parametric** | Assume a bell curve, use only the standard deviation. 99% VaR = 2.33 × standard deviation | Fast, one formula | Real markets have more extreme days than a bell curve allows (**fat tails**) |
| **Filtered historical simulation** | Use past days, but rescale them to today's volatility | Reacts when markets become nervous | More complicated. Depends on the volatility estimate |

**How the filter works.** Suppose that a past day lost $100,000 when daily volatility was $50,000. That was a "2 times normal" day. If volatility is $80,000 tonight, the same kind of day would cost
2 × 80,000 = $160,000. Every past day is rescaled in this way. Volatility is an average of recent squared results in which newer days count more: each day further back has 94% of the weight of the day after it. This is called **EWMA**, an exponentially
weighted moving average.

**Monte Carlo** is a fourth method: simulate thousands of random price paths. For a book without options it adds little to a one-day VaR. BarrelIQ uses simulation for credit instead (section 15), where
we need many months ahead.

**From one day to ten days.** A common shortcut multiplies by the square root of 10, about 3.16: 283,579 × 3.16 ≈ $897,000. It assumes that days are independent, that volatility stays the same and that you hold the same position. In a crisis none
of these is true.

---

## 11. Testing VaR against history

A VaR number is a forecast. A **backtest** checks it: count the days on which the loss was larger than the VaR of the evening before. Such a day is called a **breach**, or an **exception**.

**How it is done here.** Take the book of 8 March, keep it fixed, and run it through real price changes from 19 November 2009 to 5 April 2024. On each day, VaR is calculated only from the 500 days *before* it.
Using later data would be **look-ahead bias**, a kind of cheating. A test changes the last day's price and checks that no forecast moves.

That gives **3,541 days**. At 99% we expect 1% of them, or about **35 breaches**.

| Method | Breaches | Expected | Right number? (Kupiec) | Independent? (Christoffersen) | Average VaR |
|---|---|---|---|---|---|
| Historical | 45 | 35.4 | Passes, p = 0.12 | Passes, p = 0.60 | 220,440 |
| Normal | **90** | 35.4 | **Fails**, p < 0.001 | **Fails**, p = 0.03 | 162,727 |
| Filtered | 36 | 35.4 | Passes, p = 0.92 | Passes, p = 0.39 | 188,356 |

**What the two tests ask**

- **Kupiec:** is the *number* of breaches reasonable? 45 against 35 can still be bad luck. 90 can't.
- **Christoffersen's independence test:** do breaches come *in groups*? If a breach today makes one tomorrow more likely, VaR is reacting too slowly.

**The p-value** is the chance of seeing a result at least this unusual if the VaR model were right. Below 0.05, we usually reject the model.

**What to conclude**

- **The normal method fails badly.** It has two and a half times as many breaches as it should. Oil has more extreme days than the bell curve expects.
- **The filtered method is best here.** It has the right number of breaches *and* a lower average VaR than plain historical simulation. It is higher when it needs to be, and lower when it can be.
- **Passing isn't proof.** A test with 35 expected breaches can miss a model that is only a little wrong.

The desk's official number in this project stays with plain historical simulation, because every loss in it can be traced to a real date. A good next step would be to report both.

**The bank version: traffic lights.** Regulators count breaches of 99% VaR over 250 days. 0 to 4 is **green**, 5 to 9 is **yellow** and 10 or more is **red**. In the yellow and red zones, the bank must hold more capital.

---

## 12. Stress tests

VaR uses the last two years. What if something happens that isn't in them? A **stress test** takes a specific event and asks what the book would make or lose. It has no probability. It answers "what if", not "how likely".

**Part one: real events.** The actual price moves of each contract between two dates, applied to the 8 March book:

| Event | Dates (closing prices) | Result |
|---|---|---|
| 2008 crash, one month | 26 Sep to 24 Oct 2008 | **−653,101** |
| Hurricane Harvey | 24 to 31 Aug 2017 | +428,877 |
| OPEC price war, one day | 6 to 9 Mar 2020 | +29,233 |
| WTI goes negative | 17 to 21 Apr 2020 | +749,002 |
| Ukraine invasion | 23 Feb to 8 Mar 2022 | +834,001 |
| Sharp reversal, one day | 8 to 9 Mar 2022 | −192,971 |

**Look at the OPEC price war.** Crude fell by 24% in one day, one of the largest falls ever, and this desk *made* $29,233. Its long and short barrels almost cancel. A big headline event isn't
always your bad day.

**In 2008** all prices fell by a third, and that isn't the main cause of the loss either. The Gulf gasoline gap fell by $16 a barrel, and this alone costs $395,000.

**"WTI goes negative"**: the famous −$37 was the May 2020 contract, one day before it expired. The desk doesn't hold the nearest contract, so the stress uses the second and later ones. They also fell heavily, and the desk is short WTI.

**Part two: invented shocks.** These reach the weak spots that history doesn't show:

| Shock | Result |
|---|---|
| All prices down 10% | −54,429 |
| All prices up 10% | +54,429 |
| Brent falls $3 against WTI | −150,000 |
| WTI rises $5, nothing else moves | **−404,903** |
| Products fall $10, crude unchanged | −249,352 |
| Nearest month falls $5, the rest unchanged | −126,332 |
| Gulf gasoline falls $8 against New York | −197,869 |
| Gulf Brent cargo premium falls $1 | **−492,446** |

![Stress tests](../figures/stage4_stress.png)

**The most important lesson in this table:** "all prices move 10%" costs almost nothing, and "WTI moves alone" costs $404,903. A desk with matched barrels isn't exposed to the *level* of prices. It is exposed to the **gaps** between them: between crudes,
between months, between places, and between crude and products. If you only stress the price level, you will report that the desk is safe.

**And after T003 is priced?** The file `results/stage4_stress.csv` has a second column that adds the full cargo with no hedge. Then "all prices down 10%" costs $4.1 million, and the 2008 case $16.8 million. That is the argument for
hedging as each pricing day passes.

**A reverse stress test** starts from the other end: *what would it take to lose $1 million?* Here a fall of about $2 in the Gulf Brent premium is enough. The question is then whether that is plausible. For a cargo premium, it is.

---

## 13. Limits

A **limit** is the amount of risk that management has agreed the desk may take. Risk measures the number, compares it with the limit, and reports a **breach** if it is over.

| Limit | Measured | Limit | Used | Status |
|---|---|---|---|---|
| 99% VaR, desk | 283,579 | 300,000 | 95% | WARNING |
| 99% VaR, crude book | 144,380 | 200,000 | 72% | OK |
| 99% VaR, products book | 265,580 | 300,000 | 89% | WARNING |
| Worst stress loss | 653,101 | 1,000,000 | 65% | OK |
| Net WTI, barrels | −80,000 | 300,000 | 27% | OK |
| Net Brent, barrels | 50,000 | 300,000 | 17% | OK |
| Net gasoline, barrels | 0 | 150,000 | 0% | OK |
| Net diesel, barrels | 25,000 | 150,000 | 17% | OK |
| Largest single month, barrels | 50,000 | 100,000 | 50% | OK |
| Largest location premium, barrels | 500,000 | 400,000 | 125% | **BREACH** |

The credit limits are in section 15. A WARNING starts at 80%, so that someone can act before the limit is broken. I invented the limits, and set some of them close to the measured values so that the report has something to show.

**Why so many limits?** Each catches something that the others miss:

- **Net gasoline is zero**, a perfect score. The products VaR shows that it isn't safe.
- **VaR says nothing about T003.** The location limit catches it.
- **One month:** you can be flat in total and still long April and short June.

**What happens after a breach?** Risk informs the trader and the head of the desk on the same day. There are three choices: cut the position, get a temporary increase approved by someone with the authority, or accept a breach that comes from the market and not from
a new trade, with a plan to bring it back. The first is called an **active breach** if the trader's own deal caused it, and a **passive breach** if price moves did. In every case it is written down: who knew, who approved, until when.

**Looking ahead.** Today Brent uses 17% of its limit. If nobody trades, T003 adds 100,000 barrels on each pricing day: 150,000 on 15 April, 250,000 on 16 April and 350,000 on **17 April**. The system reports today that the 300,000-barrel limit will be broken on
that date. A report that only looks at today would find out five weeks later.

---

## 14. Credit exposure

**Market risk** is losing money because prices move. **Credit risk** is losing money because the other side doesn't perform. A market hedge doesn't remove credit risk.

**Example.** T001 buys crude from Prairie Producers at $78.50, hedged by futures T002. Suppose that crude rises to $95. The physical deal gains, the futures lose, and the desk is fine. Now Prairie fails and doesn't deliver. The futures loss is real and
already paid in cash. The gain has disappeared with Prairie.

There are two kinds of credit exposure in a physical deal:

| Stage | What you lose if they fail | Name |
|---|---|---|
| Before delivery | The extra cost of replacing the deal at today's price | **Replacement cost**, or pre-settlement risk |
| After you delivered, before they pay | **The whole invoice** | **Settlement risk**, or receivable |

**T007 shows the difference.** The desk sold 2.1 million gallons of diesel to Harbor Fuels at $2.70, an invoice of **$5.67 million**. On 8 March, the deal is worth $122,580 to the desk, and that is all it could lose. Once the diesel is delivered, it could lose
$5.67 million, until the payment on 20 May. Forty-six times more, without any price move.

**When we buy, it is the other way round.** After T009 is delivered, the desk owes Bayou Refining money. If Bayou fails, the desk has its gasoline and still owes the invoice. Exposure is zero.

**Netting.** The desk also *sells* to Bayou (T004). In mid-May:

| | Average exposure to Bayou |
|---|---|
| Without a netting agreement | $3.98 million |
| With one | $1.38 million |

The same oil and the same companies. One signed page removes 65% of the exposure. In this project only Union Bank has netting, through an ISDA agreement. Its two swaps are worth +31,067 and −69,418 today: exposure is $31,067 without netting, and zero with it.

**Futures** aren't in the table. They face the clearing house and pay gains and losses every day, so little can build up. They do need cash for margin (Lesson 3b, section 16).

---

## 15. Potential future exposure

Today's exposure is a poor guide. Union Bank's is zero today, and prices will move for four more months. **Potential future exposure (PFE)** asks: *how large could it become?* At 95%, it is the level that is exceeded in only 5% of the simulated cases on that date.

**How it is calculated**

1. Start with tonight's prices.
2. For each future day, pick one of the last 500 days at random, and apply its price changes to every commodity at once. This keeps the links between commodities.
3. Continue to 8 July, when the last deal is paid. That is one path. Make 2,000 of them.
4. On each path and each week, value every deal with the same code as in Lesson 2. The averages in swaps and index cargoes use the prices of that path.
5. Apply netting where it exists, and set negative totals to zero. If *we* owe *them*, their failure costs us nothing.
6. For each week, take the average (**expected exposure**) and the 95% level (**PFE**).

| Counterparty | Exposure today | Peak PFE | When | Limit | Status |
|---|---|---|---|---|---|
| Harbor Fuels | 122,580 | 5,667,492 | mid-May | 5,000,000 | **BREACH** |
| North Sea Trading | 0 | 9,622,614 | 31 May | 10,000,000 | WARNING |
| Bayou Refining | 88,091 | 4,797,129 | mid-May | 5,000,000 | WARNING |
| Prairie Producers | 0 | 2,707,594 | 31 May | 3,000,000 | WARNING |
| Union Bank | 0 | 680,313 | June | 2,000,000 | OK |

![Potential future exposure](../figures/stage4_credit.png)

**Three shapes to recognise**

- **The wall** (Harbor, Bayou). Small until delivery, then the whole invoice, then zero on the payment day.
- **The ramp** (North Sea, Prairie). We buy, so the danger is that prices rise and they don't deliver. It grows with time, because prices can move further. North Sea is flat at zero until 15 April, since an unpriced deal can't gain.
- **The low hill** (Union Bank). A swap pays only differences, never the full price. Swaps usually peak and then fall as the days get fixed. Here the peak stays near its top, because T011 and T012 are paid only in June and July.

**Harbor's breach could have been seen on the day of the deal.** The invoice is known: 2.1 million × $2.70. This is what a **pre-deal credit check** is for. Ways to fix it:

- ask for a **letter of credit** (Lesson 3b, section 34), so that a bank owes the money
- deliver in two parts, and send the second after the first is paid
- ask for payment before delivery
- shorten the payment terms
- have the credit team raise the limit, with reasons

**Right-way and wrong-way risk.** Prairie is an oil producer. It gets into trouble when prices *fall*. We would lose if it failed when prices are *high*. These rarely happen together. That is **right-way risk**, and it is good for us. **Wrong-way risk** is the
opposite: the customer becomes weaker exactly when it owes us more. An example would be a producer that has *bought* oil swaps from us: when prices fall, it owes us money and earns less. PFE here ignores this link.

---

## 16. CVA on real numbers

Lesson 3b, section 41 explained **credit valuation adjustment (CVA)**: the average cost of the chance that a counterparty fails.

> CVA = sum over periods of (discounted average exposure × chance of default in that period × share lost)

| Counterparty | Chance of default in a year (invented) | CVA |
|---|---|---|
| Harbor Fuels | 3% | $6,687 |
| Bayou Refining | 2% | $3,069 |
| Prairie Producers | 4% | $2,186 |
| North Sea Trading | 1% | $1,103 |
| Union Bank | 0.2% | $38 |

All use a 60% loss if they fail.

**Check Harbor by hand.** About $5.6 million is outstanding for roughly 20 days, plus a smaller amount before that. 5.6 million × 3% × 20/365 × 60% ≈ $5,500. The rest comes from the weeks before delivery.

**Why is CVA so small next to a PFE of $5.67 million?** They answer different questions. PFE is *how bad can it get*, and it sets limits. CVA is *what does it cost on average*, and it belongs in the price. If the desk earns less than $6,687 on the Harbor deal, it isn't being paid for the
credit risk.

---

## 17. The refinery hedge

A refinery buys crude and sells products. It doesn't care much whether oil is $60 or $100. It cares about the **gap** between products and crude, called the **crack spread**.

The simple version is **3-2-1**: three barrels of crude make two barrels of gasoline and one of diesel.

> crack = (2 × gasoline + 1 × diesel − 3 × crude) ÷ 3

**On 8 March 2024, with May futures:** gasoline $2.521 and diesel $2.590 a gallon, crude $77.50 a barrel. One barrel is 42 gallons.

> (2 × 2.521 + 2.590) × 42 ÷ 3 − 77.50 = 106.85 − 77.50 = **$29.35 per barrel of crude**

**The refinery's position.** It *will* buy crude and *will* sell products. It loses if crude rises or products fall. So the hedge does today what it will do later:

> **Buy crude futures. Sell gasoline and diesel futures.**

For 300,000 barrels of crude: buy 300 WTI contracts, sell 200 gasoline and 100 diesel contracts.

**What happened by 5 April?**

| | 8 March | 5 April | Hedge result |
|---|---|---|---|
| WTI, bought 300 | 77.50 | 86.91 | +2,823,000 |
| Gasoline, sold 200 | 2.521 | 2.789 | −2,251,200 |
| Diesel, sold 100 | 2.590 | 2.773 | −768,600 |
| **Crack per barrel** | **29.35** | **30.00** | **−196,800** |

The margin improved by $0.66 a barrel, so the refinery expects to earn about $196,800 more. The hedge loses the same amount. Together, the margin stays at $29.35.

**Did the hedge fail?** No. The refinery gave up a gain to be safe from a loss. That is what it asked for.

**Look at the sizes, too.** The three legs moved by $2.8, $2.3 and $0.8 million, and the net is only $0.2 million. If only one leg had been entered, or the crude leg had been sold and not bought, the mistake would cost millions. Each leg also has its own
margin calls.

**Memory hook for the direction:** *the hedge is the refinery on paper.* It buys crude and sells products, just as the refinery does.

---

## 18. Does the refinery hedge work?

One month proves nothing. So the test repeats the hedge for every month from August 2006 to March 2024, **212 months**, with real prices.

For each month M:

1. On the first trading day of the month before, note the margin at US Gulf spot prices. This is what the refinery expects.
2. On the same day, set the hedge in futures.
3. During month M, the refinery earns the average spot margin. The hedge is closed in equal parts on each day of the month.
4. The **surprise** is what it earned minus what it expected. A good hedge makes surprises small.

| | Typical size of the surprise (standard deviation) | Worst month | Variance removed |
|---|---|---|---|
| No hedge | $6.16 a barrel | −17.92 | |
| **3-2-1 futures** | **$3.51** | −13.43 | **68%** |
| Crude futures only | $11.99 | **−53.56** | **−278%** |

![Refinery margin surprises](../figures/stage4_refinery.png)

**The 3-2-1 hedge helps, but it isn't perfect.** It removes 68% of the variance, and it made the surprise smaller in 153 of 212 months.

**Hedging only the crude is worse than doing nothing.** This is the best interview point in the lesson. It sounds sensible: "we are afraid that crude rises, so we buy crude". But crude and products mostly move *together*. The refinery is already protected by that link: if crude falls,
products fall too, and the margin barely moves. When it buys crude futures alone, it adds a one-sided bet on the oil price. In 2008 that would have been a disaster.

**What remains is mostly basis.** The futures are for New York products and Oklahoma crude. The refinery sells on the Gulf. The worst hedged month was October 2017. The hedge day was 1 September 2017, a week after Hurricane Harvey, when Gulf margins were very high ($33.66). They fell back to
$19.27. New York futures hardly showed this, so the hedge made only $0.95. No New York contract can protect you from a Gulf event.

**Compare with the crack spread project.** That study measured weekly changes, and a simple one-for-one hedge removed about 40% of the variance. Here the period is a whole month, and short-term noise between places has more time to cancel. The longer the horizon, the better a futures hedge
usually looks. Always ask for the horizon when somebody quotes hedge effectiveness.

---

## 19. How BarrelIQ does it

| File | Job |
|---|---|
| `src/barreliq/scenarios.py` | Price changes of the same contract since 2007, with rolls removed |
| `src/barreliq/var.py` | VaR, expected shortfall, three methods, backtest |
| `src/barreliq/stress.py` | Real events and invented shocks |
| `src/barreliq/limits.py` | Compares measurements with limits, looks ahead |
| `src/barreliq/credit.py` | Simulated price paths, exposure, netting, CVA |
| `src/barreliq/refinery.py` | Crack spread and the 212-month study |
| `data/assumptions/limits.csv`, `counterparties.csv` | The invented limits and credit terms |
| `scripts/run_risk_limits.py` | Runs everything, saves tables and charts |
| `tests/test_stage4.py` | 21 checks |

**Design choices to be able to defend**

- **One valuation.** VaR, stress and credit all use the same `legs` function as the daily marks. Two different models for value and risk would slowly drift apart.
- **Limits live in a file, not in the code.** Changing a limit is a management decision. It shouldn't need a programmer.
- **A limit without a measurement is an error.** If the system silently skipped it, the report would look like a pass.
- **The random numbers have a fixed seed**, so the same evening always gives the same PFE.

---

## 20. Exceptions and interview traps

**"VaR is the maximum loss."** No. It is the loss that is exceeded on a small share of days. Ask what lies beyond it.

**"Zero VaR means no risk."** T003 has zero VaR and is the largest deal on the desk.

**"We are flat, so we have no risk."** Flat in barrels can still mean open in place, month and grade.

**"No breaches in three years, so the model is excellent."** For a 99% VaR you expect 7 or 8 in three years. None means that VaR is too high.

**"More history is always better."** It is a trade. Old data can hide a new, more nervous market.

**"Historical simulation makes no assumptions."** It assumes that tomorrow looks like one of the last 500 days. If the period was quiet, so is the VaR.

**"A 10-day VaR is the 1-day VaR times the square root of 10."** Only if days are independent and you could keep the position. In a crisis, losses come in a row and you can't sell.

**"Stress tests give the probability of a crash."** They give the size, not the chance.

**"The deal is hedged, so it carries no credit risk."** The hedge covers the price. If the counterparty fails, you are left with the hedge alone.

**"Our exposure is the market value."** Before delivery, yes. After you deliver, it is the whole invoice.

**"PFE and VaR are the same."** Both are bad-case levels. VaR is *our loss* over a *day* from prices. PFE is *what they could owe us*, over *months*. In fact, credit exposure is highest when we are *winning*.

**"A refinery should buy crude futures to protect itself."** Only together with selling products.

**"The backtest passed, so the P&L is safe."** It tested one fixed book. A real desk trades every day, and T003 will change the book completely.

---

## 21. What this model leaves out

- **Crude premiums.** Houston and Gulf Brent premiums are constants, so VaR shows no risk for them. Only the invented shocks do.
- **A smoother mark than the risk.** The Gulf gasoline mark uses a 10-day average, while VaR uses the daily gap. So the daily P&L in the section 8 chart looks calmer than the VaR.
- **Brent months.** Only the nearest Brent price is real. Later months follow WTI plus the gap, so the true risk between Brent months is missing.
- **Intraday moves, trading costs and liquidity.** Everything is measured from close to close, and assumes that you can trade at that price.
- **Interest rates.** Their effect on these short deals is only a few dollars.
- **Delivery on one day.** Each cargo is assumed to be delivered in full on the last day of its month. Real pipeline deals deliver a little each day.
- **Credit data is invented.** The chance of default would normally come from ratings, accounts or market prices.
- **Refinery study.** It has no trading costs, no fuel or operating costs, and fixed 3-2-1 yields. The "expected" margin is simply the spot margin on the hedge day, so normal seasonal changes also count as surprises.

---

## 22. Glossary

| Term | Meaning |
|---|---|
| Active / passive breach | Limit broken by a new trade / by price moves |
| Backtest | Comparing past VaR forecasts with what really happened |
| Breach / exception | A day with a loss larger than VaR, or a measurement over its limit |
| Christoffersen test | Checks if breaches come in groups |
| Component / contribution | The part of the desk's risk that comes from one position |
| Crack spread | Product value minus crude cost |
| CVA | Average cost of possible counterparty default |
| Diversification | Total risk is smaller than the sum of the parts |
| EWMA | An average in which recent days count more |
| Expected exposure | The average amount that a counterparty could owe us on a future date |
| Expected shortfall (ES) | Average loss on the days beyond VaR |
| Fat tails | More extreme days than a bell curve predicts |
| Filtered historical simulation | Past days rescaled to today's volatility |
| Hedge effectiveness | Share of the variance that the hedge removes |
| Historical simulation | Applying past price changes to today's book |
| Kupiec test | Checks if the number of breaches is right |
| Limit | The amount of risk that management allows |
| Look-ahead bias | Using information that wasn't known at the time |
| p-value | Chance of a result this unusual if the model is right |
| PFE | A bad-case level of future credit exposure |
| Receivable | Money that a customer owes for something already delivered |
| Replacement cost | Extra cost of redoing a deal after a default |
| Reverse stress test | Starting from a loss and asking what would cause it |
| Right-way / wrong-way risk | The customer is strong / weak at the time when it owes us most |
| Risk not in VaR | A known risk that the VaR model doesn't measure |
| Roll | The switch of a price series from one contract to the next |
| Samuelson effect | Contracts near delivery move more than distant ones |
| Stress test | The result in one chosen event, without a probability |
| Traffic light | Bank rule that counts breaches: green, yellow, red |
| VaR | The loss exceeded on a given small share of days |

Previous: [Lesson 3, exposure, hedging and daily P&L](03_exposure_hedging_pnl.md) and [Lesson 3b, options, credit, contracts and shipping](03b_quiz_notes.md). Next: [Lesson 4b, quiz notes](04b_quiz_notes.md).
