# Lesson 15 — Changing the Learning Rate
**Grade 9** · The SST Proposal · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | How does the choice of α change the run, and does one fixed α match what SST 3.2 says about intense feedback? |
| **By the end** | Students run the same record under α = 0.25, 0.5, 1 and 1.5, identify overshoot from the sign pattern of the error column, and explain with quotations from SST 3.2 and Appendix B.1 why a single fixed α gives the same update to every error of the same size, however intense the feedback. |
| **Source** | SST Appendix B: Symbolic Loop Formalism — B.1 Core Loop Variables; B.2 Loop Dynamics; SST 3.2 Affective Weighting of Feedback; SST Appendix A (Emotional Salience Modulation) |
| **Before** | [Lesson 14 — Running the Loop for Five Steps](Lesson_14_Running_The_Loop_Five_Steps.md) |
| **After** | [Lesson 16 — The Same Arithmetic Elsewhere](Lesson_16_The_Same_Arithmetic_Elsewhere.md) |
| **Student material** | [Printout](Printouts/Lesson_15_Printout.md) · [Homework](Homework/Lesson_15_Homework.md) |
| **Materials** | Printout (four-α comparison table, Ilse α = 1.5 table, SST 3.2 and B.1 quotation card, two-feedback "intensity" table, exit ticket); four colours of pencil for the four α runs |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

α = 0.5 has been a convention since Lesson 13. B.1 and B.2 give no value, so a different analyst could choose another. Today the record stays fixed and only α changes. Students see that α controls how far each update goes, and that above 1 the update carries the simulation *past* the feedback.

Term taught today:

- **overshoot** — An update that carries the prediction past the observed value, so the next error has the opposite sign.

All four runs start at S_1 = 2 with the feedback held at 0 for four steps (a what-if version of Pell's Sunday show; f(S) = S and the −3..+3 scale as before; every α value is a classroom convention, not a manuscript value):

| α | S_2 | S_3 | S_4 | S_5 | ε_1 … ε_4 |
|---|---|---|---|---|---|
| 0.25 | 1.5 | 1.125 | 0.84375 | 0.6328125 | −2, −1.5, −1.125, −0.84375 |
| 0.5 | 1 | 0.5 | 0.25 | 0.125 | −2, −1, −0.5, −0.25 |
| 1 | 0 | 0 | 0 | 0 | −2, 0, 0, 0 |
| 1.5 | −1 | 0.5 | −0.25 | 0.125 | −2, 1, −0.5, 0.25 |

What to see: smaller α, slower change; α = 1 jumps to the feedback in one step; α = 1.5 jumps past it, so the errors alternate in sign. The rule with α = 1.5 is not "wrong arithmetic"; it is a convention that produces overshoot. Notice too that nothing in B.2 keeps S inside −3..+3: our scale codes feedback, and a large α can push S to any value.

**Source tension 8 (disclosed here; Grade 10 develops it).** Two passages pull in different directions:

- SST 3.2 says: "Not all feedback is treated equally. SST emphasizes that emotional salience modulates the updating process: emotionally intense or unexpected feedback carries greater weight and leads to stronger recalibration of the simulation engine" (SST 3.2). Appendix A's "Emotional Salience Modulation" says "highly affective feedback exerts greater influence on simulation recalibration than neutral feedback" (SST Appendix A).
- B.2's update uses one α for every step, and B.1 glosses that single α as "Learning rate (affective sensitivity or emotional weighting factor)" (SST Appendix B.1).

With one fixed α, the size of the update depends only on the size of the error. At α = 0.5, an error of −2 gives ΔS = −1 whether the feedback was a mild coded 0 or a dramatic coded 0. So the weighting by intensity that 3.2 describes is not expressed by B.2 as written: B.2 has no symbol for the intensity of a feedback event. (The update is larger for "unexpected" feedback in one sense, since a bigger error gives a bigger update; but that is the error size, not a separate weight.) The manuscript does not say whether α is meant to change from one step to the next. Students should report both passages with their sections and not resolve the tension for the author.

**The misunderstanding this lesson prevents (M5, sharpened):** "α is a fixed property SST assigns." α is our choice; changing it changes every number in the run, and the manuscript's own prose suggests a single fixed value may not capture what it describes.

## Opening Problem (7 minutes)

On the board:

> Same start as Lesson 14: S_1 = 2, F_1 = 0. Three analysts use α = 0.25, α = 1 and α = 1.5 (each a classroom convention). Compute S_2 for each. Which analyst's simulation ends up on the other side of the feedback?

Students compute (3 minutes); results (4 minutes).

Expected: ε_1 = −2 for all. ΔS = −0.5, −2, −3; S_2 = 1.5, 0, −1. The α = 1.5 analyst's simulation is at −1, below the feedback 0: it went past.

Likely responses and what to do:
- "α = 1.5 is impossible; you can't take more than the whole error." Ask: does B.2 forbid it? (No.) Say we will see what it does.
- Arithmetic slips with 1.5 × (−2): settle with "1 × (−2) plus 0.5 × (−2)".
- "α = 1 is best, it gets it right in one step." Hold for Discussion 1.

## Mini-Lesson (11 minutes)

Script:

> The record does not change today; only α does. Fill the four-α table row by row (worked for α = 0.5 and α = 1.5 now; you will do 0.25 and 1). Watch the sign of the error column. When the signs alternate, minus, plus, minus, plus, the update has carried the simulation past the feedback each time. That is overshoot.
>
> Now two sentences from the manuscript side by side. Read SST 3.2: "emotionally intense or unexpected feedback carries greater weight". Read B.1: α is the "Learning rate (affective sensitivity or emotional weighting factor)". In B.2 there is one α. Ask yourself: where in S_{t+1} = S_t + α·ε_t is the intensity of the feedback?

### Worked example

α = 0.5 and α = 1.5 from S_1 = 2, F = 0 every step.

| α = 0.5 | | | | | | |
|---|---|---|---|---|---|---|
| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
| 1 | 2 | 2 | 0 | −2 | −1 | 1 |
| 2 | 1 | 1 | 0 | −1 | −0.5 | 0.5 |
| 3 | 0.5 | 0.5 | 0 | −0.5 | −0.25 | 0.25 |
| 4 | 0.25 | 0.25 | 0 | −0.25 | −0.125 | 0.125 |

| α = 1.5 | | | | | | |
|---|---|---|---|---|---|---|
| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
| 1 | 2 | 2 | 0 | −2 | −3 | −1 |
| 2 | −1 | −1 | 0 | 1 | 1.5 | 0.5 |
| 3 | 0.5 | 0.5 | 0 | −0.5 | −0.75 | −0.25 |
| 4 | −0.25 | −0.25 | 0 | 0.25 | 0.375 | 0.125 |

Answer: with α = 0.5 every error is negative and the simulation approaches 0 from above (S_5 = 0.125). With α = 1.5 the error alternates −2, 1, −0.5, 0.25: each update overshoots. In this run the size of the error still shrank, because each overshoot lands only half as far on the other side.

### Non-example

A study note (invented) reads: "With α = 1.5 the simulation is unstable: it changes sign every week, so the identity is falling apart." This looks like a reading of the table but it is not supported: the error alternates in sign and still shrinks in size in this run, and the table is a computation under conventions, not an observation of anyone's identity. "Unstable" and "falling apart" import claims the four rows do not contain. A supported version: "With α = 1.5 (classroom convention, not a manuscript value), each update carried the simulation past the feedback, so the error alternated in sign while its size halved in this run."

## Workshop (20 minutes)

### Guided practice

Together, complete the α = 0.25 and α = 1 runs on the printout's comparison table (same start, F = 0). Then fill the summary row: *α · S_5 · Did any update overshoot? · Size of ε_4.*

Expected:

| α | S_2 | S_3 | S_4 | S_5 | Overshoot? | Size of ε_4 |
|---|---|---|---|---|---|---|
| 0.25 | 1.5 | 1.125 | 0.84375 | 0.6328125 | no | 0.84375 |
| 0.5 | 1 | 0.5 | 0.25 | 0.125 | no | 0.25 |
| 1 | 0 | 0 | 0 | 0 | no (lands exactly on F) | 0 |
| 1.5 | −1 | 0.5 | −0.25 | 0.125 | yes, every step | 0.25 |

Support on the printout: for α = 0.25 the ΔS column is "a quarter of ε"; students may use fractions (−1/2, −3/8, −9/32, −27/128) and convert.

Point out: α = 0.5 and α = 1.5 give the same S_5 (0.125) by very different routes. A single end value cannot tell you which α produced it.

### Independent application

Harrow Point (invented), a what-if run: Ilse, S_1 = 0, and suppose the coach coded F = 2 at three outings in a row; α = 1.5 (classroom convention, not a manuscript value).

Tasks: (a) complete three rows; (b) mark each row where the update overshoots and say how the table shows it; (c) the club's analyst proposes "use α = 1.5 when the crew's response is intense and α = 0.5 otherwise". Say whether that rule is B.2 as written, and which SST section the analyst's idea echoes.

Expected answers: (a)

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 0 | 0 | 2 | 2 | 3 | 3 |
| 2 | 3 | 3 | 2 | −1 | −1.5 | 1.5 |
| 3 | 1.5 | 1.5 | 2 | 0.5 | 0.75 | 2.25 |

(b) Every row overshoots: S goes from 0 past 2 to 3, then back past 2 to 1.5, then past 2 to 2.25; the next error's sign flips each time (2, −1, 0.5). (c) It is not B.2 as written: B.2 uses one α, and B.1 lists one α. The idea echoes SST 3.2's "emotionally intense or unexpected feedback carries greater weight". It would be an added assumption (a rule for choosing α), not the manuscript's rule. Award full credit to answers that say this clearly whether or not they like the analyst's idea.

## Discussion (8 minutes)

1. "Which α is the right one for SST?"
   *Expected reasoning:* Strong: the manuscript gives none; B.1 names α and B.2 uses it without a value. No section of the manuscript reports a value for α either. So every α we use is a classroom convention.
   *Common wrong answer:* "α = 1, because it gets the error to zero fastest."
   *Response:* In our what-if run F never changed; with changing feedback, α = 1 makes S copy whatever the last feedback was, so the next error is just the change in feedback. Fast is not the same as right, and "right" would need data the manuscript does not report.
2. "Imagine two shows of an invented host (a what-if, not Pell's record). Feedback at the first was a shouted complaint; feedback at the second was a mild shrug. Both were coded −1 and the host expected 1 both times. What does B.2 do, and what does SST 3.2 say should happen?"
   *Expected reasoning:* Strong: B.2 with α = 0.5 gives ε = −2 and ΔS = −1 both times; the rule cannot tell the two apart because intensity is not in the formula (the code is the same, the error is the same, α is the same). SST 3.2 says "emotionally intense or unexpected feedback carries greater weight", which suggests the shouted complaint should move the simulation more. The manuscript states both and does not reconcile them.
   *Common wrong answer:* "The coder should have coded the shout −3."
   *Response:* That changes the error, not the weight; and then "intensity" would be folded into the code. 3.2 does not say how intensity relates to a feedback code; reading its "emotionally intense or unexpected feedback carries greater weight" as a weight applied on top of the feedback is our inference, not the manuscript's statement. This is a good point to name as tension 8 and say Grade 10 takes it further.
3. "Is overshoot a problem with the model?"
   *Expected reasoning:* Strong: it is a consequence of choosing α above 1. Whether it is a problem depends on what the model is for; the manuscript says nothing about α's range. Accept a reasoned "yes" (an identity simulation that swings past every feedback seems implausible) or a reasoned "no" (it is just what the chosen number does).
   *Common wrong answer:* "Yes, overshoot proves SST is wrong."
   *Response:* The overshoot comes from α = 1.5, a number we chose; B.1 and B.2 give no α, so the run tests our choice, not SST. No credit for agreement either way.

## Exit and Close (4 minutes)

**Exit ticket**
1. S_1 = 1, F = 2 at every step. Compute S_2 and S_3 with α = 1.5.
2. Did the run in item 1 overshoot? How does the error column show it?
3. Complete: "SST 3.2 says intense feedback carries greater weight, but B.2's update with one fixed α …"

**Answers**
1. ε_1 = 2 − 1 = 1, ΔS = 1.5, S_2 = 2.5; ε_2 = 2 − 2.5 = −0.5, ΔS = −0.75, S_3 = 1.75. 2. Yes: the errors are 1 then −0.5, opposite signs; S went from 1 past the feedback value 2 to 2.5. (This run climbs towards F = 2, where the lesson's runs fell towards 0: overshoot means passing the feedback, whichever side it is on.) 3. … gives the same update to any two errors of the same size, however intense the feedback was (e.g. ε = −2 always gives ΔS = −1 at α = 0.5); the formula has no symbol for intensity.

Close: "All our records so far were social: shows, outings, tours. Next lesson we run exactly the same arithmetic on a bakery and a weather station and ask what a well-fitting table can and cannot show."

## Support and extension

- **Support:** give each α run its own colour on the comparison grid, and plot S_t against t for all four runs; overshoot is visible as a zig-zag across the F line.
- **Support:** for students who find 1.5 × ε hard, write ΔS = ε + 0.5·ε on the printout.
- **Extension (Q2 extension in Student_Activities):** with F constant, show that S_{t+1} − F = (1 − α)(S_t − F). Use it to predict, before computing, what happens for α = 2 (the gap keeps the same size and flips sign every step: from S_1 = 2, F = 0, S = −2, 2, −2, …) and α = 2.5 (the gap grows by 1.5 times and flips sign: S = −3, 4.5, −6.75 …). Then say what range of α makes the gap shrink (0 < α < 2) and state clearly that this range is a property of the formula with our conventions, not a manuscript claim.

## Homework notes

Homework: Greyfriars Community Orchestra (invented); Lio, the new concert host; the orchestra manager codes the audience's response. What-if record: S_1 = −1, F = 1 at three concerts; f(S) = S.

- Task 1 (2 points): α = 0.25: ε = 2, 1.5, 1.125; ΔS = 0.5, 0.375, 0.28125; S_2, S_3, S_4 = −0.5, −0.125, 0.15625 (1). α = 1.5: ε = 2, −1, 0.5; ΔS = 3, −1.5, 0.75; S_2, S_3, S_4 = 2, 0.5, 1.25 (1). Error carried forward within a run.
- Task 2 (1 point): the α = 1.5 run overshoots at every step (S passes 1 each time; the error's sign alternates 2, −1, 0.5). The α = 0.25 run does not.
- Task 3 (2 points): quote or close paraphrase of SST 3.2 with section (intense or unexpected feedback "carries greater weight") (1); explanation that B.2 uses one α, so ΔS_2 depends only on ε_2 and α; the formula contains no term for the intensity (loudness) of the feedback, and an error of the same size always gives the same update (1). A student who argues that the error itself carries "unexpectedness" can earn both points if they also say intensity is not represented.
