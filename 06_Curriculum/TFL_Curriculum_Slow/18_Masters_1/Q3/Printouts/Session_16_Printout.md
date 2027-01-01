# Session 16 Printout — Six Predictions, One Error Rate
**Master's Year 1** · Validity, Identification and Replication · **Quarter 3** · **100 minutes**

Name: ______  Date: ______

## Reading check and opening problem

**Preparation question.** Number the six predictions in Core 4.1 and 4.2 and decide whether they form one family.

| # | Section | Bullet heading | One family, two, or six? Why? |
|---|---|---|---|
| P1 | Core 4.1 | Persistence | |
| P2 | Core 4.1 | Bias under ambiguity | |
| P3 | Core 4.1 | Resolution through contradiction | |
| P4 | Core 4.2 | Retrieval bias | |
| P5 | Core 4.2 | Simulation constraint | |
| P6 | Core 4.2 | Belief-consistent interpretation | |

**Opening problem.** If none of WV-6's six effects existed, and each test used α = .05, how likely is at least one significant result? (Assume independent tests.) ______

## Key idea

- **Familywise error rate** — the probability of at least one false positive across a declared family of tests.
- **Family** — the prespecified set of tests over which error is controlled.
- **Holm procedure** — sort p-values ascending; compare the i-th smallest with α/(m − i + 1); reject until the first failure, then stop.

Convention 12 (Holm): α = .05; the family is the set of tests declared in the preregistration.

Bonferroni: every p-value against α/m. Familywise error rate for m independent tests with all nulls true, unadjusted: 1 − (1 − α)^m.

**Holm rungs** (α = .05):

| m | Rung 1 | Rung 2 | Rung 3 | Rung 4 | Rung 5 | Rung 6 |
|---|---|---|---|---|---|---|
| 3 | .0167 | .025 | .05 | | | |
| 4 | .0125 | .0167 | .025 | .05 | | |
| 5 | .01 | .0125 | .0167 | .025 | .05 | |
| 6 | .0083 | .01 | .0125 | .0167 | .025 | .05 |

## Results WV-6 (Dr Priya Saltmarsh, Corrie Vale Lab; invented)

One Weather Vane session; the preregistration declared all six predictions as one family, Holm at α = .05.

| # | Core bullet | Operation in WV-6 | p |
|---|---|---|---|
| P1 | 4.1 Persistence | stakes (10 vs 1 point) on persistence run, flicker fixed | .004 |
| P2 | 4.1 Bias under ambiguity | longer persistence runs → more later fast-flicker displays read toward the prediction (within-person slope) | .019 |
| P3 | 4.1 Resolution through contradiction | after the vane settles opposite to the prediction, shorter persistence runs than after an uninformative ending | .041 |
| P4 | 4.2 Retrieval bias | after a 'prevailing wind' block (most winds from the west), recall of earlier trials favours west-wind trials | .27 |
| P5 | 4.2 Simulation constraint | under fast flicker after the prevailing-wind block, predictions shift toward west | .011 |
| P6 | 4.2 Belief-consistent interpretation | after the prevailing-wind block, a brief contrary flicker leaves west predictions unchanged more often than a sustained one | .032 |

## Worked example

| Rank i | Prediction | p | Holm threshold | Holm | Bonferroni (.0083) | Unadjusted (.05) |
|---|---|---|---|---|---|---|
| 1 | P1 | .004 | .0083 | reject | reject | reject |
| 2 | P5 | .011 | .0100 | fail — stop | retain | reject |
| 3 | P2 | .019 | .0125 | retain (stopped) | retain | reject |
| 4 | P6 | .032 | .0167 | retain | retain | reject |
| 5 | P3 | .041 | .0250 | retain | retain | reject |
| 6 | P4 | .27 | .0500 | retain | retain | retain |

Under the registered family: one prediction supported (P1). Unadjusted: five.

**Non-example.** After seeing the p-values, the analyst writes: 'The 4.2 bullets concern belief, a different construct, so our family is the three 4.1 tests.' Holm within {.004, .019, .041} rejects all three. What has changed, and why does it matter? ______________________________________________

## Practice — if WV-6 had declared two families

Suppose the preregistration had declared a Core 4.1 family (P1–P3) and a Core 4.2 family (P4–P6), each Holm at α = .05.

| Family | Sorted p | Thresholds | Decisions |
|---|---|---|---|
| Core 4.1 (P1–P3) | | .0167, .025, .05 | |
| Core 4.2 (P4–P6) | | .0167, .025, .05 | |

1. What does each family's result license? ______________________________________________
2. If all six effects were absent, what is the chance of at least one false positive somewhere in the report (independent families)? ______
3. Which analysis does WV-6 report, and where may the other appear? ______________________________________________

Starter: "The report may say that ___ was supported with familywise error controlled at ___ within ___."

## On your own — Results WV-6b (Corrie Vale Lab; invented)

The same six predictions, tested on WV-6's delayed-probe outcome; registered as one family of six, Holm at α = .05. The results table lists eight tests:

| Test | p |
|---|---|
| P1 Persistence | .001 |
| P2 Bias under ambiguity | .010 |
| P3 Resolution through contradiction | .046 |
| P4 Retrieval bias | .31 |
| P5 Simulation constraint | .006 |
| P6 Belief-consistent interpretation | .024 |
| Arousal manipulation check (high minus low) | .62 |
| Stakes × baseline vane-reading accuracy (exploratory) | .03 |

(a) Which tests belong in the family, and why? (b) Holm, Bonferroni and unadjusted decisions. (c) The sentence the report may write.

## Exit ticket

1. A registered family of three has p = .012, .030 and .045. How many does Holm reject?
2. Three independent tests at α = .05 each, all nulls true: the chance of at least one false positive?
3. Give one reason the family must be declared before the data.
