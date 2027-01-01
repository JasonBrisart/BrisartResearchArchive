# Session 8 — Crossing the Manipulations
**Master's Year 1** · Validity, Identification and Replication · **Quarter 2** · **100 minutes**

| | |
|---|---|
| **Question** | Which pattern of cell means would each account predict when stakes and ambiguity are crossed? |
| **By the end** | Students write each account's predicted cell pattern for a 2×2 stakes × ambiguity design before seeing data; compute the two main effects, the simple effects and the interaction contrast with their standard errors; read a two-part manipulation check against a stated tolerance; recognise a confounded manipulation; and write a conclusion that names which rivals the design separates from TFL and which it leaves standing. |
| **Source** | Core 4.1 Affective Salience and Persistent Thought (the three bullets and the closing paragraph); Core 4.5 Distinguishing Criteria; Exploratory 3.7 Distinguishing the Loop from Simpler Accounts (rival descriptions) |
| **Before** | [Session 7 — When the Data Cannot Choose](Session_07_When_The_Data_Cannot_Choose.md) |
| **After** | [Session 9 — Habit, Order and Carryover](Session_09_Habit_Order_And_Carryover.md) |
| **Student material** | [Printout](Printouts/Session_08_Printout.md) · [Homework](Homework/Session_08_Homework.md) |
| **Materials** | Printout (one-factor opening design, contrast-weights card, four blank prediction grids, Study OG-F results and checks, non-example check, Study OG-F2, exit ticket); calculators; clean copies of the Core Edition |
| **Timing** | Reading Check 10 · Short Lecture 20 · Problem Lab 40 · Discussion 25 · Wrap-Up 5 = 100 minutes |

## The idea

Session 7 showed that an observational correlation cannot choose between TFL and its rivals. The remedy is to manipulate, and to manipulate in a way that makes the accounts disagree. Core 4.1's first bullet already contains the design: "When affective support attached to an active simulation increases while ambiguity is held constant, the model is expected to maintain that simulation across more successive windows and for longer durations." The clause "while ambiguity is held constant" is a design instruction. The uncertainty-only account explains persistence by ambiguity; if affective support is raised at a fixed level of ambiguity and persistence still rises, uncertainty cannot be the whole story. To check this at more than one level of ambiguity, the study crosses the two factors.

- **Factorial design**: *a design crossing two or more manipulated factors so every combination is a cell.*
- **Contrast**: *a weighted combination of cell means whose weights sum to zero.*
- **Interaction contrast**: *the difference between the simple effects of one factor at two levels of the other: (d − c) − (b − a).*
- **Manipulation check**: *a measure showing whether a manipulation changed what it targeted and nothing else it must not change.*
- **Confounded manipulation**: *a manipulation that changes a second construct along with the target, so their effects cannot be separated.*

Label the four cells once and keep the labels: a = low stakes, clear; b = high stakes, clear; c = low stakes, fog; d = high stakes, fog. The main effect of stakes is the contrast with weights (−½, +½, −½, +½); of ambiguity (−½, −½, +½, +½); the interaction contrast has weights (+1, −1, −1, +1), which is (d − c) − (b − a). A simple effect of stakes is b − a (clear) or d − c (fog). With n participants per cell and a within-cell standard deviation SD, the standard error of any contrast is SD·√(Σw²/n), where Σw² is the sum of the squared weights: 1 for a main effect, 2 for a simple effect, 4 for the interaction. That last number matters. The interaction contrast has twice the standard error of a main effect, so a study powered to find main effects usually cannot pin down an interaction.

Two cautions keep the TFL reading honest. First, the Core predicts the simple effects of stakes (positive at each held-constant level of ambiguity) and nothing about the interaction; no Core sentence says the stakes effect should be larger in fog. Second, a stakes manipulation separates TFL from the arousal-only account only if the stakes moved affective intensity and did not move arousal. That is what the two halves of a manipulation check are for. The tolerance for "did not move arousal" is a study convention: "Arousal is treated as equated if the 90% CI for the high-minus-low difference lies inside ±0.5 scale points (study convention)."

The misunderstanding this session exists to prevent: **"A manipulated stakes effect favours TFL over the arousal-only rival."** Manipulation shows that stakes caused the difference; it does not show which construct the stakes moved. Without the arousal half of the check, the arousal-only account predicts exactly the pattern TFL predicts.

## Reading Check (10 minutes)

**Assigned reading:** Core 4.1 Affective Salience and Persistent Thought (the opening paragraph, the three bullets and the closing paragraph).

- **Why assigned:** the first bullet is the most direct empirical form of Core 1.0's first commitment, and its wording fixes how a test of it must be built.
- **What to notice:** "while ambiguity is held constant" in the first bullet; the closing demand that recurrence and bias "remain tied to the simulation itself rather than collapsing into a purely physiological account"; and that no bullet gives a size, or says that the stakes effect should depend on ambiguity.
- **Preparation question:** Which factor must be crossed with affective support to test the first bullet?
- **Effort:** 20 minutes before class.

**In class (10 minutes).** Three minutes on the preparation question. *Answer:* ambiguity. Crossing stakes (as the handle on affective support) with ambiguity gives the stakes effect at each fixed level of ambiguity, which is what the bullet predicts, and shows whether ambiguity alone moves persistence. A student who answers 'arousal' has jumped to the manipulation check; arousal is something the stakes must not move, not a factor the bullet names.

Then the opening problem (printout, seven minutes). A draft design runs every Orchard Gate trial in fog and varies only the stakes. Students write what the draft can show and what it cannot. *Expected:* it can show a stakes effect at one level of ambiguity (fog); it cannot show that the effect holds at another level, cannot show whether ambiguity itself moves persistence (the uncertainty-only account's main claim), and cannot estimate an interaction. Collect two answers aloud and keep them on the board for the worked example.

## Short Lecture (20 minutes)

**Script (about 6 minutes).** *Before we look at any means, each account gets a grid. Four cells: a, b, c, d. In each grid we draw what the account predicts: an arrow from a to b if stakes should raise persistence in clear view, from c to d in fog, from a to c and b to d for ambiguity. TFL's grid has two stakes arrows, both pointing up, and the Core draws nothing else. The uncertainty-only grid has two ambiguity arrows and no stakes arrows, provided the stakes do not change uncertainty — that is an identifying assumption from last session. The arousal-only grid has stakes arrows only if the stakes raised arousal. Then, and only then, we compute.*

*A contrast is a sum of cell means with weights that add to zero. Every effect you will compute today is one. Its standard error is the cell SD times the square root of the summed squared weights over n. Remember the 4 for the interaction: interactions are expensive.*

### Worked example

**Study OG-F** (Dr Elias Fenmore, Halden Methods Unit; invented). Orchard Gate Task, between participants: N = 160, 40 per cell, stakes 1 or 10 points × clear view or fog. Outcome: persistence run (consecutive probes coded M from the first, strict rule; six probes every 20 seconds — a study convention). Within-cell SD = 1.2.

| Persistence run (mean) | Clear view | Fog |
|---|---|---|
| Low stakes (1 point) | a = 1.2 | c = 1.6 |
| High stakes (10 points) | b = 1.9 | d = 2.9 |

Manipulation checks, taken after the sealed prediction and before the outcome:
- Intensity (rated 1–7, the target): low 2.9, high 5.1; difference 2.2, 95% CI [1.8, 2.6].
- Arousal (rated 1–7, must not move): low 3.1, high 3.3 (means shown to one decimal; the unrounded difference is 0.175); 90% CI for the difference [−0.10, 0.45].

**Step 1 — predicted patterns, written before the means** (teacher version; students fill the blank grids in guided practice):

| Account | Stakes effect, clear (b − a) | Stakes effect, fog (d − c) | Ambiguity effect | Interaction |
|---|---|---|---|---|
| TFL (Core 4.1, first bullet) | positive | positive | not fixed by the Core | not fixed by the Core |
| Uncertainty-only | zero, if stakes do not change uncertainty | zero | positive | zero |
| Arousal-only | positive if stakes raise arousal; zero if arousal is equated | same as clear | zero unless fog changes arousal | none predicted |
| Habit-based | zero unless stakes prompt extra rehearsal | same as clear | may be positive (fog pushes participants back on a habitual row) | none predicted |

**Step 2 — contrasts.**

| Effect | Weights (a, b, c, d) | Estimate | SE | 95% CI |
|---|---|---|---|---|
| Stakes main effect | (−½, +½, −½, +½) | ((1.9 + 2.9) − (1.2 + 1.6))/2 = 1.0 | 1.2·√(1/40) = 0.19 | [0.63, 1.37] |
| Ambiguity main effect | (−½, −½, +½, +½) | ((1.6 + 2.9) − (1.2 + 1.9))/2 = 0.7 | 0.19 | [0.33, 1.07] |
| Stakes, clear (b − a) | (−1, +1, 0, 0) | 0.7 | 1.2·√(2/40) = 0.27 | [0.17, 1.23] |
| Stakes, fog (d − c) | (0, 0, −1, +1) | 1.3 | 0.27 | [0.77, 1.83] |
| Interaction (d − c) − (b − a) | (+1, −1, −1, +1) | 1.3 − 0.7 = 0.6 | 1.2·√(4/40) = 0.38 | [−0.14, 1.34] |

**Step 3 — checks.** The intensity half passes: the target moved (2.2 points, CI well above 0). The arousal half passes under the convention: the 90% CI [−0.10, 0.45] lies inside ±0.5, so arousal is treated as equated.

**Step 4 — read each grid against the data.**
- TFL: both simple stakes effects are positive and their CIs exclude 0. The predicted pattern appears.
- Uncertainty-only: predicted no stakes effect at a fixed view; there is one at both views. This counts against the account, under the identifying assumption that stakes do not change uncertainty about the row (OG-F did not measure uncertainty, so the assumption is untested).
- Arousal-only: with arousal equated, it predicts no stakes effect; the effect is present. This counts against the account, conditional on the ±0.5 tolerance and on the arousal rating measuring arousal.
- Habit-based: every cell had the same practice, so habit predicts no stakes effect unless high stakes prompt rehearsal; OG-F has no rehearsal measure, so the account is not addressed (Session 9).
- Interaction: 0.6 with a CI that includes 0, for a quantity the Core does not predict. It is reported, not read as support.

**Stated answer.** *In OG-F, high stakes lengthened persistence runs at both levels of ambiguity (by 0.7 probes in clear view and 1.3 in fog) while rated intensity rose and arousal stayed within the ±0.5 tolerance. Given that stakes do not change uncertainty, this separates TFL from the uncertainty-only and arousal-only accounts; it does not address the habit-based account, and the interaction is not established.*

### Non-example

Same study, same four cell means, same intensity check; one change. The arousal check now reads low 3.1, high 4.5: difference 1.4, 90% CI [1.1, 1.7]. The draft still says *OG-F separates TFL from the arousal-only account.* It looks identical to the worked example and is not. The stakes manipulation now moved arousal by far more than the tolerance along with intensity: a **confounded manipulation**. The arousal-only account predicts exactly this stakes pattern (activation raised by the points, persistence raised by activation), so the stakes effect can no longer be attributed to affective intensity rather than arousal. The uncertainty-only verdict is unchanged; only the arousal-only verdict collapses, because only the arousal check changed.

## Problem Lab (40 minutes)

### Guided practice

(20 minutes, pairs.) Three steps on the printout, in this order, with OG-F's means covered by a folded flap until step 2.

1. *Predict.* Fill the four blank grids (TFL, uncertainty-only, arousal-only, habit-based), drawing an up-arrow, a flat line or a question mark between the cells each account speaks about. Starter: *The ___ account predicts the stakes effect at a fixed view to be ___ because ___.*
2. *Compute.* Unfold the means and complete the contrast table using the weights card. Starter: *SE = 1.2 × √(Σw²/40) = ___.*
3. *Check.* Apply the tolerance sentence to the arousal check and say whether the intensity check shows the target moved.

Watch for two errors. Students who give TFL an interaction arrow should be sent to Core 4.1 to find the sentence that predicts it (there is none). Students who compute the interaction as d − a, or as a difference of main effects, should write the weights under the cells and multiply.

### Independent application

(20 minutes, alone.) **Study OG-F2** (Fenmore; a second cohort run the following term; invented). Same task and outcome. N = 120, 30 per cell, within-cell SD = 1.0.

| Persistence run (mean) | Clear view | Fog |
|---|---|---|
| Low stakes | a = 1.4 | c = 1.8 |
| High stakes | b = 2.0 | d = 2.4 |

Intensity check: low 3.0, high 4.8; difference 1.8, 95% CI [1.3, 2.3]. Arousal check: difference 0.30, 90% CI [0.05, 0.55].

Tasks: (a) compute the stakes and ambiguity main effects, the two simple effects of stakes and the interaction contrast; (b) give the SE and 95% CI for the stakes main effect and for the interaction; (c) apply the tolerance sentence; (d) write a conclusion that names, for each rival, whether OG-F2 separates it from TFL.

**Expected answer.** (a) Stakes ((2.0 + 2.4) − (1.4 + 1.8))/2 = 0.6; ambiguity ((1.8 + 2.4) − (1.4 + 2.0))/2 = 0.4; simple stakes effects 0.6 (clear) and 0.6 (fog); interaction (2.4 − 1.8) − (2.0 − 1.4) = 0.0. (b) Stakes SE 1.0·√(1/30) = 0.18, CI [0.24, 0.96]; interaction SE 1.0·√(4/30) = 0.37, CI [−0.72, 0.72]. (c) The intensity half passes. The arousal half fails: the 90% CI's upper limit, 0.55, lies outside +0.5, so arousal is not treated as equated, even though the estimate (0.30) is small. (d) Uncertainty-only: separated from TFL, given that stakes do not change uncertainty (stakes effect present at both views). Arousal-only: not separated; arousal may have risen by up to 0.55 points, so part or all of the stakes effect may be arousal. Habit-based: not addressed. *OG-F2 shows a stakes effect of 0.6 probes at both levels of ambiguity, which counts against the uncertainty-only account; because arousal was not shown to be equated, it does not separate TFL from the arousal-only account.*

Accept a student who argues that a 0.30-point arousal difference is too small to produce a 0.6-probe effect only if the student says this needs a stated link between arousal and persistence that the study does not supply; the tolerance was fixed in advance precisely so that this argument is not made after the data.

## Discussion (25 minutes)

**Prompt 1.** A reviewer writes of OG-F: *A stakes main effect of 1.0 shows that affect governs persistence (Core 1.0).* What has to be true for that sentence to be licensed, and how much of it has OG-F shown?
*Expected reasoning:* Four things. The stakes must have moved affective intensity (shown: 2.2 points). They must not have moved arousal beyond the tolerance (shown, under the convention). They must not have changed uncertainty about the row (assumed, not measured). And the habit route through rehearsal must be closed (not addressed). Even then, 'governs persistence' is a general claim; OG-F licenses a bounded sentence about this task, these stakes and these two views, separating TFL from two of the three rivals.
*Common wrong answer:* 'It is an experiment, so the effect is causal and the sentence is fine.'
*Response:* Agree that stakes caused the difference, then point to the two check rows and the habit row of the prediction table. Ask: *caused by stakes through which construct?* Have the student rewrite the reviewer's sentence with the two conditions and the open rival in it.

**Prompt 2.** The interaction is 0.6, larger in fog. A co-author wants to report it as further support: *TFL says ambiguity matters.* Should the team report it that way?
*Expected reasoning:* No. Core 4.1's first bullet predicts the stakes effect at each held-constant level of ambiguity; no Core sentence says the effect should be larger under ambiguity. The second bullet concerns bias in interpretation, not the size of the persistence effect. The interaction's 95% CI, [−0.14, 1.34], includes 0, because its standard error is twice a main effect's. Calling it support claims a prediction the Core does not make, from an estimate the data do not establish.
*Common wrong answer:* 'Yes; the stakes effect is bigger in fog, and Core 4.1 talks about ambiguity.'
*Response:* Ask the student to read aloud the Core sentence that predicts a bigger effect in fog. When none is found, ask what result for the interaction would have counted against TFL. If the answer is 'none', the interaction was never a test.

**Prompt 3.** Arousal is 'equated' because the 90% CI, [−0.10, 0.45], sits inside ±0.5. Has OG-F shown that stakes did not change arousal at all?
*Expected reasoning:* No. It has shown that any arousal difference is probably smaller than the tolerance; the interval includes differences up to 0.45 points. The tolerance is a study convention that says how large an arousal difference the study treats as negligible, fixed before the data. The verdict against arousal-only is therefore conditional on that tolerance and on the arousal rating measuring arousal well (Session 11 shows what an unreliable measure leaves behind).
*Common wrong answer:* 'Inside the bounds means the difference is zero.'
*Response:* Ask what the upper end of the interval says. Then ask who chose ±0.5, and when. The answer — the study, beforehand — is why the verdict is honest and also why it is conditional.

## Wrap-Up (5 minutes)

**Exit ticket**
1. Cells a = 2.0, b = 2.4, c = 2.6, d = 2.7. Compute the interaction contrast.
2. Name the two halves of a manipulation check for a stakes manipulation in a TFL study.
3. An arousal check gives a 90% CI of [0.20, 0.70] for the high-minus-low difference. Is arousal treated as equated? What does that do to the arousal-only verdict?

**Answers**
1. (2.7 − 2.6) − (2.4 − 2.0) = 0.1 − 0.4 = −0.3.
2. The stakes moved affective intensity (the target), and they did not move arousal (or uncertainty) beyond the stated tolerance.
3. No: 0.70 lies outside +0.5. The manipulation is treated as confounded with arousal, so the stakes effect cannot separate TFL from the arousal-only account.

Closing sentence: *A crossed design separated TFL from two rivals today; it said nothing about habit, because every cell had the same practice. Next session puts every participant in both stakes conditions and asks what repetition, order and carryover do.*

## Support and extension

**Support.** For students who lose track of which cell is which, insist on the a–d labels written into the grid corners, and the weights written under each cell before any arithmetic. For students who treat 'inside the tolerance' as 'zero', have them mark the tolerance and the CI on one number line, then shade the arousal differences the CI still allows.

**Extension.** Add a third factor: arousal itself manipulated by a short burst of loud orchard machinery before half the trials. Write each account's predicted pattern for the 2×2×2, say which three-way pattern would favour TFL over the arousal-only account without relying on a manipulation check, and compute how much larger the standard error of the three-way interaction contrast (weights ±1 on all eight cells, Σw² = 8) is than a main effect's (weights ±¼, Σw² = 0.5) at the same cell n. *Answer:* √(8/0.5) = 4 times larger.

## Homework notes

**Homework 8 (Postal Sorter Task, dataset PS-8; 10 points).** Recap: between participants, N = 140, 35 per cell, within-cell SD 1.1; persistence-run means low/sharp 2.2, high/sharp 2.9, low/blurred 2.6, high/blurred 3.0; intensity check low 3.0, high 4.6 (difference 1.6, 95% CI [1.1, 2.1]); arousal check low 3.4, high 3.6 (difference 0.2, 90% CI [−0.05, 0.45]).

- **Task 1 (2 points):** TFL: stakes effect positive at both label conditions; nothing fixed about the interaction or the label effect (1). Uncertainty-only: no stakes effect at either label condition, given that tokens do not change uncertainty; a positive label (blur) effect (1).
- **Task 2 (3 points):** stakes main effect ((2.9 + 3.0) − (2.2 + 2.6))/2 = 0.55; label main effect ((2.6 + 3.0) − (2.2 + 2.9))/2 = 0.25; simple stakes effects 0.7 (sharp) and 0.4 (blurred) (1). Interaction (3.0 − 2.6) − (2.9 − 2.2) = 0.4 − 0.7 = −0.3 (1). Interaction SE 1.1·√(4/35) = 0.37; 95% CI [−1.03, 0.43] (1). Accept 0.55 reported as 0.6 with working shown; error carried forward.
- **Task 3 (2 points):** intensity moved (1.6, CI above 0) (1); arousal CI [−0.05, 0.45] lies inside ±0.5, so arousal is treated as equated (1).
- **Task 4 (3 points):** separates TFL from uncertainty-only (stakes effect at fixed label clarity, assuming tokens do not change uncertainty) (1); separates TFL from arousal-only, conditional on the tolerance and the arousal rating (1); habit not addressed, and the negative interaction is neither a TFL prediction nor established (CI includes 0), so it counts neither for nor against (1).
