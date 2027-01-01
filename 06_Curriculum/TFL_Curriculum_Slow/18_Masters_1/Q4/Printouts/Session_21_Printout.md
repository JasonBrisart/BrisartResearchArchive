# Session 21 Printout — Heterogeneity Across Sites
**Master's Year 1** · Validity, Identification and Replication · **Quarter 4** · **100 minutes**

Name: ______  Date: ______

## Reading check

Core 5.3. What must stay "followed with reasonable consistency" across sites? In a multi-site protocol, which elements decide that?

______________________________________________________________

______________________________________________________________

## OG-M (Five Harbours Replication Network; Dr Jonah Westerley, coordinator; invented)

Orchard Gate Task: a cart approaches a gate; the participant predicts which of three rows (east, middle, west) it will enter.

**Fixed by the network for all four sites:** stakes 1 or 10 points between person (89 per group per site); fog on every prediction trial (ambiguity held constant); *the 4-second window is a study convention; Core 4.6 requires fixed temporal windows but neither edition gives a length*; *probes every 20 seconds — a study convention*; blind M / P / N coding; persistence run of 2 or more (study convention); the analysis.

**Left to each site:** the partial-match rule (from the site's existing codebook; the network did not fix one).

**Convention 4 (partial-match rules):** "Strict: only a probe naming the same predicted outcome counts as a match. Lenient: a probe naming the same event with a different or unspecified outcome also counts. Both are study conventions."

| Site | Rule | d (stakes effect on persistence run) | SE |
|---|---|---|---|
| 1 | lenient | .40 | .15 |
| 2 | strict | .10 | .15 |
| 3 | lenient | .55 | .15 |
| 4 | strict | .05 | .15 |

## Key idea

- **heterogeneity** — variation among study or site estimates beyond what sampling error explains.
- **Q statistic** — Σw(d − pooled)², compared with df = k − 1.
- **I²** — (Q − df)/Q, set to 0 when Q < df: the share of variation attributed to real differences.
- **moderator** — a study or site feature (e.g. partial-match rule) that accounts for heterogeneity.

**Convention 14 (pooling and heterogeneity):** w = 1/SE²; pooled = Σw·d/Σw; SE = √(1/Σw); 95% CI = ±1.96·SE; prediction interval for a replication = d_orig ± 1.96·√(SE_orig² + SE_rep²); Q = Σw(d − pooled)², df = k − 1; I² = (Q − df)/Q, 0 if negative. Fixed-effect only.

**Convention 15 (rounding):** Correlations, d, reliabilities, SEs and CIs to two decimals (three where the comparison needs it); percentages to one decimal; I² to whole percent.

**Subgroup check (classroom procedure).** Split the sites by the candidate feature; compute Q inside each subgroup around that subgroup's own pooled estimate; add the within-subgroup Q values. Share of Q the feature accounts for = (total Q − sum of within-subgroup Q) ÷ total Q.

Core 5.3: "Between-person variation may be understood as differences in how readily simulations persist, how quickly they fade, and how strongly contradiction redirects them. Such differences remain meaningful only if the same underlying content and affective tendencies can still be followed with reasonable consistency."

## Worked example — Q and I² for OG-M

| Site | d | w | d − pooled | (d − pooled)² | w × (d − pooled)² |
|---|---|---|---|---|---|
| 1 | .40 | 44.44 | .125 | .015625 | 0.694 |
| 2 | .10 | 44.44 | −.175 | .030625 | 1.361 |
| 3 | .55 | 44.44 | .275 | .075625 | 3.361 |
| 4 | .05 | 44.44 | −.225 | .050625 | 2.250 |
| | | Σw = 177.78 | | | Q = 7.67 |

Pooled = .275 (SE .075; 95% CI [.128, .422]); df = 3; I² = (7.67 − 3)/7.67 = 61%.

**Non-example — imprecise sites.** The same four estimates, each with SE .40: Q = 6.25 × .1725 = 1.08, df = 3, so I² = 0. A report says *'I² = 0%: the sites agree.'* What exactly is wrong?

______________________________________________________________

______________________________________________________________

## Practice — split OG-M by rule

| Subgroup | Sites | Pooled | Within-subgroup Q |
|---|---|---|---|
| Lenient | | | |
| Strict | | | |
| | | Sum: | |

Share of Q the rule accounts for = ______ %

Starter: 'The rule accounts for ___ of Q, so ___; but because ___, the rule is not yet shown to be the cause.'

______________________________________________________________

Write the network's claim conditioned on the rule:

______________________________________________________________

## On your own — OG-M wave 2

The network let four new sites choose both the rule and the window (4 or 6 seconds). *The 6-second window is a study convention; Core 4.6 requires fixed temporal windows but neither edition gives a length.* Each site's SE is .12.

| Site | Window | Rule | d |
|---|---|---|---|
| 5 | 4 s | lenient | .44 |
| 6 | 4 s | strict | .06 |
| 7 | 6 s | lenient | .38 |
| 8 | 6 s | strict | .12 |

(a) Pooled estimate, Q, df, I²:

______________________________________________________________

(b) Split by window, then by rule:

| Split | Subgroup | Pooled | Within-subgroup Q |
|---|---|---|---|
| Window | 4 s | | |
| Window | 6 s | | |
| Rule | lenient | | |
| Rule | strict | | |

(c) Which feature accounts for the spread? What does wave 2 show that wave 1 could not?

______________________________________________________________

______________________________________________________________

## Exit ticket

1. Three sites have d = .20, .35 and .50, each with SE .10. Give the pooled estimate, Q, df and I².
2. Five sites, each with SE .45, give I² = 0%. May the report say the sites estimate one effect?
3. Which phrase in Core 5.3 must hold before site differences can be read as between-person differences?
