# Lesson 19 — Unrolling the Update
**Grade 10** · Affective Weight and Persistence · **Quarter 3** · **50 minutes**

| | |
|---|---|
| **Question** | How much of the current state comes from each past round? |
| **By the end** | Students rewrite a run of B.2 updates as one weighted sum of the starting state and past feedback, compute recency weights for fixed α, check that they add to 1, and explain why under a fixed α no event can last longer than another of the same age. |
| **Source** | SST 3.1 Recursive Simulation Updating; SST 3.4 Temporal Integration of Role Feedback (the cumulative idea only); SST Appendix B.2 Loop Dynamics |
| **Before** | [Lesson 18 — Persistence Needs a Later Measurement](Lesson_18_Persistence_Needs_A_Later_Measurement.md) |
| **After** | [Lesson 20 — Adding a Decay Term](Lesson_20_Adding_A_Decay_Term.md) |
| **Student material** | [Printout](Printouts/Lesson_19_Printout.md) · [Homework](Homework/Lesson_19_Homework.md) |
| **Materials** | Printout (stepwise and unrolled tables for three records, weight-strip diagram); calculators |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Lesson 18 asked what happens when feedback stops. Today asks the opposite: when feedback keeps coming, how much of an old round is still inside the state?

SST 3.1 says each new simulation "is not a copy of the prior model but a recursive update, incorporating both past experiences and new contextual inputs." SST 3.4 says feedback is "integrated across time, producing a temporally cumulative identity model". (Section 3.4 goes on to trait-like roles and to a brain region; Grade 11 deals with those. Today uses only the idea that past feedback accumulates in the state.) B.2 shows exactly *how* the past is incorporated, once the update is unrolled.

With f(S) = S (C3, classroom convention, not a manuscript value), the update S_{t+1} = S_t + α·(F_t − S_t) can be rewritten as

S_{t+1} = (1 − α)·S_t + α·F_t.

The new state is a mix: a share α of the newest feedback and a share (1 − α) of the old state. Substitute the old state's own formula, and again, and the state becomes a weighted sum of the starting state and every past feedback value. For three rounds:

S_4 = (1 − α)³·S_1 + α(1 − α)²·F_1 + α(1 − α)·F_2 + α·F_3.

Each coefficient is a **recency weight**: the share of the current state contributed by one past feedback value when the update is unrolled. With a fixed α between 0 and 1 the weights add to exactly 1, and they shrink by the factor (1 − α) for every round of age.

The unexpected result: under a fixed α, a feedback value's weight depends only on *how many rounds ago* it arrived. It does not depend on whether the feedback was intense, surprising, warm or cold. So under the fixed-α rule, no single event can persist longer than another event of the same age. The Abstract's claim that "Affective intensity governs simulation persistence" has nothing to act on.

Under the intensity-weighted rule from Quarter 2 (C7, classroom convention), the picture changes in an instructive way: an H round gets a bigger starting share (α_H), but after that its share is shrunk by the *later* rounds' (1 − α) factors, exactly as an L round's share would be. The event's own intensity sets where its share starts, not how fast it falls.

**The misunderstanding this lesson prevents:** thinking that the biggest or most striking feedback value is the one that "stays" in the state, or that all past feedback counts equally.

## Opening Problem (7 minutes)

Invented record, Tavi, α = 0.5 (fixed), S_1 = 4, warmth scale (C1, classroom convention, not a manuscript value), f(S) = S (C3, classroom convention). Rehearsal feedback: F_1 = 8, F_2 = 6, F_3 = 2.

Ask: "Compute S_2, S_3, S_4. Then: which of the three feedback values matters most for S_4? Vote: the 8, the 6, or the 2."

Likely answers and what to do:
- S = 6, 6, 4. Most vote "the 8, because it was the biggest" or "the 2, because it was last". Record the vote; the Mini-Lesson settles it with numbers.
- "They all count the same; S_4 is like an average." Ask them to compute the average of 4, 8, 6, 2 (5) and compare with S_4 = 4. Not equal, so the weights are not equal.

## Mini-Lesson (11 minutes)

> Take the update and collect terms: S_{t+1} = S_t + α·(F_t − S_t) = (1 − α)·S_t + α·F_t. With α = 0.5 that says: the new state is half the old state plus half the new feedback. Now let's open up the old state.

Write the unrolling line by line on the board:

- S_2 = 0.5·S_1 + 0.5·F_1
- S_3 = 0.5·S_2 + 0.5·F_2 = 0.25·S_1 + 0.25·F_1 + 0.5·F_2
- S_4 = 0.5·S_3 + 0.5·F_3 = 0.125·S_1 + 0.125·F_1 + 0.25·F_2 + 0.5·F_3

> Each number in front is a recency weight. Every round of age halves it here, because 1 − α = 0.5. Nothing in this line knows whether F_1 was loud or quiet.

### Worked example

| Source of the share | Recency weight (α = 0.5) | Value | Weight × value |
|---|---|---|---|
| S_1 | (0.5)³ = 0.125 | 4 | 0.5 |
| F_1 | 0.5·(0.5)² = 0.125 | 8 | 1 |
| F_2 | 0.5·0.5 = 0.25 | 6 | 1.5 |
| F_3 | 0.5 | 2 | 1 |
| **Total** | **1** | | **4** |

1. Weights add to 0.125 + 0.125 + 0.25 + 0.5 = 1.
2. S_4 = 0.5 + 1 + 1.5 + 1 = 4, the same as stepwise.
3. Answer to the vote: per point of feedback, F_3 counts most (weight 0.5, four times F_1's 0.125). The 8 and the 2 happen to contribute the same amount (1 each), but for different reasons: the 8 is large with a small weight; the 2 is small with a large weight.
4. Link to SST 3.1: the state does incorporate past experiences, as the section says, but through weights fixed entirely by age.

### Non-example

> *S_4 = (4 + 8 + 6 + 2) ÷ 4 = 5. Every past round is part of the state, so they count equally.*

This takes "cumulative" (SST 3.4) to mean "equal shares". B.2 does accumulate the past, but with weights that halve each round here; the equal-share average 5 is not the B.2 state 4. The cumulative idea is in the text; the equal weighting is not in the rule.

## Workshop (20 minutes)

### Guided practice

Return to Lesson 5's record (Quarter 1): Tavi, α = 0.25, S_1 = 4, F = 8, 0, 8. Stepwise it gave 5, 3.75, 4.8125. Now unroll it. Students fill the table on the printout; the support line is written on the board:

*Weight of a value that is k rounds old (k = 1 for the newest feedback) = α·(1 − α)^(k − 1); weight of S_1 = (1 − α)^(number of rounds).*

| Source | Age k | Recency weight (α = 0.25) | Value | Weight × value |
|---|---|---|---|---|
| S_1 | start | 0.75³ = 0.421875 | 4 | 1.6875 |
| F_1 | 3 | 0.25·0.75² = 0.140625 | 8 | 1.125 |
| F_2 | 2 | 0.25·0.75 = 0.1875 | 0 | 0 |
| F_3 | 1 | 0.25 | 8 | 2 |
| **Total** | | **1** | | **4.8125** |

Ask: "With a small α, which share is largest?" The starting state, 0.421875. A small α means the old state dominates and new feedback enters slowly; old feedback also leaves slowly (each round keeps 0.75 of it).

### Independent application

Tavi, fixed α = 0.5, S_1 = 8, F = 2, 6, 6.

(a) Compute S_2, S_3, S_4 stepwise. (b) Unroll S_4 and check. (c) What share of S_4 comes from F_1? (d) If three more rounds of feedback arrive, what will F_1's weight be then, whatever that feedback is?

Expected answer: (a) 5, 5.5, 5.75. (b) 0.125·8 + 0.125·2 + 0.25·6 + 0.5·6 = 1 + 0.25 + 1.5 + 3 = 5.75. (c) Weight 0.125; contribution 0.25. (d) 0.125·0.5³ = 0.015625, whatever the feedback is, because the weight depends only on age.

## Discussion (8 minutes)

1. Under the fixed-α rule, can an intense round of feedback persist longer than a calm one of the same age?

   *Expected reasoning:* No. Both have weight α(1 − α)^(k − 1), set only by age. Intensity is not in the formula. So the Abstract's persistence claim cannot be expressed by the fixed-α rule.

   *Common wrong answer:* "Yes, if the intense feedback was a bigger number."

   *Response:* A bigger value contributes more, but its *share* shrinks at the same rate; the next lesson adds a term that could change the rate.

2. Under the intensity-weighted rule (α_H = 0.75, α_L = 0.25), take S_1 = 4, F_1 = 8 (H), F_2 = 6 (L), F_3 = 2 (L). Stepwise this gives 7, 6.75, 5.5625. F_1's weight in S_4 is 0.75·0.75·0.75 = 0.421875. What would it have been if F_1 had been coded L?

   *Expected reasoning:* 0.25·0.75·0.75 = 0.140625. The H code triples the starting share; after that, both shrink by the same later factors (0.75, 0.75). So intensity changes how much of the event is in the state, not the rate at which it leaves. Whether that counts as "governing persistence" depends on how persistence is measured; Lesson 21 measures it as a share of the original change, and on that measure both would be the same.

   *Common wrong answer:* "The H event persists more, end of story."

   *Response:* Separate "more of it" from "lasts longer"; compute 0.421875 ÷ 0.75 and 0.140625 ÷ 0.25 (both 0.5625).

3. Does unrolling show that SST 3.1's "incorporating both past experiences" is true?

   *Expected reasoning:* It shows that *B.2*, with C3, incorporates past feedback, and how. It is a fact about the rule, not evidence about people.

   *Common wrong answer:* "Yes, the math proves it."

   *Response:* The math proves what the rule does; whether anyone's identity works like the rule is the open question (SST 5.1 status, Lesson 24).

## Exit and Close (4 minutes)

**Exit ticket**
1. Fixed α = 0.5. What is the recency weight of a feedback value that is 2 rounds old?
2. Fixed α = 0.2, two rounds, S_1 = 5, F_1 = 10, F_2 = 0. Give the weights of S_1, F_1, F_2 and S_3.
3. Under a fixed α, what does a feedback value's recency weight depend on?

**Answers**
1. 0.5·0.5 = 0.25.
2. S_1: 0.8² = 0.64; F_1: 0.2·0.8 = 0.16; F_2: 0.2. S_3 = 3.2 + 1.6 + 0 = 4.8 (stepwise: 6, 4.8).
3. Only on its age (how many rounds ago it arrived), not on its value, intensity or valence.

Close: "Under B.2 an old update's share shrinks only when new feedback pushes it out, and never when feedback stops. Next lesson we add a term that lets a change fade on its own, and count what that addition costs."

## Support and extension

- **Support:** a weight strip: draw a bar of length 1 for S_4 and cut it at each round: the newest feedback takes α of the bar, the next takes α of what is left, and so on. The leftover piece is S_1's weight.
- **Extension:** show that with fixed α the weight of feedback k rounds old is α(1 − α)^(k − 1), and that all weights (including S_1's) add to 1 for any number of rounds. Then explain in two sentences why this makes the Abstract's persistence claim impossible to express without adding a new term to B.2.

## Homework notes

Mei is on an invented robotics team; each round is a build review. Fixed α = 0.5, S_1 = 6, F = 4, 9, 3.

- **Task 1 (2 points).** Stepwise: S_2 = 5, S_3 = 7, S_4 = 5 (1 point for all three; error carried forward allowed for S_4 from a wrong S_3). Unrolled: 0.125·6 + 0.125·4 + 0.25·9 + 0.5·3 = 0.75 + 0.5 + 2.25 + 1.5 = 5 (1 point).
- **Task 2 (2 points).** F_2 = 9 contributes most (2.25) (1 point); F_3 has the largest weight (0.5) (1 point). Accept either order of explanation; the two must be distinguished.
- **Task 3 (1 point).** No: under fixed α the weight depends only on age; a teammate's loud review and a quiet one of the same age have the same weight.
