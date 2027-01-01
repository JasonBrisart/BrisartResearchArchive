# Lesson 32 — Final Examination
**Grade 10** · Affective Weight and Persistence · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | Can students carry out, without a template, each kind of reasoning the year taught, on new invented cases? |
| **By the end** | Students have sat the 50-point final under the conditions below; the teacher has the papers, a record of any administration issues, and the debrief plan for the next meeting. |
| **Source** | The whole year: SST Abstract; SST 3.2 Affective Weighting of Feedback; SST 5.0 Limitations and Future Work; SST 5.1 Lack of Direct Neural Tracing; SST Appendix B: Symbolic Loop Formalism — B.1 Core Loop Variables, B.2 Loop Dynamics; SST Appendix C: Experimental Testing Paradigms — C.3 Emotional Feedback Learning Rate Calibration |
| **Before** | [Lesson 31 — Practice Final](Lesson_31_Practice_Final.md) |
| **After** | End of the Grade 10 course; Grade 11 (Stability, Rigidity, and Context) follows. |
| **Student material** | [Final paper](../Final/Final_Exam.md) · [Final key (teacher only)](../Final/Final_Exam_KEY.md) · [Printout (instructions and debrief sheet)](Printouts/Lesson_32_Printout.md) · [Homework (due at the debrief)](Homework/Lesson_32_Homework.md) |
| **Materials** | One final paper per student plus two spares; the Lesson 32 printout (candidate instructions, handed out with the paper; debrief sheet, kept for the next meeting); calculators (no phones); spare pens; a visible clock; a sign for the door |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

This period is the final examination: 50 points, 50 minutes, ten items covering all four quarters. The paper and its key are in the Final folder. The lesson headings below are kept as **pacing checkpoints**: at the end of each segment, students should be at about the item shown. Announce the checkpoint time quietly; do not stop anyone.

| Segment | Minutes | Pacing checkpoint |
|---|---|---|
| Opening Problem | 7 | settle, read instructions, items 1–2 |
| Mini-Lesson | 11 | items 3–5 |
| Workshop | 20 | items 6–9 |
| Discussion | 8 | item 10 |
| Exit and Close | 4 | check and collect |

What the final assesses, item by item: 1 checking a declared conversion and one update (Lessons 2–3); 2 comparing two α paths and what estimating a learning rate would need (4–5, 25); 3 a blank round, valence versus sign, and disconfirmatory feedback (7–8); 4 one record under two rules and where their difference comes from (11); 5 bigger change or bigger weight, the rival in the record and the round that would tell them apart (12, 14); 6 a confound, a partial fix and the crossed design (15); 7 unrolling, weight set by age, and decay (19–20); 8 intensity or repetition, the missing condition, and what B.2 cannot express (18, 21–22); 9 estimation, coder dependence and SST 5.3 (25, 27–28); 10 a bounded conclusion quoting SST 3.2 and B.1, naming the notation gap, citing SST 5.0/5.1, and judging printed extracts by the kind of statement each is (1, 13, 24, 26, 29). Every item ends in a judgement, a design or a bounded statement, not only a calculation: that is what makes the final the year's most demanding paper.

Conditions: individual work; calculators allowed; no notes. Students may write formulas they remember in the margin. Every case on the paper is invented and nothing on it asks about students themselves.

## Opening Problem (7 minutes)

Settle the room, hand out papers face down with the candidate-instruction half of the printout, read the instructions (Guided practice script below), and start the clock. Checkpoint at 7 minutes: items 1–2.

Watch for students stuck on item 1's rescaling; do not prompt the rule, but you may point to the instruction *show every step*.

## Mini-Lesson (11 minutes)

No teaching during the exam. Checkpoint at 18 minutes: items 3–5. The two subsections below are for the teacher's debrief at the next meeting.

### Worked example

**A full-credit answer to item 4** (S_1 = 3; F_1 = 9 coded H, F_2 = 2 coded L; fixed α = 0.5; intensity-weighted rule α_H = 0.75, α_L = 0.25, classroom convention C7), to walk through at the debrief:

1. Fixed α: ε_1 = 9 − 3 = 6, ΔS = 3, S_2 = 6; ε_2 = 2 − 6 = −4, ΔS = −2, S_3 = 4.
2. Intensity-weighted: ε_1 = 6, ΔS = 0.75 × 6 = 4.5, S_2 = 7.5; ε_2 = 2 − 7.5 = −5.5, ΔS = 0.25 × (−5.5) = −1.375, S_3 = 6.125.
3. The second-round error differs between the rules (−4 against −5.5) because each rule carries its own S_2 forward.
4. Declared: the update's form is B.2's; f(S) = S, the warmth scale, the codes and the α values are classroom conventions, not manuscript values. The difference between 4 and 6.125 comes from the α values (C4 against C7): the rules share the scale, f and the form, and with 0.5 on H and L rounds the paths would be identical.

How the 6 points appear in this answer (mark with the Final key; this breakdown is for the debrief walk-through):

| Element | Points |
|---|---|
| Fixed-α S_2 = 6 | 1 |
| Fixed-α S_3 = 4 | 1 |
| Intensity S_2 = 7.5 | 1 |
| Intensity S_3 = 6.125, using its own S_2 | 2 |
| Conventions declared as classroom conventions, and the difference traced to the α values | 1 |

Where the Final key's element table differs from this breakdown, the key governs.

### Non-example

**A plausible answer to item 5 that loses marks:** *The round with the larger error changed the state much more, so it received greater weight, as SST 3.2 says.*

Why: it compares the size of ΔS instead of the update ratios ΔS ÷ ε (Lesson 12). Under a fixed α a larger error always gives a larger change, so this observation cannot tell "bigger change" from "bigger weight"; its conclusion happens to match the ratios (0.7 against 0.25) but is not drawn from them. It also names nothing else that could explain the pattern, although round 2 is the only round from the director (Lesson 14's confound with source). It earns none of the five points: no ratios, a judgement not drawn from ratios, no reason why ΔS cannot decide, and no rival or discriminating round.

## Workshop (20 minutes)

Checkpoint at 38 minutes: items 6–9.

### Guided practice

**Instruction script, read aloud exactly before starting:**

*This is the Grade 10 final examination. It has ten items and 50 points. You have 50 minutes. Work alone. You may use a calculator; you may not use notes or a phone. Every case on the paper is invented. Show every step of each calculation: marks are given for each step, and a later step done correctly from an earlier mistake still earns its marks. Round only your final answer to two decimals. When you quote the manuscript, quote it word for word and give the section number; if you are not sure of the exact words, paraphrase without quotation marks. You earn nothing for agreeing or disagreeing with SST; you earn marks for reasoning. I will tell you the time at 7, 18, 38 and 46 minutes. You may begin.*

### Independent application

The timed paper: [Final_Exam.md](../Final/Final_Exam.md). Students work silently. Answer only procedural questions (a misprint, a missing page). If a student asks what a term means, reply: *Use the meaning from the lesson that taught it.* Record any disruption, misprint or illness on the class list.

## Discussion (8 minutes)

Checkpoint at 46 minutes: item 10. Silent work continues. The prompts below are the debrief to run at the next meeting, after marking.

1. *Item 10: which three tensions did a full answer need, and why could none of the three printed extracts support the poster?*

   *Expected reasoning:* Tension 8 (SST 3.2's "carries greater weight" against B.1's single "Learning rate (affective sensitivity or emotional weighting factor)" in a rule that applies one α); tension 6 (the Abstract names A(t), Affective weight, with no stated link to α); tension 9 (SST 5.0 "empirically grounded" against SST 5.1 "has not yet been validated through direct neural tracing studies"). Each extract is a different kind of statement, and none is a finding: B.2's "modulating how strongly feedback reshapes identity" says what α is meant to do; Appendix A "posits"; the C.3 line ends a hypothesis in a proposal with no results.

   *Common wrong answer:* naming the tensions without quoting, or reading B.2's "reshapes identity" as support for the poster.

   *Response:* Show the quotation element in the key and have students rewrite one sentence with exact words and sections; then ask, for each extract, "Is this the manuscript reporting something it found, or saying what it proposes?"

2. *Item 9: what did coder dependence have to do with estimating α?*

   *Expected reasoning:* The grid estimate for a single α does not depend on intensity codes, but any α_H/α_L comparison does; a change of coder moves rounds between groups and can shrink or reverse the contrast (Lesson 28). SST 5.3 gives no universal account of intensity, so the dispute is settled by a coding rule declared in advance and applied blind, not by asking which coder agrees with SST.

   *Common wrong answer:* *a different coder changes the SSE.*

   *Response:* Only for a rule that uses the codes; ask which rule item 9 used.

3. *Across the paper, where did most lost marks come from: arithmetic, convention, source or reasoning?*

   *Expected reasoning:* Answered from the marked papers by item, with a routine for each (Student_Activities Reteaching routines M1–M8; the Practice Sets).

   *Common wrong answer:* *arithmetic.*

   *Response:* Compare with the element tables; reasoning elements usually carry more marks.

## Exit and Close (4 minutes)

At 50 minutes: pens down. Collect papers in seat order, count them against the class list, and collect the instruction sheets. Hand out the debrief sheet and Homework 32 (due at the debrief).

**Exit ticket**

Exit ticket: not used (final examination).

**Answers**

See the [Final key](../Final/Final_Exam_KEY.md) for every item's answer, element table and acceptable alternatives.

Closing sentence to students: *Thank you. Papers are marked against the key before the debrief; at the debrief we use the marked papers to go back over the items that cost the most marks.*

## Support and extension

**Support.** Access arrangements as the school's policy sets them (extra time, a separate room, a reader for the instructions or the case text; a reader may not explain terms). Students with extra time keep the same checkpoints, scaled. A student who misses the final sits it at the first opportunity under the same conditions.

**Extension.** Students who finish early check each calculation item by recomputing it a second way (for example, checking an unrolled state by stepping forward) and check every quotation for exact words and a section number. No additional material is handed out during the examination.

## Homework notes

Homework 32, due at the debrief meeting: a Juno debate-club record, S_1 = 1, F_1 = 6 coded H, F_2 = 5 coded L.

- **Task 1 (3 points).** Fixed α = 0.4: ε_1 = 5, S_2 = 3; ε_2 = 2, S_3 = 3.8 (1). Intensity rule α_H = 0.6, α_L = 0.2 (C7, classroom convention): ΔS_1 = 3, S_2 = 4; ε_2 = 1, ΔS_2 = 0.2, S_3 = 4.2 (1). Update ratios: fixed 0.4, 0.4; intensity 0.6, 0.2 (1). Error carried forward.
- **Task 2 (2 points).** Rewrite of the invented claim *Juno's record proves her α is high, so she is a sensitive debater.* 1 point: the paths are model outputs from declared conventions, not a measured record, so nothing about "her α" has been estimated; even an estimate would describe a record under choices. 1 point: no conclusion about any person's sensitivity, with SST 5.1 or C.3 status cited accurately. No credit for agreeing or disagreeing with SST.
