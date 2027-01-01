# Lesson 16 Printout — Same Rule, Different Story
**Grade 10** · Affective Weight and Persistence · **Quarter 2** · **50 minutes**

Name: ______  Date: ______

## Opening problem

| Table 1 | S_t | observed | ε_t | ΔS_t (rate 0.25) | S_{t+1} |
|---|---|---|---|---|---|
| step 1 | 6 | 10 | 4 | 1 | 7 |
| step 2 | 7 | 4 | −3 | −0.75 | 6.25 |

| Table 2 | S_t | observed | ε_t | ΔS_t (rate 0.25) | S_{t+1} |
|---|---|---|---|---|---|
| step 1 | 20 | 24 | 4 | 1 | 21 |
| step 2 | 21 | 18 | −3 | −0.75 | 20.25 |

One table is Tavi's warmth expectation; the other is a weather app's temperature estimate in °C. Which is which? Can you tell from the arithmetic?

______________________________________________

## Key idea

**delta rule**: Any update of the form new estimate = old estimate + rate × (observed − predicted); C.3's proposed measures include fitting a delta-rule learning model to estimate each participant's α (paraphrased).

Two separate questions about any fit:
1. **Does it fit?** Arithmetic: compute and compare.
2. **What does the fit show?** Argument: what else could produce the same numbers?

A good delta-rule fit shows that the record changes by a fixed share of each error. By itself it does not show what the numbers are about, that the rate is an "affective sensitivity", that SST's mechanism produced them, or anything about a real person.

**SST Appendix C.3 (summary).** Goal: "Quantify the affective learning rate" (α). Design (paraphrased): participants get feedback on performance or likability over repeated rounds, skewed positive, negative or neutral. Measures (paraphrased): trial-by-trial changes in self-evaluation scores; a fitted delta-rule model giving each participant's α. Hypothesis ends: "leading to faster and more volatile simulation updates". C.3 is a proposal; the manuscript reports no results from it.

## Worked example

Brightcast weather app (invented), rate 0.25:
1. Estimate 20 °C; observed 24 °C; ε = 4; ΔS = 1; new estimate 21 °C.
2. Observed 18 °C; ε = −3; ΔS = −0.75; new estimate 20.25 °C.

Tavi, α = 0.25 (classroom convention): S 6, F 10 → ε 4, ΔS 1, S 7; F 4 → ε −3, ΔS −0.75, S 6.25.

Same errors, same updates, same ratios.

## Practice

Brightcast after storm warnings: rate 0.75 on storm-warning readings, 0.25 on ordinary readings.

| Step | estimate S | observed | reading type | ε | rate | ΔS | new estimate | ratio |
|---|---|---|---|---|---|---|---|---|
| 1 | 15 | 19 | ordinary | | | | | |
| 2 | | 8 | storm warning | | | | | |

What is the same as Lesson 11's intensity-weighted rule? ______________________
Frame: *A good fit of this rule shows ______. It does not show ______, because ______.*

## On your own

**Part 1.** An invented game bot estimates a player's puzzle score with rate 0.25. Estimate 50; the player scores 62, then 45.

| Step | estimate | score | ε | ΔS | new estimate |
|---|---|---|---|---|---|
| 1 | 50 | 62 | | | |
| 2 | | 45 | | | |

**Part 2.** Suppose a study run to C.3's design found that a delta rule fitted well.

| A good fit would show | A good fit would not show by itself |
|---|---|
| 1. | 1. |
| 2. | 2. |
| 3. | 3. |

## Exit ticket

1. Show that *new = 0.7 × old + 0.3 × observed* is a delta rule, and give its rate.
   ______________________________________________
2. A Brightcast log is fitted perfectly with rate 0.3. What does that show about α as "affective sensitivity"?
   ______________________________________________
