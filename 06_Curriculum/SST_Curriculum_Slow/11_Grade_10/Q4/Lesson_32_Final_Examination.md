# Lesson 32 — Final Examination
**Grade 10** · Affective Weight and Persistence · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | Can students carry out, without a template, each kind of reasoning the year taught, on new invented cases? |
| **By the end** | Students have sat the 50-point final under the conditions below; the teacher has the papers, a record of any administration issues, and the debrief plan for the next meeting. |
| **Source** | The whole year: SST Abstract; SST 2.2 Real-Time Feedback Sampling; SST 3.2 Affective Weighting of Feedback; SST 5.0 Limitations and Future Work; SST 5.1 Lack of Direct Neural Tracing; SST Appendix B: Symbolic Loop Formalism — B.1 Core Loop Variables, B.2 Loop Dynamics; SST Appendix C: Experimental Testing Paradigms — C.3 Emotional Feedback Learning Rate Calibration |
| **Before** | [Lesson 31 — Practice Final](Lesson_31_Practice_Final.md) |
| **After** | End of the Grade 10 course; Grade 11 (Stability, Rigidity, and Context) follows. |
| **Student material** | [Final paper](../Final/Final_Exam.md) · [Final key (teacher only)](../Final/Final_Exam_KEY.md) · [Printout (instructions and debrief sheet)](Printouts/Lesson_32_Printout.md) · [Homework (due at the debrief)](Homework/Lesson_32_Homework.md) |
| **Materials** | One final paper per student plus two spares; the Lesson 32 printout (candidate instructions, handed out with the paper; debrief sheet, kept for the next meeting); calculators (no phones); spare pens; a visible clock; a sign for the door |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

This period is the final examination: 50 points, 50 minutes, nine items covering all four quarters. The paper and its key are in the Final folder. The paper is built to be finished at about a minute a point: it asks students to read about 1,100 words and a full-mark script needs about 420 words and numbers (the key's administration line gives the counts). The lesson headings below are kept as **pacing checkpoints**: at each time shown, students should be at about the item shown. Announce the time quietly; do not stop anyone.

| Segment | Minutes | Pacing checkpoint |
|---|---|---|
| Opening Problem | 7 | about 3 minutes to settle and hear the instructions; item 1 (6 points) finished by minute 7 |
| Mini-Lesson | 11 | items 2–3 (11 points) finished by minute 18 |
| Workshop | 20 | items 4–7 (22 points) finished by minute 38 |
| Discussion | 8 | item 8 (5 points) finished and item 9 begun by minute 44 |
| Exit and Close | 4 | item 9 (6 points) finished; pens down at 50 |

The checkpoints follow the points: after settling, about 47 minutes remain for 50 points. Items 1–3 are mostly calculation and run a little faster than a minute a point; item 9, the bounded conclusion, is the longest piece of writing and needs its full six or seven minutes, which is why minute 44 is announced.

What the final assesses, item by item: 1 checking a declared conversion and one update (Lessons 2–3); 2 a missing round, valence versus sign, and disconfirmatory feedback (7–8); 3 one record under two rules with no step-by-step frame, and which convention their difference comes from (11); 4 bigger change or bigger weight, the rival in the record and the round that would tell them apart (12, 14); 5 a partly crossed record with an empty cell: which conclusions survive and which rounds would complete the test (15); 6 unrolling, weight set by age, and decay against B.2 (18–20); 7 intensity or repetition, and the condition the record lacks (21); 8 estimation, coders and what a change of coder alters (25, 28); 9 a bounded conclusion quoting SST 3.2 and B.1, citing SST 5.0/5.1, and judging the printed C.3 line by the kind of statement it is (1, 11, 13, 24, 26, 29). Every item ends in a judgement, a design or a bounded statement, and most items join two quarters' ideas with less framing than the tests: that is what makes the final the year's most demanding paper, not its length.

Conditions: individual work; calculators allowed; no notes. Students may write formulas they remember in the margin. Every case on the paper is invented and nothing on it asks about students themselves.

## Opening Problem (7 minutes)

Settle the room, hand out papers face down with the candidate-instruction half of the printout, read the instructions (Guided practice script below), and start the clock by minute 3. Checkpoint at 7 minutes: item 1.

Watch for students stuck on item 1's rescaling; do not prompt the rule, but you may point to the instruction *show every step*.

## Mini-Lesson (11 minutes)

No teaching during the exam. Checkpoint at 18 minutes: items 2–3. The two subsections below are for the teacher's debrief at the next meeting.

### Worked example

**A full-credit answer to item 3** (S_1 = 3; F_1 = 9 coded H, F_2 = 2 coded L; fixed α = 0.5; intensity-weighted rule α_H = 0.75, α_L = 0.25, classroom convention C7), to walk through at the debrief:

1. Fixed α: ε_1 = 9 − 3 = 6, ΔS = 3, S_2 = 6; ε_2 = 2 − 6 = −4, ΔS = −2, S_3 = 4.
2. Intensity-weighted: ε_1 = 6, ΔS = 0.75 × 6 = 4.5, S_2 = 7.5; ε_2 = 2 − 7.5 = −5.5, ΔS = 0.25 × (−5.5) = −1.375, S_3 = 6.125.
3. The second-round error differs between the rules (−4 against −5.5) because each rule carries its own S_2 forward.
4. The difference between 4 and 6.125 comes from the α values (one α of 0.5 against α_H and α_L; classroom conventions C4 and C7). The rules share the scale, f(S) = S and the form of the update, so with 0.5 on H and L rounds the paths would be identical.

How the 7 points appear in this answer (mark with the Final key; this breakdown is for the debrief walk-through):

| Element | Points |
|---|---|
| Fixed-α S_2 = 6 | 1 |
| Fixed-α S_3 = 4 | 1 |
| Intensity S_2 = 7.5 | 1 |
| Intensity S_3 = 6.125, using its own S_2 | 2 |
| The α values named as the source of the difference, as classroom conventions | 1 |
| Justified: the rules share the scale, f and the form of the update | 1 |

Where the Final key's element table differs from this breakdown, the key governs.

### Non-example

**A plausible answer to item 4 that loses marks:** *The round with the larger error changed the state much more, so it received greater weight, as SST 3.2 says.*

Why: it compares the size of ΔS instead of the update ratios ΔS ÷ ε (Lesson 12). Under a fixed α a larger error always gives a larger change, so this observation cannot tell "bigger change" from "bigger weight"; its conclusion happens to match the ratios (0.7 against 0.25) but is not drawn from them. It also names nothing else that could explain the pattern, although round 2 is the only round from the director (Lesson 14's confound with source). It earns none of the six points: no ratios, a judgement not drawn from ratios, no reason why ΔS cannot decide, no rival, no discriminating round and no predictions.

## Workshop (20 minutes)

Checkpoint at 38 minutes: items 4–7.

### Guided practice

**Instruction script, read aloud exactly before starting:**

*This is the Grade 10 final examination. It has nine items and 50 points. You have 50 minutes. Work alone. You may use a calculator; you may not use notes or a phone. Every case on the paper is invented. Show every step of each calculation: marks are given for each step, and a later step done correctly from an earlier mistake still earns its marks. Round only your final answer to two decimals. When you quote the manuscript, quote it word for word and give the section number; if you are not sure of the exact words, paraphrase without quotation marks. You earn nothing for agreeing or disagreeing with SST; you earn marks for reasoning. Aim for about a minute a point. I will tell you the time at 7, 18, 38 and 44 minutes; by minute 44 you should be starting item 9. You may begin.*

### Independent application

The timed paper: [Final_Exam.md](../Final/Final_Exam.md). Students work silently. Answer only procedural questions (a misprint, a missing page). If a student asks what a term means, reply: *Use the meaning from the lesson that taught it.* Record any disruption, misprint or illness on the class list.

## Discussion (8 minutes)

Checkpoint at 44 minutes: item 8 finished, item 9 begun. Silent work continues. The prompts below are the debrief to run at the next meeting, after marking.

1. *Item 9: which two tensions did a full answer need, and why could the printed C.3 line not support the poster?*

   *Expected reasoning:* Tension 8 (SST 3.2's "carries greater weight" against B.1's single "Learning rate (affective sensitivity or emotional weighting factor)" in a rule that applies one α) and tension 9 (SST 5.0 "empirically grounded" against SST 5.1 "has not yet been validated through direct neural tracing studies"). The C.3 line ends a hypothesis in a proposal with no results: it says what the authors expect, not what anyone found.

   *Common wrong answer:* naming the tensions without quoting, or treating the C.3 line as support for the poster.

   *Response:* Show the quotation elements in the key and have students rewrite one sentence with exact words and sections; then ask of the C.3 line, "Is this the manuscript reporting something it found, or saying what it expects?"

2. *Item 8: what did the change of coder alter, and what did it leave alone?*

   *Expected reasoning:* The grid estimate for a single α uses no intensity codes, so it is unchanged; any α_H/α_L comparison depends on the codes, and here the contrast reverses (Lesson 28). Nowhere does the manuscript give a rule for coding intensity (SST 5.3 admits that SST "does not predict the valence or intensity of emotional responses in a universal way"), so a dispute is settled by a coding rule declared in advance and applied blind, not by asking which coder agrees with SST.

   *Common wrong answer:* *a different coder changes the SSE.*

   *Response:* Only for a rule that uses the codes; ask which rule item 8(a) used.

3. *Across the paper, where did most lost marks come from: arithmetic, convention, source or reasoning?*

   *Expected reasoning:* Answered from the marked papers by item, with a routine for each (Student_Activities Reteaching routines M1–M8; the Practice Sets).

   *Common wrong answer:* *arithmetic.*

   *Response:* Compare with the element tables; reasoning elements usually carry more marks.

## Exit and Close (4 minutes)

At 46 minutes, say quietly that four minutes remain. At 50 minutes: pens down. Collect papers in seat order, count them against the class list, and collect the instruction sheets. Hand out the debrief sheet and Homework 32 (due at the debrief).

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
