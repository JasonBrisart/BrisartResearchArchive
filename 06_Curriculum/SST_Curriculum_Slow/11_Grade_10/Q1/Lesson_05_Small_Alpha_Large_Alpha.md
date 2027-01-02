# Lesson 5 — Small Alpha, Large Alpha
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | How does the size of α change a path through mixed feedback? |
| **By the end** | Students run the same record under two α values, compute each path's volatility, describe the trade-off between following recent feedback and holding steady, and explain why a toy path that "matches" the wording of SST Appendix C.3's hypothesis is not evidence for it. |
| **Source** | SST Appendix B.2 Loop Dynamics; SST Appendix C.3 Emotional Feedback Learning Rate Calibration (hypothesis wording only) |
| **Before** | [Lesson 4 — Iterating the Loop](Lesson_04_Iterating_The_Loop.md) |
| **After** | [Lesson 6 — The Unstated Prediction Function](Lesson_06_The_Unstated_Prediction_Function.md) |
| **Student material** | [Printout](Printouts/Lesson_05_Printout.md) · [Homework](Homework/Lesson_05_Homework.md) |
| **Materials** | Printout (two-path tables for three records, volatility box, C.3 hypothesis fragment, exit ticket); calculators; two colours of board marker to plot both paths on one grid (rounds across, warmth 0–10 up) |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Lesson 4 held the feedback constant. Real records, even invented ones, jump about. When the feedback changes from round to round, α decides how much each new round moves the state: a small α keeps most of the old state and moves a little; a large α follows the newest feedback and swings. Both are the same B.2 rule with a different number in it.

To compare paths we need a summary of how much a path moves.
- **volatility**: mean absolute update per round over a declared stretch of rounds (classroom convention C12, not a manuscript value). Volatility = (|ΔS_1| + |ΔS_2| + … + |ΔS_n|) ÷ n.

SST Appendix C.3 is a proposed study, "Emotional Feedback Learning Rate Calibration". Its hypothesis ends with the words "leading to faster and more volatile simulation updates", tying higher α to a sensitivity measure that C.3 names (Lesson 26 reads the proposal's design and status). Appendix C sets out designs; the manuscript reports no results from them. A path we compute with a larger α will always have larger updates, because ΔS = α·ε. So when our α = 0.75 path is "faster and more volatile", it matches C.3's wording by arithmetic, not by evidence. That is the second thing this lesson teaches.

The misunderstanding this lesson prevents: **that the larger-α path is "better", or that it confirms C.3.** Which α is useful depends on what the model is for; and a calculation we set up cannot test a claim about people.

## Opening Problem (7 minutes)

Board and printout: *Two invented section leaders both start at state 4 and get the same three rehearsals: warmth 8, then 0 (the section ignores them completely), then 8 again. Leader A updates with α = 0.25, Leader B with α = 0.75. Without calculating, sketch both paths on the grid.*

Two minutes alone, one minute comparing. Most students draw B swinging further. Some draw A flat. Ask one student to say what "flat" would require (α = 0). Note for later: the 0 here is a recorded response, the coldest on the scale, not a missing rehearsal (Lesson 7 deals with those).

## Mini-Lesson (11 minutes)

Script:

"Same record, two α values. We run both and put them side by side." Define volatility (C12) and write the formula.

"Before we compute: what does C.3's hypothesis say about larger α?" Read the fragment: "leading to faster and more volatile simulation updates". "Hold on to that; we will ask what our numbers can say about it."

### Worked example

Tavi, S_1 = 4, F = 8, 0, 8. C3 (f(S) = S) and C12 are classroom conventions.

α = 0.25:

| Round | S_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|
| 1 | 4 | 4 | 1 | 5 |
| 2 | 5 | −5 | −1.25 | 3.75 |
| 3 | 3.75 | 4.25 | 1.0625 | 4.8125 |

Volatility = (1 + 1.25 + 1.0625) ÷ 3 = 3.3125 ÷ 3 ≈ 1.10.

α = 0.75:

| Round | S_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|
| 1 | 4 | 4 | 3 | 7 |
| 2 | 7 | −7 | −5.25 | 1.75 |
| 3 | 1.75 | 6.25 | 4.6875 | 6.4375 |

Volatility = (3 + 5.25 + 4.6875) ÷ 3 = 12.9375 ÷ 3 = 4.3125.

Stated answer: final states 4.8125 and 6.4375; volatility about 1.10 and 4.3125. The α = 0.75 path ends closer to the last feedback (gap 1.5625 versus 3.1875) and swings almost four times as much. Plot both paths in two colours.

### Non-example

*Tavi's α = 0.75 path is faster and more volatile, just as SST Appendix C.3 predicts. This supports C.3.*

Why it does not follow: we chose both α values, and ΔS = α·ε guarantees that the larger α gives larger updates on the same record. The "match" was built in. C.3's hypothesis is about whether a sensitivity measure correlates with an α estimated from people's adaptation; our numbers contain no people, no such measure and no estimate. And C.3 is a proposal: the manuscript reports no results from it.

## Workshop (20 minutes)

### Guided practice

Together, 7 minutes. *Two rehearsals: S_1 = 5, F = 9, then 1. Run α = 0.25 and α = 0.75.* Printout tables with the first row of each started.

| α | S_2 | S_3 | ΔS values | Volatility |
|---|---|---|---|---|
| 0.25 | 6 | 4.75 | 1, −1.25 | 1.125 |
| 0.75 | 8 | 2.75 | 3, −5.25 | 4.125 |

Support starter: "The larger α ends nearer to the last feedback (1) because ___, and its volatility is ___ times as large."

Answer: 2.75 is 1.75 from the last feedback, 4.75 is 3.75 from it; ratio of volatilities 4.125 ÷ 1.125 ≈ 3.67.

### Independent application

Alone, 10 minutes. *Three rehearsals: S_1 = 3, F = 7, 3, 7. Run α = 0.2 and α = 0.8 (stated by the case). Give each path, each volatility, and one sentence comparing the state after round 2.*

**Expected:**

| α | S_2 | S_3 | S_4 | \|ΔS\| values | Volatility |
|---|---|---|---|---|---|
| 0.2 | 3.8 | 3.64 | 4.312 | 0.8, 0.16, 0.672 | 0.544 |
| 0.8 | 6.2 | 3.64 | 6.328 | 3.2, 2.56, 2.688 | 2.816 |

Comparison: both paths reach exactly 3.64 after round 2 (S_3) by different routes: one barely moved, the other swung up and back. A single state does not reveal the path or the α behind it.

Round only final answers to two decimals; accept answers within 0.01.

## Discussion (8 minutes)

1. *Both independent paths were at 3.64 after two rounds. What does that tell you about inferring α from one state?*

   *Expected reasoning:* You cannot; different α values and paths can arrive at the same state, so estimating α needs a sequence of states and feedback (Lesson 25 does this).

   *Common wrong answer:* "It means α does not matter."

   *Response:* Look at round 3: the paths split again (4.312 versus 6.328).

2. *Which α is better for a model of Tavi?*

   *Expected reasoning:* It depends on what the model must do: a larger α tracks recent feedback, a smaller one resists single odd rounds; SST gives no value, so the choice must be declared and, if possible, checked against a record.

   *Common wrong answer:* "The large one, because it ends closest to the feedback."

   *Response:* The 0 round pulled the large-α path down to 1.75; is that closeness or over-reaction?

3. *C.3 hypothesises 'faster and more volatile simulation updates' with higher α. What would a real test need that our calculation lacks?*

   *Expected reasoning:* Recorded adaptation from participants, α estimated from those records (not chosen), the sensitivity measure C.3 names, and results, none of which the manuscript reports.

   *Common wrong answer:* "More rounds."

   *Response:* More rounds of numbers we chose would still be our choice.

## Exit and Close (4 minutes)

**Exit ticket**
1. S_1 = 6, F = 10 then 2, α = 0.5. Give S_2, S_3 and the volatility.
2. Which α gives a volatility of 0 on any record?

**Answers**
1. S_2 = 8 (ΔS 2), S_3 = 5 (ε −6, ΔS −3); volatility (2 + 3) ÷ 2 = 2.5.
2. α = 0 (no update ever).

Closing sentence: "Today α changed and everything else stayed fixed. Next lesson we change the one thing B.2 never fixes at all: the function f that turns the state into a prediction."

## Support and extension

**Support.** Students who lose the sign in round 2: have them write "feedback below state → ΔS negative" before computing. For volatility, insist on absolute values in a separate column before averaging; a signed average of the worked example's α = 0.25 path gives 0.27, which hides the swings.

**Extension.** On the worked-example record, find the α (to one decimal place, from 0.1 to 0.9) that gives the smallest final gap to the last feedback, and the α that gives the smallest volatility. Expected: the gap 8 − S_4 shrinks steadily as α rises (0.9 gives the smallest gap of the nine values); volatility is smallest at α = 0.1. Ask what single criterion would choose an α, and why the record cannot choose it for you.

## Homework notes

[Homework 5](Homework/Lesson_05_Homework.md) uses Mei on the invented robotics team. 5 points.

- **Task 1 (2 points).** S_1 = 6, F = 2, 10. α = 0.3: ε_1 = −4, S_2 = 4.8; ε_2 = 5.2, S_3 = 6.36 (1). α = 0.7: S_2 = 3.2; ε_2 = 6.8, S_3 = 7.96 (1). Half credit per path for one correct state; error carried forward.
- **Task 2 (1 point).** Volatility (1.2 + 1.56) ÷ 2 = 1.38 for α = 0.3 and (2.8 + 4.76) ÷ 2 = 3.78 for α = 0.7 (0.5 each).
- **Task 3 (2 points).** The team blog's line *we now know Mei is a slow learner: her α is 0.3.* Full answer: both α values were chosen by whoever ran the calculation, so the paths show what each chosen α does to the same feedback, not which α describes Mei; ending further from the last feedback is what any smaller α does by construction (1). Estimating an α would need a recorded sequence of states and feedback and a declared fitting method (Lesson 25 does this), and even a good fit describes the record under the model, not a fixed fact about a person; C.3 is a proposed paradigm to estimate individual α, with no reported results (1). Award 0.5 for "we chose the α" without the point about estimation or C.3.
