# Session 3 — Reliability, Length and Attenuation
**Master's Year 1** · Validity, Identification and Replication · **Quarter 1** · **100 minutes**

| | |
|---|---|
| **Question** | How many trials does a persistence score need, and how much can an unreliable score hide or exaggerate? |
| **By the end** | Students use the Spearman–Brown formula in both directions (predicted reliability for a lengthened or shortened score; length needed for a target reliability, rounded up); compute the ceiling that two reliabilities place on an observed correlation and the corrected correlation; plan a main study's length from a pilot; and write the sentence that bounds what a corrected value may be used for. |
| **Source** | Core 5.3 Generalizability and Individual Differences; Core 2.5 Core Integration and Persistence Structure (parameters named, no values given) |
| **Before** | [Session 2 — Reading the Multitrait–Multimethod Matrix](Session_02_Reading_The_Multitrait_Multimethod_Matrix.md) |
| **After** | [Session 4 — The Choices the Core Leaves Open](Session_04_The_Choices_The_Core_Leaves_Open.md) |
| **Student material** | [Printout](Printouts/Session_03_Printout.md) · [Homework](Homework/Session_03_Homework.md) |
| **Materials** | Printout (Pilot LC-P summary; formula card with Convention 5; worked example; the length-planning step table; the LC-P2 planning questions; exit ticket); a calculator per student; clean copies of both editions |
| **Timing** | Reading Check 10 · Short Lecture 20 · Problem Lab 40 · Discussion 25 · Wrap-Up 5 = 100 minutes |

## The idea

Session 1 named four links; Session 2 tested extrapolation with a correlation table. Today is the generalisation link: does a score from these few trials stand for the score on all the trials the study could have used? The evidence for that link is **reliability (rₓₓ)** — *the proportion of score variance that is not measurement error; read here from supplied coefficients*. A persistence score with reliability .48 is about half error.

Reliability matters to TFL for a reason the Core states itself. Core 5.3: "Between-person variation may be understood as differences in how readily simulations persist, how quickly they fade, and how strongly contradiction redirects them. Such differences remain meaningful only if the same underlying content and affective tendencies can still be followed with reasonable consistency." The Core names no coefficient and no threshold. Reading "followed with reasonable consistency" as a demand for reliable scores is this course's reading, not a Core claim, and any target value is a study choice. In the words of Convention 1: *This value is a study convention, not a manuscript value: neither edition gives thresholds.* Core 2.5 is in the same position on its own parameters — it names "A persistence threshold" and "Relative integration weights" but gives no values — so a study must set its own numbers and say so.

Three tools, used in today's exact forms:

- **Spearman–Brown formula** — *predicted reliability when a measure is lengthened k times: r′ = k·r / (1 + (k − 1)·r); solved for length: k = r′(1 − r) / (r(1 − r′))*. k below 1 shortens.
- **Attenuation** — *the shrinking of an observed correlation by measurement error; ceiling on observed r = √(rₓₓ·r_yy)*.
- **Corrected correlation** — *r_xy / √(rₓₓ·r_yy): an estimate of the correlation between error-free scores; it adds no data*.

**Convention 5 (reliability and attenuation):** Spearman–Brown r′ = k·r/(1 + (k − 1)·r); k = r′(1 − r)/(r(1 − r′)); round the number of trials or probes **up** to a whole number. Ceiling √(rₓₓ·r_yy); corrected r = r/√(rₓₓ·r_yy), "an estimate that adds no data". Rounding (Convention 15): correlations and reliabilities to two decimals; keys accept ±0.01 with correct working.

Spearman–Brown assumes the added trials are *parallel* — the same kind of trial, measuring the same thing with the same error. In a task like the Lantern Corridor, more of the same corridor can also mean more practice, so lengthening can change what is measured as well as how reliably.

**The misunderstanding this session prevents:** *"Correcting for attenuation gives a better result."* The corrected number looks like a finding. It is a calculation on the observed correlation and two reliability estimates; it contains no new observation, and it moves whenever the reliability estimates move. A second misunderstanding returns from Session 2 in a new form: *high reliability shows the score captures E(t)*. Reliability is evidence for generalisation only.

## Reading Check (10 minutes)

**Assigned reading:** Core 5.3 Generalizability and Individual Differences (the whole section, two sentences).

- **Why assigned:** it makes consistency a precondition: between-person differences "remain meaningful only if" content and affective tendencies can be followed consistently. A study that wants between-person claims must show its scores are consistent enough to carry them.
- **What to notice:** the conditional "remain meaningful only if"; the phrase "with reasonable consistency"; and that no number appears anywhere in the section.
- **Preparation question:** What must be followed "with reasonable consistency"?
- **Effort:** 15 minutes before class.

**In class.** Three minutes on the preparation question. *Answer:* "the same underlying content and affective tendencies" — both the content (what persists) and the affective tendencies (what governs persistence), so both the persistence score and the intensity measure need consistency. A student who answers ‘the simulations’ has dropped the affective half; send them back to the sentence.

Then seven minutes. Ask: "Which link of Session 1's validity argument does reliability support?" (*generalisation*). "A six-trial persistence score has reliability .48. What share of its variance is error?" (*.52*). Introduce the case. **Pilot LC-P** (Dr Tamsin Okoro, Tarnwick Cognition Lab; invented): N = 30; 6 Lantern Corridor trials each. The persistence score (matched probes per trial, averaged) has reliability .48. The E-index — the content-locked pupil index of Session 2 — has reliability .70. Across participants, the observed correlation between the E-index and persistence is r = .22.

## Short Lecture (20 minutes)

**Script (about 8 minutes).** Every observed correlation is a correlation between scores that contain error, and random error correlates with nothing. So error can only pull an observed correlation toward zero. The most it can shrink to is set by the two reliabilities: even if the error-free scores correlated perfectly, the observed correlation could not exceed the square root of their product. That is the ceiling. Dividing the observed correlation by the ceiling gives the corrected correlation — what the error-free scores would correlate if the reliability estimates are right. Notice the word *estimates*: the correction adds no data. It is the observed number seen through an assumption. And when a score is too unreliable, you have two choices before data exist: lengthen it, or accept the ceiling. Spearman–Brown tells you what lengthening buys, in either direction.

### Worked example

**Pilot LC-P**, three questions.

1. *If the persistence score were based on 18 trials instead of 6, what reliability would we predict?* k = 18/6 = 3. r′ = 3 × .48 / (1 + 2 × .48) = 1.44 / 1.96 = **.73**.
2. *What ceiling do the pilot's reliabilities place on the observed correlation?* √(.70 × .48) = √.336 = **.58**. The observed .22 is well below it; error alone does not explain how small it is.
3. *What is the corrected correlation?* .22 / .58 = **.38** — an estimate that adds no data.

**Stated answer.** Tripling the trials would raise persistence reliability from .48 to about .73. With the pilot's reliabilities, no observed correlation could exceed .58. The corrected value, .38, estimates the correlation between error-free E-index and persistence scores *if* the reliabilities of .70 and .48 are right; the observed finding remains r = .22 in 30 participants.

### Non-example

The Tarnwick draft abstract reads: *After correction for attenuation, intensity and persistence correlate .38 — a moderate relationship supporting Core 4.1.* The numbers are the worked example's; only the reporting differs, and it is wrong three ways. The .38 is presented as an observed finding, but it adds no data: the only observation is .22 in 30 people. It inherits the uncertainty of two reliability estimates from the same 30 people. And "supporting Core 4.1" claims an explanation link that neither number reaches (Session 1): a correlation between a pupil index and persistence does not show that affect governs persistence rather than arousal, uncertainty or habit.

## Problem Lab (40 minutes)

### Guided practice

(20 minutes, pairs.) **How long must the persistence score be to reach .80?** The .80 target is a study convention, not a manuscript value: neither edition gives thresholds. Pairs work through the step table on the printout:

| Step | LC-P |
|---|---|
| Current reliability r | .48 |
| Target r′ | .80 |
| Numerator r′(1 − r) | .80 × .52 = .416 |
| Denominator r(1 − r′) | .48 × .20 = .096 |
| k = numerator ÷ denominator | 4.33 (exactly 4.333…) |
| Trials = k × current trials | 4.333… × 6 = 26.0 |
| Round up to a whole number | **26 trials** |

Check by forward substitution: k = 26/6 = 4.333…; r′ = 4.333 × .48 / (1 + 3.333 × .48) = 2.08 / 2.60 = .80. A pair that rounds k up to 4.34 first gets 26.04 and then 27 trials; show why rounding belongs at the last step only.

Then each pair writes two sentences on the printout. (a) What the pilot may report about the correlation. *Expected:* "In 30 participants the E-index and the six-trial persistence score correlated r = .22; with reliabilities of .70 and .48 the observed correlation could not exceed .58, and the corrected estimate of .38 depends on those reliability estimates." (b) What lengthening assumes. *Expected:* the 20 added trials must be parallel to the first six; if repeated corridors produce practised predictions, later trials may measure habit, and the reliability gained would be reliability of a different score.

Prompt pairs who write "the real correlation is .38": "Real according to what new observation?"

### Independent application

(20 minutes, alone.) **LC-P2 — planning the main study** (Tarnwick; invented). The team will run the main study at 26 trials. The E-index is recorded on the same trials as persistence. Answer on the printout:

- (a) Predict the E-index's reliability at 26 trials.
- (b) What will the ceiling on the observed correlation be, if persistence reaches .80?
- (c) If the error-free correlation really were .38, what observed correlation should the main study expect?
- (d) A colleague proposes halving the persistence score to 3 trials to save time. Predict its reliability.
- (e) Which measure sets the trial count? (How many trials would the E-index alone need to reach .85?)
- (f) Name one reason the answer to (c) could prove too optimistic.

**Expected answers.**

- (a) k = 26/6 = 4.333…; r′ = 4.333 × .70 / (1 + 3.333 × .70) = 3.033 / 3.333 = **.91**.
- (b) √(.80 × .91) = √.728 = **.85**.
- (c) .38 × .85 = **.32** (using the unrounded corrected value .3795 gives the same .32).
- (d) k = .5: r′ = .5 × .48 / (1 − .5 × .48) = .24 / .76 = **.32** — halving a weak score makes it weaker still.
- (e) Persistence: it needs 26 trials for .80, while the E-index needs k = .85 × .30 / (.70 × .15) = .255 / .105 = 2.43, so 2.43 × 6 = 14.57 → **15 trials** for .85.
- (f) The .38 is itself an estimate from 30 people resting on two estimated reliabilities; the true error-free correlation could be smaller (Quarter 3 returns to planning on pilot values). Accept also: added trials may not be parallel (practice), so .80 and .91 may not be reached.

## Discussion (25 minutes)

**Prompt 1.** A reader of the Tarnwick draft says: so the true relation is .38 — the pilot just measured it badly. What does .38 rest on, and what would make it wrong?

*Expected reasoning:* .38 = .22 / .58. It rests on the observed .22 (30 people, so a wide margin of error) and on two reliability estimates from the same 30 people, and it assumes the errors are random and unrelated to each other. If the reliabilities were underestimated, the correction overshoots. It adds no observation: the only evidence is the .22. The study may write "estimated at .38 if the reliabilities are right", never ‘the relation is .38’.

*Common wrong answer:* Correction removes the error, so .38 is the better number to report.

*Response:* Ask which new observation the correction added. Then have the class recompute with a persistence reliability of .60 instead of .48: ceiling √(.70 × .60) = √.42 = .65, corrected .22 / .65 = .34. The "finding" moved because an assumption moved.

**Prompt 2.** Tripling the corridor trials predicts a reliability of .73. What does Spearman–Brown assume about the added trials, and which Core 4.5 rival could that assumption hide?

*Expected reasoning:* It assumes parallel trials: the same kind of trial measuring the same thing with the same error. Twelve more runs of the same corridor can turn a fresh prediction into a practised one, so later trials may increasingly measure "a system that is only repeating a habituated response" (Exploratory 3.7) — the habit-based account. Lengthening can raise reliability for a construct that has quietly shifted. Remedies: new layouts for added trials; check whether later blocks behave like the first block.

*Common wrong answer:* More trials always make a better measure.

*Response:* Better at what? If trial 17 measures a habit, the reliability you gained belongs to the wrong construct. What would you look for in the data to see whether late trials behave like early ones?

**Prompt 3.** Core 5.3 says between-person differences "remain meaningful only if the same underlying content and affective tendencies can still be followed with reasonable consistency." Does a persistence reliability of .48 meet that condition?

*Expected reasoning:* The Core gives no number, so no coefficient can ‘meet’ or ‘fail’ the section as such; the .80 target is a study convention. But on any reasonable reading, a score that is about half error cannot rank people on how readily simulations persist, so a between-person claim built on it would not meet the condition. The student should say what the section demands (consistent following of content and affective tendencies), what the course's reading adds (a reliability target the study must choose and state), and keep the two apart.

*Common wrong answer:* Core 5.3 requires a reliability of at least .80.

*Response:* Ask the student to find the number in Core 5.3. There is none. The .80 falls under Convention 1: *a study convention, not a manuscript value: neither edition gives thresholds.* The point is to defend a target, not to cite one the Core never gave.

## Wrap-Up (5 minutes)

**Exit ticket**

1. A score with reliability .60 is doubled in length. Predicted reliability?
2. Observed r = .30; reliabilities .64 and .81. Ceiling and corrected r?
3. Complete the sentence: "A corrected correlation is …"

**Answers**

1. 2 × .60 / (1 + .60) = 1.20 / 1.60 = .75.
2. Ceiling √(.64 × .81) = √.5184 = .72; corrected .30 / .72 = .42.
3. … an estimate of the correlation between error-free scores; it adds no data, and it depends on the reliability estimates being right.

The quiz follows this session in its own short period. Session 4 turns from the reliability of a score to the choices that define it — window, match rule and threshold — and asks whether a conclusion survives every reasonable setting.

## Support and extension

**Support.** For students who mix up the two directions of Spearman–Brown: the forward formula answers "what if I change the length?"; the solved formula answers "what length do I need?". Have them write the question above each calculation before choosing a formula, and always check a solved k by substituting it back. For students who divide by the product instead of its square root: compute the ceiling as a separate, labelled line before correcting.

**Extension.** Show algebraically that the corrected correlation can exceed 1 when reliability estimates are too low (try r = .50 with reliabilities .40 and .45), and explain what such a result says about the reliability estimates rather than about the constructs. Then say what an analyst should report instead.

## Homework notes

**Homework 3 — Bell Rope Task, dataset BR-3 (10 points).** Pilot of 28 participants; persistence score over 8 trials, reliability .52; intensity index (content-locked grip force) reliability .66; observed r = .19.

- **Task 1 (2 points).** k = 20/8 = 2.5; r′ = 2.5 × .52 / (1 + 1.5 × .52) = 1.30 / 1.78 = **.73** (setup 1; value 1).
- **Task 2 (2 points).** k = .85 × .48 / (.52 × .15) = .408 / .078 = 5.23 (1); 5.23 × 8 = 41.85, rounded **up** to **42 trials** (1). Error carried forward: a wrong k correctly turned into trials and rounded up earns the second point.
- **Task 3 (4 points).** Ceiling √(.66 × .52) = √.3432 = **.59** (1); corrected .19 / .59 = **.32** (1); a bounding sentence: the observed correlation is .19 in 28 people, and .32 is an estimate of the error-free correlation that adds no data and depends on both reliability estimates (1). The between-person claim (1): Core 5.3 says such differences "remain meaningful only if the same underlying content and affective tendencies can still be followed with reasonable consistency"; a score that is about half error (.52) ranks people poorly, so the claim is not yet supportable — lengthening to 42 trials is the route. The Core gives no reliability threshold; the .85 target is the team's convention, and the student should not present it as Core's.
- **Task 4 (2 points).** Errors in the draft sentence "After correction the bonus effect is a moderate .32, so the bonus manipulation clearly raises intensity": (1) the corrected .32 is presented as a finding although it adds no data (1); (2) it is a correlation between the intensity index and persistence across people, not an effect of the bonus manipulation, and it says nothing about whether the bonus raises intensity — that needs a comparison of the index between bonus and ordinary trials (1). Accept as the second error: ‘clearly’ overstates an estimate from 28 people.
