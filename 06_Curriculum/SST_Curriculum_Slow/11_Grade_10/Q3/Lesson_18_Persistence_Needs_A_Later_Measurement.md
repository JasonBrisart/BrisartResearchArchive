# Lesson 18 — Persistence Needs a Later Measurement
**Grade 10** · Affective Weight and Persistence · **Quarter 3** · **50 minutes**

| | |
|---|---|
| **Question** | What does B.2 predict when the feedback stops? |
| **By the end** | Students separate an immediate measure from a delayed one, declare a retention interval and what happens in it, compute what B.2 (with convention C5) predicts across the interval, and state what a mismatch with a record shows about B.2. |
| **Source** | SST Appendix B.2 Loop Dynamics; SST Abstract |
| **Before** | [Lesson 17 — Two Jobs for Affect](Lesson_17_Two_Jobs_For_Affect.md) |
| **After** | [Lesson 19 — Unrolling the Update](Lesson_19_Unrolling_The_Update.md) |
| **Student material** | [Printout](Printouts/Lesson_18_Printout.md) · [Homework](Homework/Lesson_18_Homework.md) |
| **Materials** | Printout (Tavi's six-rehearsal record, model-versus-record table, Lio and Nell records); board space for two columns, "B.2 predicts" and "Record shows" |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Lesson 17 said persistence needs a later measurement. Today students find out what the manuscript's own update rule says about that later measurement. B.2 runs "At each time step t": predict F̂_t = f(S_t), compute ε_t = F_t − F̂_t, update S_{t+1} = S_t + α·ε_t. Every change to S comes from an error, and every error needs observed feedback. In a round with nothing sampled, B.2 has nothing to compute. Quarter 1 settled what the course does then: convention C5 (classroom convention, not a manuscript value), no update, S carries over unchanged.

Follow that through and something surprising appears. Under B.2 with C5, an update never fades. Whatever the state is when feedback stops, it stays there until feedback starts again. Persistence is not governed by intensity or anything else; it is automatic and total. That means B.2, as written, cannot express the Abstract's claim that "Affective intensity governs simulation persistence": there is no term in the rule through which intensity, or anything, could make one change last longer than another.

Two terms. An **immediate measure** is the state taken right after the update; a **delayed measure** is the state taken at the declared later point. The **retention interval** is the declared stretch of rounds between an update and the later measurement of it. Persistence (Lesson 17) is read by comparing the delayed measure with the immediate one, with the interval and its contents stated.

A note on "records" of S. In these invented records the state is given as a number, as if it could be read off. How a state could actually be measured is a real problem; Lesson 27 takes it up. Today the record is a teaching device: it lets us compare what the rule predicts with something that did not come from the rule.

**The misunderstanding this lesson prevents (M7):** taking a change measured right after feedback as evidence that the change persists.

## Opening Problem (7 minutes)

Invented record, on the printout. Tavi, warmth scale (C1, classroom convention, not a manuscript value), f(S) = S (C3, classroom convention), α = 0.5. Rehearsals 1–3 have feedback; rehearsals 4–6 are cancelled for building work, so nothing is sampled.

| Rehearsal t | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| F_t | 8 | 6 | 6 | — | — | — |

S_1 = 4. Ask: "Using B.2, what is Tavi's state after rehearsal 3? What does B.2 say it will be after rehearsals 4, 5 and 6?" Pairs compute.

Likely answers and what to do:
- S_2 = 6, S_3 = 6, S_4 = 6, then "6, 6, 6". Correct under C5. Ask: "Why 6? What in B.2 made it stay?" Answer: nothing changed it; there was no error to add.
- Someone treats the blanks as F = 0: 3, 1.5, 0.75. Remind them of Quarter 1's missing-round lesson: a cancelled rehearsal is not freezing-cold feedback. Keep the numbers on the board; they return in the Discussion.
- "I don't know, the rule doesn't say." That is the best answer to the second half, and exactly the point of today. Ask what the course's convention C5 decides.

## Mini-Lesson (11 minutes)

> Here is what B.2 predicts: 6, 6, 6. Now here is the invented record for the same three cancelled rehearsals: 5.6, 5.28, 5.024. The record falls back toward where Tavi started. The rule says flat. Which column is the model and which is the world? In this invented case the record plays the world.

Write the two columns and the terms: immediate measure (S_4 = 6, taken right after rehearsal 3), retention interval (rehearsals 4–6: three rounds, nothing sampled), delayed measure (the state after rehearsal 6, S_7).

> Read B.2 term by term. Prediction, error, update. Is there any term that acts when there is no feedback? No. So under B.2 every change persists completely until the next feedback. That is a strong prediction, and this record breaks it.

### Worked example

Tavi, α = 0.5, S_1 = 4.

| Rehearsal t | S_t | F_t | ε_t = F_t − S_t | ΔS_t = 0.5·ε_t | S_{t+1} | Record of S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 4 | 8 | 4 | 2 | 6 | 6 |
| 2 | 6 | 6 | 0 | 0 | 6 | 6 |
| 3 | 6 | 6 | 0 | 0 | 6 | 6 |
| 4 | 6 | — | none | none (C5) | 6 | 5.6 |
| 5 | 6 | — | none | none (C5) | 6 | 5.28 |
| 6 | 6 | — | none | none (C5) | 6 | 5.024 |

1. Immediate measure: S_4 = 6.
2. Retention interval: rehearsals 4, 5, 6; nothing sampled in any of them.
3. Delayed measure: S_7. B.2 with C5 predicts 6; the record shows 5.024.
4. Mismatch: 6 − 5.024 = 0.976 at the delayed measure (0.4 and 0.72 at the two earlier points).
5. What it shows: B.2 has no term that changes S without feedback, so it cannot produce the fall. This is a mismatch between a model and an invented record; it does not show anything about a real person, and it does not show that SST's persistence claim is false. It shows that the rule in B.2 cannot *state* a persistence claim at all.

### Non-example

> *Tavi's state was 6 after rehearsal 2 and still 6 after rehearsal 3, so the round-1 change persisted.*

The interval here (rehearsal 3) was not empty: Tavi received F = 6, which matched the prediction (ε = 0). A matching round is a confirmation, not a gap. Under B.2 a confirmed state stays put whether or not anything "persists" on its own. Persistence needs the interval and its contents declared; this one contained feedback that held the state in place, so it cannot separate persistence from repeated confirmation.

## Workshop (20 minutes)

### Guided practice

Lio, an oboist (invented). S_1 = 3, α = 0.5, rehearsal 1: F = 7. Then the woodwind sectionals (rehearsals 2–5) are cancelled: nothing sampled. The record gives Lio's state after rehearsal 5 as 4.2.

Students fill this frame together (it is on the printout):

| Item | Answer |
|---|---|
| Update at rehearsal 1 | ε = 7 − 3 = 4; ΔS = 2; S_2 = 5 |
| Immediate measure | S_2 = 5 |
| Retention interval | rehearsals 2–5: four rounds, nothing sampled |
| Delayed measure | S_6 (after rehearsal 5): record 4.2 |
| B.2 with C5 predicts | 5 |
| Mismatch | 5 − 4.2 = 0.8 |
| What the mismatch shows | B.2 has no term that changes S without feedback |

Support: point to the B.2 lines one at a time and ask, "Which of these can run in rehearsal 3?"

### Independent application

Nell, a violist (invented). S_1 = 2, α = 0.5, rehearsal 1: F = 8. Rehearsals 2, 3 and 4: F = 5 each time. The record shows Nell's state as 5 after every one of those rehearsals.

Students answer: (a) Compute S_2 and the errors in rehearsals 2–4. (b) A club note says *Nell's change persisted for three rehearsals.* Does this record show persistence? Explain using "retention interval" and "what happened during it".

Expected answer: (a) ε_1 = 6, ΔS = 3, S_2 = 5; ε = 0 in rehearsals 2, 3, 4; S stays 5. (b) No. The interval was not empty: three rounds of feedback matched the prediction, so the state was confirmed, not left alone. B.2 keeps a confirmed state still whether or not changes persist on their own. To read persistence, the interval would need to contain no feedback (or the same described feedback for the changes being compared).

## Discussion (8 minutes)

1. Is the record wrong or is B.2 wrong?

   *Expected reasoning:* Neither word fits. The record is invented; B.2 is a model. The mismatch says B.2 (with C5) cannot produce this pattern. A rule that predicts "always flat" fails on any record that drifts.

   *Common wrong answer:* "The record must have an error, because SST's formula says 6."

   *Response:* A formula is not a fact about the world; when a model and an observation disagree, the model is what is on trial.

2. Someone suggests reading the cancelled rehearsals as F = 0, which makes the state fall (3, 1.5, 0.75 in the Opening Problem). Does that fix B.2?

   *Expected reasoning:* No. It produces a fall by inventing the coldest possible feedback that was never sampled; and it falls far too fast and toward 0, not toward where Tavi started. A fall caused by imagined feedback is not persistence or fading.

   *Common wrong answer:* "It fits better than 6, 6, 6, so use it."

   *Response:* Check the numbers against the record (3 versus 5.6), and ask what was observed in rehearsal 4. Nothing.

3. How long should the retention interval be?

   *Expected reasoning:* The manuscript gives no interval. Any choice is a classroom or design convention and must be declared before looking at the result; otherwise one could pick the interval that gives the hoped-for answer.

   *Common wrong answer:* "As long as it takes to see a difference."

   *Response:* That is choosing the interval after seeing the data.

## Exit and Close (4 minutes)

**Exit ticket**
1. S = 7 after an update; two rounds follow with nothing sampled. What does B.2 with C5 predict after each?
2. What is the difference between an immediate measure and a delayed measure?
3. Why does a round with F equal to the prediction not count as an empty interval?

**Answers**
1. 7 and 7.
2. The immediate measure is the state right after the update; the delayed measure is the state at the declared later point, after the retention interval.
3. It is a confirmation (ε = 0): feedback was sampled, and under B.2 it holds the state in place, so it cannot show whether the change lasts on its own.

Close: "B.2 keeps every change forever until new feedback arrives. Next lesson we ask the opposite question: when feedback *keeps* arriving, how much of an old update is still inside the state?"

## Support and extension

- **Support:** students who fill the cancelled rows with 0 can run the same rows twice on a mini whiteboard: once with "—" and C5, once with F = 0, and say in words what was observed in each row.
- **Extension:** find a value of d such that S_{t+1} = S_t − d·(S_t − 4) reproduces the record 5.6, 5.28, 5.024 from 6. (Answer: d = 0.2.) Then say what this added term assumes that B.2 does not. Lesson 20 builds on this.

## Homework notes

Oskar is on an invented school stage crew. S_1 = 3, α = 0.5, F = 9 at round 1, F = 6 at round 2; rounds 3 and 4 have nothing sampled; the record shows 5.4 and 5.0 after rounds 3 and 4.

- **Task 1 (2 points).** ε_1 = 6, ΔS = 3, S_2 = 6 (1 point); ε_2 = 0, S_3 = 6 (1 point). Error carried forward: if S_2 is wrong but round 2 is computed correctly from it, award the second point.
- **Task 2 (2 points).** Immediate measure S_3 = 6 (accept S_2 = 6 with a reason, since round 2 changed nothing); retention interval rounds 3–4, nothing sampled (1 point). B.2 with C5 predicts 6 and 6; mismatches 0.6 and 1.0 (1 point).
- **Task 3 (1 point).** B.2 has no term that changes S without feedback, so it cannot produce the fall (or: cannot express persistence that varies). "The record is wrong" earns 0.
