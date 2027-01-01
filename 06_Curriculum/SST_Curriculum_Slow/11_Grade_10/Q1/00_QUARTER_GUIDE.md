# Quarter 1 Guide — The Update Rule by Hand
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **8 lessons of 50 minutes**

## What this quarter teaches

Students turn the Grade 9 loop into the arithmetic of SST Appendix B.2. They learn what each Appendix B symbol stands for and find that the manuscript never connects those symbols to the Abstract's list; they learn that subtraction needs compatible scales; they run one update step and then many, discovering that with constant feedback the error shrinks by the same factor each round and never reaches zero, so no finite table can show the synchronization that B.3 defines by a limit. They compare small and large α on the same record, then find two more things B.2 leaves to whoever uses it: the prediction function f and what to do when no feedback was sampled. The quarter ends by separating the sign of an error from the valence of the feedback, so that Quarter 2's question, whether some feedback "carries greater weight" (SST 3.2), is not confused with whether feedback was good or bad. All cases are invented; the recurring case is Tavi, the new second-violin section leader of the invented Linden Park Youth Orchestra.

## Lessons

| Lesson | Question | What is new in this lesson |
|---|---|---|
| [1 — Reading the Update Symbols](Lesson_01_Reading_The_Update_Symbols.md) | What does each symbol in Appendix B stand for, and how does it line up with the Abstract's list? | A symbol map for B.1 and a crosswalk attempt against the Abstract's {S(t), R(t), E(t), F(t), A(t)}: every pairing is unstated (tension 6). Q1 Project set. |
| [2 — Scales Before Subtraction](Lesson_02_Scales_Before_Subtraction.md) | When can a predicted and an observed score be subtracted? | Units, range and direction checks; star-to-warmth rescaling (C2); a reverse-coded scale that flips the sign. |
| [3 — One Step with Alpha](Lesson_03_One_Step_With_Alpha.md) | What does α do to a single update? | First full B.2 step under C3 and C4; α = 1 erases the past, α > 1 overshoots; SST gives no α value. |
| [4 — Iterating the Loop](Lesson_04_Iterating_The_Loop.md) | What happens to the error when the same feedback keeps arriving? | Five-row iteration; the (1 − α) pattern; B.3's limit read against a finite table; SST 5.5's status sentence. |
| [5 — Small Alpha, Large Alpha](Lesson_05_Small_Alpha_Large_Alpha.md) | How does the size of α change a path through mixed feedback? | Two paths on one record; volatility (C12); C.3's hypothesis wording matched by construction, so not evidence. |
| [6 — The Unstated Prediction Function](Lesson_06_The_Unstated_Prediction_Function.md) | Does the same state always produce the same error? | Rival choices of f give different errors from the same record; whether a round "confirms" depends on f; declaring f. |
| [7 — Missing Feedback Is Not Zero](Lesson_07_Missing_Feedback_Is_Not_Zero.md) | What should the model do in a round where nothing was sampled? | One record run three ways (skip, F = 0, ε = 0); convention C5; a recorded 0 versus a blank. |
| [8 — Signed Error Is Not Valence](Lesson_08_Signed_Error_Is_Not_Valence.md) | Does a negative error mean unfavorable feedback? | Valence × error-sign grid; disconfirmatory feedback as mismatch in either direction (SST 2.2); B.2 has no separate role for valence. |

## Assessments

| Assessment | When | Length | Points | Paper | Key or rubric |
|---|---|---|---|---|---|
| Q1 Quiz | Its own short period after Lesson 4 | 15 minutes | 20 | [Q1 Quiz](Quiz/Q1_Quiz.md) | [Key](Quiz/Q1_Quiz_KEY.md) |
| Q1 Test | Its own period after Lesson 8 | 50 minutes | 46 | [Q1 Test](Test/Q1_Test.md) | [Key](Test/Q1_Test_KEY.md) |
| Q1 Project — The Film Club Casebook | Set in Lesson 1; due after Lesson 8, before the test | Over the quarter | 25 | [Project](Project/Q1_Project.md) | [Rubric](Project/Q1_Project_RUBRIC.md) |

Homework: one per lesson, about 25 minutes, 5 points, each on a different invented case (Mei, Oskar, Juno, Rafe). Answers are in each lesson's Homework notes.

## Reading

The quarter quotes these sections of *Simulation Synchronization Theory* (June 2025). Teachers should read them in full before Lesson 1; students meet them as printed extracts.

| Section | Used in | What students take from it |
|---|---|---|
| SST Abstract | Lessons 1, 8 | The five-symbol list and its words; valence's role in "confirmed, revised, or rejected" |
| SST 2.2 Real-Time Feedback Sampling | Lessons 7, 8 | Feedback is sampled; "especially sensitive to disconfirmatory feedback" read as mismatch with the prediction |
| SST 2.3 Prediction Error Detection | Lessons 1, 3; Test item 9 | Where the manuscript places the mismatch; "This error signal is not purely cognitive" as a claim arithmetic cannot test |
| SST 5.1 Lack of Direct Neural Tracing | Lesson 1 entry check; Test item 9 | "has not yet been validated through direct neural tracing studies" |
| SST 5.5 Boundary Conditions and Pathological States | Lesson 4 | The status sentence only: "has not yet been formally tested under conditions of identity disruption" |
| Appendix A: Defined Terms and Concepts | Lesson 1 | Affective Prediction Error |
| SST Appendix B.1 Core Loop Variables | Lessons 1–3, 6 | The six symbol descriptions, including α's |
| SST Appendix B.2 Loop Dynamics | Lessons 2–8 | The three steps; f named but not specified; "At each time step t" |
| SST Appendix B.3 Stability Criterion | Lesson 4 | Synchronization defined by a limit (Grade 11 treats this fully) |
| SST Appendix C.3 Emotional Feedback Learning Rate Calibration | Lesson 5 | Hypothesis wording only, as a proposal with no reported results (Quarter 4 reads it in full) |

Classroom conventions introduced this quarter (each labelled in every file that uses it): C1 warmth 0–10 with 5 neutral (Lessons 1–2); C2 stars to warmth (Lesson 2); C3 f(S) = S and C4 α between 0 and 1, default 0.5 (Lesson 3); C12 volatility (Lesson 5); C5 no update for a missing round (Lesson 7).

## Materials to prepare

- Lesson 1: the B.1 list and the Abstract's symbol sentence written in two board columns; Q1 Project sheet for each student.
- Lesson 2: two aligned number lines on the board (0–10 warmth above 1–5 stars); optional card strips of the same for support.
- Lesson 3: board number line with a sliding marker; paper sliders for students who need them.
- Lesson 4: calculators; a board grid (rounds 1–6 across, warmth 0–10 up).
- Lesson 5: calculators; two marker colours for two paths on one grid.
- Lesson 6: three board columns headed with the three prediction functions.
- Lesson 7: the four-rehearsal log on the board with the cancelled rehearsal as a blank; three coloured cards per student for the three readings.
- Lesson 8: four index cards per pair (the opening-problem events); a large 3 × 3 grid on the board.

## Printing

| Lesson | Print per student |
|---|---|
| 1 | [Printout 1](Printouts/Lesson_01_Printout.md); [Homework 1](Homework/Lesson_01_Homework.md); [Q1 Project](Project/Q1_Project.md) |
| 2 | [Printout 2](Printouts/Lesson_02_Printout.md); [Homework 2](Homework/Lesson_02_Homework.md) |
| 3 | [Printout 3](Printouts/Lesson_03_Printout.md); [Homework 3](Homework/Lesson_03_Homework.md) |
| 4 | [Printout 4](Printouts/Lesson_04_Printout.md); [Homework 4](Homework/Lesson_04_Homework.md) |
| Quiz period | [Q1 Quiz](Quiz/Q1_Quiz.md) |
| 5 | [Printout 5](Printouts/Lesson_05_Printout.md); [Homework 5](Homework/Lesson_05_Homework.md) |
| 6 | [Printout 6](Printouts/Lesson_06_Printout.md); [Homework 6](Homework/Lesson_06_Homework.md) |
| 7 | [Printout 7](Printouts/Lesson_07_Printout.md); [Homework 7](Homework/Lesson_07_Homework.md) |
| 8 | [Printout 8](Printouts/Lesson_08_Printout.md); [Homework 8](Homework/Lesson_08_Homework.md) |
| Test period | [Q1 Test](Test/Q1_Test.md) |
