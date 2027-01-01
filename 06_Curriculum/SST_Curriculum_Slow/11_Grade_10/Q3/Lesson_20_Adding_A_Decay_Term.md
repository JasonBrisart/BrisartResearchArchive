# Lesson 20 — Adding a Decay Term
**Grade 10** · Affective Weight and Persistence · **Quarter 3** · **50 minutes**

| | |
|---|---|
| **Question** | What does adding persistence to the model buy, and what does it cost? |
| **By the end** | Students apply a declared decay rule on no-feedback rounds, compare decay values against a record, build an intensity-dependent version as one possible model of the Abstract's claim, and name what the added term buys and what it costs. |
| **Source** | SST Abstract; SST Appendix B.2 Loop Dynamics |
| **Before** | [Lesson 19 — Unrolling the Update](Lesson_19_Unrolling_The_Update.md) |
| **After** | [Lesson 21 — Intensity or Repetition?](Lesson_21_Intensity_Or_Repetition.md) |
| **Student material** | [Printout](Printouts/Lesson_20_Printout.md) · [Homework](Homework/Lesson_20_Homework.md) |
| **Materials** | Printout (decay tables for Tavi, the intensity-dependent decay table, the "buys / costs" ledger); calculators; the Lesson 18 record on the board |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Lesson 18 found that B.2 with convention C5 predicts no change at all on rounds without feedback, while the invented record fell from 6 toward 4. Lesson 19 found that under a fixed α a change's share depends only on age. Either way, B.2 has no place where anything could make a change fade, or make one change last longer than another.

Today we add such a place, openly, as our own assumption. Convention C9 (classroom convention, not a manuscript value): on a round with no feedback,

S_{t+1} = S_t − d·(S_t − B),

where B is a declared **baseline** the state drifts toward and d (between 0 and 1) is the share of the distance to B lost each round. This is a **decay term**: an added part of a classroom model that moves the state back toward a declared baseline on rounds with no feedback. C9 replaces C5 on no-feedback rounds whenever a case declares it; on rounds with feedback, B.2 runs as before.

The manuscript does not contain this term. SST gives no decay, no baseline and no d. Adding it is a modelling choice that we make to be able to *state* the Abstract's claim, "Affective intensity governs simulation persistence", in numbers. One way to state it: changes made on H rounds decay with a small d_H and changes made on L rounds with a larger d_L. That is a classroom model of one reading of the Abstract, not SST's model.

What the addition buys: the model can now produce fading, fit records like Lesson 18's, and say something testable about intensity and persistence. What it costs: two or three new numbers (B, d, or d_H and d_L) that the manuscript does not supply; more ways to fit a record, so a fit counts for less; extra decisions nobody can check against the text (what B is; which round's intensity code governs a state built from many rounds).

**The misunderstanding this lesson prevents:** treating a term we added, and a value we fitted, as something SST says.

## Opening Problem (7 minutes)

Put Lesson 18's record back on the board: after Tavi's update the state was 6; three cancelled rehearsals; record 5.6, 5.28, 5.024; Tavi's state before the update was 4.

Ask: "Each round, what fraction of the gap between the state and 4 disappears?" Give two minutes with calculators.

Likely answers and what to do:
- "The gap goes 2, 1.6, 1.28, 1.024. Each is 0.8 of the one before: one fifth disappears every round." Correct. Write d = 0.2 on the board.
- "It drops 0.4, then 0.32, then 0.256, so it is slowing down; there is no single number." Agree it slows in absolute terms, then ask them to divide each drop by the gap before it: 0.4 ÷ 2, 0.32 ÷ 1.6, 0.256 ÷ 1.28. All 0.2.
- "Why toward 4?" Good question; hold it for the Discussion. The record was built that way; the manuscript names no baseline.

## Mini-Lesson (11 minutes)

> We just found a rule hiding in the record: each silent round, the state loses 0.2 of its distance to 4. B.2 cannot say this. So we write a new line, and we label it as ours.

Write C9 and its labels: B = declared baseline; d = declared decay; used only on rounds with no feedback; replaces C5 when a case declares it.

### Worked example

Tavi, S = 6 after the update, B = 4 (his state before the update), three rounds with no feedback.

| Round | d = 0.2: S − 0.2·(S − 4) | d = 0.5: S − 0.5·(S − 4) | Record |
|---|---|---|---|
| start | 6 | 6 | 6 |
| 1 | 6 − 0.4 = 5.6 | 6 − 1 = 5 | 5.6 |
| 2 | 5.6 − 0.32 = 5.28 | 5 − 0.5 = 4.5 | 5.28 |
| 3 | 5.28 − 0.256 = 5.024 | 4.5 − 0.25 = 4.25 | 5.024 |

With d = 0.2 the decay version matches the record exactly; d = 0.5 falls too fast. B.2 with C5 (6, 6, 6) cannot match it at all.

What this buys: a model that can fade. What it does not show: that SST includes decay, that 0.2 is a value in the manuscript, or that Tavi (an invented character) or anyone decays at that rate. The record was invented; the d was fitted to it.

### Non-example

> *SST says an update fades by 0.2 of the gap each rehearsal.*

Wrong source. SST says nothing about fading rates. The 0.2 came from our added term fitted to an invented record. The correct sentence: "In a classroom model that adds a decay term to B.2 (C9), d = 0.2 reproduces this invented record."

## Workshop (20 minutes)

### Guided practice

An intensity-dependent version of C9, as one reading of the Abstract's claim: a change made on an H round decays with d_H = 0.1; a change made on an L round decays with d_L = 0.4 (both classroom conventions, not manuscript values). Tavi's state is 8 after an update, B = 5, three rounds with no feedback. Compute both paths.

| Round | If the update came from an H round (d_H = 0.1) | If it came from an L round (d_L = 0.4) |
|---|---|---|
| start | 8 | 8 |
| 1 | 8 − 0.3 = 7.7 | 8 − 1.2 = 6.8 |
| 2 | 7.7 − 0.27 = 7.43 | 6.8 − 0.72 = 6.08 |
| 3 | 7.43 − 0.243 = 7.187 | 6.08 − 0.432 = 5.648 |

Then fill the ledger together (on the printout):

| Buys | Costs |
|---|---|
| Fading can be expressed | Two decay values (d_H, d_L) and a baseline B, none from the manuscript |
| A testable statement of the Abstract's claim: H-caused changes keep more of the gap | A new decision: which round's code governs a state built from many rounds (we chose "the round that made the change") |
| A way to tell this reading from B.2: B.2 predicts no fading at all | More parameters fit more records, so a good fit is weaker evidence |

Support: ask "Where in the manuscript is d_H?" until students say, unprompted, "nowhere; we added it."

### Independent application

Tavi's state is 6 after an update made on an **L** round; B = 2; two rounds with no feedback. The intensity-dependent version for this case uses d_H = 0.25 and d_L = 0.5 (classroom conventions).

(a) Compute the two-round path for d = 0.25 and for d = 0.5. (b) The invented record shows 5, 4.25. Which d fits? (c) What does that say about the intensity-dependent version, for this record?

Expected answer: (a) d = 0.25: 5, 4.25. d = 0.5: 4, 3. (b) d = 0.25. (c) The change came from an L round, so the intensity-dependent version predicted d_L = 0.5 (4, 3); the record fits the H value instead. In this record the intensity-dependent version fails: the L-caused change decayed slowly. This is a contrary result in an invented record; keep it, do not explain it away.

## Discussion (8 minutes)

1. Why decay toward 4 in Lesson 18's case? What else could B be?

   *Expected reasoning:* The record was built that way (Tavi's state before the update). Other choices: the neutral midpoint 5 (C1), the state at the start of the year, or a long-run average. Each gives different predictions, and the manuscript picks none. SST 5.4 notes that the model "underrepresents the role of autobiographical memory in simulation persistence", so the text itself flags that what a state returns to is not worked out.

   *Common wrong answer:* "Always back to the start."

   *Response:* That is one declared choice; name it as such.

2. C5 and C9 disagree on no-feedback rounds. Can a case use both?

   *Expected reasoning:* Not on the same round. A case must declare one. C5 says carry over (no persistence modelling); C9 says decay. Results from the two are not comparable unless the choice is stated.

   *Common wrong answer:* "Use C5 and then decay at the end."

   *Response:* That is a third rule; if you want it, declare it.

3. If the intensity-dependent decay version fits a record well, has the Abstract's claim been shown?

   *Expected reasoning:* No. A model we built, with values we chose or fitted, fits an invented record. That shows the claim *can be stated* and is consistent with that record; it says nothing about real people, and a model with more parameters fits more patterns anyway.

   *Common wrong answer:* "Yes, it fits."

   *Response:* Recall Lesson 16: a fit cannot carry the interpretation by itself.

## Exit and Close (4 minutes)

**Exit ticket**
1. S = 7, B = 3, d = 0.5, two rounds with no feedback. Compute both states.
2. Name one thing the decay term buys and one thing it costs.
3. Finish the sentence correctly: "The value d = 0.2 comes from …"

**Answers**
1. 7 − 2 = 5; 5 − 1 = 4.
2. Buys (any one): fading can be expressed; the Abstract's claim can be stated in numbers; records like Lesson 18's can be fitted. Costs (any one): new parameters not in the manuscript; more parameters make fits easier and weaker as evidence; extra choices (B, which round's code).
3. … our added decay term (C9) fitted to an invented record; it is not an SST value.

Close: *We can now model a change that fades, and a version where intensity sets the fade rate. Next lesson asks: when a change does last, was it the intensity, or the number of times the feedback came?* The quiz follows this lesson.

## Support and extension

- **Support:** a "gap" column. Before each decay step, write the gap S − B, multiply it by d, subtract. Students who subtract d itself (6 − 0.2) see immediately that the units are wrong.
- **Extension:** show that after n silent rounds the gap is (1 − d)^n times the starting gap. Then find the d that halves the gap in exactly two rounds (1 − d = √0.5, d ≈ 0.293) and explain why "half-life" would be one more convention, not a manuscript value.

## Homework notes

Ines is the cox of the invented Harbour Juniors rowing crew. After an update her state is 8; B = 4; two training sessions are cancelled; the record shows 6.8 and 5.96.

- **Task 1 (2 points).** d = 0.3: gap 4, lose 1.2 → 6.8; gap 2.8, lose 0.84 → 5.96 (1 point). d = 0.6: gap 4, lose 2.4 → 5.6; gap 1.6, lose 0.96 → 4.64 (1 point).
- **Task 2 (1 point).** d = 0.3 matches the record exactly.
- **Task 3 (2 points).** (a) d = 0, and that path (8, 8) is exactly what B.2 with C5 gives: with d = 0 the decay term does nothing (1 point; 0.5 for d = 0 without naming B.2 with C5). (b) Because d = 0 is allowed, the decay model contains B.2 with C5 as a special case: any record B.2 with C5 fits, the decay model fits too, and it fits falling records as well. A model with an extra number we are free to choose fits more records, so a good fit tells us less (1 point). "The decay model is better because it fits more" earns 0 for (b).
