# Lesson 4b. Risk, credit and the refinery hedge: notes from the quiz

This note covers the quiz of 31 December 2026 on [Lesson 4](04_risk_limits_and_credit.md). Each section starts with the question. The trades and the credit limit are invented; the prices are real.

**Contents**

1. Why a $40 million cargo has zero VaR · 2. Unpriced and unrealised · 3. A half-priced cargo · 4. Hedging it ·
5. One terrible day: VaR and expected shortfall · 6. 90 breaches instead of 35 · 7. Credit risk before and after delivery ·
8. Making a risky customer safe · 9. How large must the letter of credit be? · 10. Why hedging only crude backfires ·
11. The 3-2-1 hedge in contracts · 12. Why it removes only 68%

---

## 1. Why does T003, a cargo worth about $40 million, have zero VaR on 8 March?

**Because its price isn't set yet.** The desk will pay the average Brent price from 15 to 19 April, plus $1.20 a barrel.

If Brent rises $2 tomorrow, the cargo is worth $1 million more (500,000 × $2), and the desk will also pay $1 million more. The result is zero. A fall cancels in the same way.

**It isn't free of risk:**

- VaR looks one day ahead. This risk starts in five weeks. After 19 April, with no hedge, the desk's VaR would be about $2.77 million.
- The oil is valued at Brent plus $1.10 on the US Gulf. That premium is a fixed assumption, so VaR never sees it move. A $1 fall would cost about $492,000.

---

## 2. Unpriced and unrealised aren't the same

| Word | About | Meaning | Price risk |
|---|---|---|---|
| **Unpriced** | The cost | The price in the contract isn't fixed yet | Almost none |
| **Unrealised** | The profit | The gain or loss isn't final yet | Can be large |

T001 has a fixed price and is still open, so its profit is unrealised. Alone it has a VaR of $517,143. T003 is unpriced and has a VaR of zero.

---

## 3. On the evening of 16 April, two of five days are priced. Brent falls $3 the next day. What does the unhedged cargo lose?

Each pricing day fixes one fifth of the cargo, 100,000 barrels. After two days, 200,000 barrels have a fixed cost.

> 200,000 × $3 = **$600,000 loss**

The other 300,000 barrels lose nothing, because the desk will pay less for them too.

---

## 4. How should the desk have hedged it?

The desk is **long** the 200,000 priced barrels: it loses if Brent falls. So it **sells** futures.

> 200,000 ÷ 1,000 barrels per contract = **sell 200 contracts**

The $3 fall then brings +$600,000 on the futures and −$600,000 on the cargo.

**Timing.** Sell 100 contracts on *each* pricing day, close to the price that gets fixed. Selling all 500 on 8 March would create a risk: the futures would lose if Brent rose, and the unpriced cargo wouldn't make it back.

**Contract month.** The desk would use June Brent, which stops trading on 30 April. The cargo arrives in May. If the oil is still unsold, the hedge must be **rolled** before then: buy back June and sell July. T008 shows what happens if you forget.

---

## 5. The worst of 500 days becomes a $2 million loss instead of $517,029. What changes?

| Measure | Before | After | Why |
|---|---|---|---|
| 99% VaR (historical) | 283,579 | **283,579** | It is the 5th worst day. The worst day is still in 1st place |
| 97.5% expected shortfall | 269,149 | **about 392,700** | It is the average of the 12 worst days |

The extra loss is 2,000,000 − 517,029 = 1,482,971. Divided by 12, that adds about $123,600.

**The exception.** This is true for *historical simulation*. A VaR based on a bell curve does change, because it uses the standard deviation of all 500 days, and one extreme day raises it.

**One sentence:** historical VaR is a *rank*, expected shortfall is an *average*.

---

## 6. We tested a 99% VaR over 3,541 days. How many breaches do we expect, and what do 90 tell us?

A **breach** is a day with a loss larger than VaR. We expect 1% of 3,541, or **about 35**.

The bell curve method had **90**. A complete answer has three parts:

1. **What:** the model fails. The Kupiec test asks whether the number can be bad luck. For 90 against 35, the chance is far below 0.1%.
2. **How:** its VaR is **too low**. Losses went past it too often.
3. **Why:** a bell curve expects very large moves to be rare. Oil has them more often. This is called **fat tails**.

Historical simulation had 45 breaches and the filtered version 36. Both pass.

**Trap:** far too *few* breaches is also a problem. VaR would then be too high, and the desk would hold back for no reason.

---

## 7. Harbor Fuels owes $5.67 million for diesel, but the deal is "worth" $122,580. What do we lose if Harbor goes bankrupt?

It depends on *when*.

**Before delivery: about $122,580.** Harbor owes nothing yet, and we still have the diesel. What we lose is the good price:

| | Per gallon |
|---|---|
| Harbor's price | $2.70 |
| Price in the market today | about $2.64 |
| Difference | **about 6 cents** |

> 2.1 million gallons × about 6 cents ≈ $122,580 (the exact number uses unrounded prices and is discounted to today)

This is the **replacement cost**. It moves with the market. If diesel fell by 60 cents from $2.70 to $2.10, it would be about $1.26 million.

**After delivery, before payment: the whole $5.67 million.** The diesel is gone. The risk lasts until Harbor pays on 20 May. Something may be recovered in the bankruptcy.

| Stage | What we could lose |
|---|---|
| Before delivery | about $122,580 today |
| Delivered, not paid | about $5,670,000 |
| Paid | nothing |

**The $122,580 isn't a netted number.** Nothing has been offset. It is one deal, valued at today's prices. **Netting** means offsetting what we owe a company against what it owes us, across *several* deals.

---

## 8. The trader still wants the deal. How do we make it safe enough?

| Tool | How it helps | Does it work for Harbor? |
|---|---|---|
| **Letter of credit** | A bank promises to pay us against the right documents | Yes. Usually the first choice |
| **Prepayment** | Harbor pays before we deliver | Yes, if Harbor has the cash |
| **Two deliveries** | The second leaves only after the first is paid | Yes. It halves the amount at risk |
| **Shorter payment terms** | Less time in which Harbor can fail | Helps, but the amount is the same |
| **Parent guarantee** | A stronger parent company promises to pay | Only if there is one |
| **Netting agreement** | Offsets debts in both directions | **No.** We owe Harbor nothing, so there is nothing to offset |

**Three details about netting**

- It is signed with the **counterparty** (Harbor), not with our own trader.
- For swaps, it is normally part of the **ISDA** master agreement. "ISDA" and "netting" are therefore one answer, not two.
- An ISDA alone doesn't reduce what Harbor owes for this cargo. Collateral would need a CSA, and that usually covers derivatives and not a physical invoice.

**Where netting does help:** Bayou Refining. We sell to Bayou *and* buy from Bayou, so netting would cut the average exposure in mid-May from $3.98 million to $1.38 million.

**A letter of credit and a bank guarantee** are similar, since a bank stands behind the customer in both. The usual difference: with a normal (documentary) letter of credit, the bank is the *expected* way of payment. A guarantee, or a **standby** letter of credit, is used only if the customer doesn't pay.

---

## 9. Harbor's limit is $5 million and the invoice $5.67 million. What is the smallest letter of credit?

> 5,670,000 − 5,000,000 = **$670,000**

The bank covers that part, and $5 million remains as Harbor's own risk.

**The practical catch.** T007 has a quantity tolerance of 5%, so up to 2,205,000 gallons may be delivered:

> 2,205,000 × $2.70 = $5,953,500, so the letter of credit would need to be **$953,500**

A careful credit analyst covers the largest quantity that the contract allows.

---

## 10. A refinery buys crude and sells fuel. Why is hedging only the crude worse than no hedge?

**The positions.** The refinery is **short crude**, because it still has to buy it. It is **long gasoline and diesel**, because it will have them to sell.

**The missing piece: crude and fuel prices usually move together.** When crude gets cheaper, fuel does too. The margin between them moves much less than either price. The refinery already has a **natural hedge**.

Suppose that all prices fall by $10 a barrel:

| | No hedge | Crude futures only |
|---|---|---|
| Crude costs less | +10 | +10 |
| Fuel sells for less | −10 | −10 |
| Loss on the crude futures it bought | | **−10** |
| **Change in margin** | **0** | **−10** |

Buying crude futures fixes only the cost side. The fuel side is now open, and the refinery has a bet on the oil price that it didn't have before.

**If prices rise $10,** the same hedge gains $10 a barrel. So it isn't always a loss. It adds *risk*, in both directions. In the 212-month test, the variance of margin surprises became almost **four times** as large.

---

## 11. For every three crude contracts bought, what do you do in products?

> **Buy 3 WTI, sell 2 RBOB (gasoline), sell 1 ULSD (diesel)**

The contracts fit together because each one is 1,000 barrels. RBOB and ULSD are quoted per gallon, and one contract is 42,000 gallons = 1,000 barrels.

**Memory hook:** the hedge is the refinery on paper. It buys crude and sells products.

---

## 12. Why did the 3-2-1 hedge remove only 68% of the variance?

1. **Location basis, the main reason.** The futures are for New York fuel and Oklahoma crude. The refinery sells on the US Gulf. The worst month was October 2017: Gulf margins had jumped after Hurricane Harvey and then fell from $33.66 to $19.27 a barrel. The hedge made only $0.95.
2. **Timing.** The futures are for later delivery months than the spot sales, and the gap between months changes.
3. **The product itself.** The spot gasoline in the data and the gasoline behind the futures contract aren't exactly the same grade.

**What doesn't belong in the answer:** inventory, storage and operating costs. They are real costs for a refinery, but this test doesn't include them, so they can't explain its 68%.

**The general rule:** explain a result only with things that are in the calculation. Add other effects separately: "in practice, inventory costs would come on top".

---

Previous: [Lesson 4, VaR, stress tests, limits, credit and the refinery hedge](04_risk_limits_and_credit.md).

Next: [Lesson 5, delivery, invoices, payment and the dashboard](05_delivery_invoicing_settlement.md)
