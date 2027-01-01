# Lesson 15 Printout — Changing the Learning Rate
**Grade 9** · The SST Proposal · **Quarter 2** · **50 minutes**

Name: ______  Date: ______

## Opening problem

Same start as Lesson 14: S_1 = 2, F_1 = 0. Three analysts use α = 0.25, α = 1 and α = 1.5 (each a classroom convention). Compute S_2 for each.

| α | ε_1 | ΔS_1 | S_2 |
|---|---|---|---|
| 0.25 | | | |
| 1 | | | |
| 1.5 | | | |

Which analyst's simulation ends up on the other side of the feedback? ______

## Key idea

- **overshoot** — An update that carries the prediction past the observed value, so the next error has the opposite sign.

Sign pattern to look for in the ε column: − + − + (or + − + −) means overshoot.

**Quotation card**

| Passage | Section |
|---|---|
| "emotionally intense or unexpected feedback carries greater weight and leads to stronger recalibration of the simulation engine" | SST 3.2 |
| "highly affective feedback exerts greater influence on simulation recalibration than neutral feedback" | SST Appendix A (Emotional Salience Modulation) |
| α: "Learning rate (affective sensitivity or emotional weighting factor)" | SST Appendix B.1 |
| S_{t+1} = S_t + α·ε_t, with one α | SST Appendix B.2 |

Question to keep: where in S_{t+1} = S_t + α·ε_t is the intensity of the feedback?

Conventions: feedback scale −3..+3; f(S) = S; every α on this page (classroom conventions, not manuscript values).

## Worked example

S_1 = 2, F = 0 at every step.

| α = 0.5 | | | | | | |
|---|---|---|---|---|---|---|
| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
| 1 | 2 | 2 | 0 | −2 | −1 | 1 |
| 2 | 1 | 1 | 0 | −1 | −0.5 | 0.5 |
| 3 | 0.5 | 0.5 | 0 | −0.5 | −0.25 | 0.25 |
| 4 | 0.25 | 0.25 | 0 | −0.25 | −0.125 | 0.125 |

| α = 1.5 | | | | | | |
|---|---|---|---|---|---|---|
| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
| 1 | 2 | 2 | 0 | −2 | −3 | −1 |
| 2 | −1 | −1 | 0 | 1 | 1.5 | 0.5 |
| 3 | 0.5 | 0.5 | 0 | −0.5 | −0.75 | −0.25 |
| 4 | −0.25 | −0.25 | 0 | 0.25 | 0.375 | 0.125 |

**Not this:** "With α = 1.5 the simulation is unstable … the identity is falling apart." Supported version: "With α = 1.5 (classroom convention), each update carried the simulation past the feedback, so the error alternated in sign while its size halved in this run."

## Practice

Complete the α = 0.25 and α = 1 runs (S_1 = 2, F = 0). For α = 0.25, ΔS is a quarter of ε; fractions are fine.

| α = 0.25 | | | | | | |
|---|---|---|---|---|---|---|
| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
| 1 | 2 | | 0 | | | |
| 2 | | | 0 | | | |
| 3 | | | 0 | | | |
| 4 | | | 0 | | | |

| α = 1 | | | | | | |
|---|---|---|---|---|---|---|
| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
| 1 | 2 | | 0 | | | |
| 2 | | | 0 | | | |
| 3 | | | 0 | | | |
| 4 | | | 0 | | | |

Summary

| α | S_2 | S_3 | S_4 | S_5 | Overshoot? | Size of ε_4 |
|---|---|---|---|---|---|---|
| 0.25 | | | | | | |
| 0.5 | 1 | 0.5 | 0.25 | 0.125 | | |
| 1 | | | | | | |
| 1.5 | −1 | 0.5 | −0.25 | 0.125 | | |

Two runs end at the same S_5. Which? What does that tell you about reading α from an end value?

______________________________________________

## On your own

Harrow Point (invented, what-if): Ilse, S_1 = 0; the coach codes F = 2 at three outings in a row; α = 1.5 (classroom convention).

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} | Overshoot? |
|---|---|---|---|---|---|---|---|
| 1 | 0 | | 2 | | | | |
| 2 | | | 2 | | | | |
| 3 | | | 2 | | | | |

(b) How does the table show overshoot? ______________________________________________

(c) The club's analyst proposes: "use α = 1.5 when the crew's response is intense and α = 0.5 otherwise". Is that B.2 as written? Which SST section does the idea echo?

______________________________________________

## Exit ticket

1. S_1 = 1, F = 2 at every step, α = 1.5. S_2 = ___ S_3 = ___
2. Did the run overshoot? How does the error column show it? ______________
3. Complete: "SST 3.2 says intense feedback carries greater weight, but B.2's update with one fixed α …"

______________________________________________
