# Session 15 Printout — Trials Nested in People
**Master's Year 1** · Validity, Identification and Replication · **Quarter 3** · **100 minutes**

Name: ______  Date: ______

## Reading check and opening problem

**Preparation question.** Is "how readily simulations persist" a trial-level or a person-level claim?

______________________________________________________________

Core 5.3: "Between-person variation may be understood as differences in how readily simulations persist, how quickly they fade, and how strongly contradiction redirects them. Such differences remain meaningful only if the same underlying content and affective tendencies can still be followed with reasonable consistency."

**Opening problem.** WV-N's draft power section reads: 'We will collect 800 trials (40 participants × 20), so n = 400 trials per group, which gives power above .99 for our SESOI.' What is wrong with this, before any formula?

______________________________________________________________

## Key idea

- **Intraclass correlation (ICC)** — the share of trial-level variance that lies between participants.
- **Design effect** — 1 + (m − 1)·ICC, with m trials per participant.
- **Effective sample size** — total trials ÷ design effect.

**Formula card.**

| Quantity | Formula |
|---|---|
| ICC from variance components | between-participant variance ÷ (between + within) |
| Design effect | 1 + (m − 1) × ICC |
| Effective sample size | total trials ÷ design effect |
| Participants per group for a between-person comparison | n (Convention 10, single-trial SD units) × design effect ÷ m, rounded **up** at the last step |
| Reliability of a participant's mean of m trials (Convention 5 with k = m, r = ICC) | m × ICC ÷ (1 + (m − 1) × ICC) |
| Trial-level analysis false-positive rate (normal approximation) | 2 × (1 − Φ(1.96 ÷ √design effect)) |

Convention 10 (excerpt): between groups, n per group = 15.68/d² at power .80. The design effect applies to comparisons between people and to person-level quantities, not to within-person contrasts.

*This value is a study convention, not a manuscript value: neither edition gives thresholds.* (Applies to every reliability floor on this sheet.)

Normal table (excerpt): Φ(0.5) = .691, Φ(0.6) = .726, Φ(0.7) = .758, Φ(0.8) = .788.

## Design WV-N (Dr Priya Saltmarsh, Corrie Vale Lab; invented)

Between persons: 40 participants, 20 at each stake (1 or 10 points, set by the program's fixed schedule; participants never choose it), 20 fast-flicker trials each: 800 trials. Outcome: single-trial persistence run (strict rule). Pilot variance components for single-trial runs: **between participants .675; within participants 1.575**. Stakes SESOI: d = .36 in single-trial SD units. *The SESOI is this study's choice; the manuscripts give no magnitudes (tension 2).*

## Worked example

| Step | Working | Result |
|---|---|---|
| ICC | .675 / 2.25 | .30 |
| Design effect, 40 × 20 | 1 + 19 × .30 | 6.7 |
| Effective sample size | 800 / 6.7 | 119.4 (59.7 per group) |
| Design effect, 80 × 10 | 1 + 9 × .30 | 3.7 |
| Effective sample size | 800 / 3.7 | 216.2 (108.1 per group) |
| Independent trials needed per group | 15.68 / .1296 | 121.0 |
| Participants per group, m = 20 | 121.0 × 6.7 / 20 = 40.5 | 41 per group (1,640 trials) |
| Participants per group, m = 10 | 121.0 × 3.7 / 10 = 44.8 | 45 per group (900 trials) |

**Non-example: the trial-level analysis.** Entering all 800 trials as independent observations makes the standard error too small by √6.7 = 2.59. Normal approximation: false-positive rate 2(1 − Φ(0.757)) = .449. Simulation (20,000 simulated WV-N studies, no true effect, ICC .30, 20 per group × 20 trials): trial-level test significant in 45.1% of studies; test on participant means in 4.9%.

## Practice — spending WV-N's 800 trials

- **Aim A:** the stakes comparison at power .80 for d = .36 (single-trial units): at least 121.0 effective trials per group.
- **Aim B:** a Core 5.3 claim (how much participants differ in how readily the vane prediction persists, correlated with each participant's mean rated intensity): reliability of each participant's mean persistence run at least .70.

| Allocation | Design effect | Effective N (per group) | Reliability of a participant's mean | Aim A met? | Aim B met? |
|---|---|---|---|---|---|
| 40 × 20 | | | | | |
| 80 × 10 | | | | | |
| 100 × 8 | | | | | |
| 160 × 5 | | | | | |
| 200 × 4 | | | | | |

Which allocation meets both aims? ______ What does each aim pull toward? ______________________________________________

## On your own — Design WV-Nb (Corrie Vale Lab; invented)

1,200 trials; between persons, half the participants at each stake. Pilot variance components for single-trial persistence runs: **between participants .48; within participants 1.52**.
- **Aim A:** stakes comparison at d = .30 (single-trial units; study choice), power .80.
- **Aim B:** a Core 5.3 claim; reliability floor .80 (study convention).

| Allocation | Design effect | Effective N per group | Reliability |
|---|---|---|---|
| 30 × 40 | | | |
| 60 × 20 | | | |
| 120 × 10 | | | |
| 240 × 5 | | | |

(a) The ICC. (b) Complete the table. (c) Which allocation best serves each aim? (d) Does any allocation of the 1,200 trials serve both? If not, what must the preregistration say?

## Exit ticket

1. 25 participants × 12 trials, ICC .10: the design effect and the effective sample size.
2. True or false, with numbers: giving the same 25 people 24 trials each doubles the effective sample size.
3. Core 5.3 speaks of "how readily simulations persist". Trial-level or person-level claim, and what does that mean for allocating trials?
