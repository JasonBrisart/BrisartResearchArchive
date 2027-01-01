# Quarter 2 Guide — From Words to Symbols: Error and Update
**Grade 9** · The SST Proposal · **Quarter 2** · **8 lessons of 50 minutes**

## What this quarter teaches

In Quarter 1 students read SST's loop in words. This quarter they read the part of it that Appendix B writes in symbols. They learn to read the B.1 symbols aloud, compute signed prediction errors on a declared scale, and refuse a subtraction when a record's scales, coding direction or missing values do not allow it. They discover that B.2 names a predictive function f without saying what it is, adopt f(S) = S as a labelled classroom convention, and then run the update rule S_{t+1} = S_t + α·ε_t by hand for one step, five steps and several values of α, meeting overshoot and, briefly, the tension between B.2's single α and SST 3.2's claim that intense feedback carries greater weight (tension 8). The quarter ends by running the identical arithmetic on a bakery and a weather station, so that students can say what a well-fitting table shows and what it does not show. Every number the manuscript does not give is a classroom convention and is labelled wherever it is used: the −3..+3 feedback scale, f(S) = S, and every α value.

## Lessons

| Lesson | Question | What is new in this lesson |
|---|---|---|
| [Lesson 9 — Reading the Symbols](Lesson_09_Reading_The_Symbols.md) | What does each Appendix B.1 symbol say in words, and how do subscripts mark time? | Symbol–word translation both ways; subscripts as time steps; F in B.1 versus the Abstract. Q2 Project set. |
| [Lesson 10 — Computing Prediction Error](Lesson_10_Computing_Prediction_Error.md) | How is ε_t computed, and what does its sign mean on our scale? | Signed subtraction in the manuscript's order; the sign flips when the coding is reversed. |
| [Lesson 11 — When Subtraction Is Not Allowed](Lesson_11_When_Subtraction_Is_Not_Allowed.md) | When can an error not be computed from a record? | Pre-flight check; refuse (incompatible scales), repair (reversed coding), keep the gap (missing value as "—"). |
| [Lesson 12 — The Function Nobody Specified](Lesson_12_The_Function_Nobody_Specified.md) | How does B.2 get a predicted value from the simulation, and what happens when we must choose the rule ourselves? | Two rules for f give different errors from one record; the class declares f(S) = S. Q2 Quiz follows. |
| [Lesson 13 — One Update Step](Lesson_13_One_Update_Step.md) | How does B.2 change the simulation after one error? | The four-line update with α = 0.5; α = 1 as a different convention, not "the" rule. |
| [Lesson 14 — Running the Loop for Five Steps](Lesson_14_Running_The_Loop_Five_Steps.md) | What happens to the error when the same rule runs step after step? | Iteration tables; the error halves while feedback holds and jumps when it changes; conclusions limited to the run. |
| [Lesson 15 — Changing the Learning Rate](Lesson_15_Changing_The_Learning_Rate.md) | How does the choice of α change the run, and does one fixed α match what SST 3.2 says about intense feedback? | Four α values on one record; overshoot above α = 1; tension 8 disclosed. |
| [Lesson 16 — The Same Arithmetic Elsewhere](Lesson_16_The_Same_Arithmetic_Elsewhere.md) | If the B.2 rule fits bakery and weather records, what does a good fit on social records show? | Transfer to non-social records; fit versus mechanism; SST 6.0's measurement claim read as a claim. Q2 Project due; Q2 Test follows. |

Before this quarter: [Lesson 8 — Grounded or Validated?](../Q1/Lesson_08_Grounded_Or_Validated.md). After it: [Lesson 17 — Observed, Inferred or Unmeasured](../Q3/Lesson_17_Observed_Inferred_Or_Unmeasured.md).

## Assessments

| Assessment | When | Length | Points | Files |
|---|---|---|---|---|
| Q2 Quiz | Own short period after Lesson 12 (covers Lessons 9–12) | 15 minutes | 20 | [Quiz](Quiz/Q2_Quiz.md) · [Key](Quiz/Q2_Quiz_KEY.md) |
| Q2 Test | Own period after Lesson 16 (covers Lessons 9–16) | 50 minutes | 46 | [Test](Test/Q2_Test.md) · [Key](Test/Q2_Test_KEY.md) |
| Q2 Project — A Worked Loop Notebook | Set in Lesson 9; due after Lesson 16, before the test | — | 25 | [Project](Project/Q2_Project.md) · [Rubric](Project/Q2_Project_RUBRIC.md) |
| Homework | After every lesson | about 25 minutes each | 5 each | linked from each lesson |

## Reading

All from *Simulation Synchronization Theory* (June 2025). Students read the short passages in class from the printouts.

- **SST Appendix B: Symbolic Loop Formalism — B.1 Core Loop Variables** (Lessons 9–16): the six symbols and their glosses.
- **B.2 Loop Dynamics** (Lessons 10–16): step 1 (Simulation Prediction, the unspecified f), step 2 (Error Calculation), step 3 (Simulation Update Rule).
- **Abstract** (Lesson 9): the symbol list {S(t), R(t), E(t), F(t), A(t)}, recalled from Lesson 7 (tension 6).
- **3.1 Recursive Simulation Updating** (Lesson 14): iteration in words.
- **3.2 Affective Weighting of Feedback** and **Appendix A** "Emotional Salience Modulation" (Lesson 15): tension 8, disclosed briefly; Grade 10 develops it.
- **6.0 Final Synthesis** (Lesson 16): the measurement claim, read as a claim.

Not used this quarter: B.3 (Lesson 26), B.4 (named only, Lesson 20), B.5 (Lesson 25). Do not use stability or synchronization language when describing computed runs; say "the error shrank in this run".

## Materials to prepare

- A classroom Conventions box poster, started in Lesson 12 (feedback scale; f(S) = S) and extended in Lesson 13 (α = 0.5). Keep it up all quarter.
- The six B.1 lines on the board for Lesson 9, word column covered.
- A −3 to +3 number line on the board (Lessons 10, 13).
- Calculators for Lessons 13–16 and the test (every line must still be written).
- Four coloured pencils per student for Lesson 15.
- Copies of the Q2 Project sheet for Lesson 9.

## Printing

| Lesson | Print per student |
|---|---|
| 9 | [Printout](Printouts/Lesson_09_Printout.md), [Homework](Homework/Lesson_09_Homework.md), Q2 Project sheet |
| 10 | [Printout](Printouts/Lesson_10_Printout.md), [Homework](Homework/Lesson_10_Homework.md) |
| 11 | [Printout](Printouts/Lesson_11_Printout.md), [Homework](Homework/Lesson_11_Homework.md) |
| 12 | [Printout](Printouts/Lesson_12_Printout.md), [Homework](Homework/Lesson_12_Homework.md); Q2 Quiz for the following period |
| 13 | [Printout](Printouts/Lesson_13_Printout.md), [Homework](Homework/Lesson_13_Homework.md) |
| 14 | [Printout](Printouts/Lesson_14_Printout.md), [Homework](Homework/Lesson_14_Homework.md) |
| 15 | [Printout](Printouts/Lesson_15_Printout.md), [Homework](Homework/Lesson_15_Homework.md) |
| 16 | [Printout](Printouts/Lesson_16_Printout.md), [Homework](Homework/Lesson_16_Homework.md); Q2 Test for the following period |
