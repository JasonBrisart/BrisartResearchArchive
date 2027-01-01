# Lesson 14 — Running the Loop for Five Steps
**Grade 9** · The SST Proposal · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | What happens to the error when the same rule runs step after step? |
| **By the end** | Students complete a multi-step iteration table in which each row's S_{t+1} becomes the next row's S_t, describe the pattern in the error column in a sentence limited to the run they computed, and explain what happens to the pattern when the feedback changes partway through. |
| **Source** | SST Appendix B: Symbolic Loop Formalism — B.2 Loop Dynamics; SST 3.1 Recursive Simulation Updating |
| **Before** | [Lesson 13 — One Update Step](Lesson_13_One_Update_Step.md) |
| **After** | [Lesson 15 — Changing the Learning Rate](Lesson_15_Changing_The_Learning_Rate.md) |
| **Student material** | [Printout](Printouts/Lesson_14_Printout.md) · [Homework](Homework/Lesson_14_Homework.md) |
| **Materials** | Printout (conventions box, iteration tables for Run 1, Run 2 and Ilse, a blank axes grid for plotting ε against t, exit ticket); calculators allowed but every line written |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

B.2 begins "At each time step t, the system performs the following" (SST Appendix B.2): the three steps are meant to repeat. The output of one step, S_{t+1}, is the input S_t of the next. That repetition is what SST 3.1 describes in words: "Each time the individual anticipates a social interaction, a new iteration of the identity simulation is generated. This is not a copy of the prior model but a recursive update, incorporating both past experiences and new contextual inputs" (SST 3.1).

Term taught today:

- **iteration** — Running the same rule again on its own output, step after step.

In the table this means one discipline: **the last column of row t is copied into the S_t column of row t + 1.** Every later number depends on every earlier one, so a slip in row 1 travels through the whole run. (Keys mark this as error carried forward.)

What students should discover by computing, not be told first:

- In Run 1 (feedback steady at 0 for two weeks, then steady at 1) the error halves from one week to the next while the feedback stays the same: −2, −1; then 0.5, 0.25, 0.125.
- When the feedback changes, the error jumps (from −1 to 0.5 in Run 1; from −0.5 to 1.75 in Run 2) and then starts shrinking again.

Why it halves under our conventions: with f(S) = S, the error is the gap between S and F. Each update closes half of the gap (α = 0.5). If F does not change, half the gap remains, so the next error is half the last. This is a property of our conventions and of steady feedback; B.2 gives neither.

**What the class may conclude.** "In this run, with these conventions, the error shrank while the feedback stayed the same." Not: "the simulation became accurate", "Pell adjusted to his audience", or anything about the error reaching zero. Five rows show five rows. (Whether an error that keeps shrinking says anything about SST's synchronization is a Quarter 4 question.)

**The misunderstanding this lesson prevents:** treating the shrinking errors in a computed table as a discovery about Pell. Every number in the table follows from the starting value, the feedback codes and three conventions; the table shows what the rule does, not what happened inside anyone.

## Opening Problem (7 minutes)

On the board, from Lesson 13: Pell, Sunday show, S_1 = 2, F_1 = 0 → S_2 = 1.

> Week 2: the archivist codes F_2 = 0 again. Compute S_3. Then guess: if the archivist keeps coding 0 every week, what happens to Pell's simulation and to the error?

Students compute (3 minutes); guesses taken (4 minutes).

Expected computation: F̂_2 = 1, ε_2 = −1, ΔS_2 = −0.5, S_3 = 0.5.

Likely guesses and what to do:
- "It reaches 0 in two more weeks." Ask them to compute week 3: S_4 = 0.25, not 0. Each step closes half of what is left.
- "It keeps getting closer to 0 but never gets there." Accept as a guess about *these conventions with steady feedback*; note that we have not computed it and will not claim it.
- "Pell gets used to the audience." Record it as an interpretation, not something the numbers show; return to it in Discussion 2.

## Mini-Lesson (11 minutes)

Script:

> Read SST 3.1 with me: "This is not a copy of the prior model but a recursive update". In the table, "recursive" means one thing: the new simulation becomes the next row's starting simulation. Draw the arrow from the S_{t+1} column down and to the left into the next S_t box, every row.
>
> Then the four lines as before. Do not skip rows, and do not compute row 4 before row 3 is finished.

### Worked example

Run 1: Pell, Sunday show (invented), weeks 1–5. Conventions box: scale −3..+3; f(S) = S; α = 0.5 (each a classroom convention, not a manuscript value). Archivist's codes F = 0, 0, 1, 1, 1.

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 2 | 2 | 0 | −2 | −1 | 1 |
| 2 | 1 | 1 | 0 | −1 | −0.5 | 0.5 |
| 3 | 0.5 | 0.5 | 1 | 0.5 | 0.25 | 0.75 |
| 4 | 0.75 | 0.75 | 1 | 0.25 | 0.125 | 0.875 |
| 5 | 0.875 | 0.875 | 1 | 0.125 | 0.0625 | 0.9375 |

Results: ε = −2, −1, 0.5, 0.25, 0.125; S_2 … S_6 = 1, 0.5, 0.75, 0.875, 0.9375.

Read the error column aloud: "Weeks 1–2, steady feedback 0: the error halves, −2 then −1. Week 3, the feedback changes to 1: the error changes sign and size. Weeks 3–5, steady feedback 1: the error halves again." Bounded conclusion: *In this run, with these conventions, the error shrank in size whenever the feedback stayed the same from one week to the next, and changed when the feedback changed.*

### Non-example

A station newsletter (invented) reports the same table as: "By week 5 Pell's error was only 0.125, proving he had learned what his Sunday listeners want." This looks like a summary of the table but makes two claims the table cannot support: that a small error shows learning in Pell (the table shows what the rule computes from the codes and the conventions, and any start value would have produced shrinking errors with steady feedback) and that the result says what listeners "want" (F codes the archivist's judgement of the callers' response, nothing more).

## Workshop (20 minutes)

### Guided practice

Run 2 (a what-if run): same start, S_1 = 2, but suppose the archivist's codes were F = 0, 0, 0, 2, 2. Same conventions box.

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 2 | | 0 | | | |
| 2 | | | 0 | | | |
| 3 | | | 0 | | | |
| 4 | | | 2 | | | |
| 5 | | | 2 | | | |

Rows 1–2 are the same as Run 1 (students copy them). Do row 3 together, row 4 in pairs, row 5 alone.

Expected:

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 2 | 2 | 0 | −2 | −1 | 1 |
| 2 | 1 | 1 | 0 | −1 | −0.5 | 0.5 |
| 3 | 0.5 | 0.5 | 0 | −0.5 | −0.25 | 0.25 |
| 4 | 0.25 | 0.25 | 2 | 1.75 | 0.875 | 1.125 |
| 5 | 1.125 | 1.125 | 2 | 0.875 | 0.4375 | 1.5625 |

Then plot ε against t for both runs on the printout grid. Frame: "In Run ___, while the feedback stayed at ___, the error ___. When the feedback changed at week ___, the error ___."

Expected sentence for Run 2: while the feedback stayed at 0 (weeks 1–3) the error halved each week (−2, −1, −0.5); when the feedback changed to 2 at week 4 the error jumped to 1.75, then halved to 0.875.

### Independent application

Harrow Point (invented): Ilse, September outings 1–4. S_1 = 0; the coach codes F = −2, −2, 1, 1. Same conventions box.

Tasks: (a) complete the four-row iteration table; (b) write a bounded sentence describing the error column; (c) a crew member says "Ilse's simulation ended at 0.375, so she was nearly right by outing 4". What can and can't the table support?

Expected answers: (a)

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 0 | 0 | −2 | −2 | −1 | −1 |
| 2 | −1 | −1 | −2 | −1 | −0.5 | −1.5 |
| 3 | −1.5 | −1.5 | 1 | 2.5 | 1.25 | −0.25 |
| 4 | −0.25 | −0.25 | 1 | 1.25 | 0.625 | 0.375 |

(b) In this run, with these conventions, the error halved while the feedback stayed at −2 (−2, −1), jumped to 2.5 when the feedback changed to 1, and halved again (1.25). (c) The table supports: the last computed error was 1.25, and S_5 = 0.375 is the simulation the rule would carry into outing 5. It cannot support "nearly right" about outing 5, whose feedback is not in the record, or any claim about what Ilse thought.

## Discussion (8 minutes)

1. "In Run 1 week 3, the error changed sign. Did the rule do anything different that week?"
   *Expected reasoning:* Strong: no; the rule was identical every week. The change came from the feedback (0 to 1). Sudden changes in the error column come from the record, not from the rule.
   *Common wrong answer:* "The simulation overcorrected."
   *Response:* Check S_3 = 0.5 lies between S_2 = 1 and F_2 = 0; there was no overcorrection, the target moved.
2. "SST 3.1 says each new simulation incorporates 'both past experiences and new contextual inputs'. Does our table do that?"
   *Expected reasoning:* Strong: partly. S_{t+1} is built from S_t (which carries earlier steps) and the new feedback. But the rule uses only the current S and the current error; it does not look back at the list of past feedback. Whether that is enough to count as "past experiences" is a question to keep open (Quarter 4 returns to it).
   *Common wrong answer:* "Yes, completely." or "No, not at all."
   *Response:* Ask which column carries the past (S_t) and which carries the new input (F_t).
3. "Would the error keep halving forever if the feedback stayed at 1?"
   *Expected reasoning:* Strong: under our conventions, each extra step with F = 1 would halve it again, as far as we compute. We computed five steps; a claim about "forever" is not something our table shows, and B.2 does not tell us the feedback will stay the same.
   *Common wrong answer:* "Yes, so the error becomes zero."
   *Response:* Compute one more step (0.0625); it is smaller, not zero, and still only one more row.

## Exit and Close (4 minutes)

**Exit ticket**
1. Row t ends with S_{t+1} = 0.75. What goes in the S_t box of the next row?
2. S_1 = 0, F = 2, 2 (α = 0.5, f(S) = S, classroom conventions). Give ε_1, ε_2 and S_3.
3. Which is the bounded conclusion? (A) "The error shrank in this run while feedback stayed at 2." (B) "The simulation learned the true feedback."

**Answers**
1. 0.75. 2. ε_1 = 2, S_2 = 1; ε_2 = 1, S_3 = 1.5. 3. A.

Close: "Every run today used α = 0.5. Next lesson we change only α and see that the same record can give very different runs, including one where the simulation jumps past the feedback."

## Support and extension

- **Support:** a pre-drawn arrow on the printout from each S_{t+1} cell to the next S_t cell. Students who lose track work with a ruler covering the rows below.
- **Support:** students who are slow with halving decimals may write fractions (−1/2, 1/4, 1/8) and convert at the end; both are accepted.
- **Extension:** In Run 1, check that each ε in weeks 4–5 is exactly half the previous one, then show why: with F constant, ε_{t+1} = F − S_{t+1} = F − S_t − 0.5·ε_t = ε_t − 0.5·ε_t = 0.5·ε_t. State which conventions the proof uses (f(S) = S, α = 0.5, steady F).

## Homework notes

Homework: Ashby Puppet Theatre (invented); Juno, the new narrator for the Saturday matinee; the stage manager codes the audience's response. S_1 = −1; F = 1, 1, 1, 0; conventions scale −3..+3, f(S) = S, α = 0.5.

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | −1 | −1 | 1 | 2 | 1 | 0 |
| 2 | 0 | 0 | 1 | 1 | 0.5 | 0.5 |
| 3 | 0.5 | 0.5 | 1 | 0.5 | 0.25 | 0.75 |
| 4 | 0.75 | 0.75 | 0 | −0.75 | −0.375 | 0.375 |

- Task 1 (3 points): 1 point for rows 1 and 2 together, 1 point for row 3, 1 point for row 4; carry an early slip forward: a later row is right if it follows correctly from the student's own previous S_{t+1}.
- Task 2 (2 points): bounded sentence: while F stayed at 1 the error halved (2, 1, 0.5) (1); when F changed to 0 at matinee 4 the error changed sign (−0.75), and the sentence claims nothing about Juno or beyond the four matinees (1).
