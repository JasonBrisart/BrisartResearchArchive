# Session 11 — Windows, Probes and Persistence Criteria
**College Year 2** · Operationalisation and First Critique · **Quarter 2** · **75 minutes**

| | |
|---|---|
| **Question** | How does the choice of persistence criterion change who counts as persistent — and why must it be fixed first? |
| **By the end** | Students score probe records under two persistence criteria (and a third of their own), show that the number of "persistent" participants changes with the criterion, label every number in the scoring as a study or classroom convention, and write a prespecification sentence that fixes the criterion before the records are seen. |
| **Source** | Core 2.5 Core Integration and Persistence Structure; Core 4.6 Scope of Empirical Specification; Core 5.1 Quantifying Simulation Strength; Core 3.1 Stability, Recurrence, and Escalation |
| **Before** | [Session 10 — Convergent and Discriminant Evidence](Session_10_Convergent_And_Discriminant_Evidence.md) |
| **After** | [Session 12 — Making Belief-Congruent Bias Visible](Session_12_Making_Belief_Congruent_Bias_Visible.md) |
| **Student material** | [Printout](Printouts/Session_11_Printout.md) · [Homework](Homework/Session_11_Homework.md) |
| **Materials** | Printout (conventions box, W1–W6 probe records, scoring grid, C3 grid, prespecification frame); one coloured pen for marking where each run stops |
| **Timing** | Reading Check 10 · Short Lecture 15 · Problem Lab 30 · Discussion 15 · Wrap-Up 5 = 75 minutes |

## The idea

Core 5.1 says "Simulation strength is described only through the persistence of identifiable content across windows and its influence on ambiguity-sensitive behavior." Today is the first half of that sentence: persistence across windows. A study has to turn a sequence of observations into a persistence score, and the Core does not say how. Core 2.5 names the parameter ("A persistence threshold determines whether a simulation remains active into the next cycle.") and gives no value; Core 4.6 says the account "does not fix a single observational scheme, exclusion logic, or comparison procedure."

This is **source tension 2** at the measurement end: the Core gives no window length, no threshold value and no persistence count. Every number a study uses to score persistence is its own, and must be labelled where it is used. It also follows that a run of three probes is not "the Core's persistence threshold": the threshold in Core 2.5 belongs to the model's cycles; the cut belongs to a study's observation scale.

- **probe** — one scheduled observation point at which the participant's current content is recorded.
- **persistence criterion** — the prespecified rule that turns a sequence of probe codes into a persistence score.
- The **partial-match rule** (defined in Session 6: the codebook rule that decides whether a response sharing some but not all of the identified content counts as a match) is the third choice a persistence score depends on.

The conventions for this session, in the wording used wherever they appear:

> **Operational window.** "The 5-second window is a study convention, not a manuscript value: Core 4.6 requires fixed temporal windows but neither edition gives a length."
> **Probe interval.** "Probes every 30 seconds — a study convention."
> **Partial-match rule.** "Same agent and same action = Match (M), whatever the timing word; same agent, different action = Partial (P); different agent or no content = No match (N); unscoreable responses are excluded and counted."
> **Persistence criteria.** "C1 (strict): count consecutive probes coded M from probe 1, stopping at the first P or N. C2 (lenient): count consecutive probes coded M or P from probe 1, stopping at the first N. A participant is 'persistent' if the run is 3 or more. These criteria and the cut are classroom conventions; Core 2.5 names a persistence threshold but gives no value." A run that starts with N (or, under C1, with P) is 0.

**Wrenfield probe records** (invented; Wrenfield Perception Lab). Six participants, W1–W6, each sealed an expectation about a 20-second canal-lock clip ("the lock-keeper opens the lower gate before the barge moves"). At each probe a chime sounds and the participant has the 5-second window to say what they are thinking about the lock. A blind coder applied the partial-match rule.

| Participant | P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 |
|---|---|---|---|---|---|---|---|---|
| W1 | M | M | M | P | N | N | N | N |
| W2 | M | P | M | M | N | N | N | N |
| W3 | M | M | M | M | M | N | N | N |
| W4 | P | N | N | N | N | N | N | N |
| W5 | M | M | P | P | P | M | N | N |
| W6 | M | N | M | N | M | N | N | N |

Scores (reference):

| Participant | C1 run | C2 run | Persistent under C1? | Persistent under C2? |
|---|---|---|---|---|
| W1 | 3 | 4 | yes | yes |
| W2 | 1 | 4 | no | yes |
| W3 | 5 | 5 | yes | yes |
| W4 | 0 | 1 | no | no |
| W5 | 2 | 6 | no | yes |
| W6 | 1 | 1 | no | no |
| Count persistent | | | 2 of 6 | 4 of 6 |

**The misunderstanding this session exists to prevent:** "persistence is just there in the record; scoring it is clerical". The same six records give 2 of 6 or 4 of 6 persistent participants depending on a rule the manuscripts do not supply. Choosing the rule after seeing the records lets the result be chosen too.

## Reading Check (10 minutes)

**Assigned reading:** Core 2.5 (first two paragraphs, the parameters); Core 5.1.
**Why:** the Core names a threshold without a value and defines simulation strength through persistence "across windows".
**What to notice:** "A persistence threshold determines whether a simulation remains active into the next cycle" (Core 2.5) — a role, not a number; Core 5.1's "only".
**Preparation question:** Find where the Core gives a persistence threshold value — record the result.
**Effort:** about 15 minutes.

**Check (4 minutes).** Ask for hands: who found a value? Then ask where students looked.
**Answer:** Nowhere. Core 2.5 names "A persistence threshold" and "a persistence boundary for simulation carry-over" and gives no value; no window length appears in either edition. A student who cites Exploratory 3.4's resolution condition (intensity decaying "below the level needed to sustain it") has found another named level with no value — credit the search. A student who reports a window length in milliseconds has carried a practice number from an earlier course: no such value is in either edition, and none is used this year.

**Set the problem (6 minutes).** Show W5's record only (M M P P P M N N) and ask: *Is W5 persistent?* Take a show of hands for yes and no, then ask one student on each side for the rule they used. Both sides will have a rule; neither will have chosen it before seeing the record. That is the session.

## Short Lecture (15 minutes)

Script (about 6 minutes): A persistence score has three parts the study must choose: what counts as the same content at a probe (the partial-match rule), how a sequence becomes a number (the criterion), and what number counts as persistent (the cut). Our criteria count from probe 1 and stop at the first break, because Core 4.1's persistence prediction is about content maintained "across more successive windows"; a count of scattered returns is a different indicator (a recurrence count, which this course scores separately from a run). C1 treats a partial as a break; C2 treats it as continuing. Which is right is a judgement about what P means: if P is the same event with a changed action, C2 may be counting a revised simulation as a persisting one. The rule for today: whichever criterion you prefer, you write it down before you see a record.

### Worked example

Score W1 and W5 under both criteria.

- **W1: M M M P N N N N.** C1: M, M, M, then P stops it → 3. C2: M, M, M, P, then N stops it → 4. Cut 3: persistent under both.
- **W5: M M P P P M N N.** C1: M, M, then P stops it → 2. C2: M, M, P, P, P, M, then N stops it → 6. Cut 3: not persistent under C1, persistent under C2.

W5 is the participant whose classification depends entirely on the criterion: the strictest and the most generous scores in the set belong to the same record.

### Non-example

Dr Marrow's assistant scores all six records both ways, sees that C2 gives 4 of 6 persistent and C1 gives 2 of 6, and writes in the draft: *Using a lenient criterion appropriate to natural speech, most participants (4 of 6) showed persistence.* The arithmetic is correct and the reason given for C2 may even be a good one. The defect is the order: the criterion was chosen after the records were seen, in the direction that strengthens the claim. A reader cannot tell whether "appropriate to natural speech" was the reason or the excuse. Repair: state the criterion, the partial-match rule and the cut in the protocol before coding begins; if both criteria are of interest, prespecify one as primary and report the other as secondary, whatever it shows.

## Problem Lab (30 minutes)

### Guided practice

(12 minutes, pairs.) Score W2, W3, W4 and W6 under C1 and C2 on the printout grid. Mark with the coloured pen the probe at which each run stops. Then count persistent participants (all six) under each criterion.

Support: two questions per record, written at the top of the grid: *C1: where is the first P or N?* *C2: where is the first N?* The run is the number of probes before that point.

**Expected answers.** W2 (M P M M N …): C1 stops at P2 → 1; C2 stops at P5 → 4. W3: both stop at P6 → 5. W4 (P N …): C1 starts with P → 0; C2 stops at P2 → 1. W6 (M N M N M …): both stop at P2 → 1. Persistent (run ≥ 3): C1 — W1, W3 → 2 of 6; C2 — W1, W2, W3, W5 → 4 of 6. Common slip: scoring W6 as 3 by counting all M codes; that is a recurrence count, not a run from probe 1.

### Independent application

(18 minutes, alone.)
(a) A colleague proposes C3: *count the probes coded M among probes 1–4; persistent if 3 or more.* Score W1–W6 under C3 and count persistent participants.
(b) Put the three counts side by side and write one sentence about what they show.
(c) Write the prespecification paragraph (four to six lines) the Wrenfield protocol should have contained before coding, naming the partial-match rule, the primary criterion, the cut, how unscoreable probe responses are handled, and which numbers are conventions.

**Expected answers for the teacher.**
(a) C3 counts: W1 3 (M M M P) → persistent; W2 3 (M P M M) → persistent; W3 4 → persistent; W4 0; W5 2 (M M P P); W6 2 (M N M N). Persistent: W1, W2, W3 → 3 of 6.
(b) *The same six records give 2, 3 or 4 persistent participants out of 6 depending on a rule the manuscripts do not supply, so a persistence result means nothing until its criterion is fixed in advance.*
(c) Model: *Probe responses are coded M, P or N by a coder blind to condition, using the partial-match rule (same agent and same action = M; same agent, different action = P; different agent or no content = N). Unscoreable responses are excluded from coding, counted and reported; an unscoreable probe ends the run under both criteria [or: is skipped — any rule accepted if stated]. Primary criterion: C1, consecutive M from probe 1; secondary: C2, reported whatever it shows. Persistent = run of 3 or more. The 5-second response window, the 30-second probe interval, both criteria and the cut are study or classroom conventions; Core 2.5 names a persistence threshold but gives no value.* Credit any primary criterion if it is stated before data and the conventions are labelled.

## Discussion (15 minutes)

**Prompt 1.** "C2 is more generous. Isn't it fairer to participants whose wording drifts from one probe to the next?"
*Expected reasoning:* Either criterion can be defended, but the defence must be about what P means. Under the partial-match rule P is the same agent with a different action — arguably a changed expectation. Counting it as continuing may fold a revised simulation into a persisting one, which matters because revision is a separate outcome (Session 13). Fairness to wording is better handled in the partial-match rule than in the criterion.
*Common wrong answer:* "Yes — people never say exactly the same thing twice, so the lenient criterion is the true one."
*Response:* "Read the P rule aloud. Is 'the lock-keeper waves the barge through' the same expectation as 'the lock-keeper opens the lower gate before the barge moves'? If not, what is C2 counting?"

**Prompt 2.** "Core 2.5 names a persistence threshold. Is 'run of 3 or more' that threshold?"
*Expected reasoning:* No. Core 2.5's threshold "determines whether a simulation remains active into the next cycle" — a parameter of the model, with no value given. The cut of 3 is a classroom convention on a study's observation scale: probes every 30 seconds, chosen by the study. Calling the cut "the Core's threshold" would present a convention as a manuscript value (tension 2).
*Common wrong answer:* "Yes — the Core says there is a threshold and we have set it at 3."
*Response:* "How long is a cycle in the Core? How long is our probe interval? If you cannot answer the first, can 3 probes be the Core's threshold?"

**Prompt 3.** "W6 reported the expected content on probes 1, 3 and 5 but scores 1 under both criteria. Isn't that unfair — the content kept coming back?"
*Expected reasoning:* W6 shows recurrence without continuous persistence. Core 3.1 treats recurrence as its own feature of loop behaviour, and a recurrence count is a legitimate, different indicator. The criteria measure maintenance from the first probe because that is what the Core 4.1 persistence prediction is about. A study interested in returns should prespecify a recurrence indicator as well; it should not switch to it after seeing W6.
*Common wrong answer:* "C1 and C2 are wrong because they miss W6's recurrence."
*Response:* "They do not miss it; they are not about it. Write the rule that would capture W6, and say where in the protocol it must be written."

## Wrap-Up (5 minutes)

**Exit ticket**
1. Score this record under C1 and C2: P M M M M N N N.
2. Is the participant persistent under each criterion?
3. Name every number in today's scoring that is a convention.

**Answers**
1. C1 0 (starts with P); C2 5.
2. Not persistent under C1; persistent under C2.
3. The 5-second response window; probes every 30 seconds; the cut of 3; the criteria themselves (C1, C2) and the partial-match rule are classroom or study conventions too.

Close: "Persistence is one strand of Core 5.1's sentence. Next session: the other strand — influence on ambiguity-sensitive behaviour — and how to see it without asking anyone what they believe." Remind students that the quiz (20 minutes, 16 points) runs in its own short period before Session 12 and covers Sessions 8–11.

## Support and extension

- **Support.** Give a strip template with eight boxes; students shade the run in one colour, stopping at the first box that ends it, and count shaded boxes. Do C1 and C2 on separate strips so the stopping rules do not blur.
- **Extension.** Design a recurrence indicator that would give W6 credit, prespecify it, and compute it for W1–W6. Then argue whether it should be primary or secondary for a study testing Core 4.1's persistence prediction, and what Core 3.1's distinction between recurrence and escalation would require you to add.

## Homework notes

Homework: Larchmont probe records (invented; probes every 20 seconds — a study convention; 8 probes; same C1/C2 criteria and cut, printed on the sheet).

| Record | Codes | C1 | C2 |
|---|---|---|---|
| L1 | M M P M N N N N | 2 | 4 |
| L2 | N M M M M N N N | 0 | 0 |
| L3 | M M M M M M P N | 6 | 7 |
| L4 | P M M N N N N N | 0 | 3 |
| L5 | M M M N M M M M | 3 | 3 |

- **Task 1 (4 points).** Ten scores: award 4 points for 9–10 correct, 3 for 7–8, 2 for 5–6, 1 for 3–4, 0 for fewer. Common errors: L2 scored 4 (the run must start at probe 1); L5 scored 7 under C2 (the N at probe 4 stops the run).
- **Task 2 (2 points).** Persistent under C1: L3, L5 → 2 of 5 (1). Under C2: L1, L3, L4, L5 → 4 of 5 (1).
- **Task 3 (2 points).** Conventions: the 20-second probe interval, the cut of 3, the criteria (any two named for 1 point each; all labelled as study or classroom conventions, not manuscript values).
- **Task 4 (2 points).** Fixing first: the counts change with the criterion (2 of 5 against 4 of 5), so a criterion chosen after seeing the records lets the result be chosen (1); the Core supplies no value or rule to fall back on — Core 2.5 names a threshold without a value, Core 4.6 fixes no scheme (1).
