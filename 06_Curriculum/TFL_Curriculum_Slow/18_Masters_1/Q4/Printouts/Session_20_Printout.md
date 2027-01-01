# Session 20 Printout — Did It Replicate?
**Master's Year 1** · Validity, Identification and Replication · **Quarter 4** · **100 minutes**

Name: ______  Date: ______

## Reading check

Core 4.6, second paragraph: "Any public rendering of the loop should therefore be read only as one illustrative expression of the framework rather than as the framework itself. The present manuscript remains confined to the structural logic of TFL."

Is a public rendering the framework? What follows for replications?

______________________________________________________________

______________________________________________________________

## The studies (Five Harbours Replication Network; Dr Jonah Westerley, coordinator; invented)

**LC-O (original).** Between-person Lantern Corridor Task: a courier walks a corridor with red, green and blue doors; the lanterns dim at the 4-second mark; the participant types a sealed prediction of the exit door. *The 4-second window is a study convention; Core 4.6 requires fixed temporal windows but neither edition gives a length.* Stakes 1 or 10 points, **50 per group**. *Probes every 20 seconds — a study convention*, coded M / P / N blind, strict rule; persistence run of 2 or more (study convention). **Result: d = .58, SE .20.**

**LC-R.** LC-O's materials, conventions and analysis run at three network sites, **200 per group**. **Result: d = .16, SE .10.**

Which kind of replication is LC-R (Session 19 rule)? ______________

## Key idea

- **replication criterion** — the rule used to call a replication a success (significance in both; estimate inside the original's CI; estimate inside the prediction interval).
- **inverse-variance weight** — w = 1/SE².
- **pooled estimate (fixed effect)** — Σw·d / Σw, with SE = √(1/Σw).
- **prediction interval (replication)** — d_orig ± 1.96·√(SE_orig² + SE_rep²): where a replication estimate should fall if both studies estimate the same effect.

| Criterion (exact classroom definition) | The question it answers |
|---|---|
| **Significance in both:** each study's 95% CI (d ± 1.96·SE) excludes 0, same direction | Did each study, alone, detect an effect? |
| **Inside the original's CI:** the replication's estimate lies inside the original's 95% CI | Is the new estimate where the original says the effect lies? |
| **Inside the prediction interval:** the replication's estimate lies inside d_orig ± 1.96·√(SE_orig² + SE_rep²) | Are the two estimates compatible with one common effect? |

**Convention 14 (pooling and heterogeneity):** w = 1/SE²; pooled = Σw·d/Σw; SE = √(1/Σw); 95% CI = ±1.96·SE; prediction interval for a replication = d_orig ± 1.96·√(SE_orig² + SE_rep²); Q = Σw(d − pooled)², df = k − 1; I² = (Q − df)/Q, 0 if negative. Fixed-effect only.

**Convention 15 (rounding):** Correlations, d, reliabilities, SEs and CIs to two decimals (three where the comparison needs it); percentages to one decimal; I² to whole percent.

## Worked example — three criteria for LC-O and LC-R

| Criterion | Computation | Result |
|---|---|---|
| Significance in both | LC-O: .58 ± .392 → [.188, .972]. LC-R: .16 ± .196 → [−.036, .356] | fails |
| Inside the original's CI | .16 < .188 | fails |
| Inside the prediction interval | √(.20² + .10²) = .2236; 1.96 × .2236 = .438; .58 ± .438 → [.142, 1.018] | consistent |

**Non-example.** *'LC-R failed to replicate LC-O (p = .11), so the Lantern Corridor stakes effect is not real.'* What exactly is wrong?

______________________________________________________________

______________________________________________________________

## Practice — pool LC-O and LC-R, then write the verdict

| Study | d | SE | w = 1/SE² | w × d |
|---|---|---|---|---|
| LC-O | .58 | .20 | | |
| LC-R | .16 | .10 | | |
| Sum | | | | |

Pooled = ______  SE = ______  95% CI = [ ______ , ______ ]

Simple average of .58 and .16 = ______. Why is the pooled estimate different?

______________________________________________________________

**Verdict frame.** *By [criterion], LC-R [result]. LC-R's estimate [value, CI] is [compatible / not compatible] with LC-O's [value] (prediction interval [ , ]). If both estimate one effect, the pooled estimate is [value] (95% CI [ , ]). The network's registered criterion was [ ].*

______________________________________________________________

______________________________________________________________

## On your own — LC-R2

A fourth network site ran a second direct replication of LC-O with **102 per group**. **Result: d = 1.12, SE .14.**

| Criterion | Computation | Result |
|---|---|---|
| Significance in both | | |
| Inside the original's CI | | |
| Inside the prediction interval | | |

Pooled (LC-O with LC-R2) = ______  SE = ______  95% CI = [ ______ , ______ ]

Verdict (name the criterion; say whether the pooled estimate should be reported, and why):

______________________________________________________________

______________________________________________________________

## Exit ticket

Original d = .40 (SE .15); replication d = .25 (SE .15).

1. Is the replication inside the original's 95% CI?
2. Compute the prediction interval. Is .25 inside it?
3. Under which of the three criteria does this replication fail?
