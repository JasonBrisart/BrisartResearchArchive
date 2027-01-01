# Lesson 25 — Estimating Alpha from a Record
**Grade 10** · Affective Weight and Persistence · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | Given recorded states and feedback, which α fits best? |
| **By the end** | Students compute per-round update ratios from a record, compute the sum of squared errors (SSE) for each α on a declared grid, choose the best grid value, and state what that estimate describes (this record, under these conventions) and what it does not (a property of a person or proof of SST). |
| **Source** | SST Appendix B: Symbolic Loop Formalism — B.2 Loop Dynamics; SST Appendix C: Experimental Testing Paradigms — C.3 Emotional Feedback Learning Rate Calibration (goal only) |
| **Before** | [Lesson 24 — Revising Overclaims about Persistence](../Q3/Lesson_24_Revising_Overclaims_About_Persistence.md) |
| **After** | [Lesson 26 — Reading C.3 as a Proposal](Lesson_26_Reading_C3_As_A_Proposal.md) |
| **Student material** | [Printout](Printouts/Lesson_25_Printout.md) · [Homework](Homework/Lesson_25_Homework.md) · [Q4 Project (set today)](Project/Q4_Project.md) |
| **Materials** | Printout (Tavi record tables A, B and C, SSE work grid); calculators; one copy of the Q4 Project per student; board space for a three-column grid table |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

All year students have run the B.2 update forwards: given S_t, F_t and α, compute S_{t+1}. Today they run it backwards: given a record of states and feedback, which α makes the rule fit the record best? This is parameter estimation, and it is the arithmetic that SST Appendix C.3 points to when its goal line reads "Quantify the affective learning rate" (the line then names α in symbols).

Two methods, in order:

1. **Per-round ratio.** Under the B.2 rule with f(S) = S (classroom convention C3, not a manuscript value), ΔS_t = α·ε_t, so each round's update ratio ΔS_t ÷ ε_t (convention C8, Lesson 12) is that round's own estimate of α. Real or realistic records do not give one ratio; they give several that disagree.
2. **Grid search with SSE** (convention C13, classroom convention, not a manuscript value). Declare a short list of candidate α values. For each, predict every recorded next state from the recorded current state, subtract (recorded − model-predicted), square, and add. The α with the smallest total is the best *on that grid*.

Definitions taught today (use exactly these words):

- **sum of squared errors (SSE)**: the total of (recorded − model-predicted)² over the rounds used to compare models.
- **grid search**: trying a short declared list of parameter values and keeping the one with the smallest SSE.

Why square? Because recorded-minus-predicted differences have signs, and positive and negative misses cancel when added. The non-example below shows a model that misses every round yet sums to zero.

Note the word "error" now has two jobs. ε_t is the *prediction error* inside the model (F_t − F̂_t). The differences we square today are *fit residuals*: how far the model's predicted state is from the recorded state. Keep them apart on the board with different colours.

**What the estimate is.** A number that describes this invented record under the declared choices: the warmth scale (C1), f(S) = S (C3), the grid (C13), and the assumption that one α serves every round. Change any of these and the estimate can change. SST Appendix B gives α no value (Lesson 3), and B.1 describes it only as "Learning rate (affective sensitivity or emotional weighting factor)".

**The misunderstanding this lesson prevents (M3):** that an estimated α is a fact about a person, or that finding a well-fitting α shows SST is right. The estimate is a property of a record plus a model. Lesson 26 takes the next step: C.3 proposes estimating "individual" α, and has reported no results.

## Opening Problem (7 minutes)

Put Table A (also on the printout) on the board.

**Table A — Tavi, five rehearsals (invented record).** S on the warmth scale 0–10 (classroom convention C1).

| Round t | Recorded S_t | F_t |
|---|---|---|
| 1 | 2 | 6 |
| 2 | 3.5 | 8 |
| 3 | 5.5 | 4 |
| 4 | 5.0 | 8 |
| 5 | 6.0 | — |

Ask: *If Tavi's simulation followed B.2 with one α and f(S) = S, what was α?* Pairs compute ε_t = F_t − S_t and ΔS_t = S_{t+1} − S_t for rounds 1–4, then the ratio.

Results: ε = 4, 4.5, −1.5, 3.0; ΔS = 1.5, 2.0, −0.5, 1.0; ratios 0.375, 0.444…, 0.333…, 0.333….

Likely answers and responses:
- *"0.375, from round 1."* Ask why round 1 should outrank the other three.
- *"Average them: about 0.37."* A reasonable first move (mean ≈ 0.3715). Keep it on the board; the mini-lesson gives a second method and compares.
- *"There is no α, so B.2 is wrong."* Push back: a record can differ from a model for many reasons (rounding in the record, a different f, a varying α). The question is which single α comes closest, and how close.

## Mini-Lesson (11 minutes)

Script: "Four rounds, four different ratios. We need a rule for choosing one α that everybody would apply the same way. Here is one. Pick candidate values in advance. For each candidate, start from each recorded state, apply B.2 once, and see how far the predicted next state is from the recorded next state. Square those misses so that over- and under-shooting both count, and add them. Smallest total wins. That total is the sum of squared errors."

Write both definitions (SSE, grid search) on the board, and the label: *grid {0.2, 0.4, 0.6}: classroom convention C13, not a manuscript value.*

### Worked example

Table A, candidate α = 0.4. One-step prediction: predicted S_{t+1} = S_t + 0.4·(F_t − S_t).

| t | S_t | F_t | ε_t | Predicted S_{t+1} | Recorded S_{t+1} | Residual (recorded − predicted) | Residual² |
|---|---|---|---|---|---|---|---|
| 1 | 2 | 6 | 4 | 2 + 1.6 = 3.6 | 3.5 | −0.1 | 0.01 |
| 2 | 3.5 | 8 | 4.5 | 3.5 + 1.8 = 5.3 | 5.5 | 0.2 | 0.04 |
| 3 | 5.5 | 4 | −1.5 | 5.5 − 0.6 = 4.9 | 5.0 | 0.1 | 0.01 |
| 4 | 5.0 | 8 | 3.0 | 5.0 + 1.2 = 6.2 | 6.0 | −0.2 | 0.04 |
| | | | | | | **SSE** | **0.10** |

Repeat for the other grid values (students check two rows each; the teacher fills the summary):

| α | Predicted S_2 … S_5 | SSE |
|---|---|---|
| 0.2 | 2.8, 4.4, 5.2, 5.6 | 1.9 |
| 0.4 | 3.6, 5.3, 4.9, 6.2 | 0.10 |
| 0.6 | 4.4, 6.2, 4.6, 6.8 | 2.1 |

Answer: on the grid {0.2, 0.4, 0.6}, α = 0.4 fits best (SSE 0.10). If the grid is refined to tenths, 0.3 gives SSE 0.525 and 0.5 gives 0.625, so 0.4 is still best. The mean ratio (≈ 0.37) and the grid estimate (0.4) are close but not identical; they are two different declared methods.

Point out: the residual on S_{t+1} equals the residual on ΔS_t (both subtract the same S_t), so the SSE can be computed from (ε, ΔS) pairs directly: residual = ΔS_t − α·ε_t. Guided practice uses that form.

### Non-example

A student adds the residuals for α = 0.4 without squaring: −0.1 + 0.2 + 0.1 − 0.2 = 0, and writes *perfect fit: α = 0.4 has zero error*.

Why it is wrong: the model missed every round. The signed misses cancel. Squaring stops a miss of +0.2 from erasing a miss of −0.2. (A second non-example to name briefly: choosing α = 0.444 because round 2 alone gives that ratio. One round is one estimate; the method has to use all the declared rounds.)

## Workshop (20 minutes)

### Guided practice

Table B on the printout gives three more Tavi rounds in (ε, ΔS) form: (6, 1.8), (−2, −0.8), (4, 1.4). Grid {0.2, 0.3, 0.4} (classroom convention).

Support written on the printout: a table with headings *Round · ε · recorded ΔS · α·ε · residual (ΔS − α·ε) · residual²*, one block per α, and the starter *For α = __, the model predicts ΔS = __ × __ = __; the record shows __; the miss is __.*

Work α = 0.2 together, then pairs do 0.3 and 0.4:

| α | Residuals | SSE |
|---|---|---|
| 0.2 | 0.6, −0.4, 0.6 | 0.36 + 0.16 + 0.36 = 0.88 |
| 0.3 | 0, −0.2, 0.2 | 0 + 0.04 + 0.04 = 0.08 |
| 0.4 | −0.6, 0, −0.2 | 0.36 + 0 + 0.04 = 0.40 |

Best on this grid: α = 0.3.

### Independent application

Table C (printout): Tavi, recorded S = 8, 6.4, 7.1, 5.9 with F = 2, 9, 3 (rounds 1–3). Grid {0.2, 0.25, 0.3} (classroom convention). Students (a) compute the three ratios, (b) compute SSE for each α, (c) choose and write one sentence on how decisive the choice is.

Expected answer:
- ε = −6, 2.6, −4.1; ΔS = −1.6, 0.7, −1.2; ratios ≈ 0.267, 0.269, 0.293.
- α = 0.2: predicted 6.8, 6.92, 6.28; residuals −0.4, 0.18, −0.38; SSE = 0.3368.
- α = 0.25: predicted 6.5, 7.05, 6.075; residuals −0.1, 0.05, −0.175; SSE = 0.043125 (≈ 0.0431).
- α = 0.3: predicted 6.2, 7.18, 5.87; residuals 0.2, −0.08, 0.03; SSE = 0.0473.
- Best: 0.25, but only just ahead of 0.3 (0.0431 against 0.0473). A strong sentence says the record does not separate 0.25 from 0.3 well, and that 0.2 is clearly worse.

Round only final answers to two decimals where needed; accept answers within 0.01 (for these small SSE values, accept within 0.001).

## Discussion (8 minutes)

1. *In Table A the four ratios differ. Does that show Tavi's α changed from round to round?*

   *Expected reasoning:* Not by itself. Different ratios fit several stories: a varying α (the Q2 intensity rule), a different f, or a record with measurement noise. The record would need a reason, coded before looking at ΔS, for a round to have a different weight.

   *Common wrong answer:* *yes, round 2 got more weight.*

   *Response:* Ask what was different about round 2 apart from its ratio; the record gives nothing.

2. *We found α = 0.4 for Table A. A visitor says "so Tavi has an affective sensitivity of 0.4". What is wrong with that sentence?*

   *Expected reasoning:* The 0.4 belongs to this invented record under C1, C3, a one-α model and the grid C13. Change f or the grid and the number can change. B.1's parenthesis "affective sensitivity or emotional weighting factor" is a description of what α stands for in the manuscript, not something the fit measured.

   *Common wrong answer:* *it is fine because the fit was good.*

   *Response:* A good fit shows the arithmetic matches, not what the number means (Lesson 16's weather app fitted just as well).

3. *Why not just use the mean ratio?*

   *Expected reasoning:* It is a legitimate declared method, but it treats a round with a tiny error (where the ratio is unstable) the same as a round with a big error. SSE lets big-error rounds count more. Either way, the method must be declared.

   *Common wrong answer:* *the mean is the right answer and SSE is extra.*

   *Response:* Show that in Table A they give 0.37 and 0.4; two methods, two answers, both honest if declared.

## Exit and Close (4 minutes)

**Exit ticket**
1. Two rounds (ε, ΔS): (2, 0.6), (−4, −1.0). Compute the SSE for α = 0.25 and for α = 0.3.
2. Which fits better on this grid?
3. Finish the sentence: *This estimate describes …, not …*

**Answers**
1. α = 0.25: residuals 0.6 − 0.5 = 0.1 and −1.0 + 1.0 = 0; SSE = 0.01. α = 0.3: residuals 0 and −1.0 + 1.2 = 0.2; SSE = 0.04.
2. α = 0.25 (0.01 < 0.04).
3. Any version of: *this invented record under the declared conventions (scale, f, one α, grid), not a property of a person or evidence that SST's mechanism is real.*

Close: *We can now pull a number out of a record. Next lesson we read the manuscript's own plan for doing that with participants, C.3, and ask what it has and has not shown.*

Set the Q4 Project today (Model Card for a Weighted Update; due after Lesson 30). Students can complete Steps 1–2 (ratios and SSE for the fixed-α rule) with today's methods.

## Support and extension

**Support.** Students who lose track of signs work Table B with a column *Does the model over- or under-shoot?* before squaring. For the S-form record (Table C), have them first convert to (ε, ΔS) pairs (ε = F − S, ΔS = next S − S) and then use the Table B layout; it is the same SSE.

**Extension.** For Table B, find the α that makes SSE as small as possible, not just on the grid. Hint: SSE(α) = Σ(ΔS − α·ε)² is smallest at α* = Σ(ε·ΔS) ÷ Σε². Answer: Σε·ΔS = 10.8 + 1.6 + 5.6 = 18.0; Σε² = 36 + 4 + 16 = 56; α* = 18 ÷ 56 ≈ 0.321. Ask: why is this not the mean ratio (0.3, 0.4, 0.35 → mean 0.35)? (Rounds with larger |ε| pull harder.)

## Homework notes

Homework 25 uses an invented chess-club record for Rafe: four rounds (ε, ΔS) = (3, 1.5), (−6, −2.4), (2, 0.6), (−1, −0.5).

- **Task 1 (1 point).** Ratios 0.5, 0.4, 0.3, 0.5. Mean 0.425. 1 point for the four ratios and the mean, allowing one arithmetic slip.
- **Task 2 (2 points).** SSE on grid {0.3, 0.4, 0.5}: α 0.3 → residuals 0.6, −0.6, 0, −0.2 → 0.76; α 0.4 → 0.3, 0, −0.2, −0.1 → 0.14; α 0.5 → 0, 0.6, −0.4, 0 → 0.52. Best 0.4. 1 point for the three SSE values (error carried forward from one wrong residual), 1 point for choosing 0.4 with reason.
- **Task 3 (2 points).** A response to the club newsletter line *Rafe's learning rate is 0.4, so he is a medium-sensitivity player.* 1 point: the 0.4 describes this invented four-round record under declared choices (scale, f(S) = S, one α, the grid). 1 point: it says nothing about a person's sensitivity; B.1 describes α as "Learning rate (affective sensitivity or emotional weighting factor)" but the fit does not measure affect (a weather app's record could give the same number). Accept any accurate wording; no point for agreeing or disagreeing with SST.
