# Lesson 11 Printout — What an Extra Variable Costs
**Grade 9** · The Formal System · **Quarter 2** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

The invented Harbour Town weather board shows this forecast every day: *Tomorrow it will either rain or not rain.*

Over a year, the forecast was never wrong. Is it a good forecast? What would a forecast need to say for a day's weather to prove it wrong?

_______________________________________________________________

_______________________________________________________________

## Key idea

**Testable claim:** A claim that some possible record could contradict.

Classroom model (classroom convention, not a manuscript value): `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)`, 0–10 scale, weights at least 0 and adding to 1, fixed for the run.

Extended model with a free extra term: `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t) + X`, where X can be chosen after the record is seen.

- A free X can always close the gap to the record, so no record could contradict the extended model.
- A fixed X (decided in advance) is testable, but it is still an undeclared term, so it breaks closure (Core 3.4).
- Core 6.1 calls TFL "a constrained, falsifiable component within a broader cognitive framework". The Core does not itself link closure to falsifiability; that link is our reasoning.

## Worked example

Tamsin's cycle: `Input(t)` = 2, `Minfo(t)` = 8, `Sim(t)` = 6; weights (0.5, 0.3, 0.2), a classroom convention. Invented coded record: 7.0.

1. Run: F = 0.5·2 + 0.3·8 + 0.2·6 = 1.0 + 2.4 + 1.2 = 4.6.
2. Record 7.0 ≠ 4.6, so the record contradicts this run.
3. Free X: 4.6 + X = 7.0, so X = 2.4.
4. The extended model fits, only because X was chosen after seeing the record.

Not a correct conclusion: *The record contradicts the run, so TFL is false.* (The record contradicts one run built on classroom conventions. Other weights, such as (0, 0.5, 0.5), give 7.0 exactly, and TFL itself gives no weights.)

## Practice

Tamsin's cycle, F without X = 4.6.

| Record | Equation | X | Fits? |
|---|---|---|---|
| 1.0 | | | |
| 4.6 | | | |
| 0 | | | |
| 10 | | | |

For any record r on the 0–10 scale, X = r − 4.6, which is between ______ and ______. So no record ______________________________.

## On your own

**Ticket-office case (invented).** At the Harbour Town ticket office, Dev codes one cycle for an invented clerk expecting the 9:20 ferry to be announced: `Input(t)` = 5, `Minfo(t)` = 9, `Sim(t)` = 2. Weights (0.2, 0.5, 0.3), a classroom convention, not a manuscript value.

1. Compute F.

   _______________________________________________________________

2. Two invented records: 3.0 and 8.5. Does each contradict the run?

   _______________________________________________________________

3. With a free X, find X for each record.

   _______________________________________________________________

4. A second student proposes X fixed at +1, decided in advance. What does that version predict? Does record 8.5 contradict it? Is that version testable? Does it respect closure?

| Version | Prediction | Can a record contradict it? | Respects closure? |
|---|---|---|---|
| No X | | | |
| Free X | | | |
| Fixed X = +1 | | | |

## Exit ticket

1. Define *testable claim*.

   _______________________________________________________________

2. A run gives F = 5.3. With a free X, what X fits a record of 2.0?

   _______________________________________________________________

3. One sentence: why can no record contradict a model with a free extra term?

   _______________________________________________________________
