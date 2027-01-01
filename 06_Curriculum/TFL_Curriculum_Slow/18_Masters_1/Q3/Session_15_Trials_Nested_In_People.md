# Session 15 — Trials Nested in People
**Master's Year 1** · Validity, Identification and Replication · **Quarter 3** · **100 minutes**

| | |
|---|---|
| **Question** | Do 800 trials from 40 people give 800 observations' worth of evidence? |
| **By the end** | Students compute the intraclass correlation from variance components, the design effect and the effective sample size for a design with many trials per person; show what an analysis that treats trials as independent does to the false-positive rate; turn a power calculation into participants for a nested design; compute the reliability of a participant's mean score with Spearman–Brown; and choose an allocation of a fixed number of trials that serves both a between-group comparison and a Core 5.3 claim about differences between people. |
| **Source** | Core 5.3 Generalizability and Individual Differences; Convention 5 (Spearman–Brown, from Session 3); Convention 10 (from Session 14) |
| **Before** | [Session 14 — Power by Hand](Session_14_Power_By_Hand.md) |
| **After** | [Session 16 — Six Predictions, One Error Rate](Session_16_Six_Predictions_One_Error_Rate.md) |
| **Student material** | [Printout](Printouts/Session_15_Printout.md) · [Homework](Homework/Session_15_Homework.md) |
| **Materials** | Printout (Design WV-N summary with variance components; formula card; worked-example step table; the trial-level analysis box; allocation table for 800 trials; Design WV-Nb; exit ticket); a calculator per student; clean copies of the Core Edition |
| **Timing** | Reading Check 10 · Short Lecture 20 · Problem Lab 40 · Discussion 25 · Wrap-Up 5 = 100 minutes |

## The idea

Every Weather Vane study collects many trials from each participant, and trials from the same person resemble each other: some people's predictions simply stay on their minds longer. When the comparison of interest is between people — each participant plays at one stake, or the claim is about how people differ — the 20th trial from a participant adds much less new information than a first trial from a new participant. Session 14's formula counted independent observations. Today converts trials into the number of independent observations they are worth.

- **Intraclass correlation (ICC)**: *the share of trial-level variance that lies between participants.*
- **Design effect**: *1 + (m − 1)·ICC, with m trials per participant.*
- **Effective sample size**: *total trials ÷ design effect.*

**What the design effect does.** With m trials from each person, the variance of a group mean is larger than it would be for the same number of independent trials, by exactly the design effect. So 800 trials from 40 people at ICC .30 (m = 20, design effect 6.7) estimate a between-person comparison about as precisely as 119 independent trials would. Two limits on its use. It applies to comparisons *between* people (each person in one condition, as in WV-N) and to person-level quantities. It does not apply in this form to within-person contrasts, where each person's own level drops out; that calculation is not used in this course, and Session 14's paired formula, applied to each participant's difference score, is the tool for those designs.

**Planning with it.** For this route the effect size must be in single-trial standard-deviation units (the difference divided by the SD of single-trial scores), because Convention 10's n then counts independent trials per group. Participants per group = n × design effect ÷ m, rounded **up** at the last step. (Rounding n up first is also accepted; the two never differ by more than one participant per group.) A d computed on participant means, like WV-2's in Session 14, is on a different scale and cannot go into this route without conversion; a plan must say which scale its SESOI is on.

**People need trials too.** If trial-to-trial variation within a person is treated as error, a single trial's reliability as a measure of that person's tendency is the ICC, and the mean of m trials has reliability m·ICC / (1 + (m − 1)·ICC). That is Spearman–Brown (Convention 5, Session 3) with k = m and r = ICC; it equals m·ICC divided by the design effect. Fewer trials per person buy effective sample size and cost person-level reliability.

**Why Core 5.3 cares.** Core 5.3: "Between-person variation may be understood as differences in how readily simulations persist, how quickly they fade, and how strongly contradiction redirects them. Such differences remain meaningful only if the same underlying content and affective tendencies can still be followed with reasonable consistency." "How readily simulations persist" describes people, not trials. A claim about it needs many people, and enough trials per person that each person's tendency is followed consistently. As in Session 3, reading "followed with reasonable consistency" as a reliability floor is this course's reading, and the floor is a study choice: *This value is a study convention, not a manuscript value: neither edition gives thresholds.*

**The misunderstanding this session exists to prevent:** *"more trials are more evidence, one for one."* Past a few trials per person, extra trials mostly re-measure the same people.

## Reading Check (10 minutes)

**Assigned reading:** Core 5.3 Generalizability and Individual Differences.

- **Why assigned:** it is the Core's only statement about differences between people, and it already contains a measurement condition ("followed with reasonable consistency").
- **What to notice:** the three dimensions of variation ("how readily simulations persist, how quickly they fade, and how strongly contradiction redirects them") are all properties of a person across many cycles; the second sentence makes those differences "meaningful only if" they can be followed consistently.
- **Preparation question:** Is "how readily simulations persist" a trial-level or a person-level claim?
- **Effort:** 15 minutes before class.

**In class (10 minutes).** Four minutes on the preparation question. *Strong answer:* person-level. It describes a tendency a person shows across many trials, so it is estimated from each person's trials and compared across people; it needs many people, and each person's estimate must be consistent enough to compare. A student who says "trial-level, because persistence is measured on each trial" has confused the measurement with the claim; ask what one trial could say about how readily *a person's* simulations persist.

Six minutes on the opening problem (printout). WV-N's draft power section reads: 'We will collect 800 trials (40 participants × 20), so n = 400 trials per group, which gives power above .99 for our SESOI.' Pairs write what is wrong before seeing any formula. *Expected:* the 400 trials in a group come from only 20 people, and a person's trials are not independent; the real precision is much lower than 400 independent trials would give. (At n = 400 independent trials per group, Φ(.36 × √200 − 1.96) = Φ(3.13), above .99: the arithmetic is right, the counting is wrong.)

## Short Lecture (20 minutes)

**Script (about 6 minutes).** *Split the variation in single-trial persistence runs into two parts: how much people differ from each other, and how much one person varies from trial to trial. The ICC is the first part's share. If it is zero, a person's trials are as different as strangers' and every trial counts fully. If it is one, a person gives the same score every time, and twenty trials are worth exactly one. Real tasks sit in between, and the design effect tells you where.*

### Worked example

**Design WV-N** (Dr Priya Saltmarsh, Corrie Vale Lab; invented; summary on the printout). Between persons: 40 participants, 20 at each stake (1 or 10 points, set by the program's fixed schedule), 20 fast-flicker trials each, 800 trials in all. Outcome: single-trial persistence run (strict rule). Pilot variance components for single-trial runs: between participants .675, within participants 1.575. The stakes SESOI is d = .36 in single-trial SD units. *The SESOI is this study's choice; the manuscripts give no magnitudes (tension 2).*

| Step | Working | Result |
|---|---|---|
| ICC | .675 / (.675 + 1.575) = .675 / 2.25 | **.30** |
| Design effect, 40 × 20 | 1 + 19 × .30 | **6.7** |
| Effective sample size | 800 / 6.7 | **119.4** (59.7 per group) |
| Design effect, 80 × 10 (same 800 trials) | 1 + 9 × .30 | **3.7** |
| Effective sample size | 800 / 3.7 | **216.2** (108.1 per group) |
| Independent trials needed per group (Convention 10) | 15.68 / .36² = 15.68 / .1296 | 121.0 |
| Participants per group at m = 20 | 121.0 × 6.7 / 20 = 40.5 | 41 per group (1,640 trials) |
| Participants per group at m = 10 | 121.0 × 3.7 / 10 = 44.8 | 45 per group (900 trials) |

**Stated answer.** No: 800 trials from 40 people carry about as much information about the stakes comparison as 119 independent trials. The same 800 trials from 80 people carry about 216. To reach the SESOI with power .80, WV-N needs 41 participants per group at 20 trials each (1,640 trials) or 45 per group at 10 trials each (900 trials): more people, fewer trials, and far fewer trials in total.

### Non-example

The draft's analysis plan: test the stakes difference with all 800 trials entered as independent observations. Only the unit of analysis differs from a test on participant means. The trial-level test's standard error is too small by a factor of √6.7 = 2.59, so it calls far too many null results significant. Normal approximation: the actual false-positive rate is 2(1 − Φ(1.96 / √6.7)) = 2(1 − Φ(0.757)) = **.449**. Simulation (method: 20,000 simulated WV-N studies with no true stakes effect, ICC .30, 20 participants per group × 20 trials, normally distributed scores): the trial-level test was significant in **45.1%** of studies, and a test on participant means in **4.9%**. A plan that counts trials as people does not merely overstate power; it manufactures effects.

## Problem Lab (40 minutes)

### Guided practice

(20 minutes, pairs.) **Spending WV-N's 800 trials.** Corrie Vale has two aims for the same study. **Aim A:** the stakes comparison at power .80 for d = .36 (single-trial units), which needs at least 121.0 effective trials per group. **Aim B:** a Core 5.3 claim — how much participants differ in how readily the vane prediction persists, correlated with each participant's mean rated intensity — which needs each participant's mean persistence run to have reliability of at least .70 (*This value is a study convention, not a manuscript value: neither edition gives thresholds.*). Pairs complete the allocation table on the printout; the support is the two formulas, written above the table, and the column headings.

**Expected table** (ICC .30; 800 trials, half the participants at each stake):

| Allocation | Design effect | Effective N (per group) | Reliability of a participant's mean | Aim A (≥ 121.0 per group) | Aim B (≥ .70) |
|---|---|---|---|---|---|
| 40 × 20 | 6.7 | 119.4 (59.7) | .90 | no | yes |
| 80 × 10 | 3.7 | 216.2 (108.1) | .81 | no | yes |
| 100 × 8 | 3.1 | 258.1 (129.0) | .77 | yes | yes |
| 160 × 5 | 2.2 | 363.6 (181.8) | .68 | yes | no |
| 200 × 4 | 1.9 | 421.1 (210.5) | .63 | yes | no |

**Expected conclusion.** 100 participants × 8 trials is the only allocation of 800 trials that meets both aims. Ask pairs to say in one sentence what each aim pulls toward (A toward more people, B toward more trials per person) and why Aim B does not simply want the most trials possible: past the floor, extra trials buy reliability Aim B does not need, at the cost of people that both aims do need.

### Independent application

(15 minutes, alone.) **Design WV-Nb** (Corrie Vale Lab; invented; on the printout). A larger study: 1,200 trials; pilot variance components for single-trial persistence runs: between participants .48, within participants 1.52. Aim A: stakes comparison at d = .30 (single-trial units; study choice), power .80. Aim B: a Core 5.3 claim with a reliability floor of .80 (study convention). Candidate allocations: 30 × 40, 60 × 20, 120 × 10, 240 × 5. Tasks: (a) the ICC; (b) design effect, effective sample size per group and reliability for each allocation; (c) which allocation best serves each aim; (d) whether any allocation of the 1,200 trials serves both, and what the preregistration must then say.

**Expected answers.**
- (a) .48 / 2.00 = **.24**.
- (b)

| Allocation | Design effect | Effective N per group | Reliability |
|---|---|---|---|
| 30 × 40 | 10.36 | 57.9 | .93 |
| 60 × 20 | 5.56 | 107.9 | .86 |
| 120 × 10 | 3.16 | 189.9 | .76 |
| 240 × 5 | 1.96 | 306.1 | .61 |

- (c) Aim A needs 15.68 / .09 = 174.2 effective trials per group: 120 × 10 and 240 × 5 qualify; 240 × 5 gives the most, 120 × 10 is the better choice if person scores matter at all. Aim B: 30 × 40 and 60 × 20 meet .80; 60 × 20 has twice as many people, so it serves a between-person claim better.
- (d) No allocation of 1,200 trials meets both: 60 × 20 gives only 107.9 per group; 120 × 10 gives reliability .76. The preregistration must either name one aim primary and state the other's limitation in advance, or budget more trials. For example, 53 participants per group × 13 trials (1,378 trials) gives reliability 3.12 / 3.88 = .80 and 689 / 3.88 = 177.6 effective trials per group. Credit any correctly computed design that meets both, or a clearly stated priority.

Common errors: dividing total trials by m instead of the design effect; using the 1,200 total instead of the per-group figure against the per-group target; treating the reliability floor as a manuscript requirement.

## Discussion (25 minutes)

**Prompt 1.** Why not run 800 participants × 1 trial? The design effect is 1 and the effective sample size is 800.
*Expected reasoning:* For Aim A alone, more people and fewer trials always raise the effective sample size, so the logic points that way, up to the cost of recruiting people. But a single trial gives each person a score with reliability .30 (the ICC), so Aim B — any Core 5.3 claim about how people differ — becomes impossible: correlations with person-level measures would be attenuated toward zero (Session 3's ceiling √(.30 × r_yy)). And one trial per person cannot separate a person's tendency from that trial's accidents. The best allocation depends on which claims the study will make, which is why it belongs in the preregistration.
*Common wrong answer:* 'Yes — the design effect says trials are wasteful, so one trial each is optimal.'
*Response:* 'Optimal for which claim?' Put the 800 × 1 row next to Aim B's floor. Then ask what Core 5.3's "followed with reasonable consistency" could mean for a person measured once.

**Prompt 2.** WV-N's ICC of .30 came from a pilot of 24 people. Suppose the true ICC is .40. What happens to the 100 × 8 plan?
*Expected reasoning:* The design effect becomes 1 + 7 × .40 = 3.8, so the effective sample size per group falls from 129.0 to 400 / 3.8 = 105.3, below the 121.0 that Aim A needs: the study is underpowered by its own standard. (Reliability rises, to 3.2 / 3.8 = .84, so Aim B is safer.) The ICC is itself an estimate, and a small pilot estimates it loosely. A plan should show what happens across a plausible range of ICCs, or plan on a conservative value and say so.
*Common wrong answer:* 'Nothing important; the ICC is a property of the task, so the pilot's value is the value.'
*Response:* 'How many people did the pilot have?' Then ask how well a pilot of 24 estimated d in Session 14. The same humility applies to every planning value.

**Prompt 3.** Does the design effect apply to a Weather Vane study in which every participant plays both stakes?
*Expected reasoning:* Not in this form. When each participant contributes to both conditions, stable differences between people cancel in the within-person contrast, so the between-person part of the variance that drives the design effect does not inflate that contrast's error. The tool there is Session 14's paired formula, applied to each participant's high-minus-low difference: n participants = 7.84 / dz², with dz on the scale of those differences. The design effect still matters for anything person-level in that study, such as a Core 5.3 claim.
*Common wrong answer:* 'It applies whenever trials are nested in people.'
*Response:* 'What does the ICC measure?' Variation between people. 'What happens to that variation when you subtract a person's low-stakes mean from their high-stakes mean?' Let the class see that it subtracts out.

## Wrap-Up (5 minutes)

**Exit ticket**
1. 25 participants × 12 trials, ICC .10: the design effect and the effective sample size.
2. True or false, with numbers: giving the same 25 people 24 trials each doubles the effective sample size.
3. Core 5.3 speaks of "how readily simulations persist". Trial-level or person-level claim, and what does that mean for allocating trials?

**Answers**
1. 1 + 11 × .10 = **2.1**; 300 / 2.1 = **142.9**.
2. False: 1 + 23 × .10 = 3.3; 600 / 3.3 = 181.8, only 1.27 times 142.9.
3. Person-level: it needs many people, each measured with enough trials to be followed consistently (a declared reliability floor).

Session 16 turns from how many observations a test has to how many tests a claim has.

## Support and extension

**Support.** Students who lose track of units should label every number "trials", "effective trials" or "participants" as they write it, and every comparison "per group" or "total". For students who find the design effect abstract: compute it for ICC 0 and ICC 1 first (1 and m), then place .30 between.

**Extension.** Using WV-Nb's ICC of .24, find the allocation with the fewest total trials that meets both aims (reliability ≥ .80; at least 174.2 effective trials per group). Show that 13 trials per person is the shortest that meets the floor (12 gives .79), and that 53 per group then suffices, for 1,378 trials. Then argue whether the lab should prefer it to 60 × 20 plus a stated limitation on Aim A.

## Homework notes

**Homework 15 (Railway Signal Task, dataset RS-15; 10 points).** Between persons, stakes 1 or 5 tokens; 960 trials; pilot variance components for single-trial persistence runs: between participants .42, within .78. Aim A: stakes comparison at d = .38 in single-trial units (study choice), power .80. Aim B: a Core 5.3 claim with a reliability floor of .80 (study convention).

- **Task 1 (3 points).** ICC = .42 / 1.20 = **.35** (1). For the team's draft, 24 × 40: design effect 1 + 39 × .35 = **14.65**; effective sample size 960 / 14.65 = **65.5** (1). False-positive rate of a trial-level analysis, normal approximation: 2(1 − Φ(1.96 / √14.65)) = 2(1 − Φ(0.51)) ≈ **.61** (1; accept .60–.62 from the table).
- **Task 2 (4 points).** Table (1 for the design effects and effective sizes, 1 for the reliabilities):

| Allocation | Design effect | Effective N per group | Reliability |
|---|---|---|---|
| 48 × 20 | 7.65 | 62.7 | .92 |
| 96 × 10 | 4.15 | 115.7 | .84 |
| 120 × 8 | 3.45 | 139.1 | .81 |
| 160 × 6 | 2.75 | 174.5 | .76 |

Aim A needs 15.68 / .1444 = 108.6 effective trials per group: 96 × 10, 120 × 8 and 160 × 6 qualify (1). Both aims: 96 × 10 and 120 × 8; a choice of either with a reason (120 × 8 for more people; 96 × 10 for a margin above the floor) earns the last point (1).
- **Task 3 (3 points).** At m = 8: 108.6 × 3.45 / 8 = 46.8 → **47 per group** (94 participants, 752 trials) (2: 1 for the working, 1 for rounding up and the unit). Why more trials per person cannot replace people here: at ICC .35 the design effect grows almost in step with m, so doubling trials adds little effective sample (for the same 24 people, 20 trials each give 480 / 7.65 = 62.7 effective trials and 40 trials each give 960 / 14.65 = 65.5) (1).
