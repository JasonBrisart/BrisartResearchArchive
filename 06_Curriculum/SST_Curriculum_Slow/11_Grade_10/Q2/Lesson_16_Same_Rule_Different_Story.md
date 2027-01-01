# Lesson 16 — Same Rule, Different Story
**Grade 10** · Affective Weight and Persistence · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | If the delta rule fits a record, what has that shown about SST? |
| **By the end** | Students run the same delta-rule arithmetic on a social record and a non-social one, show the numbers are identical, and write what a good fit does and does not show, including for the fit proposed in SST Appendix C.3. |
| **Source** | SST Appendix B.2 Loop Dynamics; SST Appendix C.3 Emotional Feedback Learning Rate Calibration |
| **Before** | [Lesson 15 — Separating Intensity from Source](Lesson_15_Separating_Intensity_From_Source.md) |
| **After** | [Lesson 17 — Two Jobs for Affect](../Q3/Lesson_17_Two_Jobs_For_Affect.md) |
| **Student material** | [Printout](Printouts/Lesson_16_Printout.md) · [Homework](Homework/Lesson_16_Homework.md) |
| **Materials** | Printout (paired Tavi and Brightcast tables with the labels removed, the storm-weighted Brightcast table, the game-bot log, the C.3 summary, "shows / does not show" frame, exit ticket); calculators |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

All quarter we have computed S_{t+1} = S_t + α·ε_t. That form is not special to SST. It is the general shape of many updating rules:

**delta rule**: Any update of the form new estimate = old estimate + rate × (observed − predicted); C.3's proposed measures include fitting a delta-rule learning model to estimate each participant's α (paraphrased).

A weather app that corrects its temperature estimate, a thermostat, a game bot that tracks a player's average score: each can run exactly this arithmetic. So if the delta rule fits a record well, the fit shows that the record behaves the way a delta rule behaves. It does not, by itself, show:

- that the numbers are about identity or affect (the same numbers can be temperatures);
- that the rate is an "affective sensitivity" (B.1) rather than any other kind of rate;
- that the mechanism SST describes in 2.1–2.5 is what produced the numbers;
- anything about a real person.

Even the intensity-weighted rule of Lesson 11 has a non-social twin: a weather app that uses a larger rate after storm warnings produces the same pattern of ratios (0.25 and 0.75), with no emotion anywhere.

**SST Appendix C.3.** Its goal is to "Quantify the affective learning rate" (α in the manuscript's notation). In paraphrase, the design gives participants feedback on performance or likability over repeated rounds, skewed positive, negative or neutral; the measures are trial-by-trial changes in self-evaluation scores and a fitted delta-rule model that estimates each participant's α. Its hypothesis ends "leading to faster and more volatile simulation updates" (SST Appendix C.3). C.3 is a proposed paradigm: the manuscript reports no results from it. If it were run and a delta rule fitted well, this lesson's point would apply: the fit gives an α for each participant; what that α *means* has to be argued separately, and the fit alone cannot settle it. (Quarter 4 reads the rest of C.3 in detail, including its status.)

This is the lesson where the quarter's arithmetic and the quarter's interpretation are pulled apart on purpose. Students should leave able to say both "the rule fits" and "the fit does not show SST's story" without feeling the two contradict each other.

**The misunderstanding this lesson prevents (M6).** *If the delta rule fits the record, SST is confirmed.*

## Opening Problem (7 minutes)

Show two tables with their titles covered:

| Table 1 | S_t | observed | ε_t | ΔS_t (rate 0.25) | S_{t+1} |
|---|---|---|---|---|---|
| step 1 | 6 | 10 | 4 | 1 | 7 |
| step 2 | 7 | 4 | −3 | −0.75 | 6.25 |

| Table 2 | S_t | observed | ε_t | ΔS_t (rate 0.25) | S_{t+1} |
|---|---|---|---|---|---|
| step 1 | 20 | 24 | 4 | 1 | 21 |
| step 2 | 21 | 18 | −3 | −0.75 | 20.25 |

Ask: "One of these is Tavi's warmth expectation. The other is a weather app's temperature estimate in °C. Which is which, and how can you tell from the arithmetic?" Pairs, 3 minutes.

- *"Table 1 is Tavi, the numbers fit the 0–10 scale."* True, but that is the scale, not the arithmetic. Ask what in the ε, ΔS columns differs. (Nothing.)
- *"You can't tell from the arithmetic."* Exactly the point.
- *"Table 2 is weather because 20 is a temperature."* Ask: if Table 1 were in °F-like units on a different scale, could you still tell?

Reveal: Table 1 is Tavi; Table 2 is the invented Brightcast weather app.

## Mini-Lesson (11 minutes)

Script: "The errors and updates in the two tables are identical: 4 and 1, then −3 and −0.75. Whatever made Tavi's numbers, the arithmetic has no way of knowing it was about a person. So when a rule fits, ask two separate questions: does it fit? and what does the fit show? The first is arithmetic. The second needs an argument."

### Worked example

Brightcast, rate 0.25 (an invented app; its rate is part of the invented case):

1. Estimate S = 20 °C. Observed 24 °C. ε = 24 − 20 = 4. ΔS = 0.25 × 4 = 1. New estimate 21 °C.
2. Observed 18 °C. ε = 18 − 21 = −3. ΔS = 0.25 × (−3) = −0.75. New estimate 20.25 °C.

Tavi (rate 0.25, classroom convention): S = 6, F = 10 → ε 4, ΔS 1, S 7; F = 4 → ε −3, ΔS −0.75, S 6.25.

Same ε, same ΔS, same ratios (0.25). Statement for the board: *A perfect delta-rule fit shows that the record changes by a fixed share of each error. It does not show what the numbers are about or why the share is what it is.*

### Non-example

*The delta rule works for a weather app, so SST's update rule is shown to be wrong about people.*

It looks like the lesson's point turned round, which is why students write it. It is wrong for the same reason in reverse: that a rule fits weather data says nothing about whether it fits, or explains, anything else. A fit cannot confirm SST's interpretation, and a fit elsewhere cannot refute it. Both directions overreach.

## Workshop (20 minutes)

### Guided practice

Brightcast's designers add a rule: after a storm warning, the app corrects faster. Rate 0.75 on storm-warning readings, 0.25 on ordinary readings (part of the invented case).

| Step | estimate S | observed | reading type | ε | rate | ΔS | new estimate | ratio |
|---|---|---|---|---|---|---|---|---|
| 1 | 15 | 19 | ordinary | 4 | 0.25 | 1 | 16 | 0.25 |
| 2 | 16 | 8 | storm warning | −8 | 0.75 | −6 | 10 | 0.75 |

Fill it together, then ask: "Compare with Lesson 11's intensity-weighted rule. What is the same?" (Two rates, chosen by a code attached to each reading; ratios 0.25 and 0.75.) "If a record showed this ratio pattern, would that show emotion?" (No: the same pattern appears here with storms.)

Frame: *A good fit of this rule shows ______. It does not show ______, because ______.*

### Independent application

Part 1. An invented game bot keeps a running estimate of a player's score in a puzzle game, using rate 0.25. Estimate 50; the player scores 62; then 45. Compute both steps.

Part 2. Using the C.3 summary on the printout, write three things a well-fitting delta rule in a study run to C.3's design *would* show, and three things it would *not* show by itself.

Expected answers. Part 1: ε 12, ΔS 3, new estimate 53; ε −8, ΔS −2, new estimate 51. Part 2, *would show* (any three): each participant's self-evaluation scores changed by a roughly fixed share of the gap between feedback and expectation; an estimated α for each participant; which participants' scores moved by larger shares; whether the skew of the feedback mattered to the fitted α. *Would not show by itself* (any three): that α is an "affective sensitivity" rather than another kind of rate; that SST's simulation engine produced the scores; anything neural; that the intensity of feedback (as opposed to its size) changed the weight, unless intensity was coded and crossed (Lesson 15); anything about people outside the study. Also accept: that the C.3 hypothesis is true, since C.3 has not been run and reports no results.

## Discussion (8 minutes)

1. **Lessons 14 and 15 used fits to choose between rules. Lesson 16 says a fit does not show SST's story. Do these contradict each other?**

   *Expected reasoning:* No; a fit can rule rules in or out (which arithmetic matches the record), while what the arithmetic *means* is a separate argument. A crossed record can tell intensity from source; it cannot tell "affective weighting" from any other process that produces the same numbers.

   *Common wrong answer:* "then fitting is useless."

   *Response:* A fit narrows the arithmetic; it does not finish the explanation.

2. **C.3's hypothesis says higher emotional sensitivity goes with higher α, "leading to faster and more volatile simulation updates". What would have to be measured besides α to test this?**

   *Expected reasoning:* An independent measure of emotional sensitivity, taken separately from the updating (otherwise the link is circular), and a reason to think the self-evaluation scores track the simulation.

   *Common wrong answer:* "a high α means high sensitivity."

   *Response:* That is defining one by the other; Quarter 4 returns to this.

3. **What, if anything, has this quarter shown about SST 3.2?**

   *Expected reasoning:* What 3.2 says; that it is in tension with B.2's single α; how to write rules for it; which observation (the ratio, in a crossed record) could discriminate. It has not shown 3.2 to be true or false: every record was invented.

   *Common wrong answer:* "that intense feedback carries greater weight."

   *Response:* Ask which record showed that and whether it was real.

## Exit and Close (4 minutes)

**Exit ticket**
1. Show that the rule *new = 0.7 × old + 0.3 × observed* is a delta rule, and give its rate.
2. A Brightcast log is fitted perfectly with rate 0.3. What does that show about α as "affective sensitivity"?

**Answers**
1. 0.7 × old + 0.3 × observed = old + 0.3 × (observed − old): a delta rule with rate 0.3.
2. Nothing: a weather app has no affect; the fit shows only that the log changes by 30% of each error. The meaning of a rate comes from an argument about the system, not from the fit.

Close: "This quarter was about weight: how much one round's feedback moves the state. Next quarter asks a different question about affect: does a change last?"

## Support and extension

**Support.** Give students a two-column card: *Does it fit?* (arithmetic: compute, compare) and *What does the fit show?* (argument: what else could make these numbers). For every claim in the workshop, they place it in one column before answering.

**Extension.** Write the shortest record (fewest rounds) in which a delta rule with α = 0.25 and one with α = 0.5 could be told apart, and one in which they could not. (Any record with at least one non-zero error separates them: the ratios differ. A record in which every error is 0, for example a state already equal to the feedback every round, cannot separate them; this links back to Lesson 12's undefined ratio.)

## Homework notes

Homework: [Lesson 16 Homework](Homework/Lesson_16_Homework.md), the invented Moss Lane library's return estimate. 5 points.

- **Task 1 (2 points).** Estimate 40 books; 48 returned → ε 8, ΔS 2, new estimate 42. Then 38 returned → ε −4, ΔS −1, new estimate 41. 1 point per step.
- **Task 2 (1 point).** The invented SST round with S = 4, F = 6 under α = 0.25 has ε 2, ΔS 0.5; the library's ratio is also 0.25, so the share of each error used is identical. Point for stating that the ratio (the share of the error used) is the same.
- **Task 3 (2 points).** Shows: the library's estimate moves by a fixed quarter of each error (1 point). Does not show: anything about affect, identity or SST's mechanism; a library has no simulation of a self; the meaning of the rate is not given by the fit (1 point, any one, stated clearly).
