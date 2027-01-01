# Quarter 2 Project — Trace, Vary, Audit — Rubric
**Grade 9** · The Formal System · **Quarter 2** · **25 points**

Teacher only.

## Task summary

Students trace an invented six-cycle record (Perrin, Platform 5, Saltgate station) with weights (0.4, 0.4, 0.2) and `Sim(1)` = 5 under threshold 5 and threshold 6, compare the runs, audit and repair a four-cycle trace by Rui that contains one T1 break, give absorption verdicts for two proposed factors, and write a bounded conclusion. Lessons: 9–10 (Part D), 13 (Parts A–B), 14–15 (Part C), 16 (Part E). All numbers are classroom conventions. Error carried forward applies throughout: a wrong value followed correctly loses marks only where it was made.

| Criterion | Points | Full | Partial | Substantive error | Missing |
|---|---|---|---|---|---|
| A. Trace at threshold 5 | 7 | All six F values (5.0, 5.4, 6.2, 6.6, 7.4, 7.4) and all six `Sim(t+1)` values (5, 5, 5, 7, 7, 7) correct, with contributions shown; cycle 3 (E = 5) persists | One or two slips (e.g. releasing at E = 5 in cycle 3, or one arithmetic error), with later rows correct from the student's own values: 4–6 | `E(t)` included in F, or `Sim(t+1)` set to rounded F every cycle regardless of E: 1–3 | No threshold-5 trace: 0 |
| B. Threshold comparison computed and interpreted | 5 | Threshold-6 trace correct (5.0, 5.4, 6.2, 6.8, 7.4, 7.4; release after cycle 3 → 6, after cycle 4 → 7, after cycle 5 → 7); comparison says the path first differs at the end of cycle 3 (E = 5 persists under 5, releases under 6), F(4) differs (6.6 vs 6.8), and the final F is the same (7.4) because both runs reach `Sim(5)` = 7 | Trace correct but comparison names only the different values, or misses why the end value agrees: 3–4 | Comparison claims the threshold changed `E(t)` or F directly, or trace wrong in several rows: 1–2 | No second trace or no comparison: 0 |
| C. Planted error found, cited and repaired | 5 | Break located in row 2 (+0.3 = 0.1·`E(2)`), named T1 with Core 2.5 (or 2.3); repaired trace F 5.6, 6.4, 7.2, 7.2 with `Sim(t+1)` 6, 6, 6; carried errors marked (`Sim(3)` 7→6, F(3) 7.4→7.2, `Sim(4)` 7→6, F(4) 7.4→7.2) and the error said to travel to the end | Break found and named but repair incomplete (e.g. only row 2 corrected, later rows not re-run) or carried errors not marked: 2–4 | Rows 3–4 flagged as separate rule breaks, or the "repair" moves `E(t)` elsewhere in F: 1 | Rui's trace not attempted: 0 |
| D. Absorption verdicts with mapping | 4 | Announcement volume absorbed into `Input(t)` (information available from the environment this cycle); migraine not absorbed — reach limited, Core 3.4 extreme physiological disruption, with no new variable added | One verdict fully right and the other with verdict but weak mapping; or "partly absorbed" for the migraine argued with Core 3.4 for the severe case: 2–3 | A new variable added for either factor, or announcement volume mapped to `E(t)`: 1 | No absorption table: 0 |
| E. Bounded conclusion | 4 | States what the runs show in the model (e.g. same end value 7.4, path differs at cycle 4; rise mainly from the Input contribution), names the conventions (weights, thresholds, release and rounding) as classroom conventions, and says what the runs do not show (any person; TFL's values; TFL being right) | Two of the three parts present and accurate: 2–3 | Claims about Perrin's mind or about what TFL predicts, or causes the rise to `E(t)`: 1 | No conclusion: 0 |

## Reference values

**Part A (threshold 5):**

| Cycle | Sim(t) | Contributions | F(t) | E(t) | Decision | Sim(t+1) |
|---|---|---|---|---|---|---|
| 1 | 5 | 1.2 + 2.8 + 1.0 | 5.0 | 8 | persist | 5 |
| 2 | 5 | 1.6 + 2.8 + 1.0 | 5.4 | 6 | persist | 5 |
| 3 | 5 | 2.4 + 2.8 + 1.0 | 6.2 | 5 | persist (at threshold) | 5 |
| 4 | 5 | 3.2 + 2.4 + 1.0 | 6.6 | 4 | release | 7 |
| 5 | 7 | 3.6 + 2.4 + 1.4 | 7.4 | 3 | release | 7 |
| 6 | 7 | 3.6 + 2.4 + 1.4 | 7.4 | 6 | persist | 7 |

**Part B (threshold 6):**

| Cycle | Sim(t) | Contributions | F(t) | E(t) | Decision | Sim(t+1) |
|---|---|---|---|---|---|---|
| 1 | 5 | 1.2 + 2.8 + 1.0 | 5.0 | 8 | persist | 5 |
| 2 | 5 | 1.6 + 2.8 + 1.0 | 5.4 | 6 | persist (at threshold) | 5 |
| 3 | 5 | 2.4 + 2.8 + 1.0 | 6.2 | 5 | release | 6 |
| 4 | 6 | 3.2 + 2.4 + 1.2 | 6.8 | 4 | release | 7 |
| 5 | 7 | 3.6 + 2.4 + 1.4 | 7.4 | 3 | release | 7 |
| 6 | 7 | 3.6 + 2.4 + 1.4 | 7.4 | 6 | persist | 7 |

Comparison: the decision first differs at the end of cycle 3 (persist under 5, release under 6), so `Sim(4)` is 5 vs 6 and F(4) is 6.6 vs 6.8. Both runs release after cycle 4 to 7 (6.6 and 6.8 both round to 7), so from cycle 5 the runs are identical and the final F is 7.4 in both.

**Part C (Rui):** break in row 2, T1 (0.3 = 0.1·`E(2)`). Correct: F 5.6 (persist → 6), 6.4 (release → 6), 7.2 (persist → 6), 7.2. Rui's 6.7 rounded to 7 carried into rows 3 and 4 (`Sim` 7 instead of 6, each later F 0.2 too high).

**Part D:** announcement volume → absorbed, `Input(t)`; sudden severe migraine → not absorbed — reach limited (Core 3.4 "extreme physiological disruption").

## Use of results

| Pattern | Follow-up |
|---|---|
| Criterion A lost at cycle 3 (released at E = 5) | Lesson 13 independent application (cycle 3 at the threshold); exit ticket item 2 |
| Criterion B says the threshold changes F directly | Lesson 13 Discussion 2 and the Lesson 16 four checks (check 2: right cause inside the model) |
| Criterion C marks every later wrong value as a new break | Lesson 14 two-colour audit; Lesson 15 arrow sheet |
| Criterion D adds a variable | Lesson 10 three verdicts; Student_Activities Reteaching routine for M5 |
| Criterion E describes Perrin or TFL's predictions | Lesson 16 frame; Student_Activities Reteaching routine for M7 |
