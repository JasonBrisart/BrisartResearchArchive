# Lesson 27 — Settling Down? What a Short Record Shows

**Grade 6** · Expectations Meet Feedback · **Quarter 4** · **45 minutes**

| | |
|---|---|
| **Question** | Does a run of shrinking mismatches show that the loop has synchronized? |
| **By the end** | Students compare the first and second halves of a ledger by average size of mismatch, explain why a finite record cannot show what SST Appendix B.3 describes, and write a bounded conclusion — then rewrite it when a new row arrives. |
| **Source** | SST 2.5 Synchronization Stabilization · SST Appendix B.3 Stability Criterion (in words only) · SST Appendix A: Defined Terms and Concepts (Feedback Synchronization) · Teacher background: SST 5.5 Boundary Conditions and Pathological States (first clause) |
| **Before** | [Lesson 26 — After a Mismatch](Lesson_26_After_A_Mismatch.md) |
| **After** | [Lesson 28 — Other Reasons for a Match](Lesson_28_Other_Reasons_For_A_Match.md) |
| **Student material** | [Printout](Printouts/Lesson_27_Printout.md) · [Homework](Homework/Lesson_27_Homework.md) |
| **Materials** | Printout (Mesa's Week 3 ledger, halves table, blank round 9 lines to copy the slip onto, conclusion frames); the round 9 card on a separate slip, kept face down until the Workshop |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

SST names a state the loop is said to reach: "Once simulations and feedback reach high congruence, the identity simulation becomes synchronized." (SST 2.5). Appendix A defines Feedback Synchronization as "The alignment between internal role simulations and external emotional feedback." Appendix B.3 says when this counts, in words: "When the prediction error approaches zero over successive iterations" (SST Appendix B.3).

**Synchronization (SST)** is SST's name for the state when "simulations and feedback reach high congruence" (SST 2.5).

**Source tension (taught today).** B.3's words describe the error getting closer and closer to zero as the iterations go on, with no last iteration named. (Teacher background: the line under these words in B.3 is written as a limit as time goes on without end; do not show the symbols.) Any ledger has a last row. Eight rows, or eighty, can show that mismatches got smaller *so far*; no finite record can show that they will keep approaching zero. The manuscript itself does not report any record of this kind, and SST 5.5 says the model "has not yet been formally tested under conditions of identity disruption" (teacher background only; do not list the conditions it names).

Two more limits from earlier lessons still apply: our sizes are paper differences on a classroom scale, not SST's inner "affective prediction error" (Lesson 23); and Mesa is a robot greeter, not a person with an "identity simulation". The lesson uses Mesa because nothing personal is at stake.

So the honest thing to write is a **bounded conclusion**: a conclusion that says exactly which records it rests on and goes no further.

**Classroom conventions used today:** size of mismatch and average size (Lesson 22); comparing the first half of a ledger with the second half. These are classroom conventions, not values from the manuscript. The manuscript gives no number for "high congruence".

**The misunderstanding this lesson exists to prevent (M8):** ‘A few matches in a row prove the loop has synchronized.’

## Opening Problem (6 minutes)

Board: Mesa's sizes of mismatch for Week 3, rounds 1–8: **2, 2, 1, 1, 1, 0, 0, 0**.

Ask: ‘A museum volunteer writes in the newsletter: *Mesa has synchronized.* Thumbs up if the record supports this, thumbs sideways if partly, thumbs down if not. Then one sentence: what does the record really show?’

**Likely answers and responses**
- Thumbs up, ‘the mismatches went to zero’: ask ‘for how long?’ (three rounds) ‘and what about round 9?’ (no record).
- Sideways: ‘They got smaller but we don't know what comes next’ — this is the bounded idea; hold it up as the target.
- Students who say ‘two 2s at the start means Mesa is broken’ are judging the robot; redirect to what the numbers show.

## Mini-Lesson (10 minutes)

*Script.* ‘Here is SST's word for the state at the end of the loop.’ Read 2.5 and define synchronization (SST). ‘Appendix B tells us when SST counts the loop as synchronized.’ Read the B.3 words slowly and underline *approaches zero* and *over successive iterations*. ‘Approaching zero means getting closer and closer. Successive iterations means round after round after round. Does it say when to stop counting?’ (No.) ‘Our ledger stops at row 8. So whatever we write must stop at row 8 too.’

Introduce the halves comparison: split the record into the first four rounds and the last four rounds, and compare average size. Then introduce the conclusion frame:

*In [which records], [what the numbers were]. These records do not show [what lies beyond them].*

Define **bounded conclusion**.

### Worked example

Mesa, Harbour Science Museum main door, Week 3 (warmth scale; difference = observed minus expected):

| Round | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Expected | 3 | 3 | 4 | 3 | 4 | 3 | 4 | 3 |
| Observed | 5 | 1 | 3 | 4 | 3 | 3 | 4 | 3 |
| Difference | +2 | −2 | −1 | +1 | −1 | 0 | 0 | 0 |
| Size | 2 | 2 | 1 | 1 | 1 | 0 | 0 | 0 |

- Rounds 1–4: total size 2 + 2 + 1 + 1 = 6; average size 6 ÷ 4 = **1.5**.
- Rounds 5–8: total size 1 + 0 + 0 + 0 = 1; average size 1 ÷ 4 = **0.25**.
- Bounded conclusion: *In Mesa's Week 3 ledger, the average size of mismatch was 1.5 in rounds 1–4 and 0.25 in rounds 5–8, and rounds 6–8 were matches. These eight rows do not show what happens after round 8, and they do not show synchronization in SST's sense.*

### Non-example

*The sizes went down to zero, so Mesa's loop is synchronized, just as Appendix B.3 says.*

Why it is not right: B.3's words need the error to approach zero "over successive iterations" — round after round with no end given. The ledger has eight rows and its last three are zero; that is three rounds, not a trend that has been shown to continue. The claim also turns paper differences into SST's inner error (Lesson 23). The record supports ‘smaller so far’, not "synchronized".

## Workshop (18 minutes)

### Guided practice

First, two minutes on the printout's partly completed example (Oskar's six foyer rounds from Lesson 25, sizes 2, 1, 0, 1, 0, 0): rounds 1–3 total 3, average 3 ÷ 3 = **1**; rounds 4–6 total 1, average 1 ÷ 3 ≈ **0.33** (accept 1/3 or 0.3). A bounded conclusion: *In Oskar's six foyer rounds, the average size fell from 1 to about 0.33, with matches in rounds 5 and 6; these records do not show later shows or what happened inside Oskar.*

Then the newsletter claim from the Opening Problem: *Mesa has synchronized.* Rewrite it together as a bounded conclusion. Build it in three parts on the board:

| Part | What we write |
|---|---|
| Which records | Mesa's Week 3 ledger, rounds 1–8, main door |
| What the numbers were | average size 1.5 (rounds 1–4), 0.25 (rounds 5–8); matches in rounds 6, 7 and 8 |
| What these records do not show | what happens after round 8; anything inside visitors or Mesa; synchronization as SST 2.5 and B.3 describe it |

Joined: *In Mesa's Week 3 ledger (rounds 1–8), the average size of mismatch fell from 1.5 in the first four rounds to 0.25 in the last four, with matches in rounds 6–8; the ledger does not show what happens after round 8 or whether this is SST's "synchronized".*

### Independent application

Turn over the round 9 slip: **Round 9 — expected 4, observed 2.**

Tasks:
1. Compute the difference and size for round 9.
2. Compute the average size of the last four rounds now (rounds 6–9).
3. Rewrite the bounded conclusion so it includes round 9.
4. Answer: did round 9 make the earlier records wrong?

**Expected answers for the teacher**
1. 2 − 4 = −2; size 2.
2. Rounds 6–9: 0 + 0 + 0 + 2 = 2; 2 ÷ 4 = **0.5**.
3. For example: *In Mesa's Week 3 ledger (rounds 1–9), the average size of mismatch was 1.5 in rounds 1–4; rounds 6–8 were matches, but round 9 had a size of 2. These nine rows do not show a steady approach to zero, and they do not show what happens after round 9.* Accept any version that names the rows, gives the numbers correctly and states a limit.
4. No. Rounds 1–8 are still correct records (never erased — Lesson 15's correction rule applies to errors, and these are not errors). What changes is the conclusion. A conclusion bounded to rounds 1–8 is still true of rounds 1–8; the claim *Mesa has synchronized* was never supported.

## Discussion (7 minutes)

1. How many rows would be enough to show what B.3 describes?
   *Expected reasoning:* No finite number. More rows can make a pattern more convincing, but B.3's words describe the error approaching zero "over successive iterations" with no last one; every ledger stops somewhere.
   *Common wrong answer:* a number (‘20’, ‘100’).
   *Response:* ‘And what might row 101 show?’

2. Is a bounded conclusion weaker than *Mesa has synchronized*?
   *Expected reasoning:* It claims less, so it is harder to knock down: round 9 did not make the bounded rounds 1–8 conclusion false, but it did contradict the big claim. A conclusion's job is to be true of its records.
   *Common wrong answer:* ‘Bounded conclusions are just being unsure.’
   *Response:* A bounded conclusion is sure about exactly what it names.

3. SST's "synchronized" is about an "identity simulation" (SST 2.5). Mesa is a robot. What does that add to our caution?
   *Expected reasoning:* Even a perfect run of zeros in Mesa's ledger would be a record about a robot's program and visitors' responses on our scale, not about any identity simulation; the word does not transfer to the ledger.
   *Common wrong answer:* ‘Robots can synchronize too.’
   *Response:* ‘Where in SST does it say so?’ (Nowhere in what we have read.)

## Exit and Close (4 minutes)

**Exit ticket**
A four-round ledger has sizes **3, 1, 1, 0**.
1. Average size of rounds 1–2 and of rounds 3–4.
2. Which is a bounded conclusion? (A) *The loop has synchronized.* (B) *In these four rounds the average size fell from 2 to 0.5; the record does not show later rounds.*
3. Why can four rows not show what B.3's words describe?

**Answers**
1. (3 + 1) ÷ 2 = 2; (1 + 0) ÷ 2 = 0.5.
2. B.
3. B.3 describes the error approaching zero over successive iterations with no end given; four rows stop at round 4 (accept ‘no record can show what comes after its last row’).

Close: ‘Mesa's matches might have a reason that has nothing to do with any loop. Tomorrow: other reasons for a match.’

## Support and extension

- **Support:** give the halves table with the totals already in place and ask only for the two divisions and the conclusion; provide the three-part conclusion frame on a card.
- **Support:** for students who treat round 9 as erasing the record, physically add the slip beneath row 8 rather than replacing anything.
- **Extension:** Write two different eight-round ledgers that both have average size 1.5 in rounds 1–4 and 0.25 in rounds 5–8, but where the last row is a mismatch in one and a match in the other. Which bounded conclusion changes, and which numbers stay the same? (Example: sizes 2, 2, 1, 1, 0, 0, 0, 1 versus 2, 2, 1, 1, 1, 0, 0, 0.)

## Homework notes

The homework uses a new invented case: Linnea, a tour guide at the invented Fernside Glasshouse; 8 tours, expected 3, 4, 2, 3, 4, 3, 3, 4; observed 5, 2, 3, 4, 3, 3, 4, 4.

- **Task 1 (1 point).** Sizes 2, 2, 1, 1, 1, 0, 1, 0 (all eight correct for the point; differences +2, −2, +1, +1, −1, 0, +1, 0).
- **Task 2 (2 points).** Tours 1–4: 6 ÷ 4 = 1.5 (1). Tours 5–8: 2 ÷ 4 = 0.5 (1). Error carried forward from Task 1.
- **Task 3 (2 points).** A bounded conclusion naming the records and numbers (1) and one limit (1), for example: *In Linnea's eight tours, the average size fell from 1.5 to 0.5; tour 7 was still a mismatch, and the record does not show later tours or synchronization in SST's sense.*
