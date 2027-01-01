# Lesson 4 — Iterating the Loop
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | What happens to the error when the same feedback keeps arriving? |
| **By the end** | Students iterate the B.2 update for five rounds, find that with constant feedback each error is (1 − α) times the one before, and explain why a finite table can show a shrinking error but cannot show the limit that SST Appendix B.3 uses to define synchronization. |
| **Source** | SST Appendix B.2 Loop Dynamics; SST Appendix B.3 Stability Criterion; SST 5.5 Boundary Conditions and Pathological States (status sentence only) |
| **Before** | [Lesson 3 — One Step with Alpha](Lesson_03_One_Step_With_Alpha.md) |
| **After** | [Lesson 5 — Small Alpha, Large Alpha](Lesson_05_Small_Alpha_Large_Alpha.md) |
| **Student material** | [Printout](Printouts/Lesson_04_Printout.md) · [Homework](Homework/Lesson_04_Homework.md) |
| **Materials** | Printout (prediction line, five-row iteration table, partly completed table, blank table, B.3 text, exit ticket); calculators; board grid with rounds 1–6 across and warmth 0–10 up, for plotting the path |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

One B.2 step moves the state a fraction α of the way to the feedback. Repeat the step, carrying each new state into the next round, and you have an iteration.

Definition:
- **iteration**: one pass through predict, compare and update, carrying the new state into the next round.

With constant feedback F and C3 (f(S) = S, classroom convention), the error after each step is ε_{t+1} = F − S_{t+1} = F − S_t − α·(F − S_t) = (1 − α)·ε_t. So with α = 0.5 (C4, classroom convention) the error halves every round. It gets smaller every time and never becomes zero in any finite number of rounds. That is the unexpected result for students who expect the state to "arrive".

SST Appendix B.3 defines synchronization by a limit: "When the prediction error approaches zero over successive iterations", written as the limit of ε_t as t goes to infinity, "the simulation is said to be synchronized, and the identity enters a stable attractor state." A limit is a statement about the whole unending sequence. A table of five rows, or five hundred, can show an error that is shrinking; it cannot show where the sequence ends up, because the next row could change. This is a gap in what any finite record can establish (tension 10; Grade 11 treats it fully). SST 5.5 adds a status point: the model "has not yet been formally tested under conditions of identity disruption". The stability criterion is a definition in the manuscript, not a tested result.

The misunderstanding this lesson prevents (M8): **a shrinking error table shows the simulation is "synchronized".**

## Opening Problem (7 minutes)

Board and printout: *Tavi starts at state 2. The section gives warmth 8 at every rehearsal. With α = 0.5, after how many rehearsals will Tavi's state reach 8?* Students write a number (or "never") and one reason, 2 minutes; then a show of hands.

Likely answers and what to do:
- *2* (halfway, then the rest): the second step is half of the remaining gap, not the same size as the first. Keep it on the board.
- *12 or so* (some steady approach): keep it.
- *Never*: ask for the reason; if the student says "always half of what is left", write that on the board without endorsing it yet.

Close: "We will compute it rather than vote."

## Mini-Lesson (11 minutes)

Script:

"Same rule as yesterday, run again and again. The state you finish a round with is the state you start the next round with." Write S_2 = S_1 + α·ε_1, then S_3 = S_2 + α·ε_2, and so on.

"Watch the error column, not the state column."

### Worked example

Tavi: S_1 = 2, F_t = 8 every round, α = 0.5 (C3, C4: classroom conventions).

| Round t | S_t | F̂_t = S_t | F_t | ε_t | ΔS_t = 0.5·ε_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 2 | 2 | 8 | 6 | 3 | 5 |
| 2 | 5 | 5 | 8 | 3 | 1.5 | 6.5 |
| 3 | 6.5 | 6.5 | 8 | 1.5 | 0.75 | 7.25 |
| 4 | 7.25 | 7.25 | 8 | 0.75 | 0.375 | 7.625 |
| 5 | 7.625 | 7.625 | 8 | 0.375 | 0.1875 | 7.8125 |

Stated answer: after five rehearsals S_6 = 7.8125. Errors 6, 3, 1.5, 0.75, 0.375: each is half the one before. Plot the path on the board grid: it bends toward 8 and does not reach it.

Then show the algebra in one line: ε_{t+1} = (1 − α)·ε_t. With α = 0.5 the next error is 0.1875, then 0.09375, and so on: smaller every round, never 0.

### Non-example

A caption under the plot: *After five rehearsals the error is only 0.375, which is basically zero. Tavi's simulation is synchronized.*

Why it does not follow: (1) B.3 defines synchronization by the error approaching zero "over successive iterations", a limit over an unending sequence; five rows cannot show a limit. (2) "Basically zero" is a cut-off the caption never declares; 0.375 is 6% of the starting error, not zero. (3) The shrinking comes from our record (feedback held at 8) and our conventions (f(S) = S, α = 0.5); a different next rehearsal could enlarge the error again.

## Workshop (20 minutes)

### Guided practice

Together, 8 minutes. *Tavi's state starts at 9 after an over-hopeful first week. The section gives warmth 5 at every rehearsal. α = 0.5.* The printout table has round 1 completed and round 2 partly completed; finish together.

| Round t | S_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|
| 1 | 9 | −4 | −2 | 7 |
| 2 | 7 | −2 | −1 | 6 |
| 3 | 6 | −1 | −0.5 | 5.5 |
| 4 | 5.5 | −0.5 | −0.25 | 5.25 |

Support: the starter "Each error is ___ times the one before." Answer: 0.5. Point out that approach from above works the same way: negative errors, halving in size.

### Independent application

Alone, 10 minutes. *A different stretch of rehearsals: Tavi's state is 0, the section gives warmth 4 every time, and the case states α = 0.25.* Complete four rows and answer: (a) What number multiplies each error to give the next? (b) Predict ε_5 without computing S_5. (c) Does the table show the state "reaching" 4?

**Expected:**

| Round t | S_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|
| 1 | 0 | 4 | 1 | 1 |
| 2 | 1 | 3 | 0.75 | 1.75 |
| 3 | 1.75 | 2.25 | 0.5625 | 2.3125 |
| 4 | 2.3125 | 1.6875 | 0.421875 | 2.734375 |

(a) 0.75, that is 1 − α. (b) ε_5 = 0.75 × 1.6875 = 1.265625. (c) No; S_5 = 2.734375, and every error is 0.75 of the one before, so the gap never closes in a finite number of rounds. Round only final answers to two decimals; accept answers within 0.01.

## Discussion (8 minutes)

1. *With a smaller α (0.25) the error shrank more slowly. Is the α = 0.25 path 'less synchronized'?*

   *Expected reasoning:* Both paths have errors that shrink toward zero under constant feedback, so in B.3's sense both approach the same limit; α changes the speed, and B.3 says nothing about speed. Neither finite table shows the limit.

   *Common wrong answer:* "Yes, because its error is bigger at round 4."

   *Response:* B.3's condition is about where the sequence goes, not where it is at round 4.

2. *B.3 says the identity then 'enters a stable attractor state'. What would you need, beyond a table, to say that?*

   *Expected reasoning:* An argument about the whole sequence (like the one-line algebra, which holds only while feedback stays constant and α stays between 0 and 1), plus evidence that the feedback in a real record stays constant, which no record of a person could show.

   *Common wrong answer:* "More rows."

   *Response:* How many rows would settle it? Any number leaves the next row open.

3. *SST 5.5 says the model 'has not yet been formally tested under conditions of identity disruption'. Why mention that next to a definition of stability?*

   *Expected reasoning:* B.3 says what synchronization would mean; 5.5 reminds us the manuscript has not tested when or whether loops stabilize or break down. A definition is not a finding.

   *Common wrong answer:* "It means SST is wrong."

   *Response:* Untested is not wrong; it means our tables are illustrations of the rule, not evidence about people.

## Exit and Close (4 minutes)

**Exit ticket**
1. S_1 = 1, F = 7 every round, α = 0.5. Give ε_1, S_2, ε_2, S_3.
2. Does your two-row table show that the simulation is synchronized in B.3's sense? One sentence.

**Answers**
1. ε_1 = 6, S_2 = 4, ε_2 = 3, S_3 = 5.5.
2. No: B.3 defines synchronization by the error approaching zero over successive iterations (a limit); two rows show only that the error has halved once.

Closing sentence: "Every path today used one α. Next lesson the feedback jumps around, and we compare a small α with a large one on the same record."

## Support and extension

**Support.** Students who lose track of rows: give them a strip with three boxes (S, ε, new S) and an arrow from "new S" back to the next row's S. For the halving pattern, have students write the ratio ε_{t+1} ÷ ε_t in the margin of each row before any algebra.

**Extension.** Show that with constant feedback F and C3, S_{t+1} = F − (1 − α)^t·(F − S_1). Check it on the worked example (t = 5: 8 − 0.5^5 × 6 = 7.8125). Then: what happens for α = 1 (exact arrival in one step) and α = 2 (the state bounces between S_1 and 2F − S_1 forever)? Which of these has an error that "approaches zero over successive iterations"?

## Homework notes

[Homework 4](Homework/Lesson_04_Homework.md) uses Rafe at an invented chess club. 5 points.

- **Task 1 (2 points).** S_1 = 2, F = 7 each meeting, α = 0.4. Rows: ε 5, 3, 1.8; ΔS 2, 1.2, 0.72; S 4, 5.2, 5.92. Award 2 for all three rows correct, 1 for two rows (error carried forward from an earlier slip).
- **Task 2 (1 point).** Both ratios are 0.6, which is 1 − α (0.5); ε_4 = 0.6 × 1.8 = 1.08 (0.5). Accept ε_4 computed from S_4 = 5.92 (7 − 5.92 = 1.08) for the second half-point only if the ratio is also given.
- **Task 3 (2 points).** The newsletter caption *Rafe's state will keep rising at every meeting from now on.* A full rewrite says what the table shows: while the feedback stayed at 7, the state rose by smaller and smaller steps (2, 1.2, 0.72) toward 7, and with α between 0 and 1 it cannot pass 7 (1); and what it cannot show: the table says nothing about later meetings, where feedback below the state would give a negative error and a fall, and B.3 defines synchronization only by the error approaching zero "over successive iterations", a limit that three rows cannot establish (1). Award 0.5 for "we don't know future feedback" without B.3, or for B.3 without the point about later feedback.
