# Lesson 6 Printout — Why Two Runs Differ

**Grade 9** · The Formal System · **Quarter 1** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

Two invented groups ran Tamsin's Pier 3 cycle at 8:04, from the same description of the scene. Group Gull got `F(t)` = 4.6. Group Tern got `F(t)` = 5.1. The scene did not change. List every reason you can think of for the difference.

______________________________________________________________________

______________________________________________________________________

## Key idea

- **run**: one calculation of the classroom model on one set of inputs, with one set of weights and conventions.

Identical runs agree (conditional determinism, Lesson 5). So disagreeing runs differ somewhere. Check in this order: **codes → scale → weights → arithmetic**.

Core 4.6: "Adaptations are permitted at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings."

The Core does not define these items. The table below is **the course's reading of Core 4.6**, not the Core's own mapping; another reading can be defended with a reason.

| Source | Choice or mistake? | Core 4.6 item (course's reading) |
|---|---|---|
| codes | choice | closest item: feature mappings |
| scale | choice | coding labels (or: equivalent measurement channels) |
| weights | choice | parameter values |
| arithmetic | mistake | none: an error is corrected |

Permitted does not mean correct.

## Worked example

**Pair a**

| | Group Gull | Group Tern |
|---|---|---|
| Codes (`Input(t)`, `Minfo(t)`, `Sim(t)`) | (2, 8, 6) | (3, 8, 6) |
| Scale | 0–10 | 0–10 |
| Weights | (0.5, 0.3, 0.2) | (0.5, 0.3, 0.2) |
| Working | 1.0 + 2.4 + 1.2 | 1.5 + 2.4 + 1.2 |
| `F(t)` | 4.6 | 5.1 |

Codes differ (`Input(t)` 2 vs 3); scale, weights and arithmetic match. **Source: input coding.** Both runs are correct calculations.

**Pair d**

| | Group Gull | Group Skua |
|---|---|---|
| Codes | (2, 8, 6) | (2, 8, 6) |
| Scale | 0–10 | 0–10 |
| Weights | (0.5, 0.3, 0.2) | (0.5, 0.3, 0.2) |
| Working | 1.0 + 2.4 + 1.2 | 1.0 + 2.0 + 1.2 |
| `F(t)` | 4.6 | 4.2 |

Everything matches except the working: 0.3 × 8 was written as 2.0. **Source: arithmetic slip** (an error). Corrected value 4.6.

**Non-example:** *"Gull and Tern disagree, so the classroom model is not conditionally deterministic."* The inputs were not identical, so the property makes no promise here.

## Practice — pairs b and c (groups of three)

**Pair b**

| | Group Gull | Group Heron |
|---|---|---|
| Codes | (2, 8, 6) | (2, 8, 6) |
| Scale | 0–10 | 0–10 |
| Weights | (0.5, 0.3, 0.2) | (0.2, 0.3, 0.5) |
| Working | 1.0 + 2.4 + 1.2 | 0.4 + 2.4 + 3.0 |
| `F(t)` | 4.6 | 5.8 |

**Pair c**

| | Group Gull | Group Puffin |
|---|---|---|
| Codes | (2, 8, 6) | (20, 80, 60) |
| Scale | 0–10 | 0–100 |
| Weights | (0.5, 0.3, 0.2) | (0.5, 0.3, 0.2) |
| Working | 1.0 + 2.4 + 1.2 | 10 + 24 + 12 |
| `F(t)` | 4.6 | 46 |

**Diagnosis checklist** (one per pair)

| Check | Pair b: same or different? Evidence | Pair c: same or different? Evidence |
|---|---|---|
| Codes | | |
| Scale | | |
| Weights | | |
| Arithmetic | | |
| **Source** | | |
| **Core 4.6 item or "error"** | | |

## On your own — Odile at Platform 2

Reference run: codes (9, 4, 3), scale 0–10, weights (0.3, 0.5, 0.2), working 2.7 + 2.0 + 0.6, `F(t)` = 5.3.

| Pair | Second group's sheet | Source | Core 4.6 item or error |
|---|---|---|---|
| e | codes (9, 4, 5), scale 0–10, weights (0.3, 0.5, 0.2), working 2.7 + 2.0 + 1.0, `F(t)` = 5.7 | | |
| f | codes (90, 40, 30), scale 0–100, weights (0.3, 0.5, 0.2), working 27 + 20 + 6, `F(t)` = 53 | | |
| g | codes (9, 4, 3), scale 0–10, weights (0.3, 0.5, 0.2), working 2.7 + 2.0 + 1.2, `F(t)` = 5.9 | | |
| h | codes (9, 4, 3), scale 0–10, weights (0.5, 0.3, 0.2), working 4.5 + 1.2 + 0.6, `F(t)` = 6.3 | | |

## Exit ticket

1. Name the four places to check, in order. ______________________________
2. Two runs: codes (4, 6, 8), weights (0.4, 0.2, 0.4), `F(t)` = 6.0; and codes (4, 6, 8), weights (0.4, 0.2, 0.4), `F(t)` = 5.6. Source of the difference? ______________
3. Is that source on Core 4.6's permitted list? ______________
