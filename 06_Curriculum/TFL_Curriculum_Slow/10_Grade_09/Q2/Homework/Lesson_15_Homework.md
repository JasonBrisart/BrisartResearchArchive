# Lesson 15 Homework — Repair and Re-run
**Grade 9** · The Formal System · **Quarter 2** · **25 minutes** · **5 points**

Name: ______________________  Date: ______________

**Invented case.** Ottar is at the Scarth Moor trailhead, expecting rain. Scale: 0 = "no rain now", 10 = "rain is certainly starting now". Weights (0.6, 0.2, 0.2), threshold 5, `Sim(1)` = 5. All of these are classroom conventions, not manuscript values.

Tracing rules: **T1** `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)`, never with `E(t)`. **T2** if `E(t)` ≥ 5, `Sim(t+1)` = `Sim(t)`; if `E(t)` < 5, `Sim(t+1)` = F(t) rounded (halves up). **T3** add nothing else.

A supplied trace with two breaks:

| Cycle | Input | Minfo | Sim | E | Working | F | Decision | Sim(t+1) |
|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 6 | 5 | 8 | 2.4 + 1.2 + 1.0 | 4.6 | persist | 5 |
| 2 | 7 | 6 | 5 | 4 | 4.2 + 1.2 + 1.0 + 1 (dark sky) | 7.4 | release | 7 |
| 3 | 8 | 5 | 7 | 7 | 4.8 + 1.0 + 1.4 | 7.2 | release | 7 |
| 4 | 9 | 5 | 7 | 3 | 5.4 + 1.0 + 1.4 | 7.8 | — | — |

The two breaks: row 2 adds "+1 (dark sky)" (T3); row 3 releases although `E(3)` = 7 (T2).

## Task 1 (2 points)

Write the correct trace: F for each row and `Sim(t+1)` for rows 1–3.

| Cycle | Correct Sim | Correct working | Correct F | Decision | Correct Sim(t+1) |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | — |

## Task 2 (2 points)

Trace the row-2 break. Does it travel? Into which rows, and by how much does it change each value it reaches?

_______________________________________________________________

_______________________________________________________________

## Task 3 (1 point)

Compute the final F if only the "+1" is removed, and the final F if only the row-3 decision is fixed. What do the two results show about checking a repair by its final value?

_______________________________________________________________

_______________________________________________________________
