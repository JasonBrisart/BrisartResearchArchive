# Lesson 22 — Same State, Different History
**Grade 10** · Affective Weight and Persistence · **Quarter 3** · **50 minutes**

| | |
|---|---|
| **Question** | Can two simulations with the same number respond differently? |
| **By the end** | Students state the state-sufficiency assumption built into B.2, compute B.2's prediction for two characters with equal states and different feedback histories, judge whether a record is consistent with the assumption, and connect a violation to the limitation SST names in 5.4, while listing rival explanations. |
| **Source** | SST 5.4 Role of Memory and Narrative Coherence; SST Appendix B.2 Loop Dynamics; SST 3.1 Recursive Simulation Updating |
| **Before** | [Lesson 21 — Intensity or Repetition?](Lesson_21_Intensity_Or_Repetition.md) |
| **After** | [Lesson 23 — Confirmed, Revised or Rejected](Lesson_23_Confirmed_Revised_Or_Rejected.md) |
| **Student material** | [Printout](Printouts/Lesson_22_Printout.md) · [Homework](Homework/Lesson_22_Homework.md) |
| **Materials** | Printout (history tables for Pell and Quin, Tamsin and Ulla, Vida and Wim; the "consistent / violates" frame); calculators |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

B.2's next state is S_{t+1} = S_t + α·(F_t − f(S_t)). Everything on the right-hand side is about *now*: the current state, the current feedback, a fixed α and a fixed f. History enters only through S_t. This is **state sufficiency**: the assumption, built into B.2, that the current S_t alone fixes the next update; history matters only through S_t. Lesson 19 showed the history is in S_t, as a weighted sum. State sufficiency says that is the only place it is.

The consequence is sharp. Two simulations with the same number, given the same feedback, must update identically under B.2, however different the routes by which they reached that number. One with a steady history and one with a turbulent history are indistinguishable to the rule.

SST itself flags a gap here. SST 5.4 says the theory "underrepresents the role of autobiographical memory in simulation persistence" and that long-term stability "likely depends on narrative coherence and memory integration, which may be incorporated into a future framework extension or hybrid model". SST 3.1 says updating incorporates "both past experiences and new contextual inputs". The appendix rule incorporates past experience only through S_t. So the manuscript's own limitation points at exactly the assumption students test today. (5.4 does not say *how* memory should enter; any added history term is a classroom model, not SST's.)

A record in which equal states respond differently to equal feedback is inconsistent with state sufficiency. It is not, by itself, evidence that history caused the difference: different people may simply have different α (SST 5.3 says emotional responses are "context-dependent and idiosyncratic"), the rounds may have differed in intensity, or the record may contain measurement error.

**The misunderstanding this lesson prevents:** assuming that the number in the model captures everything about the simulation, so that equal states must behave equally in the world, not just in the rule.

## Opening Problem (7 minutes)

Two invented second violinists, on the printout. Fixed α = 0.5, f(S) = S (C3, classroom convention, not a manuscript value), warmth scale (C1, classroom convention).

| | S_1 | F_1 | F_2 | F_3 | S_4 |
|---|---|---|---|---|---|
| Pell | 6 | 6 | 6 | 6 | ? |
| Quin | 2 | 2 | 10 | 6 | ? |

Ask: "Compute S_4 for both. Then at rehearsal 4, both receive F = 3. What does B.2 predict for each?"

Likely answers and what to do:
- Pell: 6, 6, 6 → S_4 = 6. Quin: 2, 6, 6 → S_4 = 6. Both then 4.5. Correct. Ask: "Does B.2 know that Quin was at 2 three rehearsals ago?" No.
- "Quin will drop more because he's been up and down." That is a guess about a character, not what the rule says. Write it on the board as a claim to check against the record in the Mini-Lesson.
- Arithmetic slip on Quin's round 2: (2 + 10) ÷ 2 = 6. Use the (1 − α)·S + α·F form from Lesson 19.

## Mini-Lesson (11 minutes)

> Read B.2 out loud and point to every quantity: S_t, F_t, f, α. Which one remembers the past? Only S_t. That is state sufficiency. It's not in the text as a sentence; it's built into the form of the rule.

Write the definition, then reveal the invented record for rehearsal 4: Pell's state afterwards is 4.5; Quin's is 3.5.

### Worked example

1. B.2 prediction: both have S_4 = 6, F_4 = 3, ε = −3, ΔS = −1.5, S_5 = 4.5.
2. Record: Pell 4.5, Quin 3.5.
3. Pell's record is consistent with B.2. Quin's update was −2.5 (ratio −2.5 ÷ −3 ≈ 0.83, against Pell's 0.5).
4. Equal states, equal feedback, different updates: this record is inconsistent with state sufficiency.
5. Link to the manuscript: SST 5.4 says the theory "underrepresents the role of autobiographical memory in simulation persistence". Quin's turbulent history is the kind of thing a memory term might carry.
6. Bounded statement: in this invented record, B.2 cannot account for Quin's update; history is one candidate explanation; others (a different α for Quin, an intensity difference, measurement error) are not ruled out. Both rounds were coded L, so intensity is ruled out in this case.

### Non-example

> *Pell's feedback averaged 6 and Quin's averaged 6 too, so their histories are the same and the different updates must be noise.*

The averages are equal ((6 + 6 + 6) ÷ 3 and (2 + 10 + 6) ÷ 3), but the histories are not: one is flat, one swings by 8 points. An average hides exactly the difference that a history term might use. And "must be noise" closes the question without evidence.

## Workshop (20 minutes)

### Guided practice

Two invented horn players. Fixed α = 0.5, f(S) = S.

| | S_1 | F_1 | F_2 | F_3 | S_4 | F_4 | Record of S_5 |
|---|---|---|---|---|---|---|---|
| Tamsin | 4 | 4 | 4 | 4 | | 8 | 6 |
| Ulla | 0 | 0 | 8 | 4 | | 8 | 6 |

Together: Tamsin 4, 4, 4 → S_4 = 4; Ulla 0, 4, 4 → S_4 = 4. B.2 predicts S_5 = 6 for both. The record shows 6 and 6: consistent with state sufficiency.

Then ask, using the frame on the printout: *This record is ___ with state sufficiency, because ___. It does / does not show that state sufficiency is true, because ___.*

Expected: consistent; it does not show the assumption is true. One consistent pair cannot show that every pair would match; Pell and Quin already broke it.

### Independent application

Two more invented players, α = 0.5, f(S) = S.

| | S_1 | F_1 | F_2 | S_3 | F_3 | Record of S_4 |
|---|---|---|---|---|---|---|
| Vida | 7 | 7 | 7 | | 5 | 6 |
| Wim | 10 | 10 | 4 | | 5 | 6.6 |

(a) Compute S_3 for both and B.2's prediction for S_4. (b) Is the record consistent with state sufficiency? (c) Compare Wim with Quin: what does the direction of each difference suggest about any simple "turbulent history means bigger updates" rule? (d) Name two rival explanations for Wim's result.

Expected answer: (a) Vida 7, 7 → S_3 = 7; Wim 10, 7 → S_3 = 7. B.2: ε = −2, ΔS = −1, S_4 = 6 for both. (b) Vida's is consistent; Wim's update was −0.4 (ratio 0.2), so the record is inconsistent with state sufficiency. (c) Quin, with a turbulent history, updated *more* than B.2 predicts; Wim, also with a turbulent history, updated *less*. A single rule "turbulent history means bigger updates" fits one and not the other; whatever history does (if anything), it is not that simple in these invented records. (d) Any two: Wim has a different α; the round differed in intensity or source; measurement error; Wim's recent drop (10 to 7) matters more than his overall history.

## Discussion (8 minutes)

1. Does SST 5.4 say B.2 is wrong?

   *Expected reasoning:* No. 5.4 says the theory "underrepresents" autobiographical memory and that this "may be incorporated into a future framework extension or hybrid model". It names a gap; it does not specify a fix, and it is not about B.2 specifically. Our reading, that state sufficiency is where the gap shows in the appendix rule, is a classroom inference.

   *Common wrong answer:* *Yes, SST admits the formula is wrong.*

   *Response:* Quote the sentence and ask which word in it says the formula is wrong.

2. If someone added a history term (say, α larger when recent feedback was variable), what would it buy and cost?

   *Expected reasoning:* Buys: it could fit Quin. Costs: it predicts Wim wrongly (he updated less); it adds parameters not in the manuscript; it is one of many possible history terms.

   *Common wrong answer:* "Add whatever term fits."

   *Response:* A term chosen to fit one record will fit the next record only by luck; declare it before looking.

3. Why can't we test state sufficiency on a single character?

   *Expected reasoning:* The test needs two cases with the same state and the same feedback but different histories. One character has one history at a time.

   *Common wrong answer:* "Run the same character twice."

   *Response:* The second run has a different history (it includes the first).

## Exit and Close (4 minutes)

**Exit ticket**
1. Define state sufficiency.
2. Two characters both have S = 5 and receive F = 9; α = 0.5. What does B.2 predict for each?
3. The record shows 7 and 8. Is it consistent with state sufficiency? Give one rival explanation other than history.

**Answers**
1. The assumption, built into B.2, that the current S_t alone fixes the next update; history matters only through S_t.
2. 7 for both.
3. No (the second updated by 3, not 2). Rivals: a different α for that character; an intensity or source difference in that round; measurement error.

Close: "B.2 can move a state by any amount, but it can only ever move it. Next lesson asks whether that is enough for the three outcomes the Abstract names: confirmed, revised, or rejected."

## Support and extension

- **Support:** a two-column "what B.2 can see / what B.2 cannot see" list for each pair. Students write S_t, F_t, α, f in the first column; the earlier feedback values in the second.
- **Extension:** write a modified rule with a declared history term (for example α_t = 0.5 + 0.1 × the number of the last three feedback values more than 3 points from the state, capped at 1). Check it against Pell, Quin and Wim. Report how many of the three it fits, and why a rule that fitted all three would still not show that SST includes memory.

## Homework notes

The invented school chess club. α = 0.5, f(S) = S. Rafe: S_1 = 5, F = 5, 5 → S_3 = 5. Sol: S_1 = 3, F_1 = 9 → S_2 = 6, F_2 = 4 → S_3 = 5. Both then receive F_3 = 7 (both coded L). Record: Rafe 6, Sol 6.6.

- **Task 1 (2 points).** Both S_3 = 5 (1 point); B.2 predicts 6 for both (ε 2, ΔS 1) (1 point).
- **Task 2 (2 points).** Inconsistent with state sufficiency: same state, same feedback, Rafe updated by 1 as predicted but Sol by 1.6, an update ratio of 0.8 against 0.5 (1 point). Quotes SST 5.4 "underrepresents the role of autobiographical memory in simulation persistence" with section, linked to Sol's history (1 point).
- **Task 3 (1 point).** One rival other than history, with a reason (Sol's α differs; intensity or source of the round; measurement error).
