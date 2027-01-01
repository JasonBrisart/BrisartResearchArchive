# Lesson 14 Homework — Find the Broken Rule
**Grade 9** · The Formal System · **Quarter 2** · **25 minutes** · **5 points**

Name: ______________________  Date: ______________

**Invented case.** Ansel is waiting at the Harbour Town tram stop. Scale: 0 = "the tram is certainly not arriving now", 10 = "the tram is certainly arriving now". Tove (an invented student) traced four cycles with weights (0.5, 0.3, 0.2), threshold 5, `Sim(1)` = 4. All of these are classroom conventions, not manuscript values.

Tracing rules: **T1** `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)`, never with `E(t)`. **T2** if `E(t)` ≥ 5, `Sim(t+1)` = `Sim(t)`; if `E(t)` < 5, `Sim(t+1)` = F(t) rounded (halves up). **T3** add nothing else.

Tove's trace:

| Cycle | Input | Minfo | Sim | E | Tove's working | Tove's F | Tove's decision | Tove's Sim(t+1) |
|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 6 | 4 | 7 | 1.5 + 1.8 + 0.8 | 4.1 | persist | 4 |
| 2 | 6 | 6 | 4 | 2 | 3.0 + 1.8 + 0.2·2 | 5.2 | release | 5 |
| 3 | 7 | 7 | 5 | 3 | 3.5 + 2.1 + 1.0 | 6.6 | persist | 5 |
| 4 | 8 | 7 | 5 | 6 | 4.0 + 2.1 + 1.0 + 0.3 (crowd at the stop) | 7.4 | — | — |

## Task 1 (3 points)

Find the three rule breaks. For each, give the row, the rule (T1, T2 or T3) and what exactly was done wrong.

| Row | Rule | What was done wrong |
|---|---|---|
| | | |
| | | |
| | | |

## Task 2 (1 point)

Name one value in rows 3 or 4 that is wrong only because of an earlier error, and give its correct value.

_______________________________________________________________

## Task 3 (1 point)

Tove says the crowd at the stop matters. Where in the model should the crowd go instead of an extra term? One sentence.

_______________________________________________________________
