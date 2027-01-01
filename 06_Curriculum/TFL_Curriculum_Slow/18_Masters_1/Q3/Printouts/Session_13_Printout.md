# Session 13 Printout — Writing the Decision Rules
**Master's Year 1** · Validity, Identification and Replication · **Quarter 3** · **100 minutes**

Name: ______  Date: ______

## Reading check and opening problem

**Preparation question.** Write a result that would count against the first Core 4.1 bullet.

______________________________________________________________

Core 4.1, first bullet: "When affective support attached to an active simulation increases while ambiguity is held constant, the model is expected to maintain that simulation across more successive windows and for longer durations."

Core 6.1: "TFL is therefore best understood as a constrained, falsifiable component within a broader cognitive framework."

**Opening problem.** The WV-1 draft (below) decides H1 with one line: 'If p < .05 for the stakes effect, H1 is supported; otherwise H1 is not supported.' List two kinds of result this line handles badly.

1. ______________________________________________
2. ______________________________________________

## Key idea

- **Preregistration** — a time-stamped plan filed before data exist stating hypotheses, primary outcome, decision rules, sample size, exclusions, analysis and stopping rule.
- **Decision rule** — the prespecified mapping from results to verdicts: favours TFL / favours a named rival / inconclusive.
- **Smallest effect size of interest (SESOI)** — the smallest effect a study declares in advance would matter for its claim; a study choice, because the manuscripts give no magnitudes.

Convention 16: *The SESOI is this study's choice; the manuscripts give no magnitudes (tension 2).*

Convention 13 (developed in Session 17): *Equivalent if the 90% CI lies wholly inside ±bound; different if the 95% CI excludes 0; otherwise inconclusive. Bounds come from the prespecified SESOI.*

**The course's decision-rule template** (directional prediction, SESOI *s*; apply in this order):

| Order | Region | Condition | Meaning |
|---|---|---|---|
| 1 | Negligible | 90% CI wholly inside ±*s* | the predicted effect is smaller than anything that matters; favours the account(s) predicting no effect, if each one's own positive prediction holds; if the 95% CI also excludes 0, report "different but negligible" (still this region) |
| 2 | Present | otherwise, 95% CI wholly on the predicted side of 0 | favours the predicting account, if the declared checks pass |
| 3 | Reversed | otherwise, 95% CI wholly on the other side of 0 | counts against the predicting account; favours no named rival unless one predicted a reversal |
| 4 | Inconclusive | anything else | no verdict |

## Weather Vane Task card (study conventions; invented)

- A weather vane on screen flickers between bearings for 5 seconds; the participant then types a sealed prediction of the direction it will settle on: N, E, S or W. *The 5-second window is a study convention; Core 4.6 requires fixed temporal windows but neither edition gives a length.*
- Ambiguity: slow flicker (clear) or fast flicker (ambiguous).
- Stakes: a correct prediction earns 1 or 10 points. The program sets the stake from a schedule fixed before the session; participants never choose it.
- After each trial, a seed-packet sorting task with six probes ('What is on your mind?'). *Probes every 15 seconds — a study convention.* Two coders, blind to stakes and to the sealed prediction, code each probe M (names the predicted direction), P (names the vane but no direction, or a different direction) or N (anything else).
- *Strict: only a probe naming the same predicted outcome counts as a match. Lenient: a probe naming the same event with a different or unspecified outcome also counts. Both are study conventions.* Weather Vane studies use the strict rule. **Persistence run** = consecutive matched probes from the first (0–6).
- **Bias** = the share of later fast-flicker displays read toward the sealed prediction.
- After each block: rated intensity of the prediction (1–7; the target of the stakes manipulation) and rated arousal (1–7; must not move). *Arousal is treated as equated if the 90% CI for the high-minus-low difference lies inside ±0.5 scale points (study convention).*

## Plan WV-1 — draft preregistration (Dr Priya Saltmarsh, Corrie Vale Lab; invented; not yet filed)

1. **Question.** Does higher affective support lengthen persistence at fixed ambiguity (Core 4.1, "Persistence")?
2. **Design.** Within person: stakes (1 or 10 points) × flicker (slow or fast); 10 trials per cell, 40 per participant. Eight vane sequences, each shown five times, balanced across the four cells by the program's schedule.
3. **Hypotheses.** H1: higher stakes lengthen persistence at each flicker level. H2: longer persistence goes with more bias on later fast-flicker displays (Core 4.1, "Bias under ambiguity").
4. **Outcomes.** (A) persistence run, strict rule; (B) matched-probe count (all M probes, 0–6); (C) bias on later fast-flicker displays; (D) time to make the next prediction.
5. **Checks.** Rated intensity and rated arousal after each block, as on the card.
6. **Sample size.** To be justified.
7. **Exclusions.** Participants with more than 10% uncodable probes are excluded before unblinding.
8. **Analysis.** Paired comparisons of participant means; 95% and 90% CIs for every effect.
9. **Decision.** 'If p < .05 for the stakes effect, H1 is supported; otherwise H1 is not supported.'
10. **Stopping.** Fixed sample; no interim looks.

## Worked example

**Step 1 — primary outcome:** (A), because the first bullet predicts maintenance "across more successive windows"; (B) declared secondary; (C) is H2's outcome; (D) exploratory.

**Step 2 — SESOI:** the stakes effect is the mean of participants' high-minus-low differences in mean persistence run, divided by the SD of those differences. Practice runs drift by up to about 0.25 probes per trial for reasons unrelated to stakes; the SD of differences was about 1.0 probe. SESOI = .30 (about 0.3 probes per trial). *The SESOI is this study's choice; the manuscripts give no magnitudes (tension 2).*

**Step 3 — regions for H1:** negligible (90% CI inside ±.30) → TFL's prediction fails at the declared size; present → favours TFL if the checks pass; reversed → counts against the first bullet; otherwise inconclusive.

**Step 4 — five hypothetical results** (standard error .10 each):

| Result | Estimate | 95% CI | 90% CI | Region | Verdict |
|---|---|---|---|---|---|
| R1 | .42 | [.224, .616] | [.255, .585] | present | favours TFL, checks passing |
| R2 | .04 | [−.156, .236] | [−.124, .205] | negligible | TFL fails; go to the rival checks |
| R3 | .14 | [−.056, .336] | [−.024, .304] | inconclusive | no verdict |
| R4 | −.27 | [−.466, −.074] | [−.434, −.106] | reversed | counts against the first bullet |
| R5 | .21 | [.014, .406] | [.045, .374] | present; arousal check fails (difference 0.6, 90% CI [0.3, 0.9]) | TFL and arousal-only not separated |

**Non-example.** The draft line gives R1 "supported", R2 "not supported", R3 "not supported", R4 "not supported", R5 "supported". Same results, different rule. What has gone wrong in each of R2/R3, R4 and R5? ______________________________________________

## Practice — complete WV-1's rival regions

WV-1 also records:
- **Intensity check:** rated intensity higher at 10 points than at 1 point, 95% CI of the difference wholly above 0 (WV-1's own criterion). If it fails, H1 is not tested.
- **Flicker effect** on persistence (fast minus slow): present if its 95% CI lies wholly above 0.
- **Repetition trend** (change per showing of the same sequence, 1st to 5th): rising if its 95% CI lies wholly above 0; flat otherwise.
- **Arousal check:** Convention 8, as on the card.

Reminder (Session 8): uncertainty-only predicts no stakes effect at fixed ambiguity and longer persistence under fast flicker; arousal-only predicts a stakes effect only if stakes raise arousal; habit-based predicts no stakes effect and persistence that rises with repetition (possibly also a flicker effect).

Starter: "A negligible stakes effect favours ___ only if ___, because that account also predicts ___."

| Stakes effect | Arousal check | Flicker effect | Repetition trend | Verdict |
|---|---|---|---|---|
| present | equated | any | any | |
| present | not equated | any | any | |
| negligible | any | present | flat | |
| negligible | any | not present | rising | |
| negligible | any | present | rising | |
| negligible | any | not present | flat | |
| reversed | any | any | any | |
| inconclusive | any | any | any | |

Completeness check: how many combinations of the five recorded outcomes are there, and does each land in exactly one row? ______

Is there any row in which arousal-only beats TFL? What should the preregistration say about that? ______________________________________________

**Four-question card.** Is every region written in numbers? Does each rival the design can favour have its own region, with that rival's own prediction in it? Is there a reversal region? Would two analysts put the same result in the same region?

## On your own — Plan WV-1b (Corrie Vale Lab; invented)

All trials use fast flicker. Within each participant, stakes (1 or 10 points, program-set) are crossed with sequence type: **repeated** (four familiar sequences, each shown six times) or **novel** (a new sequence every trial). H1b: higher stakes lengthen persistence runs on novel-sequence trials. Practice runs: SD of participants' high-minus-low differences about 0.9 probes; practice drift on novel sequences about 0.15 probes per trial.

Write the full decision rule for H1b:

| Part | Your rule |
|---|---|
| SESOI (scale, value, reason) | |
| Negligible region and which account it favours, under what extra condition | |
| Present region and the checks it needs | |
| Reversed region | |
| Inconclusive region | |
| What this design cannot decide | |

## Exit ticket

1. Name two elements the WV-1 draft lacked that left some results without a defensible verdict.
2. SESOI .30. A result has 95% CI [−.10, .26] and 90% CI [−.07, .23]. Which region?
3. Why can WV-1 not take its SESOI from Core 4.1?
