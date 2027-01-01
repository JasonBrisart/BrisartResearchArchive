# Session 20 — Did It Replicate?
**Master's Year 1** · Validity, Identification and Replication · **Quarter 4** · **100 minutes**

| | |
|---|---|
| **Question** | Did LC-R replicate LC-O — and why do the criteria disagree? |
| **By the end** | Students apply three replication criteria to an original–replication pair with exact numbers, compute inverse-variance weights, a fixed-effect pooled estimate with its standard error and 95% CI, and a replication prediction interval; explain which question each criterion answers and why they can disagree; and write a verdict that names its criterion and reports the estimates. |
| **Source** | Core 4.6 Scope of Empirical Specification (second paragraph: a public rendering is "one illustrative expression of the framework"); Core 4.1 Affective Salience and Persistent Thought (the persistence prediction LC-O tested) |
| **Before** | [Session 19 — What Counts as a Replication?](Session_19_What_Counts_As_A_Replication.md) |
| **After** | [Session 21 — Heterogeneity Across Sites](Session_21_Heterogeneity_Across_Sites.md) |
| **Student material** | [Printout](Printouts/Session_20_Printout.md) · [Homework](Homework/Session_20_Homework.md) |
| **Materials** | Printout (LC-O and LC-R summaries, Convention 14, Convention 15, the three criteria, criteria table, pooling table, verdict frame, LC-R2 summary, exit ticket); calculators; clean copies of the Core Edition |
| **Timing** | Reading Check 10 · Short Lecture 20 · Problem Lab 40 · Discussion 25 · Wrap-Up 5 = 100 minutes |

## The idea

Session 19 settled what a replication repeats. Today the results arrive, and the question 'did it replicate?' turns out to have no single answer. It has three common answers, each the answer to a different question, plus a way of combining the two studies. A **replication criterion** is *the rule used to call a replication a success (significance in both; estimate inside the original's CI; estimate inside the prediction interval).* In this course the three criteria are defined exactly:

1. **Significance in both.** Each study's 95% CI (d ± 1.96·SE) excludes 0, in the same direction. It asks: *did each study, alone, detect an effect?* That depends on each study's precision as much as on the effect.
2. **Inside the original's CI.** The replication's point estimate lies inside the original's 95% CI. It asks: *is the new estimate where the original says the effect lies?* It ignores the replication's own sampling error, and it trusts the original's interval, which may be wide or inflated.
3. **Inside the prediction interval.** The replication's estimate lies inside the **prediction interval (replication)**, *d_orig ± 1.96·√(SE_orig² + SE_rep²): where a replication estimate should fall if both studies estimate the same effect.* It asks: *are the two estimates compatible with one common effect?* It uses both studies' sampling error.

If both studies estimate one effect, the best single estimate weights each by its precision. An **inverse-variance weight** is *w = 1/SE²*; the **pooled estimate (fixed effect)** is *Σw·d / Σw, with SE = √(1/Σw)*.

**Convention 14 (pooling and heterogeneity):** w = 1/SE²; pooled = Σw·d/Σw; SE = √(1/Σw); 95% CI = ±1.96·SE; prediction interval for a replication = d_orig ± 1.96·√(SE_orig² + SE_rep²); Q = Σw(d − pooled)², df = k − 1; I² = (Q − df)/Q, 0 if negative. Fixed-effect only.

**Convention 15 (rounding):** Correlations, d, reliabilities, SEs and CIs to two decimals (three where the comparison needs it); percentages to one decimal; I² to whole percent.

Where the manuscript comes in. Core 4.6's second paragraph says: "Any public rendering of the loop should therefore be read only as one illustrative expression of the framework rather than as the framework itself." A replication repeats a rendering (here the Lantern Corridor Task with its stakes, window, probe and coding conventions). Whatever the verdict, it is a verdict about that rendering's result. It reaches TFL only as far as the rendering's validity argument (Session 1) and its identification against the rivals (Quarter 2) reach. This cuts both ways: a failed replication does not refute the framework by itself, and it is not irrelevant either.

The misunderstanding this session exists to prevent (predicted misconception 7): **'The replication failed because it was not significant.'** Significance in both is the folk criterion. It treats a replication that could not exclude zero as evidence of zero, and it calls two significant studies a success even when their estimates disagree.

## Reading Check (10 minutes)

**Assigned reading:** Core 4.6 Scope of Empirical Specification, second paragraph ("Any public rendering ... structural logic of TFL").

- **Why assigned:** before judging whether a replication succeeded, students need to know what a replication can succeed or fail *at*. This paragraph separates the framework from any rendering of it.
- **What to notice:** "only as one illustrative expression"; the paragraph's place, straight after "leaving specific empirical renderings open"; and "The present manuscript remains confined to the structural logic of TFL."
- **Preparation question:** *Is a public rendering the framework? What follows for replications?*
- **Effort:** 15 minutes before class.

**In class (10 minutes).** Four minutes on the preparation question. *Answer:* no; a rendering is "one illustrative expression of the framework rather than as the framework itself" (Core 4.6). So a replication tests whether a rendering's result recurs; its bearing on TFL runs through that rendering's validity and identification. Two wrong answers usually appear. 'A failed replication refutes TFL' ignores that a rendering adds study conventions the framework does not contain. 'A failed replication says nothing about TFL, because renderings are only illustrations' turns the paragraph into a shield. Response to both: 'If the Lantern Corridor rendering has a strong validity argument and separates the rivals, what does its failure to recur say about Core 4.1's persistence prediction? And if it has neither, what did its success ever say?'

Six minutes: students read the LC-O and LC-R summaries on the printout and say, using Session 19's rule, what kind of replication LC-R is (direct: same rendering and conventions, new participants at new sites).

**LC-O** (original; invented; Five Harbours Replication Network, coordinated by Dr Jonah Westerley). A between-person version of the Lantern Corridor Task: a courier walks a corridor with red, green and blue doors; the lanterns dim at the 4-second mark; the participant types a sealed prediction of the exit door. *The 4-second window is a study convention; Core 4.6 requires fixed temporal windows but neither edition gives a length.* Stakes 1 or 10 points, 50 participants per group. *Probes every 20 seconds — a study convention* during a filler card sort, coded M / P / N blind, strict rule; persistence run of 2 or more (study convention). **Result:** d = .58, SE .20.

**LC-R** (direct replication; invented). The network ran LC-O's materials, conventions and analysis at three sites combined, 200 participants per group. **Result:** d = .16, SE .10.

## Short Lecture (20 minutes)

**Script (about 7 minutes).** *Three people read the same pair of results. One says 'failed: LC-R is not significant'. One says 'failed: .16 is outside LC-O's interval'. One says 'consistent: .16 is inside the prediction interval'. All three have done their arithmetic correctly. They disagree because they asked different questions. The first asked whether each study alone could detect an effect. The second asked whether the new estimate landed where the old interval said the effect is, forgetting that the new estimate has its own error. The third asked whether two noisy estimates could be estimates of the same thing. You may prefer one question. What you may not do is report the answer to one as if it were the answer to another, or choose the question after you have seen which answer you like.*

### Worked example

The three criteria for LC-O and LC-R, step by step.

| Criterion | Computation | Result |
|---|---|---|
| Significance in both | LC-O: .58 ± 1.96 × .20 = .58 ± .392 → [.188, .972], excludes 0. LC-R: .16 ± 1.96 × .10 = .16 ± .196 → [−.036, .356], includes 0 | **fails** (LC-R alone does not exclude 0) |
| Inside the original's CI | is .16 inside [.188, .972]? .16 < .188 | **fails** |
| Inside the prediction interval | √(.20² + .10²) = √.05 = .2236; 1.96 × .2236 = .438; .58 ± .438 → [.142, 1.018]; is .16 inside? | **consistent** (.16 > .142) |

Why they disagree. The first two criteria treat LC-O's .58 as if it were known. It is not: LC-O's own interval runs from .19 to .97. The prediction interval adds the two studies' uncertainties, so it is wider than either interval, and .16 falls (just) inside it. The difference between the estimates is .42 with a standard error of .2236, about 1.88 standard errors: large, but within what two studies of this precision could produce if they estimated one effect.

Stated answer: by significance in both and by the original's CI, LC-R 'fails'; by the prediction interval, LC-R is compatible with LC-O. None of the three is the finding. The finding is two estimates, .58 (SE .20) and .16 (SE .10), and the question of what single effect, if any, they share. The Problem Lab answers that.

### Non-example

The network's first bulletin read: *'LC-R failed to replicate LC-O (p = .11), so the Lantern Corridor stakes effect is not real.'* (LC-R's z = .16/.10 = 1.6, two-sided p ≈ .11.)

It looks like a careful verdict: it cites a test and a p-value. It is wrong for an exact reason. A replication that does not exclude zero has not shown zero: LC-R's own interval runs up to .356, so effects of a third of a standard deviation remain plausible on LC-R alone. 'Not real' is the claim of an equivalence test, and no bounds were set (Session 17). The same numbers support a different and correct sentence: LC-R does not exclude zero, but its estimate is compatible with LC-O's. The data are identical in the worked example and the non-example; only the criterion and the claim drawn from it differ.

## Problem Lab (40 minutes)

### Guided practice

(20 minutes, pairs.) Pool LC-O and LC-R, then write the verdict. The printout supplies the pooling table and the verdict frame.

| Study | d | SE | w = 1/SE² | w × d |
|---|---|---|---|---|
| LC-O | .58 | .20 | 25 | 14.5 |
| LC-R | .16 | .10 | 100 | 16.0 |
| Sum | | | 125 | 30.5 |

Pooled = 30.5 / 125 = **.244**. SE = √(1/125) = **.089**. 95% CI = .244 ± 1.96 × .0894 = .244 ± .175 → **[.069, .419]**.

Points to draw out while pairs work:
- LC-R gets four times LC-O's weight because its SE is half as large. Pooling is not averaging (the simple average would be .37).
- The pooled estimate is meaningful only if both studies estimate the same effect. The prediction-interval check is what makes that assumption reasonable here; it is not guaranteed by pooling itself.
- The pooled interval excludes 0 while LC-R's does not: two studies together are more precise than either.
- LC-O was small (50 per group). Session 14's pilot inflation applies to small originals too: an estimate from a small study that passed a significance filter tends to overstate the effect. The data are consistent with that reading; they do not prove it.

Verdict frame (printout): *By [criterion], LC-R [result]. LC-R's estimate [value, CI] is [compatible / not compatible] with LC-O's [value] (prediction interval [ , ]). If both estimate one effect, the pooled estimate is [value] (95% CI [ , ]). The network's registered criterion was [ ].*

Model verdict: *By significance in both, LC-R fails: its 95% CI [−.04, .36] includes 0. Its estimate is compatible with LC-O's .58 (prediction interval [.14, 1.02]). If both estimate one effect, the pooled estimate is .24 (95% CI [.07, .42]): positive, and less than half the size LC-O reported. In this rendering the stakes effect on persistence looks real but smaller than first estimated; which label applies depends on the criterion the network registered before LC-R ran.*

### Independent application

(15 minutes, alone; last 5 minutes checking.) **LC-R2** (invented): a fourth network site ran a second direct replication of LC-O with 102 participants per group. **Result:** d = 1.12, SE .14. Apply the three criteria, pool LC-O with LC-R2, and write a verdict.

*Expected answer.*
- Significance in both: LC-R2's CI is 1.12 ± .274 → [.846, 1.394], excludes 0; LC-O's excludes 0. **Passes.**
- Inside the original's CI: 1.12 > .972. **Fails** (too large).
- Prediction interval: √(.04 + .0196) = √.0596 = .2441; 1.96 × .2441 = .478; .58 ± .478 → [.102, 1.058]. 1.12 is above it. **Not compatible.** (Difference .54, SE .2441, about 2.21 standard errors.)
- Pooled: w = 25 and 1/.0196 = 51.02; Σw = 76.02; Σwd = 14.5 + 57.14 = 71.64; pooled = .942; SE = √(1/76.02) = .115; 95% CI [.718, 1.167].
- Verdict: *Significance in both calls LC-R2 a success, but its estimate (1.12) is not compatible with LC-O's (.58): it lies above the prediction interval [.10, 1.06]. A fixed-effect pooled estimate (.94) assumes one common effect, which the prediction interval argues against, so the two estimates should be reported separately and the difference between the sites examined.*

The point to draw out: LC-R 'failed' by the folk criterion and was compatible; LC-R2 'succeeded' by the folk criterion and was not. A student who writes 'LC-R2 replicated LC-O even more strongly' has read significance as agreement. Accept 'the pooled estimate should not be reported' or 'report it with a warning', provided the student says why.

## Discussion (25 minutes)

**Prompt 1.** Rewrite the network bulletin's sentence ('LC-R failed to replicate LC-O (p = .11), so the Lantern Corridor stakes effect is not real') so that every clause is true.
*Expected reasoning:* The rewrite must name its criterion and report the estimates rather than only a p-value. For example: 'LC-R's estimate (d = .16, 95% CI [−.04, .36]) does not exclude zero, but it is compatible with LC-O's (prediction interval [.14, 1.02]); pooled, the two give d = .24 (95% CI [.07, .42]).' 'Not real' is dropped because LC-R did not test negligibility: no equivalence bounds were set before data.
*Common wrong answer:* 'LC-R failed to replicate LC-O at p = .11.' (The p-value is kept and the overclaim removed, but the sentence still reports one criterion as if it were the finding and omits the estimates.)
*Response:* 'True, but what does a reader learn about the size of the effect from your sentence? Add the two numbers a reader would need to judge it for themselves, and the criterion's name.'

**Prompt 2.** The network had not chosen its criterion before LC-R ran. A member now proposes: 'Report whichever criterion LC-R passes, since all three are standard.' What is wrong with that, and what should have happened?
*Expected reasoning:* A criterion chosen after the results is a forking path (College 2) and a decision rule written after the data (Session 13): with three criteria, an analyst can almost always find one that delivers the preferred label. The criterion is part of the replication's preregistration, fixed with the sample size, because the sample size needed depends on it (a prediction-interval criterion with a noisy original is easy to pass; significance in both needs a well-powered replication). Now that the results are in, the honest course is to report all three with the estimates and say that none was registered.
*Common wrong answer:* 'There's no harm, because all three criteria are legitimate.'
*Response:* 'Each is legitimate as a question. Choosing the question after seeing the answers is not. If LC-R had come out .60, which criterion would that member have proposed?'

**Prompt 3.** Suppose LC-R had found d = .00 with SE .03. What would that count against, given Core 4.6's second paragraph?
*Expected reasoning:* A tight null (CI about [−.06, .06]) from a direct replication of a rendering counts against the claim that this rendering, with these conventions, produces a stakes effect on persistence of practical size. Because a rendering is "one illustrative expression of the framework rather than as the framework itself", it does not by itself refute TFL. But it is not irrelevant either: if the rendering had a strong validity argument (the stakes move felt intensity, the score carries persistence) and separated the rivals, its null counts against Core 4.1's persistence prediction *in that rendering*, and a programme must then ask whether another rendering would do better or whether the prediction fails.
*Common wrong answer (two forms):* 'It falsifies TFL.' / 'It says nothing about TFL, because renderings are only illustrations.'
*Response:* 'Each of those answers would also have to apply to a strong positive result. If a positive Lantern Corridor result would have counted for Core 4.1, a tight null counts against it to the same extent. How far does the rendering's validity argument reach? That is how far both results reach.'

## Wrap-Up (5 minutes)

**Exit ticket**
1. Original d = .40 (SE .15); replication d = .25 (SE .15). Is the replication inside the original's 95% CI?
2. For the same pair, compute the prediction interval and say whether .25 is inside it.
3. Under which of the three criteria does this replication fail?

**Answers**
1. Original CI = .40 ± .294 → [.106, .694]; .25 is inside.
2. √(.0225 + .0225) = .2121; 1.96 × .2121 = .416; .40 ± .416 → [−.016, .816]; inside.
3. Significance in both: the replication's CI, .25 ± .294 → [−.044, .544], includes 0.

Closing sentence: 'Two studies can disagree because of sampling error or because they estimate different things. With two studies we can barely tell which. Next session we have four sites, and a statistic that measures how much they disagree beyond sampling error.'

## Support and extension

**Support.** Students who confuse the original's CI with the prediction interval should draw both on one number line: the original's estimate with its interval, then the wider band produced by adding the replication's SE. Ask: 'Which band is about where the *effect* is, and which is about where a *new estimate* would land?' For students whose pooled value comes out as the simple average, have them recompute with weights and explain in words why the larger study counts more.

**Extension.** Pool all three studies (LC-O, LC-R, LC-R2) and compute Q, df and I² using Convention 14. (Answer: w = 25, 100, 51.02; Σw = 176.02; Σwd = 14.5 + 16.0 + 57.14 = 87.64; pooled = .498; Q = 25(.082)² + 100(−.338)² + 51.02(.622)² = 0.17 + 11.42 + 19.75 = 31.33; df = 2; I² = 94%.) Then write a paragraph on whether the three-study pooled estimate means anything, and what the network should look for in LC-R2's site before Session 21.

## Homework notes

**Homework 20 (Weir Gauge Task, dataset WG-20; 10 points).** Original WG-O20: d = .66, SE .22. Direct replication WG-R20: d = .21, SE .09.

- **Task 1 (4 points):**
  - (1) Significance in both: original CI .66 ± .431 → [.229, 1.091]; replication CI .21 ± .176 → [.034, .386]; both exclude 0. **Passes.**
  - (1) Inside the original's CI: .21 < .229. **Fails.**
  - (1) Prediction interval: √(.0484 + .0081) = √.0565 = .2377; 1.96 × .2377 = .466; .66 ± .466 → [.194, 1.126]; .21 inside. **Consistent.**
  - (1) Which criteria agree, and why the odd one out disagrees: significance in both and the prediction interval agree; the original's-CI criterion fails because it ignores WG-R20's own sampling error, and .21 sits just below the original's lower limit.
- **Task 2 (3 points):** (1) w = 1/.0484 = 20.66 and 1/.0081 = 123.46; Σw = 144.12; Σwd = 13.64 + 25.93 = 39.56. (1) Pooled = .274 (accept .27); SE = √(1/144.12) = .083; 95% CI [.111, .438]. (1) Reading: the pooled estimate sits much closer to WG-R20 because WG-R20 carries six times the weight; it is well under half of WG-O20's .66.
- **Task 3 (3 points):** (2) A verdict that names its criterion and reports both estimates and the pooled estimate, for example: *By the prediction interval WG-R20 is compatible with WG-O20 (.21 inside [.19, 1.13]); both studies exclude zero; pooled, d = .27 (95% CI [.11, .44]), about 40% of WG-O20's estimate. By the original's-CI criterion WG-R20 falls just short.* One point for naming the criterion and one for reporting the estimates and pooled value; 0 for the second point if the verdict says 'replicated' or 'failed' without numbers. (1) The criterion should be registered before the replication runs, because the label otherwise follows whichever criterion the result passes, and because the replication's sample size depends on the criterion chosen.
