# Lesson 31 — Practice Final
**Grade 9** · The Formal System · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | Where are our gaps, by item type, and how do we repair them before the final? |
| **By the end** | Students complete a timed practice paper covering all four quarters at the final's pace, mark it against an element-level key with error carried forward, sort each lost mark into an error pattern, and name the two reteaching routines and the re-attempt item they will use before the final. |
| **Source** | The whole year: Core 2.1 Core Variables; Core 2.3 Affective Salience as Gain Control; Core 2.5 Core Integration and Persistence Structure; Core 3.4 Variable Closure and Boundary Conditions; Core 4.6 Scope of Empirical Specification; Core 5.4 Scope and Interpretive Limits |
| **Before** | [Lesson 30 — A New Harbour](Lesson_30_A_New_Harbour.md) (then the Q4 Test, in its own period) |
| **After** | [Lesson 32 — Final Assessment](Lesson_32_Final_Assessment.md) |
| **Student material** | [Printout](Printouts/Lesson_31_Printout.md) (practice paper, marking sheet, routing table, re-attempt items) · [Homework](Homework/Lesson_31_Homework.md) |
| **Materials** | Printout 31; a visible timer; the practice key below, projected or printed for the Discussion only; a different-coloured pen per student for self-marking |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

The practice paper is not scored. Its job is diagnosis: which *kinds* of item a student loses marks on, so the days before the final go to the right routine. Six items, 17 practice points in 17 minutes — the final's pace of one point a minute, so the time diagnosis carries over — on two new invented cases — **Noor**, who watches the school-garden rain gauge (0 = "no rain in the next minute", 10 = "rain arrives now"), and **Ivo**, an attendant waiting for a museum clock's hour chime (0 = "the chime is certainly not sounding now", 10 = "certainly sounding now"). Like the final, the practice paper prints a short strip of lettered manuscript passages, one of which settles nothing on the paper, so students practise choosing a passage and applying it rather than recalling wording. No case, number or passage selection on it is reused in the final.

How marks are earned on the final, which students must know before they practise:
- **Element tables.** Each item's points are split into elements (a role, a contribution, a decision, a quote, a bounded clause). Every element earns its point independently.
- **Error carried forward.** In a calculation or trace, a mistake costs the element where it happens; later steps done correctly *from the wrong value* still earn their points.
- **Bounded conclusions** earn their points for three things: what was shown, under which conventions, and what was not shown. A conclusion about a person, or one that calls a classroom number the Core's, loses the bounding point.
- **Passages.** The final prints a strip of manuscript passages, lettered A–H. An element that asks for a passage is earned by choosing one that supports the point and applying it; a passage cited for a point it does not support earns nothing. Not every passage is needed.
- **Agreement earns nothing.** No mark depends on agreeing with TFL.

Error patterns are routed to the routines in Reteaching.md in Student_Activities, keyed to the year's predicted misconceptions M1–M8.

**The misunderstanding this lesson prevents:** "A practice paper is for getting a score." The score is the least useful thing on it; the error pattern is what changes what happens next.

## Opening Problem (7 minutes)

One mixed retrieval item, on the board:

> Invented student Kit writes about Rhodri, an invented boatman at the Harbour Town slipway: ‘Under weights (0.2, 0.3, 0.5), Rhodri's F is 5.6, so TFL says his simulation dominates.’ (Input 3, Minfo 5, Sim 7.) Find two errors.

Answer: (1) The weights are a classroom convention; "TFL says" is wrong — Core 2.5 names "relative integration weights" with no values. (2) Contributions are 0.6, 1.5, 3.5, so Sim(t) is the dominant contribution *in this run of the classroom model*; it is a fact about the run, not about Rhodri, and not something TFL says. Accept also: F = 5.6 is correct, so the arithmetic is not one of the errors.

Likely responses: students who find only "F is wrong" — check the arithmetic together (it is right), then look for errors of status rather than of number. That distinction is the whole Mini-Lesson.

## Mini-Lesson (11 minutes)

Script: "On the final you earn marks element by element. A slip early in a trace costs one element, not the item — if you keep working correctly from your own numbers. And a conclusion earns its points only if it is bounded. Let's watch that happen on an answer."

### Worked example

Marking an invented answer to a three-cycle trace written for this lesson (weights (0.4, 0.4, 0.2), Sim(1) = 5, θ = 5, classroom conventions; rows (Input, Minfo, E): (3, 6, 6), (7, 6, 2), (8, 5, 6)), 6 practice points: 2 per cycle (F value 1, decision and Sim(t+1) 1).

| Cycle | Answer given | Correct | Marking |
|---|---|---|---|
| 1 | F = 1.2 + 2.4 + 1.0 = 4.6, persist, Sim(2) = 5 | Same | 2 / 2 |
| 2 | F = 2.8 + 2.4 + 1.0 = 6.2, persist, Sim(3) = 5 | F 6.2, **release**, Sim(3) = 6 | F 1 / 1; decision 0 / 1 (E = 2 < 5) |
| 3 | F = 3.2 + 2.0 + 1.0 = 6.2, persist | 3.2 + 2.0 + 1.2 = 6.4 | 1 / 1 for F — correct *from their Sim(3) = 5* (error carried forward); decision: E = 6 ≥ 5, persist, 1 / 1 |

Total 5 of 6. The one error cost one element. Point out what would have cost more: abandoning the trace after cycle 2, or "fixing" cycle 3 by guessing.

### Non-example

Item: ‘Compute F for Input 3, Minfo 9, Sim 4, weights (0.5, 0.3, 0.2).’ Answer: ‘The integration relation is F(t) = Integration[Input(t), Minfo(t), Sim(t)], the Core's compact statement of how the current state is formed (Core 2.5).’ Every word is true and it earns 0: it restates a lesson instead of answering the item. Nothing on the final asks for a summary.

## Workshop (20 minutes)

### Guided practice

First minute, together: read the paper's instructions and plan time. 17 points in 17 minutes is one point a minute, the same pace as the final (50 points in 50 minutes): items 1–2 by minute 5 of the paper, item 3 by minute 9, item 4 by minute 12, items 5–6 by minute 17. Agree one rule: if stuck for a minute, move on and return.

### Independent application

17 minutes, timed, alone: the practice paper on the printout. Then, still inside the Workshop, **2 minutes of self-marking**: project the key rows for P1 and P2 only; students mark those two items in a second colour against the element lists and write any lost element beside each item on the marking sheet. Expected answers (the practice key; the P1–P2 rows are shown at minute 18 of the Workshop, the rest only in the Discussion):

| Item | Points | Model answer (what a full-mark answer needs) | Elements |
|---|---|---|---|
| P1 | 2 | (a) `Input(t)`, integration input; (b) `Minfo(t)`, integration input; (c) `E(t)`, persistence control — not an argument of integration (A). | (a) and (b) both right: 1 — (b) is one remembered afternoon brought forward now. (c) role and passage A, or the first Core 2.1 table: 1. |
| P2 | 3 | 1.5, 2.7, 0.8; F = 5.0. `Minfo(t)` dominates (2.7): dominance is weight × value, not weight alone, and the weights are a classroom convention (B gives no values). | Contributions and F: 1. Dominant `Minfo(t)`: 1. Why ‘w1 is largest’ fails (1.5 < 2.7), with the weights labelled a convention: 1. |
| P3 | 4 | 3.6, persist, 4; 5.6, release, 6. | 1 per F (c1: 1.0 + 1.8 + 0.8; c2: 3.0 + 1.8 + 0.8); 1 per decision with `Sim(t+1)`; error carried forward. |
| P4 | 3 | A: 2·w1 − 4·w2 = −0.6; B: 2·w1 + 4·w2 = 1.8; w1 = 0.3, w2 = 0.3, w3 = 0.4. Check A: 2.4 + 0.6 + 2.4 = 5.4. | Both equations (after substituting w3 = 1 − w1 − w2): 1. Weights: 1. Check: 1. Any correct method. |
| P5 | 3 | (a) Silence. (b) Denial, A. (c) Scope exclusion, E. | 1 each. (a) has no passage (tension 2); for (b) Core 2.5 also says "It is not an argument of integration"; passage C (Core 3.3) settles none of the three. |
| P6 | 2 | Permitted as "coding labels" (D), but with θ = 5 on a 0–5 scale a simulation persists only at the very top, so θ must be re-stated (about 2.5). This is a point about the classroom model, not about any person. | Permitted level with passage D ("parameter values" for θ also accepted): 1. Consequence for persistence (old E = 6 persisted; re-coded as 3 it is released) with a bounded conclusion: 1. |

Budgets, counted by script: the practice paper has 410 words to read (24 per point; the final has 22) and its model answers total 117 words (7 per point; the final's total 9.5), so students rehearse the final's pace with room to spare.

## Discussion (8 minutes)

Project the rest of the key. Students mark P3–P6 in a second colour and write the lost element(s) beside each item on the marking sheet, as they did for P1–P2 at the end of the Workshop (4 minutes). Then two prompts (2 minutes each). The routing table below is filled in the Exit.

| Pattern | Typical lost element | Routine in Reteaching.md | Re-attempt item (on printout) |
|---|---|---|---|
| Affect put inside integration, or E(t) added in a trace | P1(c), P3 | M1 — Bracket check | R1 |
| A classroom number called the Core's | P2 label, P6 | M2 — Three-column sort | R2 |
| Dominance judged by the largest weight | P2 | M3 — Contribution table | R3 |
| One record treated as enough; equations not set up from both records | P4 | M6 — Two weight sets, one record | R4 |
| Silence read as denial or exclusion | P5 | M8 — Three-way sort | R5 |
| Conclusion about a person, or unbounded | P6 | M7 — Headline rewrite | R6 |

Prompts:

1. Invented student Bo's marking sheet reads: P1 2/2; P2 1/3 (dominance read from the largest weight; weights not labelled); P3 4/4; P4 1/3 (one equation set up, then ten minutes spent on it); P5 and P6 blank. "Which of Bo's lost marks are a pattern of knowledge, which a pattern of time, and which routine should Bo do first?"
*Expected reasoning:* P2 and P4 are knowledge patterns (M3, contribution table; M6, two records); the blank P5 and P6 (5 points) are a time pattern, because P4's 3 points were worth about 3 minutes, not 10. Bo's first routine is M3 or M6, together with the one-point-a-minute plan; P5 and P6 say nothing yet about Bo's knowledge of silence or bounding. Common wrong answer: "Bo should do M8, because P5 scored 0." Respond: P5 was left blank, not answered wrongly — what does a blank item tell us, and what would the minute checkpoints have changed?

2. "Bo stopped P4 after one equation. Which of P4's points could Bo still have earned by keeping going, even with a slip on the way — and why?"
*Expected reasoning:* All three were still available. The equations point needs the second equation, which does not depend on the first; a slip in solving costs the weights point only, and the check earns its point if it is done correctly with Bo's own weights (error carried forward). Only steps left blank, or values changed to match a guess, lose more than one element. Common wrong answer: "None — once one step is wrong the rest is wrong anyway." Respond: point to the worked example's cycle 3, where 6.2 earned its point although the correct value is 6.4, because it was right from the student's own `Sim(3)` = 5.

## Exit and Close (4 minutes)

**Exit ticket**
1. Fill the routing table on the printout from your marked paper and circle your two priority routines and the re-attempt item for the first of them.
2. True or false: on the final, a wrong Sim(3) means every later value in the trace scores 0.

**Answers**
1. Any two rows of the routing table that match the student's lost elements — the teacher checks the match against their marked paper while collecting tickets. The circled re-attempt item is done as the first part of the homework.
2. False — error carried forward: later steps done correctly from the wrong value still earn their points.

Close: "Next lesson is the final itself: 50 minutes, seven items, the whole year, with a passage strip like today's printed on the paper. Before then, do your re-attempt item and work your first routine at its Reteaching station."

## Support and extension

**Support.** Students who did not finish the paper mark only what they attempted and route from that; they add the unattempted items to their homework. Students with reading-time adjustments do items 1–4 only in the timed window and items 5–6 untimed afterwards; mark both, but route from all six.

**Extension.** For students who lose fewer than 3 practice points: write a seventh item for the paper on a new invented case that would catch the M5 pattern (closure read as "nothing else exists"), with its element table and one acceptable alternative answer.

## Homework notes

[Homework 31](Homework/Lesson_31_Homework.md), invented **Maud** at the harbour-mouth tide gauge (0 = "the tide is certainly not turning now", 10 = "certainly turning now").

- **Before the tasks (unscored, about 3 minutes).** The re-attempt item circled in the Exit. Answers: R1 — arguments are Input(t), Minfo(t), Sim(t); E(t) governs persistence only (Core 2.5). R2 — (a) ‘θ = 5’ is a classroom convention; (b) ‘persistence depends on E(t)’ is Core 2.5. R3 — Input 1, Minfo 8, Sim 2, weights (0.6, 0.2, 0.2): 0.6, 1.6, 0.4, F = 2.6, Minfo dominates. R4 — record (9, 1, 5, F 5.0): weights (0.3, 0.3, 0.4) give 2.7 + 0.3 + 2.0 = 5.0 and (0.5, 0.5, 0) give 4.5 + 0.5 + 0 = 5.0; one record cannot decide. R5 — ‘TFL prescribes clinical protocols’ → scope exclusion, Core 5.4. R6 — ‘The trace proves Noor expects rain’ → ‘Under weights (0.5, 0.3, 0.2) and θ = 5 (classroom conventions), the model's F rises from 3.6 to 5.6 and the simulation is released after cycle 2; this says nothing about what anyone expects.’ Students check their answer against the matching Reteaching station card.
- **Task 1 (2 points).** Input 2, Minfo 8, Sim 7, weights (0.5, 0.2, 0.3) (classroom convention): 1.0, 1.6, 2.1, F = **4.7** (1); dominant Sim(t), 2.1, although w1 = 0.5 is the largest weight (1).
- **Task 2 (2 points).** Rewrite ‘The model proves Maud knew the tide was turning.’ 1 point for naming the conventions (weights (0.5, 0.2, 0.3)); 1 point for saying what is not shown (nothing about what anyone knew or expected — the model is a classroom calculation).
- **Task 3 (1 point).** ‘TFL specifies exact neural circuits for the loop.’ → scope exclusion: Core 5.4 says TFL "does not specify exact neural circuits".
