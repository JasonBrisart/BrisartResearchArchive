# Lesson 13 Homework — Tracing Five Cycles
**Grade 9** · The Formal System · **Quarter 2** · **25 minutes** · **5 points**

Name: ______________________  Date: ______________

**Invented case.** Sefa is a harbour pilot waiting at the harbour mouth for the tide-signal flag to go up. Scale: 0 = "the flag is certainly not going up now", 10 = "the flag is certainly going up now". Weights (0.4, 0.3, 0.3), threshold 5, `Sim(1)` = 3. The scale, weights, threshold and starting value are classroom conventions, not manuscript values.

Tracing rules: **T1** `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)`, never with `E(t)`. **T2** if `E(t)` ≥ 5, `Sim(t+1)` = `Sim(t)`; if `E(t)` < 5, `Sim(t+1)` = F(t) rounded (halves up). **T3** add nothing else.

## Task 1 (3 points)

Complete the trace. Show the three contributions in each row.

| Cycle | Input | Minfo | Sim | Contributions | F(t) | E(t) | Sim(t+1) |
|---|---|---|---|---|---|---|---|
| 1 | 2 | 4 | 3 | | | 6 | |
| 2 | 5 | 4 | | | | 6 | |
| 3 | 7 | 5 | | | | 2 | |
| 4 | 8 | 7 | | | | 3 | — |

## Task 2 (1 point)

At the end of which cycle is the simulation first released? Give the reason, quoting the numbers.

_______________________________________________________________

## Task 3 (1 point)

Name three things in this homework that are classroom conventions, and say what Core 2.5 does and does not give about the threshold.

_______________________________________________________________

_______________________________________________________________
