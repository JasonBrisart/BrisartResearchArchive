# Session 17 — Supporting a Null
**Master's Year 1** · Validity, Identification and Replication · **Quarter 3** · **100 minutes**

| | |
|---|---|
| **Question** | What would it take to support Core 2.3's claim that affect "does not alter integration weighting"? |
| **By the end** | Students state which Core sentence predicts zero and zero of what; carry out an equivalence test from a 90% interval and prespecified bounds; convert between 90% and 95% intervals through the standard error; give the three-way verdict of Convention 13 (with "different but negligible" where the numbers give it); write a bounded conclusion about Core 2.3 that names the operation, the bound and what the result leaves open; and explain why bounds chosen after the data, or a switch to the second Core 2.1 table after the data, cannot earn the verdict. |
| **Source** | Core 2.3 Affective Salience as Gain Control; Core 2.5 Core Integration and Persistence Structure; Core 2.1 Core Variables (both tables: source tension 1, taught in Session 10); Convention 13; Convention 16 |
| **Before** | [Session 16 — Six Predictions, One Error Rate](Session_16_Six_Predictions_One_Error_Rate.md) |
| **After** | [Session 18 — Deviations and Stopping](Session_18_Deviations_And_Stopping.md) |
| **Student material** | [Printout](Printouts/Session_17_Printout.md) · [Homework](Homework/Session_17_Homework.md) |
| **Materials** | Printout (the Core 2.3, 2.5 and 2.1 passages; the WV-E design card; Studies WV-E1 and WV-E2 results; interval-conversion frame; verdict line diagram; Study WV-E3; exit ticket); calculators; clean copies of the Core Edition |
| **Timing** | Reading Check 10 · Short Lecture 20 · Problem Lab 40 · Discussion 25 · Wrap-Up 5 = 100 minutes |

## The idea

Most of this course's predictions say an effect should exist. Core 2.3 says one should not. "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting." Core 2.5 restates it as a relation: "Affective state is deliberately absent from this relation." A study of this claim is a study of a null, and a null cannot be supported by failing to find something. "Not significant" is what an absent effect produces, and it is also what a small study produces whatever the truth. Session 13 already used the remedy in its negligible region; today develops it.

- **Equivalence test (two one-sided tests)**: *concluding an effect lies inside ±bound when the whole 90% CI lies inside the bounds (each one-sided test at α = .05).*
- **Equivalence bounds**: *the prespecified ±limits, set from the SESOI, inside which an effect is treated as negligible.*
- **Inconclusive result**: *a result that is neither significantly different from zero nor inside the equivalence bounds.*

**Convention 13 (equivalence).** *Equivalent if the 90% CI lies wholly inside ±bound; different if the 95% CI excludes 0; otherwise inconclusive. Bounds come from the prespecified SESOI.* Both can hold: a precise study can show a small effect that is reliably non-zero and still inside the bounds, reported as **"different but negligible"**. As in Session 13's template, it counts with the negligible results, because the study declared effects inside the bounds too small to matter for its claim.

**Why 90%.** The equivalence test is two one-sided tests: is the effect reliably above the lower bound, and reliably below the upper bound? Each is run at α = .05, and an interval that excludes both bounds at that level is the 90% interval. To move between the two intervals, go through the standard error: SE = (half-width of the 90% CI) / 1.645, and the 95% CI is the estimate ± 1.96 × SE.

**Zero of what.** The Core's null concerns integration within a cycle: with Input(t), Minfo(t) and Sim(t) held fixed, changing E(t) should not change the integrated state. Session 10 called this the specification target: Core 2.5's `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`, with persistence depending on E(t). Operationally, a study holds the display, the primed memory and the sealed prediction fixed, raises affective intensity, and looks for a shift in interpretation *in the same window*. The same rule predicts that E(t) *does* matter later, through persistence ("Its role is restricted to determining whether simulated content remains active across temporal windows or is released, replaced, or allowed to decay", Core 2.3). An effect three windows later tests a different sentence.

**Tension 1, again.** The second Core 2.1 table says: "The current state reflects the best available integration of input, memory, simulation, and affect." The first table marks E(t) "Persistence control only — not an integration input", and Core 2.3 and 2.5 exclude affect from integration. An equivalence result supports the Core 2.3/2.5 rule, at the declared bound, for that operation; it does not remove the tension from the text. A "different" result counts against the rule the study declared as its target, and the table's wording is not a second rule the study may switch to after the data.

**Bounds come before data, and from the SESOI.** Convention 16: *The SESOI is this study's choice; the manuscripts give no magnitudes (tension 2).* Core 2.3's "does not alter" has no tolerance attached. So no study can show what the Core literally says, an effect of exactly zero. It can show only that any effect is smaller than a bound the study chose and defended in advance.

**The misunderstanding this session exists to prevent:** *"No significant effect of E(t) on immediate interpretation confirms Core 2.3."*

## Reading Check (10 minutes)

**Assigned reading:** Core 2.3 Affective Salience as Gain Control; Core 2.5 Core Integration and Persistence Structure (the relation, the persistence condition and the paragraph that follows them).

- **Why assigned:** these are the Core sentences that predict a zero; an equivalence study must name which one it tests and zero of what.
- **What to notice:** "exclusively as a persistence condition"; "does not alter integration weighting"; "Affective state is deliberately absent from this relation"; and the compact form, which "is offered only as a notational summary of what the preceding subsections already state in full" (Core 2.5).
- **Preparation question:** Which Core sentence predicts zero, and zero of what?
- **Effort:** 20 minutes before class.

**In class (10 minutes).** Four minutes on the preparation question. *Strong answer:* Core 2.3's "does not contribute representational content to the integrated state and does not alter integration weighting" (restated in Core 2.5: "Affective state is deliberately absent from this relation"). Zero change in the integrated state — operationally, in same-window interpretation — when only affective intensity changes and input, retrieved memory and the active simulation are held fixed. A student who answers "zero effect of affect on persistence" has the sentence backwards: persistence is exactly where the Core says affect *does* act. Ask them to read the first sentence of Core 2.3 aloud.

Six minutes on the opening problem (printout). Study WV-E2 reports 'no significant effect of stakes on same-window interpretation (p > .05)' and its draft discussion says 'this confirms Core 2.3'. Pairs write the one question they would ask first. *Expected:* how wide is the interval — could the study have detected an effect that matters? Keep the answers; they set up the worked example.

## Short Lecture (20 minutes)

**Script (about 6 minutes).** *Draw a number line. Mark −6 and +6: those are the study's bounds, chosen before data. Now draw the 90% interval as a bar. If the whole bar sits between the marks, the effect is negligible: equivalent. Separately, ask whether the 95% bar crosses zero: if it does not, the effect is different from zero. Four outcomes: equivalent; different; both, which is different but negligible; neither, which is inconclusive. Only the first and third support the null at the bound.*

### Worked example

**Studies WV-E1 and WV-E2** (Dr Priya Saltmarsh, Corrie Vale Lab; invented; design card on the printout). Within each participant, test trials hold the vane display, the primed memory card (a weather note read before the trial) and the sealed prediction (assigned by the program on test trials) fixed; only the stakes change, 1 or 10 points, which the manipulation check shows raises rated intensity (E1: 5.2 against 3.1; E2: 5.0 against 3.2 on the 1–7 scale). Outcome: within the 5-second window, the share of ambiguous gust readings that point toward the sealed prediction. Effect: high-stakes minus low-stakes share, in percentage points. Bounds ±6: Corrie Vale's practice runs show the same participant's score moving by up to about 5 points between two identical blocks, and the lab treats shifts inside ±6 as too small to read as a change in integration. *The SESOI is this study's choice; the manuscripts give no magnitudes (tension 2).* E1 tested 96 participants; E2 tested 40.

**WV-E1.** Estimate 1.5 points; 90% CI [−2.1, 5.1].

| Step | Working | Result |
|---|---|---|
| Inside ±6? | −2.1 > −6 and 5.1 < 6 | yes: **equivalent** |
| Standard error | (5.1 − (−2.1)) / 2 / 1.645 = 3.6 / 1.645 | 2.19 |
| 95% CI | 1.5 ± 1.96 × 2.19 | [−2.79, 5.79] |
| Different from 0? | the 95% CI includes 0 | no |
| Verdict (Convention 13) | equivalent, not different | **equivalent** |

**Bounded conclusion.** 'With input, primed memory and the sealed prediction held fixed, raising stakes (which raised rated intensity) shifted same-window interpretation by between −2.1 and +5.1 points (90% CI), inside the prespecified ±6. This supports Core 2.3's claim that affective intensity "does not alter integration weighting", for this operation and at this bound. It does not show a shift of exactly zero, says nothing about shifts smaller than 6 points, and does not bear on effects in later windows, where the Core predicts affect does act.'

### Non-example

**WV-E2.** Estimate 1.6 points; 90% CI [−4.0, 7.2]; SE = 5.6 / 1.645 = 3.40; 95% CI 1.6 ± 6.67 = [−5.07, 8.27]. Not different (the 95% CI includes 0), and **not equivalent**: the 90% interval crosses +6. Verdict: **inconclusive**. The draft discussion's 'no significant effect, so Core 2.3 is confirmed' is exactly the misunderstanding: WV-E2's interval is compatible with shifts as large as 7.2 points in one direction and 4.0 in the other.

The two studies differ in one feature only, the width of the interval (E2 had 40 participants against E1's 96). The estimates, 1.5 and 1.6, are for practical purposes the same: re-centre E2's interval on 1.5 and it becomes [−4.1, 7.1], which still crosses +6. The width decides the verdict.

## Problem Lab (40 minutes)

### Guided practice

(20 minutes, pairs.) Three tasks on the E1/E2 pair, with the verdict number line and the conversion frame on the printout.

1. **What would E2 need?** For the same estimate (1.6) to count as equivalent, the 90% half-width must be at most 6 − 1.6 = 4.4, so SE ≤ 4.4 / 1.645 = 2.67. E2's SE is 3.40. Standard errors shrink with √n, so E2 needs (3.40 / 2.67)² = 1.62 times as many participants: about **65 instead of 40**, if the spread of scores stayed the same. Point out that this is a check on precision, not a plan: a plan would size the study before data, for a true effect of zero (Session 14's logic applied to two bounds).
2. **Bound-shopping.** After seeing E2, a colleague suggests the bounds 'should really have been ±8, since 6 was arbitrary anyway'. Under ±8, E2's 90% CI [−4.0, 7.2] lies inside: "equivalent". Pairs explain why that verdict is worthless. *Expected:* bounds chosen after seeing the interval can always be widened to contain it, so the test can no longer fail. The bound was a declared, defended study choice (Convention 13: "Bounds come from the prespecified SESOI"); a better bound belongs in the next preregistration, with its reason.
3. **Which Core passage?** Pairs complete the table: for each verdict, what does it say about Core 2.3/2.5, and about the second Core 2.1 table's sentence?

| Verdict | Core 2.3 / 2.5 rule (the declared target) | "reflects the best available integration of input, memory, simulation, and affect" (Core 2.1, second table) |
|---|---|---|
| Equivalent (E1) | supported at ±6 for this operation | not contradicted outright (the table gives no size either), but the result fits the rule, not a literal reading of the table |
| Inconclusive (E2) | neither supported nor contradicted | nothing |
| Different, not negligible (hypothetical) | counts against the declared rule | fits a literal reading of the table; that is evidence that tension 1 matters, not a rescue |

Support: the starter "Within ___ (operation), with ___ held fixed, the shift lay between ___ and ___ (90% CI), so ___; this does not show ___."

### Independent application

(15 minutes, alone.) **Study WV-E3** (Corrie Vale Lab; invented; on the printout). The same design with 340 participants. Estimate 3.1 points; 90% CI [1.2, 5.0]; bounds ±6; rated intensity 5.3 against 3.0. Tasks: (a) the standard error and 95% CI; (b) the Convention 13 verdict; (c) a bounded conclusion about Core 2.3; (d) one feature of the design to check before believing the 3-point shift is about integration at all.

**Expected answers.**
- (a) SE = 1.9 / 1.645 = **1.15**; 95% CI 3.1 ± 2.26 = **[0.84, 5.36]**.
- (b) Equivalent (90% CI inside ±6) **and** different (95% CI excludes 0): **different but negligible**, counted with the negligible results.
- (c) 'Raising stakes produced a reliable but small same-window shift of about 3 points (95% CI 0.84 to 5.36), wholly inside the prespecified ±6. At the declared bound this supports Core 2.3's "does not alter integration weighting" for this operation; it also shows the shift is not exactly zero, which the study's bound treats as negligible and which Core 2.3, stating no tolerance, cannot be tested against more finely than the bound allows.'
- (d) Any check that the manipulation changed only affective intensity: for example, whether the 10-point screen differed visually from the 1-point screen (a change in Input(t)), or whether high stakes changed how carefully participants read the gust indicator (effort). If either moved, the shift may not be an effect of E(t) on integration at all.

Common errors: reporting "equivalent" alone and missing the "different" half; reading the reliable non-zero shift as refuting Core 2.3 (the study declared shifts inside ±6 negligible); computing the 95% CI with 1.645.

## Discussion (25 minutes)

**Prompt 1.** WV-E1 is equivalent at ±6. Has Core 2.3's "does not alter integration weighting" been confirmed?
*Expected reasoning:* Supported, within limits that must be stated. The result shows that any same-window shift in this operation is smaller than 6 points; it cannot show exactly zero, which is what the Core's sentence says, because no finite study can. The bound is the study's choice (tension 2): a reader with a stricter bound may find the question still open. The conclusion also rests on the manipulation (stakes raised rated intensity, but did they raise only intensity?), on the operation (one task, one interpretation measure) and on the sample. "Confirmed" is too strong; "supported at ±6 for this operation" is accurate.
*Common wrong answer:* 'Yes — equivalence is exactly what Core 2.3 predicts, so it is confirmed.'
*Response:* 'Equivalence to within what?' Ask for the number. Then ask whether a study with bounds of ±1 and the same data would also call it equivalent (no: the 90% CI reaches 5.1). The verdict belongs to the bound.

**Prompt 2.** After seeing WV-E2, a colleague argues that ±8 would have been a perfectly reasonable bound, so E2 should be reported as equivalent at ±8. What is wrong with that, if ±8 really is reasonable?
*Expected reasoning:* Reasonableness is not the issue; timing is. A bound chosen after seeing the interval can always be made wide enough to contain it, so the equivalence test can no longer fail and its verdict carries no information. The bound must come from the prespecified SESOI (Convention 13). If ±8 is better justified, the lab should say so and use it in its next preregistered study; E2's verdict at its registered bound stays inconclusive. Session 18 will classify this kind of change as a deviation.
*Common wrong answer:* 'If ±8 is defensible on its own merits, it does not matter when it was chosen.'
*Response:* 'Then tell me a result E2 could have produced that ±8, chosen after the data, would have called not equivalent.' There is none: the colleague would simply have chosen ±9. Let the class name that as the problem.

**Prompt 3.** Suppose a WV-E study had found a large same-window shift: +9 points, 95% CI [4, 14]. Could TFL be defended by pointing to the second Core 2.1 table, which says the current state "reflects the best available integration of input, memory, simulation, and affect"?
*Expected reasoning:* Not as a defence of the study's claim. The study declared its specification target in advance: Core 2.3 and 2.5's rule, under which affect is "deliberately absent" from integration. A different result counts against that rule. The table sentence is the source of tension 1 in the manuscript, not a second rule the study may adopt once it sees the data; switching targets after the data is the same move as switching outcomes. Honestly reported, the result counts against the declared Core rule and fits a literal reading of the table sentence, which shows that the Core's two passages make different predictions and that the tension matters empirically.
*Common wrong answer:* 'Yes — the Core itself says the current state integrates affect, so the result fits the Core.'
*Response:* 'Which sentence did the study name as its target before data?' Read Core 2.5's "Affective state is deliberately absent from this relation" aloud next to the table sentence. Then ask: if both passages could absorb any result, could any result count against Core TFL here?

## Wrap-Up (5 minutes)

**Exit ticket** (bounds ±6 for both)
1. 90% CI [−3.0, 4.4]; 95% CI [−3.7, 5.1]. Verdict?
2. 90% CI [−7.5, 1.9]; 95% CI [−8.4, 2.8]. Verdict?
3. Name two things that must be fixed before data for an equivalence verdict about Core 2.3 to count.

**Answers**
1. **Equivalent** (90% CI inside ±6; the 95% CI includes 0, so not different).
2. **Inconclusive** (the 90% CI crosses −6; the 95% CI includes 0).
3. Any two of: the bounds (from the SESOI); the outcome and its window (same-window interpretation); the specification target (Core 2.3/2.5's rule); what is held fixed and the manipulation check.

Session 18 audits a full report against its preregistration and asks which of its claims kept the status this session's verdicts depend on.

## Support and extension

**Support.** Students who conflate "inconclusive" with "equivalent": give them the number-line diagram and have them draw each interval before writing any word. Students who struggle with the conversion: write the three lines in fixed order — half-width, SE, 95% CI — and check that the 95% interval is wider than the 90% one.

**Extension.** Plan an equivalence study before data, for a true effect of zero. With the classroom normal approximation, the chance that the 90% CI lands inside ±b when the true effect is 0 is about 2Φ(b / SE − 1.645) − 1. Using E1's spread (SE × √n ≈ 21.4 points), find the n that gives this chance .80 for b = 6 (b / SE must reach 1.645 + 1.28 = 2.93, so SE ≈ 2.05 and n ≈ (21.4 / 2.05)² ≈ 109). Compare with E1's 96 and E2's 40 and say what that means for how each was planned.

## Homework notes

**Homework 17 (Railway Signal Task, dataset RS-17; 10 points).** Same-window interpretation of an ambiguous signal lamp (% read toward the sealed route); stakes 1 or 5 tokens with the display, primed memory and sealed route held fixed; the intensity check passes in every study; bounds ±7 from the team's SESOI.

- **Task 1 (4 points; 1 per result for the 95% CI and the verdict together).** a: SE 2.01; 95% CI [−3.03, 4.83]; **equivalent**. b: SE 2.31; 95% CI [0.77, 9.83]; **different** (not equivalent: the 90% CI reaches 9.1). c: SE 4.13; 95% CI [−7.30, 8.90]; **inconclusive** (the 90% CI crosses +7). d: SE 0.79; 95% CI [0.65, 3.75]; **different but negligible**.
- **Task 2 (4 points).** b (2): a same-window shift of about 5 points, reliably above zero and not shown to be inside ±7, counts against Core 2.3's "does not alter integration weighting" for this operation (1); bounded by the operation and the manipulation: before concluding, check that only intensity changed, since a change in the display or in effort would produce a shift without touching integration (1). d (2): a reliable shift of about 2 points that lies wholly inside the prespecified ±7, so the study treats it as negligible: support for Core 2.3 at the declared bound (1); but not a shift of exactly zero, and the report should say so and look for its source (1).
- **Task 3 (2 points).** Widening to ±10 after seeing c is not allowed: chosen after the data, a bound can always be made wide enough to contain the interval, so the test cannot fail (1). What the team may do: report c as inconclusive at the registered ±7, and argue for a different, justified bound in its next preregistration (1).
