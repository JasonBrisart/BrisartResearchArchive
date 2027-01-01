# Quarter 2 Project — Trace, Vary, Audit
**Grade 9** · The Formal System · **Quarter 2** · **25 points**

Name: ______________________  Date: ______________

**Set:** Lesson 9. **Due:** after Lesson 16, before the Quarter 2 test.

## The task in plain words

You will trace one invented record under two different thresholds, compare the two runs, audit and repair someone else's trace, decide whether two proposed factors can be absorbed into the model, and finish with a bounded conclusion. Everything you need is on this sheet. All the data are invented; no one is described, and nothing about you is asked or used.

**Suggested schedule.** Part D after Lesson 10. Parts A and B after Lesson 13. Part C after Lesson 15. Part E after Lesson 16.

## The material

**Invented case.** Platform 5, Saltgate station. Perrin is waiting for the 7:52 train. Scale: 0 = "the train is certainly not departing now", 10 = "the train is certainly departing now".

**Conventions** (classroom conventions, not manuscript values): weights (0.4, 0.4, 0.2) for `Input(t)`, `Minfo(t)`, `Sim(t)`; `Sim(1)` = 5; the 0–10 scale.

**Tracing rules.** **T1** `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)`; `E(t)` never appears in this line (Core 2.5). **T2** If `E(t)` is at or above the threshold, `Sim(t+1)` = `Sim(t)`; if below, `Sim(t+1)` = F(t) rounded to the nearest whole number, halves rounding up. **T3** No other term may be added (Core 3.4). Show F to one decimal place.

**Perrin's record:**

| Cycle | Input(t) | Minfo(t) | E(t) |
|---|---|---|---|
| 1 | 3 | 7 | 8 |
| 2 | 4 | 7 | 6 |
| 3 | 6 | 7 | 5 |
| 4 | 8 | 6 | 4 |
| 5 | 9 | 6 | 3 |
| 6 | 9 | 6 | 6 |

**Rui's trace** (Rui is an invented student). Same platform and scale, a different morning; weights (0.4, 0.4, 0.2), threshold 5, `Sim(1)` = 6. It contains one rule break.

| Cycle | Input | Minfo | Sim | E | Rui's working | Rui's F | Rui's decision | Rui's Sim(t+1) |
|---|---|---|---|---|---|---|---|---|
| 1 | 5 | 6 | 6 | 7 | 2.0 + 2.4 + 1.2 | 5.6 | persist | 6 |
| 2 | 7 | 6 | 6 | 3 | 2.8 + 2.4 + 1.2 + 0.3 | 6.7 | release | 7 |
| 3 | 8 | 7 | 7 | 6 | 3.2 + 2.8 + 1.4 | 7.4 | persist | 7 |
| 4 | 8 | 7 | 7 | 2 | 3.2 + 2.8 + 1.4 | 7.4 | — | — |

**Two proposed factors** for Perrin's mornings:
1. The volume of the platform announcements.
2. A sudden severe migraine that leaves Perrin unable to follow the announcements or the departure screen.

## Steps

**Part A — Trace with threshold 5.** Complete a six-cycle trace of Perrin's record with threshold 5. Show the three contributions, F, the decision and `Sim(t+1)` in every row.

**Part B — Vary the threshold.** Trace the same record with threshold 6 (also a classroom convention). Then write a short paragraph comparing the two runs: in which cycle does the path first differ, which values differ, and does the final F differ? Explain why, using the rules.

**Part C — Audit and repair Rui's trace.** Find the rule break; name the rule and the Core passage behind it. Re-run every row from the break onward. Mark which later values were carried errors, and say how far the error travelled.

**Part D — Absorb or add.** For each proposed factor, give a verdict (absorbed / partly absorbed / not absorbed — reach limited) and a written mapping: the checklist item it goes into, with the Core 2.1 definition that licenses it, or the Core 3.4 condition that applies.

**Part E — Bounded conclusion.** Write one paragraph (four to six sentences) about what your two runs of Perrin's record show: what happened in the model, under which conventions, and what the runs do not show.

## What to hand in

1. Two completed trace tables (Parts A and B) and the comparison paragraph.
2. Rui's trace with the break marked and labelled, the repaired trace, and the carried errors marked.
3. A two-row absorption table (Part D).
4. The bounded-conclusion paragraph (Part E).

## What is never scored

- Whether you agree with TFL.
- Whether the numbers "feel right" for a real train platform or a real person.
- Anything about you: no part of this project asks about your own expectations, journeys or feelings, and nothing of that kind should be included.
- Neatness beyond legibility.
