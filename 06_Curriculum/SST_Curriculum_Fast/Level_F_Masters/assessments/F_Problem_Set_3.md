# Level F - Problem Set 3

**Assign after:** Session 8 · **Due:** Session 10 · **Points:** 25 · **Weight:** 5% of course grade

---

## Part 1 - Parameter Recovery (10 points)

Simulate 40 trials from `S_(t+1) = S_t + α·ε_t` with α = 0.3 and Gaussian noise (SD 0.5) on a 1-7 scale. Fit α. Repeat 20 times. Report mean and spread of α̂.

## Part 2 - Contrast (8 points)

State your adjudicating contrast: manipulation, SST prediction, rival prediction, minimum detectable effect.

## Part 3 - Confounds (7 points)

Complete a four-row confound/control table, including deception ethics if applicable.

---

## Scoring

| Part | Pts | Criteria |
|---|---|---|
| 1 | 10 | Recovery shown; bias or spread discussed |
| 2 | 8 | Rival in strongest form; predictions differ |
| 3 | 7 | Controls address the named threat |

## Instructor-only calibration

For the optional synthetic recovery exercise, require the generator, seed, observation-noise location, number of repetitions, and all failed fits. The deterministic session calibration is a debugging check, not an uncertainty estimate. A contrast must distinguish the strongest stated rival.

No data collection is authorized by this assignment. Work with invented records or an explicitly labelled simulation. Mark the design and reasoning, not the student's expected outcome for SST.

## Synthetic recovery specification

This is a learner-generated simulation assignment, not a supplied human dataset. To make the comparison reproducible, use f(S)=S, S0=4, and a declared feedback sequence on the 1-7 scale. Add Gaussian noise with SD .5 to the observed forecast indicator, not silently to the latent update. The latent state still follows the declared recurrence. Report the random seed, whether indicator values are clipped or left unbounded, fitting loss, alpha search range, and all repetitions including failed/boundary fits.

**Minimal teacher check:** before noise, the declared generator and fitter should recover alpha=.3 on a sufficiently informative sequence. After noise, report mean recovery and spread, not a single lucky fit. Different feedback sequences may have different information; compare results only with the design choices stated. A learner may use a spreadsheet or standard-library code. A recovery plan without execution can receive formative feedback, but it is not completed recovery evidence. Within Part 1's ten points, allocate two each to generator specification, fitting procedure, deterministic indexing check, repeated recovery summary, and failure/boundary reporting. A plan without executed repeated recovery cannot earn the final four evidence points. Publish any alternative assessment arrangement before use.

## Grade Bands (shared standard)

| Points | Band |
|---|---|
| 22-25 | Secure (85% and above) |
| 17-21 | Developing (65-84%) |
| 12-16 | Emerging (45-64%) |
| 0-11 | Not yet (below 45%): reteach, then reassess with a new case |

A failed gate requirement overrides the band. Bands are instructional conventions, not validated cut scores.
