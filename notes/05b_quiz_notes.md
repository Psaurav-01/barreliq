# Lesson 5b. Settlement: notes from the quiz

This note covers the short quiz of 31 December 2026 on [Lesson 5](05_delivery_invoicing_settlement.md), and the practice after it (sections 5 to 8). The trades and the contract terms are invented; the prices are real.

## 1. How can a hedged cargo still lose $1.08 million?

**A hedge fixes the price level. It does not promise a profit, and it does not cover every difference.**

T003 is our purchase of a Brent cargo. The hedge was futures sold while the cargo was being priced. Brent fell, the oil lost $2,558,768 and the futures gained $1,476,000. What was left, $1,082,768, came from four things the futures did not cover:

| What was left open | Loss | Share |
|---|---|---|
| **The step between months.** Bought against June Brent, sold against July. On 30 April June was 87.86 and July 86.33 | $765,000 | 71% |
| **Oil lost at sea.** Paid for 510,960 barrels, received 508,400 | $217,549 | 20% |
| **Location premium.** Paid Brent + 1.20, sold at Brent + 1.10 in the US Gulf | $51,096 | 5% |
| **Barrels above the hedge.** 510,960 barrels against futures for 500,000 | $49,123 | 5% |

(The shares are rounded, so they add up to 101.)

**The month step is the big one, not the location.** Its name is **calendar spread risk**: the risk that the price difference between two delivery months costs you money. Here the later month was cheaper, which is called **backwardation**. The desk had to buy back June futures and sell July futures at a price $1.53 lower, because the ship arrived after June had stopped trading.

Location basis, the difference between the price where the oil is sold and the price the future refers to, is a real risk on many cargoes. On this one it cost only 10 cents a barrel.

**Two answers that sound right but don't explain this loss:**

- *"The price is an average that isn't known yet."* True in March, but the average was complete on 19 April. The desk also sold futures on the same five days, 100 lots each day, so the hedge followed the average. Timing would matter if the hedge had been done on other days than the pricing days.
- *"The hedge failed."* It gained $1.48 million. Without it the loss would have been more than twice as large.

**In one breath:** "The hedge covered the price level. We still lost the step from June to July, the normal loss at sea, a little premium and a few unhedged barrels. The month step was about 70% of it."

## 2. The outturn is lower than the bill of lading. Who pays?

The bill of lading is the quantity loaded. The outturn is the quantity measured at unloading. **The contract decides who carries the difference**, so start your answer with that sentence.

| Contract says | Normal loss | Loss above the allowance |
|---|---|---|
| Pay on outturn | seller | seller |
| Pay on bill of lading, with an allowance (T003, 0.5%) | buyer | seller, because the buyer pays for fewer barrels |
| Pay on bill of lading, no allowance (common when risk passes at loading, as in FOB and CIF sales) | buyer | buyer, who then claims from the shipowner or the cargo insurer |

**FOB** (free on board) means the buyer arranges the ship. **CIF** (cost, insurance and freight) means the seller pays for the ship and the insurance. In both, the risk usually passes to the buyer when the oil is loaded.

So "I carry the loss up to 0.5%, and above that the supplier pays" is exactly right for T003. The trap is to say it as a general rule. On many cargoes the claim goes to the shipowner or the insurer.

For T003: allowed loss 2,560 barrels, real loss 3,600, so the seller bills 1,040 barrels less.

**And the hedge?** It is sized on a planned quantity. Any difference is either not hedged or hedged too much, and somebody has to adjust the futures after the measurement.

## 3. How is the cash on a swap different from the cash on a future?

| | Future | Swap |
|---|---|---|
| Cash | every day | once, after the averaging month |
| Amount | the day's change in price x quantity | (average - fixed) x quantity |
| Deposit | initial margin | usually none, or collateral under a CSA |
| Who can fail to pay | the clearing house stands in between | the other company |
| P&L | every day | every day too |

Three words about the margin account:

- **Initial margin** is the deposit you pay to open a position.
- **Maintenance margin** is the lowest level the account may fall to.
- **Variation margin** is the daily gain or loss. If losses push the account below the maintenance level, you must top it up. That request is a **margin call**.

**The trap is the last row.** No cash for a month does not mean no result for a month. A swap is valued every evening like everything else. While it is winning, the other side owes us money it has not paid yet, and that is credit risk.

From the desk: T002, a future, paid out $425,000 in daily pieces. T011, a swap, paid $187,807 in one amount on 7 June.

## 4. Why compare the final result with the bank balance?

**Because it proves that the P&L is real money.** The daily P&L is calculated from prices and trade records. The bank balance comes from outside. When every deal is closed, nothing is left to estimate, so both must show the same number: -$1,072,717.

If they differ, one of these happened:

- a trade was booked with the wrong price, quantity or side
- a payment or an invoice is missing, or was counted twice
- a value in the system was never real. A trader who hides losses can enter false trades, but can't make the bank show the money

Three checks that are easy to mix up:

| Check | Question | Looks |
|---|---|---|
| VaR | How much could we lose tomorrow? | forward |
| P&L explain | Which causes made today's result, and is anything unexplained? | at one day |
| Cash reconciliation | Did the money really arrive? | back |

VaR has nothing to do with the bank balance. It is about losses that have not happened.

P&L explain splits the result into price moves, new trades, location, time and rates. A part nobody can explain is a warning: a wrong booking, a wrong price, a missing cause in the model, or in rare cases manipulation. So look for the error first. Cash reconciliation catches what the explain can miss: if a false trade is in the system, the explain will explain it perfectly.

## 5. VaR goes above its limit. What happens next?

**Closing positions is not the first step.** A limit is a signal to stop and look.

1. **Check that the breach is real.** A wrong price, a deal entered twice or a missing hedge can all create a false breach.
2. **Tell the people named in the limit policy** the same day: the risk manager and the head of the desk. The trader does not decide alone.
3. **Find the cause.** Did the positions change, or did markets become more volatile?
4. **Agree on an action.** Reduce the position, add a hedge, or get a temporary higher limit approved in writing with an end date.
5. **Record it**, and check the next day that VaR is back inside.

This desk shows why closing something at random is dangerous. On 28 March 2024 the 50-lot diesel future T008 was closed. VaR rose from $293,140 to $424,130, above the $300,000 limit. T008 was a purchase that balanced diesel the desk had already sold.
Without it, the sale was left open. Closing a deal can raise the risk, if that deal was the hedge.

## 6. The customer says the invoice uses the wrong pricing window

**Start with the sale contract, not the ISDA.** The ISDA agreement covers swaps and other derivatives. A physical cargo is governed by its own sale contract, often with a large oil company's published general terms attached.

The **pricing window** is the set of days whose prices are averaged. It is often fixed by an event, for example the five trading days around the bill of lading date. So:

1. Read the pricing clause: which published price, which days, and what happens on a holiday.
2. Check the event date on the document itself, usually the bill of lading.
3. Calculate the price again from the published prices, and compare day by day with the customer's figures.
4. If we are wrong, replace the invoice and keep the old one on record. If they are wrong, send the workings.
5. Many contracts ask the customer to pay the part nobody disputes on the due date, while the rest is settled. Check that ours does.

In this project the supplier made this kind of mistake: invoice NST-88 left out the last pricing day, so it charged 89.8300 instead of 89.5620.

## 7. Netting or a letter of credit?

| | Netting | Letter of credit |
|---|---|---|
| What it does | Sets what they owe us against what we owe them, so only the difference is at risk | The buyer's bank promises to pay us when we present the right documents, such as the bill of lading and the invoice |
| When it helps | We buy from and sell to the same company, under a signed agreement | We only sell to them, and their credit is weak, unknown or already at its limit |
| When it does not help | They owe us and we owe them nothing. There is nothing to set off | The documents contain mistakes. The bank can refuse to pay |

Both are arranged **before** delivery. If a buyer is already about to default, it is too late to ask for a letter of credit, and the right answer is not to deliver.

## 8. The cargo is short. The steps after the measurement

Section 2 says who pays. This is what operations does:

1. Compare like with like: ship's figures, shore tank figures, and the independent surveyor's report, all at the same standard temperature. Oil expands when it is warm, so a volume without a temperature means little.
2. Give the ship a **letter of protest** at the port. It is a written record that we do not accept the figures. It proves nothing alone, but a claim without one is weak.
3. Read the contract: is there an allowance, and who is responsible above it?
4. Send the claim before the **time bar**, the last date on which a claim is accepted. After that date even a correct claim is lost.
5. Follow it until the money arrives, and book it as a separate receipt.

---

Previous: [Lesson 5, delivery, invoices, payment and the dashboard](05_delivery_invoicing_settlement.md)
