# Session 9 Printout — Habit, Order and Carryover
**Master's Year 1** · Validity, Identification and Replication · **Quarter 2** · **100 minutes**

Name: ______  Date: ______

## Opening problem (Reading Check)

Preparation question (Exploratory 3.7, last sentence): what would 'fully explained by ... habit alone' look like in data?

______________________________________________________________

A within-person Orchard Gate draft runs every participant through ten low-stakes trials and then ten high-stakes trials. Mean persistence runs: 1.5 in the first block, 2.7 in the second. List everything besides the stakes that changed between the blocks.

______________________________________________________________

## Key idea

Exploratory 3.7: "Wherever these phenomena are fully explained by uncertainty alone, by arousal alone, or by habit alone, the loop architecture is not the operative explanation in that instance."

- **Crossover design**: each participant receives both conditions in counterbalanced order (AB or BA).
- **Period effect**: the change from first to second period whatever the condition.
- **Carryover**: an effect of the first condition that persists into the second.

**Crossover formula card** (A = high stakes, B = low stakes; AB₁ = sequence AB, period 1, and so on)

| Quantity | Formula |
|---|---|
| Treatment effect (A − B) | ((AB₁ − AB₂) + (BA₂ − BA₁)) / 2 |
| Period effect (period 2 − period 1) | ((AB₂ − AB₁) + (BA₂ − BA₁)) / 2 |
| Identity | (BA₂ − BA₁) − (AB₁ − AB₂) = 2 × period effect, always |
| Differential-carryover check | sequence mean AB = (AB₁ + AB₂)/2 against sequence mean BA = (BA₁ + BA₂)/2 |
| Carryover-free fallback | first period only: AB₁ − BA₁ (a between-groups comparison) |

Counterbalancing removes the period effect from the treatment estimate. It does nothing about habit inside a period or about differential carryover.

## Worked example — Study OG-X (invented)

Dr Elias Fenmore, Halden Methods Unit. Orchard Gate Task, within person, fog on every trial (ambiguity held constant). N = 40: 20 in sequence AB (high stakes, then low), 20 in BA (low, then high), assigned at random; a two-minute break between periods. Each period: 5 novel scenes never seen before and 5 showings of the training scene practised before the study. Primary outcome: persistence run on novel scenes (strict rule; six probes every 20 seconds — a study convention).

| Novel-scene persistence run (mean) | Period 1 | Period 2 |
|---|---|---|
| Sequence AB (high, then low), n = 20 | 2.4 (high) | 1.8 (low) |
| Sequence BA (low, then high), n = 20 | 1.5 (low) | 2.7 (high) |

Standard error of the difference between the two sequence means: 0.22.

| Quantity | Your working | Value |
|---|---|---|
| Treatment effect | | |
| Period effect | | |
| Gap between the two within-sequence differences | | |
| Sequence means (AB, BA) and their difference | | |

**Habit check.** Repeated content (the training scene), averaged over periods and sequences:

| Showing of the training scene | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| High stakes | 1.6 | 1.8 | 1.9 | 2.1 | 2.3 |
| Low stakes | 1.6 | 1.8 | 1.9 | 2.1 | 2.3 |

Novel scenes:

| Novel scenes | 1st novel trial | 5th novel trial | Mean of the five |
|---|---|---|---|
| High stakes | 2.6 | 2.5 | 2.55 |
| Low stakes | 1.6 | 1.7 | 1.65 |

Frame: *On novel scenes the stakes effect is ___ and persistence across trials ___; on the training scene persistence ___ with repetition and the stakes effect is ___. For the training scene, the habit-based account ___; for novel scenes it cannot, because ___.*

## Non-example

Same participants and novel-scene measurements, one change: no counterbalancing — all 40 run low stakes first and high stakes second. The draft reports *a stakes effect of 1.2 probes, larger than the crossover's 0.9 and therefore stronger support.* What is 1.2 made of, and why is it worse evidence?

______________________________________________________________

## On your own — Study OG-X2 (invented)

A follow-up Halden cohort run with **no break** between periods. Same task, fog on every trial, novel scenes only. N = 40, 20 per sequence. Standard error of the difference between sequence means: 0.17. For a first-period-only comparison: within-group SD = 1.0, n = 20 per group.

| Novel-scene persistence run (mean) | Period 1 | Period 2 |
|---|---|---|
| Sequence AB (high, then low) | 2.8 (high) | 2.6 (low) |
| Sequence BA (low, then high) | 1.9 (low) | 2.7 (high) |

(a) Compute the treatment and period effects.

(b) Is differential carryover suspected? Use the right comparison and say which direction of carryover would produce what you see.

(c) Compute the first-period-only estimate, its standard error √(SD²/20 + SD²/20) and its 95% CI. Compare it with (a).

(d) Propose one design fix and say which threat it addresses.

## Exit ticket

1. Sequence AB (high, then low): 2.0, 1.6. Sequence BA (low, then high): 1.4, 2.2. Compute the treatment and period effects.
2. Which comparison checks for differential carryover, and why is the check weak?
3. What do novel-content trials rule out that a washout does not?
