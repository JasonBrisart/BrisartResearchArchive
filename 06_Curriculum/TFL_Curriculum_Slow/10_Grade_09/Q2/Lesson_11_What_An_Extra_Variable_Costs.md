# Lesson 11 — What an Extra Variable Costs
**Grade 9** · The Formal System · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | What does a model lose if a free extra variable is allowed? |
| **By the end** | Students compute a classroom-model F(t), compare it with an invented coded record, then add a free extra term X and solve for the X that makes any record fit; they explain in writing why the extended model can no longer be contradicted by any record, using the term *testable claim*; they separate this cost from the closure problem of a fixed extra term. |
| **Source** | Core 1.0 Introduction; Core 2.5 Core Integration and Persistence Structure; Core 3.4 Variable Closure and Boundary Conditions; Core 6.1 Closing Statement |
| **Before** | [Lesson 10 — Absorb or Add](Lesson_10_Absorb_Or_Add.md) |
| **After** | [Lesson 12 — Principled or Convenient?](Lesson_12_Principled_Or_Convenient.md) |
| **Student material** | [Printout](Printouts/Lesson_11_Printout.md) · [Homework](Homework/Lesson_11_Homework.md) |
| **Materials** | Printout (the forecaster card, Tamsin's cycle and record, the X table, the ticket-office case); calculators |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Lesson 10 asked whether a proposed factor could be absorbed. Today asks what happens if, instead, we simply let the model have one more term that can take any value. The answer is a calculation, and it shows something students rarely expect: the extra term makes the model fit everything, and a model that fits everything can no longer be caught out by any record.

**Testable claim:** A claim that some possible record could contradict.

Setup (all numbers are classroom conventions, not manuscript values): the classroom model from Quarter 1, `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)`, on the 0–10 scale, weights at least 0 and adding to 1, fixed for the run.

Tamsin's cycle from Quarter 1: `Input(t)` = 2, `Minfo(t)` = 8, `Sim(t)` = 6, weights (0.5, 0.3, 0.2). The run gives F = 0.5·2 + 0.3·8 + 0.2·6 = 1.0 + 2.4 + 1.2 = **4.6**.

Suppose an invented coded record for that cycle says the current state was 7.0. The run says 4.6. The record contradicts this run: the claim "with these weights and codes, F = 4.6" is testable, and this record goes against it.

Now allow a free extra term X: `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t) + X`, where X may take whatever value is needed. Then F = 4.6 + X.

| Record | X needed | Does the extended model fit? |
|---|---|---|
| 7.0 | 7.0 − 4.6 = 2.4 | yes |
| 1.0 | 1.0 − 4.6 = −3.6 | yes |
| 4.6 | 0 | yes |
| 0 (lowest on the scale) | −4.6 | yes |
| 10 (highest on the scale) | 5.4 | yes |

Every possible record on the 0–10 scale fits with some X between −4.6 and 5.4. So no record could contradict the extended model. By today's definition, "F = 4.6 + X, with X free" is not a testable claim.

**Linking to the Core, carefully.** The Core does two relevant things. It closes the variable set (Core 2.1, 3.4; Lesson 9), and it describes TFL as "a constrained, falsifiable component within a broader cognitive framework" (Core 6.1). The Core does not itself say *we close the set in order to stay falsifiable*; that link is our reasoning, and students should present it as such. What the calculation shows is that a free extra term would work against the Core's own description of TFL as falsifiable.

**Two different problems, kept apart.** A free X costs testability. A *fixed* X (say X = 1 always, decided in advance) does not: the model then predicts 5.6 for Tamsin's cycle and a record could contradict it. But a fixed X is still an undeclared term, so it breaks closure (Core 3.4). Testability and closure are separate checks.

**A limit on what the record shows.** The record 7.0 contradicts *this run* (these weights, these codes). It does not contradict TFL, and it does not even rule out the classroom model with other weights: Lesson 8 showed one record can fit more than one weight set (here, for example, weights (0, 0.5, 0.5) give 0 + 4.0 + 3.0 = 7.0). What can be contradicted is a specific claim.

**The misunderstanding this lesson prevents:** "A model that fits every record is the best model." Fitting everything means the model rules nothing out.

## Opening Problem (7 minutes)

On the board (and on the printout):

> The invented Harbour Town weather board shows this forecast every day: *Tomorrow it will either rain or not rain.*
> Over a year, the forecast was never wrong. Is it a good forecast? What would a forecast need to say for a day's weather to prove it wrong?

Students write two sentences, then share.

- *"It's perfect, it's never wrong."* Ask: what did it tell a ferry passenger deciding whether to take a coat? Nothing. It is never wrong because it rules nothing out.
- *"It's useless because it doesn't say anything."* Right direction. Push: what would a useful forecast say? ("Rain tomorrow", which a dry day could contradict.)
- *"A forecast is good if it gets it right."* Ask: right *by ruling something out*, or right by allowing everything?

Close: "A forecast that no day could prove wrong tells us nothing. Today we make a model like that on purpose, by adding one free term, and see exactly how it happens."

## Mini-Lesson (11 minutes)

Script:

> Define a testable claim: a claim that some possible record could contradict. 'Rain tomorrow' is testable. 'Rain or no rain' is not.

> Now Tamsin's cycle. The classroom model with weights 0.5, 0.3, 0.2, which are classroom conventions, gives 4.6. That is a definite number. A record of 7.0 would contradict it. So 'this run gives 4.6' is testable.

> Now I add a term X, and I am allowed to choose X after I see the record. Record 7.0? X is 2.4. Fits. Record 1.0? X is minus 3.6. Fits. There is no record I cannot fit.

> The Core closes its variable set, and Core 6.1 calls TFL 'falsifiable'. The Core does not say these two are connected. Our calculation suggests why they might be: a free extra term would make the model fit anything.

### Worked example

Tamsin's cycle, record 7.0.

1. Compute the run: F = 0.5·2 + 0.3·8 + 0.2·6 = 1.0 + 2.4 + 1.2 = 4.6.
2. Compare: record 7.0 ≠ 4.6. The record contradicts this run.
3. Add free X: F = 4.6 + X. Solve 4.6 + X = 7.0: X = 2.4.
4. Conclusion: the extended model fits the record, but only because X was chosen after seeing it.

### Non-example

*The record 7.0 contradicts the run, so TFL is false.*

This looks like a correct use of testability but overreaches twice. The record contradicts a specific run built from classroom conventions (these weights, these codes). It does not reach TFL, which gives no weights at all (Core 2.5 says its compact form "is offered only as a notational summary"). And the record does not even rule out the classroom model with other weights: weights (0, 0.5, 0.5) give 7.0 exactly. A contradiction lands on the specific claim it contradicts.

## Workshop (20 minutes)

### Guided practice

Together, complete the X table on the printout for Tamsin's cycle (F without X = 4.6):

| Record | Equation | X | Fits? |
|---|---|---|---|
| 1.0 | 4.6 + X = 1.0 | −3.6 | yes |
| 4.6 | 4.6 + X = 4.6 | 0 | yes |
| 0 | 4.6 + X = 0 | −4.6 | yes |
| 10 | 4.6 + X = 10 | 5.4 | yes |

Then the frame: "For any record r on the 0–10 scale, X = r − 4.6, which is between ___ and ___. So no record ___." (−4.6 and 5.4; can contradict the extended model.)

Ask: "Is there any possible record the extended model cannot fit?" Only a record off the scale, which the coding does not allow.

### Independent application

The printout's ticket-office case (invented): at the Harbour Town ticket office, Dev codes one cycle for an invented clerk expecting the 9:20 ferry to be announced: `Input(t)` = 5, `Minfo(t)` = 9, `Sim(t)` = 2. Weights (0.2, 0.5, 0.3), a classroom convention.

1. Compute F.
2. Two invented records: 3.0 and 8.5. Does each contradict the run?
3. With a free X, find X for each record.
4. A second student proposes X fixed at +1, decided in advance. What does that version predict? Does record 8.5 contradict it? Is that version testable? Does it respect closure?

Expected answers:

1. F = 0.2·5 + 0.5·9 + 0.3·2 = 1.0 + 4.5 + 0.6 = **6.1**.
2. Both contradict the run (3.0 ≠ 6.1; 8.5 ≠ 6.1).
3. X = 3.0 − 6.1 = **−3.1**; X = 8.5 − 6.1 = **2.4**. Both fit.
4. Predicts 6.1 + 1 = **7.1**. Record 8.5 contradicts it, so the fixed-X version is testable. But X is an undeclared term, so it breaks closure (Core 3.4; Lesson 9). Testable, not closed.

## Discussion (8 minutes)

1. *Is a model that no record can contradict "safe" or "empty"?*
   *Expected reasoning:* Strong answer: empty. It is safe from being wrong only because it says nothing a record could check, like the rain-or-no-rain forecast. Common wrong answer: "Safe, because it is always right." Respond: right about what? Ask the student to name one thing the extended model rules out.

2. *The fixed-X version is testable. Does that make it acceptable?*
   *Expected reasoning:* Not as TFL: it still adds an undeclared term (Core 3.4). It is also unexplained: why +1? Testability is necessary for a useful claim but is not the only check. Common wrong answer: "It is testable, so it respects closure." Respond: draw the two-column table *testable? / closed?* and fill one row for free X and one for fixed X; the fixed X gets yes / no.

3. *Core 6.1 calls TFL "falsifiable". Does today's calculation show that TFL is falsifiable?*
   *Expected reasoning:* No. It shows that a free extra term would make the classroom model unfalsifiable. Whether TFL itself is falsifiable depends on what records could contradict its commitments; the manuscripts do not list such records. Strong students say: our calculation supports the idea that closure helps keep a model testable, and that idea is our reasoning, not a Core sentence. Common wrong answer: "Yes, we proved TFL is falsifiable." Respond: which record did we find that could contradict TFL itself, rather than our run with its conventions?

## Exit and Close (4 minutes)

**Exit ticket**

1. Define *testable claim*.
2. A run gives F = 5.3. With a free X, what X fits a record of 2.0?
3. One sentence: why can no record contradict a model with a free extra term?

**Answers**

1. A claim that some possible record could contradict.
2. X = 2.0 − 5.3 = −3.3.
3. Because X can be chosen after the record is seen, so it always closes the gap between the model's value and the record.

Close: "Closure keeps the model from having a free dial. But someone could say closure is just a way to wave away awkward cases. Next lesson we hear both sides and test them against Core 3.4."

## Support and extension

**Support.** Use a number line from 0 to 10 with 4.6 marked. Students draw an arrow from 4.6 to each record and label its length and direction: that arrow is X. They see that an arrow can reach every point.

**Extension.** Suppose X is not completely free but must be between −1 and +1 (decided in advance). Which records on the 0–10 scale could still contradict the model for Tamsin's cycle? (Records below 3.6 or above 5.6.) Explain why a limited extra term is partly testable, and why it still breaks closure.

## Homework notes

The homework ([Homework](Homework/Lesson_11_Homework.md)) uses a new invented case: Keir at the Harbour Town quay, expecting the water taxi. `Input(t)` = 3, `Minfo(t)` = 7, `Sim(t)` = 4, weights (0.3, 0.5, 0.2), classroom convention.

- **Task 1 (2 points).** F = 0.3·3 + 0.5·7 + 0.2·4 = 0.9 + 3.5 + 0.8 = **5.2** (1 point). Records 8.0 and 2.0: X = **2.8** and X = **−3.2** (half a point each). Carry forward an error in F.
- **Task 2 (2 points).** Any record r fits with X = r − 5.2, which lies between −5.2 and 4.8 on the 0–10 scale (1 point); so no possible record could contradict the extended model, and by definition it is not a testable claim (1 point).
- **Task 3 (1 point).** Fixed X = +1 predicts 6.2; record 8.0 contradicts it, so it is testable; but X is undeclared, so it breaks closure (Core 3.4). Half a point for "testable" with the prediction, half for "breaks closure".
