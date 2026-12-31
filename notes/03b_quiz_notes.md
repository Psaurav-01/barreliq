# Lesson 3b. Options, credit, contracts and shipping: notes from the quiz

This note covers everything from the quiz of 30 December 2026. Volatility skew comes first because it needs the most explanation. Topics that
already have a full section elsewhere get a short answer here and a link. Numbers are invented unless they are described as real.

**Contents**

*Options:* 1. Volatility skew · 2. Implied and historical volatility · 3. Delta and gamma hedging · 4. Asian options

*Price exposure and hedging:* 5. Average-priced deals: does exposure grow or shrink? · 6. Fixed and floating price deals · 7. Basis risk and cross-hedges ·
8. Is the hedge working? · 9. Rolling and roll yield · 10. Calendar spreads · 11. The refinery hedge · 12. Contango and backwardation ·
13. WTI and Brent

*Instruments:* 14. Swaps and futures · 15. Valuing a swap · 16. Margin · 17. EFP

*Risk and control:* 18. VaR, stress test and backtest · 19. Credit exposure and netting · 20. Market and liquidity risk · 21. Trading limits ·
22. Mark to market and mark to model · 23. Realised and unrealised P&L · 24. The trade lifecycle

*Shipping:* 25. Demurrage and charters · 26. FOB and CIF

*Second half, options:* 27. Theta · 28. Vega and volatility crush · 29. Put-call parity

*Second half, contracts and operations:* 30. Contango storage arbitrage · 31. ISDA · 32. Nominations · 33. Loaded and delivered quantity ·
34. Letter of credit · 35. Three ship documents

*Second half, value, risk and control:* 36. Notional and mark-to-market value · 37. Booking errors and controls · 38. P&L explain · 39. Forwards and futures ·
40. Dated Brent · 41. CVA · 42. Calculating expected shortfall

43. Glossary

---

# Options

## 1. Volatility skew

### Step 1: an option is insurance

A **put** gives you the right to sell at a fixed price, the **strike**. A **call** gives you the right to buy at a fixed price. Say crude futures are at
$75, and look at two options that expire in three months:

- The **$65 put** pays only if crude falls below $65. It is insurance against a crash.
- The **$85 call** pays only if crude rises above $85. It is insurance against a spike.

Both are **out of the money**, which means that they would pay nothing if they expired at today's price.

### Step 2: volatility is the price tag of that insurance

**Volatility** says how much a price moves around, in percent per year. The more it moves, the likelier it is that an option pays, so the
more the option costs.

You can turn this around. Take the price at which the option really trades and ask: "what volatility would a pricing formula need to give this price?"
The answer is the **implied volatility**. A higher implied volatility simply means that the option is more expensive for its strike and expiry.

Why not compare the dollar prices directly? Because they mislead. If both options have exactly the same volatility, 35%, the formula gives $1.42 for
the $65 put and $1.94 for the $85 call. The call costs more even though neither is "in demand", because a price can rise without limit but can
fall only to around zero. Implied volatility removes that effect, so you can compare strikes fairly.

### Step 3: skew means the volatility changes with the strike

If the market feared every move equally, each strike would have the same implied volatility. A chart of volatility against strike would be a flat
line. In reality it is tilted. **That tilt is the skew.**

![Skew example](../figures/skew_example.png)

| Situation | $65 put | $85 call | What it says |
|---|---|---|---|
| No skew | 35%, costs $1.42 | 35%, costs $1.94 | Both moves are priced alike |
| **Put skew** | **40%, costs $1.94** | 32%, costs $1.58 | Crash insurance is the expensive one |
| **Call skew** | 32%, costs $1.13 | **42%, costs $2.84** | Spike insurance is the expensive one |

(Prices per barrel from the Black-76 formula, three months, future at $75, interest ignored.)

### Step 4: who causes it?

Insurance gets expensive when many people want it and few want to sell it.

| Who | What they fear | What they buy | Effect |
|---|---|---|---|
| Oil producers | A price fall. They have oil to sell | Puts, low strikes | Raises volatility on the **left** |
| Airlines, refiners, other buyers | A price rise. They must buy oil or fuel | Calls, high strikes | Raises volatility on the **right** |
| Speculators | Whichever big move they expect | Either | Pushes the stronger side further |

Many producers also **sell calls** to pay for their puts (a collar, see [Lesson 1b, section 4](01b_trading_in_practice.md)). That adds sellers of high strikes and makes
the calls cheaper. Both actions of the producer tilt the line the same way: towards puts.

### Step 5: which way does crude lean?

**Usually towards puts.** A CME study found that from January 2009 to April 2019, WTI out-of-the-money puts were more expensive than calls 92.5% of
the time. The exceptions came when supply was in danger, for example early 2011, when the Arab Spring took Libyan oil off the market.

**It flips to calls when people fear losing supply.** The year 2026 is a strong example. During the crisis around the Strait of Hormuz, the sea passage for much of the Gulf's
oil, market reports described WTI volatility as higher for calls than for puts (one commentary put the gap at 18.6 percentage points on 13 July 2026).

So the full answer is: *normally put skew, but it flips to call skew when a supply shock is the bigger fear.*

### Step 6: how it is quoted

Traders often use one number, the **risk reversal**:

> risk reversal = implied volatility of an out-of-the-money call − implied volatility of an out-of-the-money put

The strikes are usually chosen with a **delta** of 0.25 (section 3 explains delta). Negative means put skew, positive means call skew. In the table above
it is 32 − 40 = −8 for put skew and 42 − 32 = +10 for call skew. (Some people subtract the other way round, so check the sign.)

### Step 7: why a trading company cares

- **Valuation.** If you value the $65 put at the 35% of the middle strike when the market says 40%, you get $1.42 instead of $1.94. You are wrong by a quarter.
  Each strike needs its own volatility.
- **Hedging cost.** Our producer buys the $65 put and sells the $85 call. With put skew it pays 1.94 − 1.58 = **$0.36**. With call skew it *receives* 2.84 − 1.13 =
  **$1.71**. The same hedge, but a very different deal.
- **Reading the market.** Skew shows which big move people pay more to be protected from.

### Traps

**"Skew predicts where the price will go."** No. It shows the price of protection. People buy fire insurance without expecting a fire.

**"Puts have a higher volatility than calls."** This is a shorthand. A put and a call with the *same* strike and expiry have practically the same implied volatility. If not, traders could
combine them with the future for a nearly free profit. The difference is between **low strikes and high strikes**.

**"It works like equity skew."** The result often looks the same, but one reason is different. In shares, a falling price makes a company's debt larger compared with its value, so the share becomes
riskier. This is called the **leverage effect**. Crude has no balance sheet, so that argument doesn't apply. For crude, talk about hedging demand, stocks and supply shocks. Also, "leverage" in an
out-of-the-money option means something else: a small premium controls a large position.

**Skew, smile and surface.** A *skew* is tilted to one side. A *smile* is raised at both ends. A **volatility surface** is the complete picture: implied volatility for every strike **and** every expiry. Skew is one slice of
it, at a single expiry.

**Say it in 20 seconds:** "Skew means that implied volatility differs by strike for the same expiry. In crude, producers buy puts and sell calls, so low strikes usually carry the higher volatility. When the market fears a supply loss,
consumers and speculators bid up calls and the skew flips. It is a price for protection, not a forecast."

*Sources: [CME Group on energy option skews](https://www.cmegroup.com/education/featured-reports/energy-options-skews-beyond-supply-shocks.html) (2019),
[AEGIS Hedging on call skew](https://aegis-hedging.com/insights/rising-call-skew-signals-acute-oil-risk-and-a-rare-hedging-window) (February 2026),
[a market commentary with the July 2026 figure](https://djellaldjouad.com/blog/oil-market-update-hormuz-escalation-july-2026/).*

---

## 2. Implied and historical volatility

| | Historical | Implied |
|---|---|---|
| Where it comes from | Past price changes | Today's option prices, through a formula such as Black-76 |
| Looks | Backwards | Forwards, over the life of the option |
| Changes when | New prices arrive | Option buyers and sellers change their minds |

**It gives size, not direction.** An implied volatility of 35% says nothing about up or down.

**From a year to a day.** Divide by the square root of 252, the number of trading days in a year: 35% ÷ 15.87 = 2.2%. On $75 crude, a normal day is a move of about $1.65. So the option isn't telling you what tomorrow's price will be. It
tells you what size of move is priced as normal, on average, until expiry.

**Trap:** implied volatility isn't a pure forecast. It is usually somewhat higher than the volatility that follows, because sellers of insurance want to be paid for the risk.

---

## 3. Delta and gamma hedging

**Delta** is how much the option price changes when the future moves by $1. A call with delta 0.4 gains about 40 cents when crude rises by $1.

**Example.** You own 10 calls, each on 1,000 barrels.

> 10 × 1,000 × 0.4 = **4,000 barrels**

Your options behave like 4,000 barrels, so you **sell 4 futures** to be **delta neutral**. Watch the unit: the answer is 4,000 *barrels*. The gain per $1 move is
$4,000. The two numbers match only because the move is one dollar.

**Why it doesn't stay neutral.** An option isn't a straight line in price. As crude rises, the call becomes likelier to pay and its delta grows. **Gamma** measures this: the change in delta per $1 move.

Suppose gamma is 0.03 and crude rises by $2. Delta becomes about 0.4 + 2 × 0.03 = 0.46, so you now have 4,600 barrels against 4 lots. You sell about one more lot.

**Long gamma.** If you *own* options, rebalancing means selling after a rise and buying after a fall, which earns money. It isn't free: an option loses value as time passes, called **theta**. You profit if
crude moves more than the implied volatility you paid for. If you *sold* the options, everything reverses, and large moves hurt you.

---

## 4. Asian options

A normal option looks at the price on the last day. An **Asian option** pays according to the **average** price over a period. Because the route matters and not only the end point, it is called **path-dependent**.

Why oil uses them:

1. **They match real deals.** Physical crude and swaps are often priced on a monthly average. An option on the same average protects exactly that.
2. **They are cheaper.** An average moves less than a single day's price, so the volatility is lower.
3. **They are hard to distort.** One strange price on the last day changes the average only a little.

**Trap:** "because crude is volatile and politics matters" explains why people want *options*. It doesn't explain why they want the *average*. Lead with reason 1.

---

# Price exposure and hedging

## 5. Average-priced deals: does exposure grow or shrink?

You hear both answers, and each is right about something different. Take a physical purchase of 100,000 barrels priced on the average of a month with 20 trading days. After five days, 25,000 barrels are priced.

| | Unpriced barrels | Priced barrels |
|---|---|---|
| Before the month | 100,000 | 0 |
| After 5 days | 75,000 | 25,000 |
| After 20 days | 0 | 100,000 |

**View A, "it shrinks to zero".** This counts the **unpriced** barrels. It answers: how much of my purchase price is still unknown? This number falls every day.

**View B, "it builds up".** This counts the barrels where a price move changes your **profit**:

- *Unpriced barrels.* If crude rises by $1, the oil is worth $1 more and you also pay $1 more. No gain or loss.
- *Priced barrels.* If crude rises by $1, the oil is worth $1 more, but your cost is fixed. You gain $1.

So the flat price exposure is the **priced** part, and it grows from 0 to 100,000.

**These notes and BarrelIQ use View B for physical deals.** Exposure means "what changes my P&L". For T003, when three of the five days are priced, the exposure is 300,000 barrels, not the 200,000 that are left.

**For a swap, the shrinking view is the P&L view too.** A swap has no barrels behind it. Once a day is fixed, only a known amount of cash is left, so its exposure really does run down to zero. T011 shows this. When somebody says "the hedge is unwound bit by bit through the month",
they are usually describing a swap or a position that has the other side fixed.

**What a refinery might say.** If you buy at the average and have already sold the products at a fixed price, the unpriced barrels *are* your risk: the selling price is known and the cost isn't. View A is then the right one. So always ask first: **is the other
side fixed or floating?**

**In an interview:** "The unpriced share falls evenly each day. For a physical cargo held at market value, the priced share becomes flat price exposure, so I would build the hedge day by day. For a swap it runs off."

Full worked tables: [Lesson 3, sections 4 and 5](03_exposure_hedging_pnl.md).

---

## 6. Fixed and floating price deals

- **Fixed:** one agreed number, such as $78.50. You are exposed to the full oil price from the moment you agree.
- **Floating (index):** benchmark average plus or minus a **differential**, such as Brent + $1.20. Until pricing starts, you are exposed mainly to the differential.

The differential pays for quality, place and timing. The published prices often come from agencies such as Platts or Argus.

**Trap:** floating isn't "no risk". On 500,000 barrels, a 10-cent change in the market differential is $50,000, and flat price exposure arrives during the pricing days.

---

## 7. Basis risk and cross-hedges

**Basis** is the gap: physical price minus futures price. **Basis risk** is the danger that this gap changes *unexpectedly*, so the hedge doesn't fully offset the loss.

A basis that is large but stable does no harm, because you know it when you hedge. The problem is the movement.

| Type | Example |
|---|---|
| Location | Gasoline on the US Gulf hedged with New York futures |
| Time | April barrels hedged with a May contract |
| Grade | Heavy, high-sulphur crude hedged with light, low-sulphur WTI |
| Product (**cross-hedge**) | Jet fuel hedged with heating oil (ULSD) futures |

Airlines do the last one because there is no very active jet fuel future. The usual direction is *jet fuel risk, heating oil future*, not the reverse.

**A real example from the desk.** Gulf gasoline (T009) against New York futures (T010): the location gap alone cost $99,608 between 6 March and 5 April 2024.

**About convergence.** Spot and futures should meet at expiry, but only for oil that could be delivered under the contract: the right grade, at the right place, at that time. A cargo in Houston has no reason to converge exactly with a contract at Cushing.
WTI crude hedged with Brent futures mixes two types, grade and location.

---

## 8. Is the hedge working?

Compare the change in the hedge with the change in the thing it protects. This is the **dollar offset ratio**:

> dollar offset = change in hedge value ÷ change in hedged item value, ignoring the sign

| Case | Hedged item | Hedge | Ratio |
|---|---|---|---|
| Good hedge | −$100,000 | +$90,000 | 90% |
| Poor hedge | −$100,000 | +$50,000 | 50% |
| Desk, WTI (T001 and T002), 8 to 28 March, real prices | +$559,291 | −$567,000 | 101% |
| Desk, gasoline (T009 and T010), 6 March to 5 April, real prices | +$146,107 | −$256,200 | 175% |

100% is perfect. The gasoline pair at 175% is a poor hedge, although its barrels net to zero.

**The 80% to 125% range.** In US accounting (US GAAP), a hedge must be "highly effective" to get special treatment, and practice reads this as roughly 80% to 125%. The international standard **IFRS 9** has no fixed range. It asks for a real economic
relationship between the two. ([KPMG comparison](https://kpmg.com/us/en/articles/2022/hedge-accounting-ifrs-standards-gaap.html))

**Weakness of the ratio.** On a quiet day, small numbers give a silly result: +$1,000 against −$300 is 30%, and it means nothing. So people also use **regression** on many days of changes. The slope suggests the hedge size, and **R-squared**
(0 to 1) says how much of the movement the hedge explains.

---

## 9. Rolling and roll yield

**Rolling** means closing the expiring contract and opening the next one, because your physical need is later than the expiry.

| Market | A **long** hedger does | Roll yield |
|---|---|---|
| Contango (later months dearer) | Sells the cheap month, buys the dear one | **Negative**, a cost |
| Backwardation (later months cheaper) | Sells the dear month, buys the cheap one | **Positive**, a gain |

For a **short** hedger, such as a producer, both signs reverse.

**Two real examples.** On 20 March 2024, April WTI was 81.68 and May 81.27. Rolling a long position moved it into a contract 41 cents cheaper. On 28 March, April diesel was 2.616 and May 2.623, so a long rolled into a contract 0.7 cents a gallon dearer.

**Trap 1: the words.** Don't say "the roll yield is high in contango" when you mean "it costs more". Say "the roll yield is negative for a long position".

**Trap 2: no money disappears on the roll day.** You sell one contract at its market price and buy another at its market price. The cost shows up over time: a contract bought above the spot price slides down towards it as expiry approaches, if spot
doesn't move.

---

## 10. Calendar spreads

A **calendar spread** is the price difference between two delivery months of the same product. Trading one means buying one month and selling the other.

**As a bet on the shape of the curve.** On 8 March 2024, April WTI was 78.01 and June 77.03, a spread of $0.98. If you expect supply to tighten, you buy April and sell June. If the spread widens to $1.50, you gain $0.52 a barrel, or $520 per pair of lots. If all of oil falls
by $5 and the spread stays the same, you lose nothing.

**As a hedge.** A storage company buys the near month and sells the far one to lock in contango. A hedger uses one to move exposure from one month to another, which is exactly what a roll is.

So it can be speculation or a hedge. It depends on whether there is a physical position behind it.

**Trap:** "less risk than an outright position" is usually true, but not always. In April 2020 the gap between the May and June WTI contracts moved by tens of dollars.

---

## 11. The refinery hedge

A refinery will **buy crude and sell products**. It is short crude and long products. Its margin is the **crack spread**: product prices **minus** crude cost.

- **Crude rising** hurts, so it *buys* crude futures. This is a **long hedge**.
- **Products falling** hurts too, so it *sells* gasoline and diesel futures.

Doing both is called **selling the crack**. Buying only the crude futures protects half of the margin and leaves the refinery exposed to product prices.

**3:2:1** means that 3 barrels of crude give 2 of gasoline and 1 of diesel. With real April prices from 8 March 2024, converted to barrels at 42 gallons:

> (2 × 106.13 + 1 × 110.92 − 3 × 78.01) ÷ 3 = **$29.72 per barrel of crude**

This is a *gross* margin. Energy, staff, chemicals and maintenance still have to be paid. More: [Lesson 1b, section 2](01b_trading_in_practice.md).

---

## 12. Contango and backwardation

- **Contango:** later months cost **more**. The curve slopes up. Usually plenty of oil now.
- **Backwardation:** nearer months cost **more**. The curve slopes down. Usually scarce oil now.

A sentence to remember for backwardation: *"I pay extra to have it today."* The benefit of having the oil in your tank, such as not having to stop the refinery, is called the **convenience yield**.

**Trap:** describe the curve as *prices today for later delivery*. Don't say that the price "will be" lower. The curve isn't a forecast.

---

## 13. WTI and Brent

| | WTI | Brent |
|---|---|---|
| Based on | US crude delivered at Cushing, Oklahoma, inland | North Sea crude loaded onto ships |
| Role | US benchmark | Main benchmark for crude moved by sea |
| Quality | Light and low in sulphur, slightly lighter | Light and low in sulphur |

**What widens the gap (WTI further below Brent):**

- Pipelines out of Cushing are full, or US output jumps. Barrels are stuck inland.
- Trouble in the Middle East or Russia. It threatens oil moved by sea, so Brent usually reacts more.
- Higher freight from the US coast to other countries.

**What narrows it:** new pipelines and export terminals, or low stocks at Cushing.

Transport cost sets the normal size of the gap. *Changes* in bottlenecks and world supply make it move. The question "why might it widen" asks for the second.

**Name check:** WTI stands for *West Texas Intermediate*. Midland is the producing area in Texas, Cushing is the delivery point of the future, and Houston is the coast. Since 2023, WTI from Midland is also one of the crudes used to set the Dated Brent price (section 40), which ties the two
markets closer together.

---

# Instruments

## 14. Swaps and futures

| | Future | Swap |
|---|---|---|
| Agreed | On an exchange | Directly between two companies, or through a broker (**OTC**, over the counter) |
| Terms | Standard | Can be tailored |
| Settles on | The contract's own price | Usually the average over a month |
| Oil delivered? | Possible for WTI | No, cash only |
| Credit risk | Clearing house stands between | The other company, unless cleared |

**"But aren't swaps traded on exchanges too?"** Partly. Many standard swaps are **cleared**: the two sides agree the deal between themselves, then a clearing house takes over and collects margin. That removes most of the credit risk. So keep two questions apart: *where was it agreed?*
and *who guarantees it?* A cleared swap is agreed privately and guaranteed centrally. More: [Lesson 1, section 14](01_trades_and_lifecycle.md).

**Buying a swap** means paying the fixed price and receiving the floating one. You gain when prices rise.

---

## 15. Valuing a swap

You pay a fixed $75 on 10,000 barrels a month for three months. Future averages aren't known, so use the **forward curve**:

| Month | Forward | Minus fixed | × barrels | Discount factor | Value today |
|---|---|---|---|---|---|
| 1 | 78 | +3 | +30,000 | 0.995 | +29,850 |
| 2 | 77 | +2 | +20,000 | 0.990 | +19,800 |
| 3 | 74 | −1 | −10,000 | 0.985 | −9,850 |
| **Total** | | | | | **+$39,800** |

**Pricing and valuing are different questions:**

- **Pricing a new swap:** find the fixed price that makes the two sides equal, so the value is zero at the start.
- **Valuing an existing swap:** the fixed price is already set. Calculate what the difference is worth now.

For the right contract month behind each average, see [Lesson 2, section 12](02_market_data_and_valuation.md).

---

## 16. Margin

- **Initial margin:** a deposit you make when you open the position. The clearing house sets it with a risk calculation, so it rises when markets become wild. It isn't a fixed percentage.
- **Variation margin:** the daily gain or loss, paid in cash.
- **Maintenance margin:** the minimum balance. If you fall below it, you get a **margin call** and must bring the account back up to the *initial* level.

**Which two prices?** Today's settlement minus **yesterday's settlement**. Not today's opening price.

| | Price |
|---|---|
| Yesterday's settlement | 78.00 |
| Today's opening trade | 78.90 |
| Today's settlement | 78.50 |

One long lot receives (78.50 − 78.00) × 1,000 = **$500**. The opening price isn't used at all. It differs from yesterday's settlement because news arrives overnight. On the day you enter a trade, your own trade price replaces yesterday's settlement.

**How the settlement is set.** For the most active WTI contract, it is the **volume-weighted average price (VWAP)** of trades between 2:28 and 2:30 pm New York time. "Volume-weighted" means that large trades count more. The other months are worked out mainly from spread trades in the same two minutes. ([CME procedure](https://cmegroupclientsite.atlassian.net/wiki/spaces/EPICSANDBOX/pages/457218849/NYMEX+Crude+Oil))

---

## 17. EFP: exchange of futures for physical

In an **EFP**, two companies agree a physical deal and pass futures between them at the same time. It is negotiated privately, then the futures part is reported to the exchange and cleared.

**Example.** A producer will sell crude and is **short** futures from $79. A refiner will buy crude and is **long** futures from $76. They agree a cargo at $80.50 and an EFP futures price of $80:

| | Producer | Refiner |
|---|---|---|
| Futures before | Sold at 79 | Bought at 76 |
| EFP at 80 | Buys back, −$1 | Sells, +$4 |
| Physical | Receives 80.50 | Pays 80.50 |
| **Final price** | **79.50** | **76.50** |

Each gets the price it had locked in, plus the 50-cent premium. Remember the rule: *the seller of the oil buys the futures, and the buyer of the oil sells them.*

**Why bother?** Both hedges close at one agreed price, at the moment the physical price is set. Neither side has to trade a large order in the open market and risk moving the price.

---

# Risk and control

## 18. VaR, stress test and backtest

| | Question it answers | Uses |
|---|---|---|
| **VaR** | How much could I lose on a bad but ordinary day? | A probability, such as 95% |
| **Expected shortfall** | When it is worse than that, how bad is it on average? | The worst days only |
| **Stress test** | What would I lose if *this* happened? | One extreme scenario on **today's** portfolio |
| **Backtest** | Was my VaR model right? | Past VaR numbers against actual P&L |

"One-day 95% VaR of $1 million" means: on about 5 days in 100, expect to lose more than $1 million. It isn't the maximum loss.

**Keep these two apart.** Taking April 2020, when WTI went to −$37.63, and applying it to today's positions is a **stress test**. Counting how many days the loss was larger than VaR is a **backtest**. With a 95% VaR over 250 days you expect about 12 or 13 breaches. Many more means
that the model is too optimistic.

---

## 19. Credit exposure and netting

- **Current exposure:** what you would lose if the other side failed **today**. It is the value of the deal if positive, less any collateral you hold.
- **Potential future exposure (PFE):** how large that could **become** before the deal ends, at a chosen confidence such as 95%.

Both are about the other side failing. The difference is *now* or *later*. A new swap worth zero has no current exposure, but it does have PFE, because prices will move.

**Why only when the value is positive?** If the deal is worth +$5 million to you, they owe you, and you could lose it. If it is worth −$5 million, you owe them. Their failure doesn't cancel your debt.

**Netting** lets you add up all deals with the same company:

| Deals | Without netting | With netting |
|---|---|---|
| +$5m and −$3m | $5m | **$2m** |

**On the desk, 8 March:** two swaps with Union Bank, T011 at −$69,418 and T012 at +$31,067. Without netting, the exposure is $31,067. With netting, the sum is −$38,351, so the desk owes the bank and its exposure is **zero**.

**Trap:** netting works only between the *same two legal entities* and only if a signed agreement holds up in court. It isn't automatic.

**Futures** have very little credit risk, because the clearing house is the counterparty to both sides and collects losses every day, so nothing large builds up.

---

## 20. Market and liquidity risk

- **Market risk:** prices move against you.
- **Market liquidity risk:** you can't get out without moving the price yourself.
- **Funding liquidity risk:** you run out of cash, usually because of margin calls, even though the overall position is fine.

The third one is often forgotten. In 2022 margin calls put heavy pressure on energy companies in Europe, especially those hedging gas and power. More: [Lesson 1b, section 8](01b_trading_in_practice.md).

---

## 21. Trading limits

Two kinds share the name:

- **Exchange position limits**, set by the exchange or regulator.
- **Internal limits**, set by the company's own risk committee. Interviewers usually mean these.

| Internal limit | Example |
|---|---|
| Position | No more than 200,000 barrels net |
| VaR | One-day 95% VaR below $500,000 |
| Stop-loss | Reduce or close after a loss of $1 million |
| Tenor | Nothing beyond 24 months |
| Credit | No more than $2 million exposure to one company |

**What middle office does:** compares positions with limits every day, reports a **breach** at once, and escalates it. The trader must reduce the position or get a written temporary approval. Middle office reports breaches, it doesn't approve its own exceptions.

---

## 22. Mark to market and mark to model

- **Mark to market:** value at a price you can observe, such as a settlement or broker quote.
- **Mark to model:** no reliable price exists, so you *calculate* one from other inputs.

You need a model for months far ahead, unusual grades or places, and complex options. It brings **model risk**: the assumptions may be wrong. So companies have models checked independently and may hold back part of the profit as a **valuation reserve**.

In BarrelIQ, May WTI is marked to market. June Brent is partly model, because it is derived from WTI.

---

## 23. Realised and unrealised P&L

- **Unrealised:** the trade **has been done** and the position is still **open**. Its value changes daily with mark to market.
- **Realised:** the position is closed or settled. The result is final.

**Trap:** unrealised doesn't mean that the trade hasn't happened yet. A trade that hasn't been made has no P&L at all.

---

## 24. The trade lifecycle

1. **Capture:** the trader enters the deal.
2. **Validation and confirmation:** the terms are checked, then agreed in writing with the other side. This is often done by the back office or a confirmations desk. Some firms, and BarrelIQ, put it in the middle office. What matters is that the trader doesn't do it.
3. **Valuation and risk:** middle office marks the deal every day **until it settles**. This step is easily forgotten, because it runs beside all the others.
4. **Scheduling:** operations arranges the pipeline, ship or truck.
5. **Delivery and actualization:** the real quantity is recorded.
6. **Invoicing:** based on the *actual* quantity.
7. **Settlement:** cash is paid or received.

---

# Shipping

## 25. Demurrage and charters

**Demurrage** is money paid to the **shipowner** when loading or unloading takes longer than the agreed **laytime**. It isn't a port fee.

- The company that hired the ship, the **charterer**, pays the owner.
- It then tries to claim the money back from whoever caused the delay, under the sales contract.

**A word trap:** the *charter party* is the **contract** for the ship, not a person. The company that pays is the *charterer*.

| | Voyage charter | Time charter |
|---|---|---|
| You hire the ship for | One trip | A period, such as six months |
| You pay | Freight for the trip | A daily hire rate |
| Fuel and port costs | Usually the owner | Usually the charterer |
| A delay costs you | Demurrage | More days of hire, so normally no demurrage |

A company that has a ship on time charter can still *receive* demurrage if it lets the ship to somebody else for a voyage.

---

## 26. FOB and CIF

| | FOB, *Free On Board* | CIF, *Cost, Insurance and Freight* |
|---|---|---|
| Who hires the ship and pays freight | **Buyer** | **Seller** |
| Who pays for insurance | Buyer, if it wants it | Seller |
| Risk passes to the buyer | Once loaded | **Also once loaded** |

**The trap is the last row.** Under CIF the seller pays for the voyage, but if the cargo is lost at sea, it is the buyer's loss, and the buyer claims on the insurance.

A way to remember FOB: the seller's job ends when the oil is *on board*. Everything after that belongs to the buyer. More, with a worked margin: [Lesson 1b, section 5](01b_trading_in_practice.md).

---

# Second half of the quiz

## 27. Theta: what waiting costs

**Theta** is how much an option's value changes as one day passes, if nothing else moves. For someone who *owns* the option it is normally negative.

An option's price has two parts: what it would pay if used now, and the hope that things get better before it ends. Less time means less hope. A $75 call with crude at exactly $75 and 35% volatility (Black-76, interest ignored):

| Days left | Value | Lost over the next day |
|---|---|---|
| 90 | $5.19 | 3 cents |
| 30 | $3.00 | 5 cents |
| 7 | $1.45 | 11 cents |

The loss speeds up near the end. This is true for options **at the money**, where the strike is close to today's price. An option far out of the money has lost most of its value earlier, so little is left to lose at the end.

**For a hedger:** theta is the daily cost of the insurance. A producer who buys a put and sees no price fall loses the premium, just as you "lose" the cost of fire insurance in a year with no fire. That isn't a failed hedge.

**Gamma and theta come together.** The owner gains from large moves (gamma) and pays for waiting (theta). The seller has the opposite: a small daily income and the risk of a large loss.

---

## 28. Vega and volatility crush

**Vega** is how much the option's value changes when implied volatility moves by **one percentage point**, such as from 35% to 36%. It is positive for anyone who owns options, calls or puts.

| $75 option at the money | Vega |
|---|---|
| 3 months left | about 15 cents |
| 1 year left | about 29 cents |

Longer options have more vega, because there is more time for the higher volatility to act.

**Say "percentage point", not "1%".** One percent *of* 35% would be only 0.35 points.

**Volatility crush** is a sudden fall in implied volatility, usually when a scare ends. If volatility drops from 35% to 25%, our 90-day option falls from $5.19 to $3.71 although crude hasn't moved. This is the danger of buying protection in the middle of a panic: you can be right about the direction and still lose.

---

## 29. Put-call parity

For a call and a put with the same strike and expiry:

> on something you buy today: C − P = S − K × e^(−rT)
>
> on a **future**: C − P = (F − K) × e^(−rT)

C and P are the call and put prices, S the spot price, F the futures price, K the strike, r the interest rate, T the time in years. e^(−rT) is a discount factor.

**Why it holds.** Buy the call and sell the put. If crude ends above K, you use the call and buy at K. If it ends below, the put is used against you and you also buy at K. Either way you buy at K, exactly like a forward agreed at K. Two things with the same result must cost the same. Otherwise you could buy the cheap one, sell the dear one and
keep the difference. That is an **arbitrage**.

**Check with numbers.** Future at $75, strike $70, three months, 35% volatility, interest ignored: the call is $7.94 and the put $2.94. The difference is $5.00, and 75 − 70 = 5.

**Why use F and not S for crude?** Entering a future costs nothing up front, so there is no purchase price to finance. That moves the discounting to the whole difference.

**Exceptions**

- It is exact only for **European** options, which can be used only on the last day. The main WTI options on NYMEX are **American**: they can be used any day. For those, parity becomes a range and not an exact equation.
- This is also why a put and a call at the same strike share one implied volatility (section 1).

---

## 30. Contango storage arbitrage

**Contango** means that oil for delivery now costs less than oil for delivery later. The trade: buy oil now, store it, and sell a later future today. The selling price is locked.

> it pays when: later price − price now > storage + interest + insurance + losses

**Two traps in the wording**

- *"Supply now is high"* is right. But compare it with **demand now**. Contango usually comes from too much oil today, not from a shortage later.
- *Locked, not hoped for.* You sell the future on the same day that you buy the oil. Buying oil and waiting for a higher price is speculation, not arbitrage.

On 8 March 2024 this trade made no sense: April WTI was 78.01 and June 77.03. You would have paid for a tank in order to sell at a lower price. Worked example with every cost: [Lesson 1b, section 3](01b_trading_in_practice.md).

---

## 31. ISDA: the contract behind the swaps

**ISDA** is the International Swaps and Derivatives Association, a trade body. It publishes a standard contract, so that two companies don't have to negotiate the legal terms again for every swap.

| Document | How often | What it contains |
|---|---|---|
| **Master Agreement** | Signed once | General rules: what counts as a default, how deals are ended, netting |
| **Schedule** | Signed once | Changes that these two companies agreed to the standard text |
| **Credit Support Annex (CSA)** | Once, if wanted | Collateral: who must pay it, above what amount, in what form |
| **Confirmation** | **For every trade** | Quantity, price, dates and index |

So the size and price of a trade are **not** in the ISDA. They are in the confirmation.

**Why it matters: close-out netting.** If one side fails, all the trades under the agreement are ended together and become **one** net amount. Without this, the manager of the failed company could demand payment on the trades it was winning and refuse to pay on the others. This is the legal basis for the netting in section 19.

**On the desk:** T011 and T012 are both swaps with Union Bank. One master agreement would cover both, with two confirmations. T011 is still unconfirmed in the system, so its paperwork is incomplete.

**In an interview:** "ISDA gives the master terms, the confirmation gives the trade, and the CSA gives the collateral."

---

## 32. Nominations

A **nomination** is the formal notice that says what you will move: how much, which grade, on which dates, from where and to where. You send it to the pipeline, terminal or other company.

- **Pipelines** work in monthly cycles with fixed deadlines. Miss one and your barrels may get no space.
- **Ships:** the buyer or seller names a vessel, and the other side accepts or rejects it, for example because the ship is too long for the berth or fails an inspection.
- **Shore tanks:** the terminal or receiver names the tanks that will load or receive the cargo. Those tanks are measured before and after.

**Nomination and scheduling aren't the same.** Scheduling is the whole plan. A nomination is one formal message within it.

In an ETRM system, a nomination is attached to a trade, and one trade can have several. In BarrelIQ the status `SCHEDULED` marks this step.

---

## 33. Loaded and delivered quantity

A **bill of lading (B/L)** is the document issued when the cargo is loaded. It states the quantity, acts as a receipt and gives its holder the right to the cargo. The **outturn** is the quantity measured at discharge. The two almost never match exactly.

**Why they differ**

| Reason | Explanation |
|---|---|
| Measurement | Ship and shore are measured separately, each with its own errors |
| Temperature | Oil expands when warm, so volumes are converted to a standard temperature |
| Evaporation | Light products such as gasoline lose more |
| Water and sediment | Counted in the gross volume, but not in the net |
| Oil left in the ship | Stuck to walls or below the reach of the pumps |

**Words to know**

- **Ullage:** the empty space between the liquid and the top of the tank. Surveyors often measure this, and a table converts it to volume. If the ship isn't level, the reading needs a correction. **Trim** is the tilt from front to back and **list** is the tilt to one side.
- **OBQ (on board quantity):** what is already in the ship's tanks **before loading**.
- **ROB (remaining on board):** what is still there **after discharge**.
- **VEF (vessel experience factor):** how this ship's figures have compared with shore figures on earlier voyages. If the ship usually reads 0.2% high, you allow for that before you suspect a loss.
- **Deadweight:** the total weight a ship can carry, including fuel and stores. It is a size, not a way to measure the oil left behind.

**Why it matters.** The contract says which figure is invoiced. If it is the B/L and less arrives, the buyer has paid for oil that didn't come, and may claim.

**How much loss is normal?** Contracts differ. About 0.5% is an old rule of thumb for crude, but courts don't accept it automatically. A study quoted by an insurers' guide found calculation errors of about ±0.21% in volume alone ([UK P&I Club](https://ukpandi.com/fileadmin/uploads/ukpandi/Documents/uk-p-i-club/carefully-to-carry/2023/UKPI_Carefully_to_Carry_2023_18.pdf)). So a very
small difference may be only measurement noise.

For a 500,000-barrel cargo, 0.5% is 2,500 barrels, or $200,000 at $80.

**In the ETRM system** this is **actualization**: the trade says one quantity, the outturn or B/L gives the real one, and the invoice follows the contract.

---

## 34. Letter of credit

A **letter of credit (LC)** is a promise by the **buyer's bank** to pay the seller, if the seller presents the right documents on time. Typical documents are the B/L, the invoice, and certificates of quality and quantity.

1. Buyer and seller agree the cargo.
2. The buyer asks its bank to issue the LC.
3. The seller loads the cargo and collects the documents.
4. The seller presents them, and the bank pays.
5. The bank gives the documents to the buyer, who uses them to collect the oil and repays the bank.

**Why use it?** One cargo can be worth $40 million or more. The seller may not know the buyer well. The LC replaces the buyer's credit risk with the **bank's**.

**Traps**

- The bank checks **documents, not oil**. A spelling mistake can delay payment, although the cargo is perfect.
- It isn't free. The bank charges a fee and uses up part of the buyer's credit line.
- The seller still depends on the issuing bank. For a weak bank, a second bank can add its own promise. That is a **confirmed LC**.

---

## 35. Three ship documents that sound alike

| Document | Who gives it | What it says |
|---|---|---|
| **Notice of readiness (NOR)** | The ship's master | "We have arrived and are ready." It normally starts the laytime clock, often after a few hours' grace |
| **Letter of protest (LOP)** | Whoever disagrees, often the master or the terminal | "We record a problem", such as a quantity difference or slow pumping. It keeps the evidence for a later claim |
| **Letter of indemnity (LOI)** | The receiver or charterer, **to the shipowner** | "Deliver without the original B/L, and we will cover you if that goes wrong" |

**Why the LOI is so common in oil.** The original B/L travels through several banks and traders, and the ship is often faster. Without the B/L, the master doesn't know who really owns the cargo. A ship can't wait for weeks, so it unloads against an LOI.

**The risk is the shipowner's.** If the oil goes to the wrong company, the true owner can sue, and the owner's normal liability insurance generally doesn't cover it. The LOI is only as good as the company that signed it, so owners like a bank to sign as well. Receivers often resist, because it costs money. ([UK P&I Club](https://ukpandi.com/news-and-resources/briefings/2020/letters-of-indemnity))

**Don't mix up LC and LOI.** An LC is a bank's promise *to pay the seller*. An LOI is a promise *to protect the shipowner*.

---

## 36. Notional and mark-to-market value

- **Notional:** the size of the deal, quantity × price. It hardly tells you what you can lose.
- **Mark-to-market value:** what the deal is worth today.

**Example.** You pay a fixed $75 on a 100,000-barrel swap. The notional is **$7.5 million**. If the forward price rises to $78, the value is 100,000 × 3 = **$300,000**, before discounting.

If the bank failed today, you would lose about $300,000, not $7.5 million, because the $75 itself is never exchanged: only the difference is paid. For a *physical* cargo that has been delivered and not paid for, the full amount is at risk.

**"So it is settled in cash?"** It depends. A future pays its change every day. A normal swap shows the value in the books and pays only on its payment dates, unless a CSA requires collateral.

**Trap:** $300,000 is today's credit exposure, not the most you could lose. Prices may rise further. That is PFE (section 19).

---

## 37. Booking errors and the controls that catch them

A **trade capture error** is a deal entered wrongly: quantity, price, buy instead of sell, month or counterparty. It may be a mistake or deliberate. The position, P&L, limits and hedge are then all wrong.

| Control | What it catches |
|---|---|
| System checks at entry | Impossible values, such as an expired contract |
| Confirmation matching with the other side | Terms that differ |
| Reconciling with the broker or clearing statement | Missing or extra futures trades |
| Daily check by middle office | Prices far from the market, odd sizes |
| P&L explain | A strange profit on new or amended trades |
| **Segregation of duties** | One person entering *and* approving |
| Audit trail | Who changed what, and when |

**On the desk:** T013 was entered as 4.2 million gallons instead of 0.42 million, ten times too large, and cancelled 20 minutes later. BarrelIQ also refuses a confirmation by the person who entered the trade, and never deletes the old version.

---

## 38. P&L explain

**P&L explain** answers: *why did our result change since yesterday?* It isn't the profit after positions are closed. That is **realised P&L**.

> yesterday's value + new trades + amendments + price moves + basis + time + rates + unexplained = today's value

For options, add volatility (vega) and gamma. For deals in other currencies, add exchange rates.

**Real numbers from the desk, 8 March 2024:** the result was −$21,945. Futures price moves gave −$24,352, the larger T012 swap +$1,882, location prices +$519, and time +$5. A large **unexplained** amount is a red flag for a booking or price error.

**Memory hook:** *realised* says **is it final?** *Explain* says **why did it move?** Full lesson: [Lesson 3, sections 11 to 14](03_exposure_hedging_pnl.md).

---

## 39. Forwards and futures

| | Forward | Future |
|---|---|---|
| Agreed | Privately (OTC) | On an exchange |
| Terms | Any quantity, grade and place | Standard |
| Counterparty | The other company | Clearing house |
| Cash before delivery | Normally none | Every day, through margin |
| Usual end | Physical delivery | Mostly closed before expiry |

**A trap in a common answer: "forwards are not marked to market daily".** They **are** valued every day. Any trading company marks its forwards each evening for P&L and risk, and this is exactly what an ETRM system does with T001. What doesn't happen is the daily **cash payment**. Say: *"Both are valued daily, but only the future is settled daily in cash."*

---

## 40. Dated Brent

"Brent" is used for several different prices. **Dated Brent** is the price of a real, physical cargo of North Sea-type crude with fixed loading dates. **Brent futures** on ICE are paper contracts for a delivery month.

- **Who publishes it:** Platts, a price reporting agency.
- **Which cargoes:** those loading from 10 days up to a month ahead.
- **When:** the value at 16:30 London time. Companies publicly show bids, offers and trades in the period before it. This process is called **Market on Close**.
- **Which crudes:** Brent, Forties, Oseberg, Ekofisk, Troll and, since 2023, WTI Midland from the US. Production from the old Brent field became too small to carry a world benchmark alone.
- **Which one sets the price:** the **most competitive** grade, meaning the cheapest after adjustments such as quality and freight.

([Platts explanation](https://www.spglobal.com/energy/en/pricing-benchmarks/assessments/crude-oil/dated-brent-price-explained))

**Why it matters:** a large part of the world's physical crude is priced as "Dated Brent plus or minus a differential". A cargo priced on Dated and hedged with Brent futures still has basis risk between the two. Traders cover it with swaps called **CFDs** (contracts for difference) and **DFLs** (Dated to frontline).

**In BarrelIQ,** T003 is priced on the front-month Brent *future*, which keeps the example simple. A real cargo of this type might well use Dated Brent.

---

## 41. CVA: the price of a weak counterparty

Imagine two identical swaps, each worth $1 million to you. One is with a very safe bank, the other with a company in trouble. You would prefer the first. **Credit valuation adjustment (CVA)** is how much less the second one is worth.

> CVA ≈ expected exposure × probability of default × loss given default

- **Expected exposure:** how much they are likely to owe you, on average, over the life of the deal.
- **Probability of default:** the chance that they fail in that time.
- **Loss given default:** the share you don't get back.

**Example.** Average exposure $2 million, 3% chance of default, 60% lost if it happens:

> 2,000,000 × 0.03 × 0.60 = **$36,000**

A swap worth $1,000,000 without this risk is then worth $964,000. In practice the calculation is done for each future period, discounted, and added up.

**How it differs from PFE.** PFE is a *bad case*, used to set limits. CVA is an *average cost*, used in the value.

**XVA** is the family name for such adjustments. DVA is the same idea for your own default, and FVA is the cost of funding. For most ETRM roles, CVA in one sentence is enough: *"the discount for the risk that my counterparty doesn't pay."*

---

## 42. Calculating expected shortfall

**Expected shortfall (ES)** is the average of the losses beyond VaR.

**With past data (historical simulation):** take today's portfolio, apply the price moves of the last 500 days, and sort the 500 results. At 95%, the worst 5% are 25 days. ES is the average of those 25 losses. VaR is about where that group begins.

**Small example.** 100 days, and the five worst losses are $1.1m, $1.3m, $1.6m, $2.0m and $4.0m.

- 95% VaR is about **$1.1 million**.
- 95% ES = (1.1 + 1.3 + 1.6 + 2.0 + 4.0) ÷ 5 = **$2.0 million**.

If the worst loss had been $10m instead of $4m, VaR would stay the same and ES would rise to $3.2m. That is why ES is useful: it notices how bad the bad days are. Bank rules for market risk have moved from VaR to ES (at 97.5%) for this reason.

**Trap:** ES rests on very few days, so it is less stable than VaR. One new extreme day can change it a lot.

**Still open for the next quiz:** the difference between a *cash flow hedge* and a *fair value hedge*.

---

## 43. Glossary

| Term | Meaning |
|---|---|
| American option | Can be used on any day up to expiry |
| Arbitrage | A profit without risk, from two prices that don't fit together |
| Asian option | An option on an average price |
| Bill of lading (B/L) | Receipt and title document issued when a cargo is loaded |
| Black-76 | A common formula for options on futures |
| Charter party | The contract for hiring a ship |
| Close-out netting | Ending all deals after a default and paying one net amount |
| Confirmation | The document with the terms of one trade |
| Convenience yield | The benefit of having oil available now |
| Cross-hedge | Hedging one product with a future on another |
| CSA | The ISDA annex on collateral |
| CVA | The value lost because a counterparty may default |
| Dated Brent | Price of physical North Sea-type cargoes with fixed loading dates |
| Delta neutral | Small price moves have no net effect |
| Delta | Change in option price per $1 move in the future |
| Dollar offset | Change in hedge divided by change in the hedged item |
| EFP | A physical deal and a futures transfer agreed together |
| European option | Can be used only on the last day |
| Expected shortfall | Average loss beyond VaR |
| Gamma | Change in delta per $1 move |
| Implied volatility | The volatility that explains an option's market price |
| ISDA Master Agreement | Standard contract for swaps between two companies |
| Laytime | Time allowed for loading and unloading |
| Letter of credit | A bank's promise to pay a seller against documents |
| Letter of indemnity | A promise to protect the shipowner, often for delivery without the B/L |
| Letter of protest | A written record of a dispute |
| Leverage effect | Falling share prices raise a company's relative debt and risk |
| Loss given default | The share of a debt that isn't recovered |
| Maintenance margin | The minimum margin balance |
| Netting | Adding up all deals with one company before measuring exposure |
| Nomination | Formal notice of what will be moved |
| Notice of readiness | The master's notice that the ship is ready |
| Notional | Quantity times price |
| OBQ / ROB | Oil in the ship before loading / left after discharge |
| OTC | Agreed directly between companies, not on an exchange |
| Out of the money | Would pay nothing at today's price |
| Outturn | Quantity measured at discharge |
| PFE | How large credit exposure could become |
| Put-call parity | The fixed link between call, put and futures prices |
| Risk reversal | Call volatility minus put volatility, a measure of skew |
| Roll yield | Gain or cost from moving a futures position to a later month |
| Skew | Implied volatility that differs by strike |
| Theta | Value an option loses as time passes |
| Ullage | Empty space above the liquid in a tank |
| Valuation reserve | Profit held back because a value is uncertain |
| VEF | How a ship's figures usually compare with shore figures |
| Vega | Change in option price per percentage point of volatility |
| Volatility crush | A sudden fall in implied volatility |
| Volatility surface | Implied volatility for all strikes and expiries |
| VWAP | Average price where larger trades count more |

Next: [Lesson 4, VaR, stress tests, limits, credit and the refinery hedge](04_risk_limits_and_credit.md).
