# Lesson 7 — Missing Feedback Is Not Zero
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | What should the model do in a round where nothing was sampled? |
| **By the end** | Students run one record three ways (skip the blank, read it as F = 0, read it as ε = 0), compare the resulting states, declare convention C5, and explain why "no feedback", "feedback of 0" and "an error of 0" are three different claims about a rehearsal. |
| **Source** | SST Appendix B.2 Loop Dynamics ("At each time step t"); SST 2.2 Real-Time Feedback Sampling |
| **Before** | [Lesson 6 — The Unstated Prediction Function](Lesson_06_The_Unstated_Prediction_Function.md) |
| **After** | [Lesson 8 — Signed Error Is Not Valence](Lesson_08_Signed_Error_Is_Not_Valence.md) |
| **Student material** | [Printout](Printouts/Lesson_07_Printout.md) · [Homework](Homework/Lesson_07_Homework.md) |
| **Materials** | Printout (spreadsheet extract with a blank, three-way comparison tables for three records, exit ticket); calculators; the rehearsal log extract on the board, with the cancelled rehearsal written as a blank cell |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

SST Appendix B.2 says the three steps happen "At each time step t". SST 2.2 describes feedback as cues that "are sampled from the environment". Neither section says what happens at a time step when nothing was sampled: a rehearsal that was cancelled, a meeting nobody recorded. A model has to do something with that round, and the choice changes the numbers.

Definition:
- **missing round**: a round in which no feedback was sampled; it is not the same as feedback of 0 or an error of 0.

Three readings of a blank:
1. **Skip** (convention C5, classroom convention, not a manuscript value): no update that round; S carries over unchanged.
2. **F = 0**: treat the blank as the coldest possible response. This is what happens when a spreadsheet fills an empty cell with 0. It asserts that the section responded with total coldness, which the record does not say.
3. **ε = 0**: treat the blank as a perfect match. Under our current rule this gives the same numbers as skipping, but it asserts something different: that feedback was sampled and matched the prediction. If a later rule counts confirmations or treats no-feedback rounds specially (Lesson 20 does), the two readings come apart.

Only the skip reading says what the record says: nothing was observed. C5 adopts it.

The misunderstanding this lesson prevents (M2): **a round with no feedback counts as feedback 0 or as error 0.**

## Opening Problem (7 minutes)

On the board, the orchestra manager's log for four rehearsals, exported to a spreadsheet: *Feedback: 7, 5, [blank], 9. The rehearsal on 3 October was cancelled (hall flooded).* The spreadsheet's average column reads 5.25.

Ask (3 minutes, pairs): *How did the spreadsheet get 5.25? Is that the section's average response?*

Answer: (7 + 5 + 0 + 9) ÷ 4 = 5.25; the spreadsheet counted the blank as 0. The average of the three rehearsals that happened is 21 ÷ 3 = 7. Likely responses:
- *5.25 is right, there were four rehearsals.* Ask what the section did on 3 October (nothing; there was no rehearsal).
- *It should be 7.* Yes, for the three that happened. Ask: what should Tavi's state do on 3 October?

## Mini-Lesson (11 minutes)

Script:

"B.2 says 'At each time step t'. It does not say what to do at a time step with nothing sampled. We have three options, and they make three different claims." Write the three readings on the board with one sentence each: nothing observed; total coldness observed; a perfect match observed.

"We will run all three on one record. Then we will ask which claim the log actually makes."

### Worked example

Tavi: S_1 = 3, α = 0.5, F = 7, 5, —, 9 (round 3 cancelled). C3 and C4 as before (classroom conventions).

| Round | F | Skip (C5): ε, S_{t+1} | Blank as F = 0: ε, S_{t+1} | Blank as ε = 0: ε, S_{t+1} |
|---|---|---|---|---|
| 1 | 7 | 4, 5 | 4, 5 | 4, 5 |
| 2 | 5 | 0, 5 | 0, 5 | 0, 5 |
| 3 | — | no update, 5 | −5, 2.5 | 0 (asserted), 5 |
| 4 | 9 | 4, 7 | 6.5, 5.75 | 4, 7 |

Stated answer: after round 4, skip gives S_5 = 7; blank-as-0 gives 5.75. Reading the blank as 0 invents a cold rehearsal and drags Tavi's state down by 2.5, then round 4's error is inflated to 6.5 to recover part of it. Blank-as-ε = 0 gives 7, the same number as skip, but the log would now say round 3 was a perfect match, which nobody observed.

### Non-example

*Round 2 and round 3 are the same: in both, nothing changed.*

Why it is wrong: in round 2 feedback was sampled (warmth 5) and matched the prediction (ε = 0): an observed match. In round 3 nothing was sampled. The states agree, but the record supports "confirmed" for round 2 only. A count of matched rehearsals would be 1 under skip, 2 under ε = 0.

## Workshop (20 minutes)

### Guided practice

Together, 8 minutes. *Tavi: S_1 = 6, α = 0.5, F = —, 8, —, 4 (rounds 1 and 3 cancelled).* Fill two columns.

| Round | F | Skip (C5): S_{t+1} | Blank as F = 0: ε, S_{t+1} |
|---|---|---|---|
| 1 | — | 6 | −6, 3 |
| 2 | 8 | 7 (ε 2) | 5, 5.5 |
| 3 | — | 7 | −5.5, 2.75 |
| 4 | 4 | 5.5 (ε −3) | 1.25, 3.375 |

Support starter: "Under skip the state ends at ___; under blank-as-0 it ends at ___; the difference comes from ___ invented cold rehearsals." Answer: 5.5; 3.375; two.

### Independent application

Alone, 10 minutes. *Tavi, a run of bad weather: S_1 = 8, α = 0.25 (stated), F = 4, —, —, 6.* (a) Run skip and blank-as-0. (b) What is the gap between the two final states? (c) Write one sentence on what the log supports.

**Expected:**

| Round | F | Skip: S_{t+1} | Blank as 0: S_{t+1} |
|---|---|---|---|
| 1 | 4 | 7 | 7 |
| 2 | — | 7 | 5.25 |
| 3 | — | 7 | 3.9375 |
| 4 | 6 | 6.75 | 4.453125 |

(b) 6.75 − 4.453125 = 2.296875 (accept 2.30). (c) The log records two rehearsals that did not happen; it supports no update on those rounds, so the skip path (final state 6.75) is the one the record supports; the other path describes two cold rehearsals nobody observed.

## Discussion (8 minutes)

1. *Under our rule, skip and ε = 0 give the same numbers. Why insist on the difference?*

   *Expected reasoning:* They make different claims (nothing observed versus a match observed), and any rule or count that treats observed matches specially will separate them; the record must say what happened, not only what the numbers turn out to be.

   *Common wrong answer:* "Same numbers, same thing."

   *Response:* The non-example's count of matched rehearsals (1 versus 2).

2. *Could a model reasonably make the state drift when no feedback arrives?*

   *Expected reasoning:* Yes, as an added assumption (for instance, drifting toward a baseline), but B.2 has no such term; whoever adds it must declare it. Lesson 20 does exactly this.

   *Common wrong answer:* "B.2 already does that."

   *Response:* Look at the update rule; without ε there is nothing to add.

3. *In the opening problem the 0 came from software. In Lesson 5 a rehearsal had a recorded warmth of 0. How would you tell them apart in a log?*

   *Expected reasoning:* A recorded 0 has an observation behind it (the section ignored Tavi completely); a blank has a reason for no observation (cancelled). Logs need a separate code for 'not sampled'.

   *Common wrong answer:* "You can't, 0 is 0."

   *Response:* The number is the same; what was observed is not.

## Exit and Close (4 minutes)

**Exit ticket**
1. S_1 = 4, α = 0.5, F = —, 6. Give the final state under skip (C5) and under blank-as-0.
2. Which reading does a log that says "rehearsal cancelled" support? One reason.

**Answers**
1. Skip: 4 carried over, then ε = 2, final 5. Blank as 0: ε = −4, state 2; then ε = 4, final 4.
2. Skip: no feedback was sampled, so there is no observation to compute an error from.

Closing sentence: "We have now settled the scale, the step, the prediction rule and the blanks. Last lesson of the quarter: the sign of an error. Does negative mean bad?"

## Support and extension

**Support.** Give students three coloured cards for the three readings; they hold up the reading they are computing before each blank row. Students who still fill blanks with 0: ask them to write next to the blank what the section did that day (nothing; cancelled) and then whether "warmth 0" describes that.

**Extension.** On the worked-example record, continue both the skip path and the blank-as-0 path for four more rounds of feedback 4, 8, 6, 2, and record the gap between the paths after each round. The gap is 1.25 after round 4, then 0.625, 0.3125, 0.15625 and 0.078125: it halves every round (with α = 0.5) whatever the feedback is. Ask students to show why (both paths receive the same feedback, so the gap g becomes (1 − α)·g each round), and then: if the gap shrinks, does the choice of reading matter? (It matters for every state reported in between, and for any claim about what happened on the cancelled day.)

## Homework notes

[Homework 7](Homework/Lesson_07_Homework.md) uses Rafe at the invented chess club. 5 points.

- **Task 1 (2 points).** S_1 = 5, α = 0.5, F = 9, —, 3. Skip: S = 7, 7, 5 (1). Blank as 0: S = 7, 3.5, 3.25 (1).
- **Task 2 (1 point).** Skip and ε = 0 give the same states (7, 7, 5) (0.5); ε = 0 claims a matched meeting that never took place (0.5).
- **Task 3 (2 points).** Two logs: meeting 4 *club met; nobody spoke to Rafe all evening; warmth 0* and meeting 5 *club cancelled (exam week)*. Meeting 4 is a recorded F = 0 and is updated normally (1); meeting 5 is a missing round, no update under C5 (1).
