# Lesson 13 — One Update Step
**Grade 9** · The SST Proposal · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | How does B.2 change the simulation after one error? |
| **By the end** | Students carry out one full B.2 step in the four-line layout (F̂_t, ε_t, ΔS_t, S_{t+1}) with the conventions box filled in, check the direction of the update against the sign of the error, and explain why adding the whole error is a different convention (α = 1), not the same rule. |
| **Source** | SST Appendix B: Symbolic Loop Formalism — B.1 Core Loop Variables; B.2 Loop Dynamics (step 3, Simulation Update Rule) |
| **Before** | [Lesson 12 — The Function Nobody Specified](Lesson_12_The_Function_Nobody_Specified.md) |
| **After** | [Lesson 14 — Running the Loop for Five Steps](Lesson_14_Running_The_Loop_Five_Steps.md) |
| **Student material** | [Printout](Printouts/Lesson_13_Printout.md) · [Homework](Homework/Lesson_13_Homework.md) |
| **Materials** | Printout (conventions box with α added, four-line layout, Pell, Teodor and Ilse cases, number line, exit ticket); the classroom Conventions box poster from Lesson 12 |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

B.2's third step is the "Simulation Update Rule":

> S_{t+1} = S_t + α·ε_t. "The internal simulation is updated to reduce future error" (SST Appendix B.2).

Read it in words: the simulation at the next step equals the simulation now plus α times the error. B.1 lists the pieces: ΔS_t, "Update to the simulation at time t, based on error signal", and α, "Learning rate (affective sensitivity or emotional weighting factor)" (SST Appendix B.1).

Two terms are taught today:

- **learning rate α** — The number in S_{t+1} = S_t + α·ε_t that sets what fraction of the error is added to the simulation; B.1 glosses it as "affective sensitivity or emotional weighting factor".
- **update ΔS_t** — The change made to the simulation at step t: ΔS_t = α·ε_t, so S_{t+1} = S_t + ΔS_t.

B.1 and B.2 give no value for α. The class adopts **α = 0.5** (classroom convention, not a manuscript value): each update adds half of the error. With the two earlier conventions, one step now runs entirely by hand:

1. F̂_t = f(S_t) = S_t (convention f(S) = S)
2. ε_t = F_t − F̂_t (B.1, B.2)
3. ΔS_t = α·ε_t = 0.5·ε_t (convention α = 0.5)
4. S_{t+1} = S_t + ΔS_t (B.2)

Why "fraction of the error"? With f(S) = S, the gap between the simulation and the feedback is exactly ε_t. α = 0.5 closes half of that gap in one step. α = 1 would close all of it: the next simulation would equal the last feedback. α = 0 would ignore the feedback. The manuscript's gloss ("affective sensitivity") suggests that α expresses how strongly feedback moves the simulation; it does not say how large it is or whether it can change.

A sign check is built in: if ε_t is negative, ΔS_t is negative and the simulation moves down the scale (toward less approving); if ε_t is positive it moves up. Under our conventions the simulation always moves *toward* the feedback just sampled.

**The misunderstanding this lesson prevents (M5):** "α = 0.5 is SST's learning rate." It is ours; B.1 names α and gives no value. A second error to watch for is adding the whole error and calling it "the B.2 rule": that is the rule with α = 1, a different convention.

Language note for the teacher: in Lessons 13–16 describe results only as "the error shrank (or grew) in this run". Words such as "synchronized" or "stable" are not used until Quarter 4.

## Opening Problem (7 minutes)

On the board:

> Radio Kestrel, Pell's Sunday request show (invented). Going into week 1 the record gives Pell's simulation as S_1 = 2 (on the feedback scale). The archivist codes week 1 at F_1 = 0.
> Under our conventions, what was the error? If Pell's simulation "moves toward" the feedback, where might it be going into week 2? Give a number and say why.

Students write an answer (3 minutes); collect three or four (4 minutes).

Likely answers and what to do:
- "ε_1 = −2." Correct (F̂_1 = S_1 = 2 under f(S) = S; 0 − 2 = −2).
- "S_2 = 0, it goes to the feedback." That is a full step (α = 1). Keep it on the board.
- "S_2 = 1, halfway." Keep it too.
- "S_2 = 4" or "S_2 = −2 + 2". Ask which direction the simulation should move if the feedback was below the prediction. The sign check settles it.

Say: "B.2 decides between 0 and 1 with a number it does not give us."

## Mini-Lesson (11 minutes)

Script:

> B.2 step 3: S at t plus 1 equals S at t plus alpha times epsilon at t. The error tells you which way and how far; alpha tells you what fraction of that to take. B.1 calls alpha a "Learning rate" and adds in brackets "affective sensitivity or emotional weighting factor". It gives no number. Our convention: alpha is one half. Add it to the conventions box poster now.
>
> Every update is four lines, always in this order: predict, error, update, new simulation. Write each line in full, even when it looks obvious.

### Worked example

Pell, Sunday show, week 1. Conventions box: feedback scale of whole numbers −3..+3; f(S) = S; α = 0.5 (each a classroom convention, not a manuscript value).

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 2 | 2 | 0 | −2 | −1 | 1 |

Four lines:
1. F̂_1 = f(S_1) = 2
2. ε_1 = F_1 − F̂_1 = 0 − 2 = −2
3. ΔS_1 = α·ε_1 = 0.5 × (−2) = −1
4. S_2 = S_1 + ΔS_1 = 2 + (−1) = 1

Sign check: ε negative, ΔS negative, S moved from 2 down to 1, toward F_1 = 0. Answer: S_2 = 1, so under f(S) = S Pell's predicted feedback for week 2 is 1.

### Non-example

A notebook (invented) writes the same step as:

> S_2 = S_1 + ε_1 = 2 + (−2) = 0. "This is the B.2 update."

The arithmetic is correct, but it is the update with α = 1, not with the class's α = 0.5. Both are allowed by B.2; neither is given by it. The notebook's error is presenting one choice of α as "the" rule without declaring it. Corrected line: "With α = 1 (classroom convention, not a manuscript value), S_2 = 0."

## Workshop (20 minutes)

### Guided practice

Fenwick Chess Club (invented): going into tournament 8 of his first season, Teodor's simulation is S_8 = −1; the club secretary codes tournament 8 at F_8 = 1. Same conventions box.

Printout layout (filled together, one line at a time; students say each line aloud before writing):

| Line | Write | Teodor |
|---|---|---|
| 1. Predict | F̂_8 = f(S_8) = | −1 |
| 2. Error | ε_8 = F_8 − F̂_8 = | 1 − (−1) = 2 |
| 3. Update | ΔS_8 = α·ε_8 = | 0.5 × 2 = 1 |
| 4. New simulation | S_9 = S_8 + ΔS_8 = | −1 + 1 = 0 |
| Sign check | ε and ΔS same sign? S moved toward F_8? | yes; −1 → 0, toward 1 |

### Independent application

Harrow Point (invented): going into her sixth outing in August (outing 6), Ilse's simulation is S_6 = 0.5; the coach codes outing 6 at F_6 = 2.

Tasks: (a) write the conventions box; (b) the four lines and the sign check; (c) the club coach's notebook says "S_7 = 2.5, because she was 2 points out". Find the two things wrong with the coach's line.

Expected answers: (a) feedback scale of whole numbers −3..+3; f(S) = S; α = 0.5, each labelled classroom convention, not a manuscript value. (b) F̂_6 = 0.5; ε_6 = 2 − 0.5 = 1.5; ΔS_6 = 0.5 × 1.5 = 0.75; S_7 = 0.5 + 0.75 = 1.25. Sign check: positive error, positive update, S moved from 0.5 up toward 2. (c) The error is 1.5, not 2 (the coach compared feedback with 0 instead of with F̂_6 = 0.5), and the notebook added the error to F rather than adding α·ε to S (2 + 0.5 = 2.5 mixes F and S). Accept any wording that finds both: wrong error, wrong thing updated or α missing.

## Discussion (8 minutes)

1. "Under our conventions, can one update overshoot the feedback, that is, carry S past F?"
   *Expected reasoning:* Strong: not with α = 0.5: S moves half of the gap, so it stays between its old value and F. It could only pass F if α were bigger than 1.
   *Common wrong answer:* "Yes, if the error is big."
   *Response:* Try ε = −6 (from 3 to −3): ΔS = −3, S lands at 0, halfway. Size of error changes the step, not the fraction. (Lesson 15 tests α above 1.)
2. "B.2 says the simulation is updated 'to reduce future error'. Does one step show that the next error will be smaller?"
   *Expected reasoning:* Strong: no. The next error depends on the next feedback, which nobody knows yet. If week 2's feedback were +3, the error from S_2 = 1 would be 2, as large as before. The rule moves S toward the *last* feedback.
   *Common wrong answer:* "Yes, S is now closer."
   *Response:* Closer to F_1, not necessarily to F_2.
3. "B.1 calls α 'affective sensitivity or emotional weighting factor'. Does a fixed number 0.5 capture that?"
   *Expected reasoning:* Strong: a fixed α treats every error the same way: an error of −2 always gives ΔS = −1. Whether that matches what SST says elsewhere about intense feedback is the question for Lesson 15. Accept "not sure yet" with a reason.
   *Common wrong answer:* "Yes, 0.5 is the sensitivity."
   *Response:* Whose sensitivity, and to which feedback? The number is ours.

## Exit and Close (4 minutes)

**Exit ticket**
1. S_t = 0, F_t = −2, α = 0.5 (classroom convention). Give ε_t, ΔS_t and S_{t+1}.
2. S_t = −1.5, F_t = 1, α = 0.5. Give ε_t, ΔS_t and S_{t+1}.
3. Which value in item 1 came from a classroom convention rather than from B.2?

**Answers**
1. ε = −2 − 0 = −2; ΔS = −1; S_{t+1} = −1. 2. ε = 1 − (−1.5) = 2.5; ΔS = 1.25; S_{t+1} = −0.25. 3. α = 0.5 (and f(S) = S, which made F̂ = 0); the form S_{t+1} = S_t + α·ε_t is B.2's.

Close: "One step works. Next lesson we run the same rule again on its own output for five weeks and watch what the error does, including what happens when the feedback suddenly changes."

## Support and extension

- **Support:** the printout's four-line layout has the operation printed on each line (= S; F − F̂; 0.5 × ε; S + ΔS). Students who mix up S and F circle S values in one colour and F values in another before starting.
- **Support:** students who multiply negatives wrongly use the number line: half of an arrow of length 2 pointing left is an arrow of length 1 pointing left.
- **Extension:** for Pell's week 1 (S_1 = 2, F_1 = 0), find the α that would put S_2 at exactly 0.5. (S_2 = 2 + α·(−2) = 0.5, so α = 0.75.) Then explain why "finding the α that fits" one step tells us nothing about SST's α (B.1 gives none; a one-step fit can be made for any target between 0 and 2 with some α between 0 and 1).

## Homework notes

Homework: Pinecrest Bowling League (invented); Hollis, the new league announcer; the league secretary codes bowlers' response. Conventions: scale −3..+3 (whole numbers), f(S) = S, α = 0.5.

- Task 1 (2 points): Week 1: S_1 = 1.5, F_1 = −1. F̂_1 = 1.5; ε_1 = −1 − 1.5 = −2.5; ΔS_1 = −1.25; S_2 = 0.25. 2 points for all four lines; 1 point if one slip is carried forward correctly.
- Task 2 (2 points): Week 5: S_5 = −2, F_5 = 1. F̂_5 = −2; ε_5 = 1 − (−2) = 3; ΔS_5 = 1.5; S_6 = −0.5. Same marking.
- Task 3 (1 point): the secretary's S_6 = 1 is the update with α = 1 (−2 + 3 = 1): the secretary added the whole error. Answer must name α = 1 or "added the whole error, not half".
