# Lesson 3 — One Step with Alpha
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | What does α do to a single update? |
| **By the end** | Students carry out one full B.2 step (predict, compare, update) under declared conventions, state where the new state lies between the old state and the feedback, and explain with numbers why α = 1 erases the old state and α > 1 overshoots. |
| **Source** | SST Appendix B.1 Core Loop Variables; SST Appendix B.2 Loop Dynamics; SST 2.3 Prediction Error Detection |
| **Before** | [Lesson 2 — Scales Before Subtraction](Lesson_02_Scales_Before_Subtraction.md) |
| **After** | [Lesson 4 — Iterating the Loop](Lesson_04_Iterating_The_Loop.md) |
| **Student material** | [Printout](Printouts/Lesson_03_Printout.md) · [Homework](Homework/Lesson_03_Homework.md) |
| **Materials** | Printout (B.2 steps, one-step table, three α number lines, practice cases, exit ticket); board number line 0–10 with three marked points (S = 4, feedback 7, and a sliding marker for S_2) |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

SST Appendix B.2 says "At each time step t, the system performs the following" three steps: prediction F̂_t = f(S_t); error ε_t = F_t − F̂_t; update S_{t+1} = S_t + α·ε_t. In words, B.2 says "The internal simulation is updated to reduce future error", with α "modulating how strongly feedback reshapes identity". SST 2.3 describes the same moment without symbols: "When the observed emotional feedback deviates from the predicted simulation, an affective prediction error is generated", prompting model revision.

Definitions:
- **learning rate (α)**: the number in B.2 that sets what fraction of the error is added to the state; B.1 describes it as "Learning rate (affective sensitivity or emotional weighting factor)".
- **update (ΔS_t)**: the change made to the state at round t: ΔS_t = α·ε_t.

Two classroom conventions are needed before a single step can be computed, because B.2 does not supply them:
- **C3 (classroom convention, not a manuscript value).** f(S) = S: the prediction equals the state, both on the warmth scale. B.2 names f but does not say what it is. With C3, S_t can be read as "the warmth the simulation expects". This deliberately collapses the S/F̂ distinction from Lesson 1; Lesson 6 reopens it.
- **C4 (classroom convention, not a manuscript value).** α is between 0 and 1; in Quarter 1, α = 0.5 unless a case states otherwise. SST gives no value for α anywhere in B.1 or B.2.

Why 0 to 1: rewrite the update as S_{t+1} = (1 − α)·S_t + α·F_t (using C3, F̂_t = S_t). With α between 0 and 1, the new state lies on the line between the old state and the feedback, a fraction α of the way to the feedback. α = 0: no change. α = 1: the state jumps to the feedback and the old state is erased. α > 1: the state passes the feedback and lands on the other side (overshoot), so the next error, against the same feedback, has the opposite sign.

The misunderstanding this lesson prevents (M3): **that SST gives α a value, or that α is a fact about a person.** It is a symbol in a rule; any number we use is ours.

## Opening Problem (7 minutes)

Board and printout: *Tavi's state is 4 (with C3, Tavi expects warmth 4). The section responds with warmth 7. Where should Tavi's state be after this rehearsal: 4, 5.5, 7, or 8.5? Pick one and write one sentence why.*

Students vote by holding up fingers (1–4), then pairs argue for 2 minutes. Likely positions:
- *4 (no change):* one rehearsal is not enough. Keep it; that is α = 0.
- *7 (match the feedback):* the feedback is the truth. Keep it; that is α = 1.
- *5.5 (halfway):* a compromise. Keep it; that is α = 0.5.
- *8.5:* rare; ask what it would mean to expect more warmth than was shown.

Close: "Every answer except one corresponds to a value of α. SST's rule does not tell us which one. Let us see why."

## Mini-Lesson (11 minutes)

Script:

"B.2 has three steps. Step one: predict. With our C3 convention, the prediction is the state itself. Step two: error, observed minus predicted, which you did last lesson. Step three: add α times the error to the state." Write the three lines on the board.

"Search B.1 and B.2 on the printout for a number for α." Give 30 seconds. "There is none. B.1 calls α a 'Learning rate', with a parenthesis we will return to in Quarter 2. So for this quarter we declare α = 0.5, convention C4."

Show the rewritten form S_{t+1} = (1 − α)·S_t + α·F_t on the board number line: the new state sits α of the way from S_t to F_t.

### Worked example

Tavi: S_1 = 4, F_1 = 7, α = 0.5 (C3 and C4, classroom conventions).

| Step | Calculation | Value |
|---|---|---|
| Predict (C3) | F̂_1 = f(S_1) = S_1 | 4 |
| Error | ε_1 = F_1 − F̂_1 = 7 − 4 | 3 |
| Update size | ΔS_1 = α·ε_1 = 0.5 × 3 | 1.5 |
| New state | S_2 = S_1 + ΔS_1 = 4 + 1.5 | 5.5 |

Stated answer: S_2 = 5.5, halfway from 4 to 7.

### Non-example

Same record with α = 1 and with α = 1.5.

- α = 1: ΔS_1 = 3, S_2 = 7. The state jumps to the feedback. Everything Tavi expected before this rehearsal is gone after one round. Not wrong arithmetic, but it is a rule in which the past plays no part.
- α = 1.5: ΔS_1 = 4.5, S_2 = 8.5. Tavi now expects more warmth than the section showed. If the next rehearsal again gives F_2 = 7, then ε_2 = 7 − 8.5 = −1.5: the error has flipped sign, though the feedback never changed. That is overshoot. C4 rules it out by convention; B.2 itself does not.

## Workshop (20 minutes)

### Guided practice

Together, 7 minutes. *Tavi's state is 8 (expects warmth 8). The section responds with warmth 6. Use α = 0.25 (stated by the case).*

Table on the printout, filled together, with the starter "The new state lies ___ of the way from ___ to ___":

| Step | Calculation | Value |
|---|---|---|
| Predict | F̂ = S = 8 | 8 |
| Error | 6 − 8 | −2 |
| Update size | 0.25 × (−2) | −0.5 |
| New state | 8 + (−0.5) | 7.5 |

The new state lies 0.25 of the way from 8 to 6. Mark it on the board number line. Point out the negative update: the state moves down because the feedback was below the prediction.

### Independent application

Alone, 10 minutes. *Tavi's state is 6. The section responds with warmth 3. α = 0.5.*

(a) Complete the four-row table. (b) Mark S_1, F_1 and S_2 on the printout's number line. (c) What would S_2 be with α = 0? With α = 1?

**Expected:** (a) F̂ = 6; ε = 3 − 6 = −3; ΔS = 0.5 × (−3) = −1.5; S_2 = 4.5. (b) 4.5 marked halfway between 6 and 3. (c) α = 0 → 6 (no change); α = 1 → 3 (jumps to the feedback).

## Discussion (8 minutes)

1. *B.1 calls α a learning rate and also, in brackets, an 'affective sensitivity or emotional weighting factor'. Does choosing α = 0.5 say anything about how sensitive Tavi is?*

   *Expected reasoning:* No. We chose 0.5 to compute. Tavi is invented, and even for an invented character the number is our convention.

   *Common wrong answer:* "Yes, Tavi is medium-sensitive."

   *Response:* Ask what record we used to pick 0.5 (none). Lesson 25 shows how α could be estimated from a record, and what that estimate still would not show.

2. *Why might someone building a model want α below 1?*

   *Expected reasoning:* Below 1 the past still counts and no single round wipes it out; above 1 the state overshoots and the error flips sign with unchanged feedback.

   *Common wrong answer:* "Because SST says so."

   *Response:* SST does not; C4 is ours. The reason is what the numbers do.

3. *SST 2.3 says this error 'is not purely cognitive'. What did our table add to or take from that claim?*

   *Expected reasoning:* Nothing either way. The table subtracts and multiplies numbers we chose. Whether an error is felt is a claim our arithmetic cannot reach.

   *Common wrong answer:* "Our error is cognitive, so SST is wrong."

   *Response:* Our table is not a mind; it is a model of a rule.

## Exit and Close (4 minutes)

**Exit ticket**
1. S = 2, F = 6, α = 0.5. Give ε, ΔS and the new state.
2. What would the new state be with α = 1?
3. True or false: SST Appendix B gives α = 0.5.

**Answers**
1. ε = 4, ΔS = 2, new state 4.
2. 6.
3. False. B.1 and B.2 give no value; 0.5 is classroom convention C4.

Closing sentence: "One step moves the state part of the way. Next lesson the same feedback keeps arriving, and we follow the state for five rounds to see whether it ever gets there."

## Support and extension

**Support.** Give students a strip with the number line and a paper slider: put the slider on S_1, the pin on F_1, and move the slider "half the gap" for α = 0.5. Then compute and check against the slider. For sign errors, have students say aloud "feedback is above / below the state, so the state goes up / down" before computing.

**Extension.** Show algebraically that S_{t+1} = S_t + α·(F_t − S_t) equals (1 − α)·S_t + α·F_t. Then: for which α does S_{t+1} land exactly on the far side of F_t at the same distance as S_t is on the near side? (α = 2: the state reflects across the feedback, and with constant feedback it will bounce forever.) What does that say about B.2 if α is left unbounded?

## Homework notes

[Homework 3](Homework/Lesson_03_Homework.md) uses Juno at the invented debate club. 5 points.

- **Task 1 (2 points).** S = 5, F = 9, α = 0.5. F̂ = 5 (0.5); ε = 4 (0.5); ΔS = 2 (0.5); S_next = 7 (0.5).
- **Task 2 (1 point).** S = 7, F = 2, α = 0.4. ε = −5 and ΔS = −2 (0.5); S_next = 5 (0.5). Error carried forward from a wrong ε.
- **Task 3 (2 points).** S = 5, F = 9, α = −0.5. S_next = 5 + (−0.5) × 4 = 3 (0.5); next round with F = 9 again: ε = 9 − 3 = 6 (0.5); explanation (1): with a negative α the state moves *away* from the feedback, so the error grows (4, then 6) instead of shrinking, and it will keep growing while the feedback stays at 9; B.1 calls α a "Learning rate" but B.1 and B.2 give it no range, so Appendix B does not forbid it; C4 (classroom convention) keeps α between 0 and 1. Award 0.5 for "it went the wrong way" without the growing error or the point about Appendix B.
