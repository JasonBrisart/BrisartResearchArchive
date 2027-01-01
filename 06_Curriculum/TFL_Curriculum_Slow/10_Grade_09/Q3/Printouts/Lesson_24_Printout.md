# Lesson 24 Printout — Two Records Fix the Weights
**Grade 9** · The Formal System · **Quarter 3** · **50 minutes**

Name: ______________________  Date: ______________

## 1. Opening problem

**Lesson 8 recap.** Pier 3 record A: Input 4, Minfo 6, Sim 8, coded F 6.0. Under the classroom model it fits (0.4, 0.2, 0.4): 1.6 + 1.2 + 3.2 = 6.0, and (0.2, 0.6, 0.2): 0.8 + 3.6 + 1.6 = 6.0. The weights were **underdetermined**.

A second record arrives: **B — Input 0, Minfo 10, Sim 5, coded F 4.0.**

Which of the two weight sets fits record B as well? Show the working.

(0.4, 0.2, 0.4): ______________________  (0.2, 0.6, 0.2): ______________________

## 2. Key idea

Classroom model (classroom conventions, not manuscript values): F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t), 0–10 scale, weights at least 0 and adding to 1. Core 2.5 names "Relative integration weights" and gives no values.

**estimate** — A parameter value worked out from records under a stated model.

Since w3 = 1 − w1 − w2, each record gives one equation:

**F − Sim = w1·(Input − Sim) + w2·(Minfo − Sim)**

Two independent records → solve for w1, w2 → w3 = 1 − w1 − w2. A third record **checks** the estimate.

If all three inputs are equal, F equals that value for **any** weights adding to 1.

## 3. Worked example — records A and B

| Step | Working |
|---|---|
| Record A | 6.0 − 8 = w1·(4 − 8) + w2·(6 − 8) → −2 = −4·w1 − 2·w2 → 2·w1 + w2 = 1 |
| Record B | 4.0 − 5 = w1·(0 − 5) + w2·(10 − 5) → −1 = −5·w1 + 5·w2 → w1 − w2 = 0.2 |
| Add | 3·w1 = 1.2 → w1 = 0.4; w2 = 0.2; w3 = 0.4 |
| Check A | 1.6 + 1.2 + 3.2 = 6.0 ✓ |
| Check B | 0 + 2.0 + 2.0 = 4.0 ✓ |

**Non-example:** ‘Record A gives 2·w1 + w2 = 1, and the weights add to 1 — two equations, solved.’ The sum-to-1 rule was already used; it is not new information.

## 4. Practice — check records C and D against (0.4, 0.2, 0.4)

| Record | Input | Minfo | Sim | Coded F | Estimate gives | Fits? |
|---|---|---|---|---|---|---|
| C | 6 | 6 | 1 | 4.0 | | |
| D | 5 | 5 | 5 | 7.0 | | |

Frame: ‘Record ___ gives ___ under the estimate; the coded F is ___; so it fits / does not fit. If it does not fit, could other weights fit? ___ because ___.’

______________________________________________________________________

______________________________________________________________________

## 5. On your own — Scarth Moor trailhead (invented; 0 = no rain, 10 = rain certain)

| Record | Input | Minfo | Sim | Coded F |
|---|---|---|---|---|
| E | 6 | 2 | 9 | 4.5 |
| G | 1 | 8 | 3 | 5.8 |
| H | 3 | 7 | 5 | 6.0 |

Equation frame: ‘___ − ___ = w1·(___ − ___) + w2·(___ − ___)’

(a) Equation from E: ______________________ Equation from G: ______________________

(b) w1 = ____ w2 = ____ w3 = ____

(c) Check H: ______________________

(d) Bounded sentence. Frame: ‘Under ___ and ___, records ___ fit only the weights ___, and record ___ agrees; this shows ___, not ___.’

______________________________________________________________________

______________________________________________________________________

## 6. Exit ticket

1. Record (7, 7, 7, coded F 6.0). Can any classroom weights fit it? Why?
   ______________________________________________________________________
2. Does record (2, 4, 9, coded F 5.2) fit (0.4, 0.2, 0.4)? Show the working.
   ______________________________________________________________________
