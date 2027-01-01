# Session 16 — Six Predictions, One Error Rate
**Master's Year 1** · Validity, Identification and Replication · **Quarter 3** · **100 minutes**

| | |
|---|---|
| **Question** | Which of six preregistered Core predictions survive familywise error control? |
| **By the end** | Students compute the familywise error rate of uncorrected tests; apply Bonferroni and the Holm step-down procedure by hand; decide which tests belong in a family (the confirmatory tests of the claims the report will make, not manipulation checks or exploratory analyses); show with numbers why the family must be declared before the data; and say what a prediction that is not rejected does and does not mean. |
| **Source** | Core 4.1 Affective Salience and Persistent Thought (three bullets); Core 4.2 Belief-Congruent Perception (three bullets); Convention 12 |
| **Before** | [Session 15 — Trials Nested in People](Session_15_Trials_Nested_In_People.md) |
| **After** | [Session 17 — Supporting a Null](Session_17_Supporting_A_Null.md) |
| **Student material** | [Printout](Printouts/Session_16_Printout.md) · [Homework](Homework/Session_16_Homework.md) |
| **Materials** | Printout (the six Core 4.1/4.2 predictions numbered; Results WV-6 with each operation; Holm step table; two-family table; Results WV-6b; exit ticket); calculators; clean copies of the Core Edition |
| **Timing** | Reading Check 10 · Short Lecture 20 · Problem Lab 40 · Discussion 25 · Wrap-Up 5 = 100 minutes |

## The idea

Core 4.1 and 4.2 between them make six predictions, each introduced as a bullet. Core 4.1: "Persistence", "Bias under ambiguity", "Resolution through contradiction". Core 4.2: "Retrieval bias", "Simulation constraint", "Belief-consistent interpretation". A study that tests all six at α = .05 each has six chances to be wrong. If none of the six effects existed and the tests were independent, the chance of at least one false positive would be 1 − .95⁶ = .265. A report that then says "five of six Core predictions were supported" has protected none of its six claims at the level it implies.

- **Familywise error rate**: *the probability of at least one false positive across a declared family of tests.*
- **Family**: *the prespecified set of tests over which error is controlled.*
- **Holm procedure**: *sort p-values ascending; compare the i-th smallest with α/(m − i + 1); reject until the first failure, then stop.*

**Convention 12 (Holm).** α = .05; the family is the set of tests declared in the preregistration.

**Bonferroni and Holm.** Bonferroni tests every p-value against α/m; it keeps the familywise error rate at or below α. Holm starts with the same threshold for the smallest p-value and relaxes it one step at a time (α/m, then α/(m − 1), …, then α). It keeps the same familywise guarantee and never rejects fewer hypotheses than Bonferroni. The stopping rule is what keeps the guarantee: once a p-value fails its threshold, every larger p-value is retained, even one that would pass its own threshold.

**What a family is for.** A family is defined by the claim the report will make. If the report will say something about the six Core 4.1/4.2 predictions together, the six tests are one family. If it will make two separate claims — one about affect and persistence (Core 4.1), one about the belief prior (Core 4.2) — two families are defensible, but only if the preregistration declares them. Manipulation checks are not in the family: they test whether the design worked and enter the decision rule as checks (Session 13). Exploratory analyses are not in it either: they support no confirmatory claim. Choosing the family after seeing the p-values is a forking path; it lets the analyst choose the thresholds.

**What "not rejected" means.** A prediction that is not rejected under Holm is not supported at the familywise level. It has not been shown false. Showing that an effect is absent or negligible needs the equivalence logic of Session 17.

**The misunderstanding this session exists to prevent:** *"Five of six predictions were significant, so TFL was supported five times."*

## Reading Check (10 minutes)

**Assigned reading:** Core 4.1 Affective Salience and Persistent Thought (the three bullets); Core 4.2 Belief-Congruent Perception (the three bullets).

- **Why assigned:** these six bullets are the predictions WV-6 tests; deciding whether they form one claim or two decides the family.
- **What to notice:** the 4.1 bullets concern affective support, persistence and contradiction; the 4.2 bullets concern "stabilized priors" and ambiguous input. Two bullets (4.1's third and 4.2's third) both concern contradiction. None gives a size.
- **Preparation question:** Number the six predictions and decide whether they form one family.
- **Effort:** 20 minutes before class.

**In class (10 minutes).** Five minutes on the preparation question. *Strong answer:* P1 Persistence, P2 Bias under ambiguity, P3 Resolution through contradiction (Core 4.1); P4 Retrieval bias, P5 Simulation constraint, P6 Belief-consistent interpretation (Core 4.2). Whether they form one family depends on the claim the report will make: one claim about "the Core's predictions" means one family of six; two claims (affect and persistence; the belief prior) can mean two families, declared in advance. Some students answer "six families — they are six separate predictions". Ask what the report's abstract would then be allowed to say about TFL as a whole.

Five minutes on the opening problem (printout): 'If none of WV-6's six effects existed, and each test used α = .05, how likely is at least one significant result?' *Answer:* 1 − .95⁶ = .265, assuming independent tests. Most students guess .05 or .30; the point is that the answer is far from .05.

## Short Lecture (20 minutes)

**Script (about 6 minutes).** *Holm is a ladder. Put the p-values in order, smallest first. The bottom rung is strict, α divided by the number of tests; each rung up is a little easier. Climb while you pass. The first time you fail a rung, you stop, and everything above it stays unrejected, however good it looks. That last rule is not fussiness. It is what keeps the whole family's error at five per cent.*

### Worked example

**Results WV-6** (Dr Priya Saltmarsh, Corrie Vale Lab; invented; full table on the printout). WV-6 tested the six predictions in one Weather Vane session. Its preregistration declared all six as one family, Holm at α = .05.

| # | Core bullet | Operation in WV-6 | p |
|---|---|---|---|
| P1 | 4.1 Persistence | stakes (10 vs 1 point) on persistence run, flicker fixed | .004 |
| P2 | 4.1 Bias under ambiguity | longer persistence runs → more later fast-flicker displays read toward the prediction (within-person slope) | .019 |
| P3 | 4.1 Resolution through contradiction | after the vane settles opposite to the prediction, shorter persistence runs than after an uninformative ending | .041 |
| P4 | 4.2 Retrieval bias | after a 'prevailing wind' block (most winds from the west), recall of earlier trials favours west-wind trials | .27 |
| P5 | 4.2 Simulation constraint | under fast flicker after the prevailing-wind block, predictions shift toward west | .011 |
| P6 | 4.2 Belief-consistent interpretation | after the prevailing-wind block, a brief contrary flicker leaves west predictions unchanged more often than a sustained one | .032 |

| Rank i | Prediction | p | Holm threshold .05/(6 − i + 1) | Holm | Bonferroni (.0083) | Unadjusted (.05) |
|---|---|---|---|---|---|---|
| 1 | P1 | .004 | .0083 | reject | reject | reject |
| 2 | P5 | .011 | .0100 | fail — stop | retain | reject |
| 3 | P2 | .019 | .0125 | retain (stopped) | retain | reject |
| 4 | P6 | .032 | .0167 | retain | retain | reject |
| 5 | P3 | .041 | .0250 | retain | retain | reject |
| 6 | P4 | .27 | .0500 | retain | retain | retain |

**Stated answer.** Under the registered family, one prediction survives: P1 (Persistence). Bonferroni gives the same answer here; the unadjusted count is five. P2–P6 are not supported at the familywise level. That is not evidence that they are false.

### Non-example

After seeing these p-values, the analyst writes: 'The 4.2 bullets concern belief, a different construct, so our family is the three 4.1 tests.' Holm within {.004, .019, .041}, thresholds .0167, .025 and .05: all three rejected. The p-values and the procedure are identical to the worked example; only the moment the family was chosen differs. The registered family of six gives one supported prediction; the re-drawn family gives three. The argument about constructs may even be a good one, but made after the data it is a choice of thresholds, and it belongs in the next preregistration, not in this report.

## Problem Lab (40 minutes)

### Guided practice

(20 minutes, pairs.) **What if WV-6 had declared two families?** Suppose the preregistration had declared, before data, a Core 4.1 family (P1–P3) and a Core 4.2 family (P4–P6), each with Holm at α = .05. Pairs fill the two-family table on the printout; the support is the rung thresholds already written in for m = 3 (.0167, .025, .05) and the sentence starter "The report may say that ___ was supported with familywise error controlled at ___ within ___."

**Expected answers.**

| Family | Sorted p | Thresholds | Decisions |
|---|---|---|---|
| Core 4.1 (P1–P3) | .004, .019, .041 | .0167, .025, .05 | all three rejected (P1, P2, P3) |
| Core 4.2 (P4–P6) | .011, .032, .27 | .0167, .025, .05 | P5 rejected; .032 fails .025 → stop; P6 and P4 retained |

Four predictions survive, against one under the registered single family. Then three questions:
1. *What does each family's result license?* A claim about the Core 4.1 predictions with familywise error at .05, and a separate claim about Core 4.2 at .05.
2. *If all six effects were absent, what is the chance of at least one false positive somewhere in the report?* Up to 1 − .95² = .0975 for two independent families: each claim is protected, but a sentence pooling them ("four of six Core predictions held") is not.
3. *Which analysis does WV-6 report?* The registered one: one family of six, one prediction supported. The two-family analysis may appear only as a labelled sensitivity analysis, with the reason it was not the plan.

### Independent application

(15 minutes, alone.) **Results WV-6b** (Corrie Vale Lab; invented; on the printout). The same six predictions tested on WV-6's delayed-probe outcome, registered as a family of six, Holm at α = .05. The results table also lists two further tests: an arousal manipulation check (high-minus-low arousal, p = .62) and an exploratory stakes × baseline vane-reading accuracy interaction (p = .03). Tasks: (a) say which of the eight tests belong in the family and why; (b) apply Holm, Bonferroni and unadjusted testing; (c) write the sentence the report may write.

**Expected answers.**
- (a) The six prediction tests only. The arousal check is a manipulation check that enters the decision rule (Convention 8), not a claim about TFL. The interaction was not registered as confirmatory and supports no confirmatory claim.
- (b) Sorted: P1 .001, P5 .006, P2 .010, P6 .024, P3 .046, P4 .31. Holm thresholds .0083, .01, .0125, .0167, .025, .05: .001 ✓, .006 ✓, .010 ✓, .024 fails .0167 → stop. **Holm rejects 3** (P1, P5, P2). Bonferroni (.0083) rejects **2** (P1, P5). Unadjusted rejects **5**.
- (c) 'On the delayed-probe outcome, three of the six registered predictions (Persistence, Simulation constraint, Bias under ambiguity) were supported with familywise error controlled at .05 (Holm); the other three were not supported at that level. The arousal check is reported with the decision rule; the accuracy interaction is exploratory.'

Common errors: continuing up the ladder after the first failure (rejecting P6 because .024 < .025 at the next rung); putting the arousal check in the family; reporting "Holm rejected P5 because .006 < .0083" (the second rung is .01, though the decision is the same).

## Discussion (25 minutes)

**Prompt 1.** Holm rejected only P1 in WV-6. Did WV-6 show that the other five predictions are false?
*Expected reasoning:* No. Retaining a hypothesis means the data do not support the prediction at the familywise level; it does not show the effect is absent. P5's p of .011 is weak evidence against its null, just not strong enough for its rung. To say an effect is negligible, the study needs a SESOI and an equivalence check (Session 13's negligible region; Session 17). And the six tests were run in one session of one task, so even P1's success is a claim about this operation.
*Common wrong answer:* 'Holm showed that five of the six Core predictions fail.'
*Response:* 'Show me the interval that tells us P5's effect is negligible.' There is none on the sheet. Then ask which region of Session 13's template a retained P5 falls in: almost certainly inconclusive.

**Prompt 2.** Why not test each bullet in its own study, at α = .05 each, and avoid the correction altogether?
*Expected reasoning:* Six separate studies with six separate claims are six separate families, and each claim is protected at .05. But the problem moves rather than disappears: any later sentence that combines them ("the Core's predictions held in five of six studies") is again a claim over six tests and is not protected at .05. Separate studies are also more expensive and run on different samples. The honest rule is the same either way: decide which claims will be made, and control error over each claim's tests.
*Common wrong answer:* 'Then no correction is needed, so separate studies are more powerful and just as rigorous.'
*Response:* 'Each study is rigorous about its own claim. Who protects the claim that adds them up?' Write "5 of 6 studies" on the board and ask for the chance of at least one false positive across six studies with true nulls (.265 again).

**Prompt 3.** A reviewer asks WV-6 to put the arousal check and the exploratory interaction into the Holm family "to be safe". Should it?
*Expected reasoning:* No. The family is the set of confirmatory tests of the claims the report makes. Adding non-claims makes the thresholds stricter for the real tests (eight rungs instead of six), lowering their power for no protected claim. The arousal check already has a role: it decides, through the decision rule, whether a stakes effect can be credited to TFL rather than to the arousal-only account. Exploratory results are labelled as such. "Safe" means declaring the family before the data, not enlarging it.
*Common wrong answer:* 'More tests in the family is always more conservative, and conservative is always better.'
*Response:* 'Conservative about which error?' Point out that a stricter ladder raises the chance of missing real effects, which Session 14 counted as a cost. Then ask what claim the arousal check would be protecting.

## Wrap-Up (5 minutes)

**Exit ticket**
1. A registered family of three has p = .012, .030 and .045. How many does Holm reject?
2. Three independent tests at α = .05 each, all nulls true: the chance of at least one false positive?
3. Give one reason the family must be declared before the data.

**Answers**
1. Thresholds .0167, .025, .05: .012 rejected; .030 fails .025 → stop. **One.**
2. 1 − .95³ = **.143**.
3. Choosing the family after seeing p-values lets the analyst choose the thresholds (WV-6: one family gives 1 rejection; the 4.1-only family drawn afterwards gives 3).

Session 17 asks what it would take to show that an effect the Core predicts to be zero really is negligible.

## Support and extension

**Support.** Students who keep climbing after a failure: give them a printed ladder with a "STOP" box beside each rung and ask them to cross out every rung above the first failure before writing any decision. Students who confuse α/(m − i + 1) with α/i: have them write the rung thresholds out before sorting the p-values, from strictest (α/m) to loosest (α).

**Extension.** Show that Holm never rejects fewer hypotheses than Bonferroni: Bonferroni rejects exactly the p-values at or below α/m, and every one of those passes Holm's rungs, because each rung is at least α/m and the ladder cannot stop before them. Then explain why no set of p-values can make Holm reject anything when Bonferroni rejects nothing (the first rungs are the same), construct a set of four p-values for which Holm rejects all four and Bonferroni only one (for example .010, .016, .024, .049), and say what that set tells you about when the choice of procedure matters.

## Homework notes

**Homework 16 (Railway Signal Task, dataset RS-16; 10 points).** The RS-16 preregistration named four confirmatory tests as one family, Holm at α = .05: T1 contradicting route → shorter runs (Core 4.1 Resolution through contradiction), p = .014; T2 predictions under mist shift toward the trained route (Core 4.2 Simulation constraint), p = .004; T3 recall favours trained-route trials (Retrieval bias), p = .09; T4 a brief contrary signal leaves trained-route predictions unchanged (Belief-consistent interpretation), p = .011.

- **Task 1 (4 points).** Holm ladder (2): sorted .004 (T2), .011 (T4), .014 (T1), .09 (T3); thresholds .0125, .0167, .025, .05; .004 ✓, .011 ✓, .014 ✓, .09 fails .05 → retained. Holm rejects **3: T2, T4, T1** (1). Bonferroni (.0125) rejects **2** (T2, T4); unadjusted rejects **3** (1).
- **Task 2 (3 points).** The report's claim that 'Holm and the unadjusted analysis agree, so the correction made no difference and could have been skipped' is wrong because: the familywise guarantee belongs to the procedure across all the results the study could have produced, not to this one outcome (1); with four tests and all nulls true, unadjusted testing has a familywise error rate of 1 − .95⁴ = .185 (1); and the registered procedure is the one that gives the claims their confirmatory status, so it must be reported whether or not it changed anything (1).
- **Task 3 (3 points).** 'One family per outcome measure' defines families by convenience: a persistence family would mix tests of different Core predictions, and a claim about one prediction measured two ways would be split across families (1). The rule is to declare the family by the claim the report will make (1). Example declaration: 'The confirmatory family consists of the three tests of Core 4.1's bullets (stakes → persistence; persistence → bias; contradiction → shorter runs), Holm at α = .05; manipulation checks and all other analyses are outside the family and reported as checks or as exploratory' (1).
