# Lesson 7 Printout — Missing Feedback Is Not Zero
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

The orchestra manager's log, exported to a spreadsheet:

| Rehearsal | 1 | 2 | 3 (3 October: cancelled, hall flooded) | 4 | Average (spreadsheet) |
|---|---|---|---|---|---|
| Feedback (warmth) | 7 | 5 | | 9 | 5.25 |

How did the spreadsheet get 5.25? Is that the section's average response? ________________________________

## Key idea

SST Appendix B.2 runs its steps "At each time step t". It does not say what to do when nothing was sampled.

- **missing round**: a round in which no feedback was sampled; it is not the same as feedback of 0 or an error of 0.

| Reading of a blank | What it claims happened |
|---|---|
| Skip (C5, classroom convention): no update, S carries over | Nothing was observed |
| Blank as F = 0 | The section responded with total coldness |
| Blank as ε = 0 | Feedback was observed and matched the prediction |

Conventions (classroom, not manuscript values): warmth 0–10; f(S) = S; α = 0.5 unless stated; C5 skip rule.

## Worked example — Tavi, F = 7, 5, —, 9, S_1 = 3

| Round | F | Skip (C5): ε, S_{t+1} | Blank as F = 0: ε, S_{t+1} | Blank as ε = 0: ε, S_{t+1} |
|---|---|---|---|---|
| 1 | 7 | 4, 5 | 4, 5 | 4, 5 |
| 2 | 5 | 0, 5 | 0, 5 | 0, 5 |
| 3 | — | no update, 5 | −5, 2.5 | 0 (asserted), 5 |
| 4 | 9 | 4, 7 | 6.5, 5.75 | 4, 7 |

Round 2 is an observed match. Round 3 is no observation. Same state, different record.

## Practice — Tavi, F = —, 8, —, 4, S_1 = 6, α = 0.5

| Round | F | Skip (C5): S_{t+1} | Blank as F = 0: ε, S_{t+1} |
|---|---|---|---|
| 1 | — | | |
| 2 | 8 | | |
| 3 | — | | |
| 4 | 4 | | |

Under skip the state ends at ______; under blank-as-0 it ends at ______; the difference comes from ______ invented cold rehearsals.

## On your own — Tavi, F = 4, —, —, 6, S_1 = 8, α = 0.25

| Round | F | Skip: S_{t+1} | Blank as 0: S_{t+1} |
|---|---|---|---|
| 1 | 4 | | |
| 2 | — | | |
| 3 | — | | |
| 4 | 6 | | |

(b) Gap between the two final states: ______
(c) What does the log support? ________________________________________________

## Exit ticket

1. S_1 = 4, α = 0.5, F = —, 6. Final state under skip: ____  under blank-as-0: ____
2. Which reading does a log that says "rehearsal cancelled" support? Why? ____________________________
