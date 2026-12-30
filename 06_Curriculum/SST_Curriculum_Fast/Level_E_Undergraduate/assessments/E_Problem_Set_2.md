# Level E - Problem Set 2

**Assign after:** Session 7 · **Due:** Session 9 · **Points:** 25 · **Weight:** 6% of course grade

---

## Part 1 - Sampling (8 points)

A fictional musician posts a song; 60 comments arrive (45 favourable, 15 unfavourable). She reads the 8 most recent (2 favourable, 6 unfavourable). For this invented binary-coding exercise only, favourable=+1, unfavourable=-1, and there are no neutral comments. No later forecast or update is supplied.

**(a)** State available, sampled, and interpreted feedback.

**(b)** Write F_t under two definitions (all available vs. sampled only) on a −1 to +1 scale coded as the mean. Compute both.

**(c)** Explain why replacing sampled feedback with available feedback can bias the fitted effective update rate. Can the direction of that bias be determined from these comment counts alone? Explain what additional record is missing.

---

## Part 2 - α (8 points)

**(a)** State the two readings of α given in B.1.

**(b)** Use two invented trials with the same nonzero error, -2, but independently stated low versus high intensity. With fixed alpha=.25, compute both updates. Explain why this model cannot produce an intensity difference at equal error.

**(c)** Write a trial-varying-alpha or separate-weight extension that can produce different updates at that same nonzero error. Name what must be measured independently. Then explain why any finite multiplier still produces zero error-driven update when error is exactly zero.

---

## Part 3 - The Four Box (9 points)

Use the six invented cases supplied below. For each, classify congruence and valence, compute the signed error, and state what repeated occurrences do or do not establish about B.3. A finite run is not proof of an infinite limit.

All scores use the same 1-5 scale, with higher meaning a more favourable response under the explicit preference.

| Case | Predicted | Observed | Stated preference |
|---|---:|---:|---|
| A | 5 | 5 | Wants the higher response |
| B | 1 | 1 | Wants the higher response |
| C | 1 | 5 | Wants the higher response |
| D | 5 | 1 | Wants the higher response |
| E | 3 | 3 | Wants the higher response; 3 is explicitly neutral |
| F | 4 | Missing | Wants the higher response |

---

## Scoring

| Part | Pts | Criteria |
|---|---|---|
| 1 | 8 | Correct layers and binary arithmetic; explains why bias direction is not identified without forecasts/updates |
| 2 | 8 | Both readings; numerical demonstration; extension labelled as extension |
| 3 | 9 | Correct errors and classifications; neutral/missing cases retained; finite run not confused with an infinite limit |

## Instructor-only solution and calibration

Part 1: under the explicitly declared binary coding (favourable=+1, unfavourable=-1, no neutral category), available mean=.5 and sampled mean=-.5. Interpreted feedback remains unmeasured. Bias direction is not identified without the forecast/update sequence and fitting model. Part 2: fixed alpha=.25 gives -.5 on both -2-error trials; alpha_low=.1 and alpha_high=.5 would give -.2 and -1 as an explicitly added rule. A finite multiplier cannot make an error-driven update nonzero at zero error. Part 3: A matched/favourable, error 0; B matched/unfavourable, 0; C mismatched/favourable, +4; D mismatched/unfavourable, -4; E matched/neutral, 0, outside a forced binary valence grid; F insufficient information, error undefined. A finite run of zeros is consistent with, but does not establish, B.3.

Score the published part allocations, keeping arithmetic errors separate from inference errors. Accept a specific unresolved conclusion when the record cannot decide. Remove this section from the student copy.

## Grade Bands (shared standard)

| Points | Band |
|---|---|
| 22-25 | Secure (85% and above) |
| 17-21 | Developing (65-84%) |
| 12-16 | Emerging (45-64%) |
| 0-11 | Not yet (below 45%): reteach, then reassess with a new case |

A failed gate requirement overrides the band. Bands are instructional conventions, not validated cut scores.
