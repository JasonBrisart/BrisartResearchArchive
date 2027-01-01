# Session 13 — Writing the Decision Rules
**Master's Year 1** · Validity, Identification and Replication · **Quarter 3** · **100 minutes**

| | |
|---|---|
| **Question** | What must a preregistration state so that every result is already assigned a verdict? |
| **By the end** | Students name what a preregistration must fix before data exist; choose a primary outcome from a list of candidates and justify the choice from Core 4.1; set a smallest effect size of interest as a declared study choice with a reason that comes neither from the manuscripts nor from the data; write a decision rule for a 2×2 stakes × flicker design that sends every possible result to "favours TFL", "favours a named rival" or "inconclusive", and says in advance what a reliable reversal means; and test the rule for completeness by running hypothetical results through it. |
| **Source** | Core 4.1 Affective Salience and Persistent Thought (the three bullets); Core 4.5 Distinguishing Criteria; Core 6.1 Closing Statement; Exploratory 6.0 Final Synthesis (closing sentence); Exploratory 3.7 Distinguishing the Loop from Simpler Accounts (the rival descriptions, recalled from Quarter 2); Core 2.5 Core Integration and Persistence Structure (parameters named without values: tension 2) |
| **Before** | [Session 12 — The Identification Audit](../Q2/Session_12_The_Identification_Audit.md) |
| **After** | [Session 14 — Power by Hand](Session_14_Power_By_Hand.md) |
| **Student material** | [Printout](Printouts/Session_13_Printout.md) · [Homework](Homework/Session_13_Homework.md) |
| **Materials** | Printout (Weather Vane Task card; Plan WV-1 draft preregistration; the decision-rule template; five hypothetical WV-1 results; the rival-region grid; Plan WV-1b; exit ticket); clean copies of the Core and Exploratory Editions; the Q3 project brief, [Preregistration for the Market Scale Study](Project/Q3_Project.md), to hand out in Wrap-Up |
| **Timing** | Reading Check 10 · Short Lecture 20 · Problem Lab 40 · Discussion 25 · Wrap-Up 5 = 100 minutes |

## The idea

Quarter 2 ended with designs that can tell TFL from its rivals. A design that *can* separate accounts is not yet a claim. A claim is earned when the verdict for every possible result was fixed before the data existed, so that nobody — least of all the people hoping for a particular result — could choose the verdict after seeing the numbers. This quarter earns claims step by step: decide in advance (this session), size the study (Sessions 14 and 15), control a family of tests (Session 16), support a null (Session 17), and audit what was actually done (Session 18).

Three terms are defined today and used with exactly these meanings for the rest of the year:

- **Preregistration**: *a time-stamped plan filed before data exist stating hypotheses, primary outcome, decision rules, sample size, exclusions, analysis and stopping rule.*
- **Decision rule**: *the prespecified mapping from results to verdicts: favours TFL / favours a named rival / inconclusive.*
- **Smallest effect size of interest (SESOI)**: *the smallest effect a study declares in advance would matter for its claim; a study choice, because the manuscripts give no magnitudes.*

**Why TFL needs decision rules.** Core 6.1 calls TFL "a constrained, falsifiable component within a broader cognitive framework." The Exploratory Edition's closing words are similar ("a constrained, falsifiable architecture intended to be tested, refined, and built upon", Exploratory 6.0). Neither edition lists the results that would count against it, and neither reports a result. A study that claims to test TFL therefore has to supply the results that would count against it, and it has to supply them before the data. Core 4.5 says what those results are measured against: "TFL is intended to remain distinguishable from uncertainty-only, arousal-only, and habit-based accounts." So a decision rule for a TFL study needs a region in which a named rival wins. A rule in which every result either supports TFL or is "inconclusive" makes TFL unfalsifiable *in that study*, whatever Core 6.1 says.

**Tension 2 returns.** Core 4.1's first bullet gives a direction — "When affective support attached to an active simulation increases while ambiguity is held constant, the model is expected to maintain that simulation across more successive windows and for longer durations" — and no size. Core 2.5 names "A persistence threshold" and "Relative integration weights" and gives no values for either. The line between an effect that matters and one that does not cannot be read from the manuscripts. Convention 16 says so at every point of use: *The SESOI is this study's choice; the manuscripts give no magnitudes (tension 2).* A defensible SESOI states its scale (the effect size the analysis will estimate) and its reason. Acceptable reasons come from the study: measurement (differences smaller than this cannot be told from known noise in the measure), purpose (the smallest difference that would separate the accounts in this task), or resources (the smallest effect the study can afford to detect, said plainly). Two sources are never acceptable: the manuscripts, which give none, and the data the claim will rest on.

**The decision-rule template.** This course uses one template for a directional prediction with SESOI *s*. It is a classroom rule built on Convention 13, which Session 17 develops in full: *Equivalent if the 90% CI lies wholly inside ±bound; different if the 95% CI excludes 0; otherwise inconclusive. Bounds come from the prespecified SESOI.* Apply the regions in this order:

1. **Negligible** — the 90% CI lies wholly inside ±*s*. The predicted effect, if it exists, is smaller than anything the study declared would matter. The result favours the account(s) predicting no effect, provided each such account's own positive prediction also holds. If the 95% CI also excludes 0, report "different but negligible"; the result stays in this region, because the study declared effects inside ±*s* too small to matter.
2. **Present** — otherwise, the 95% CI lies wholly on the predicted side of 0. The result favours the account predicting the effect, provided the declared checks pass.
3. **Reversed** — otherwise, the 95% CI lies wholly on the other side of 0. The result counts against the predicting account and favours no named rival unless one predicted a reversal.
4. **Inconclusive** — anything else.

Every result lands in exactly one region, which is the point. Why two intervals: the 95% CI is the ordinary two-sided test against zero; the 90% CI is the interval for "inside the bounds", because that check is two one-sided tests, each at α = .05.

**The misunderstanding this session exists to prevent:** *the decision rule is simply 'p < .05 supports TFL'.* That rule fails in four ways. An effect too small to matter counts as support. No result can favour a rival, so TFL cannot lose to one. A precise near-zero result and an imprecise one get the same verdict ("not supported"). A reliable reversal is filed with a near miss.

## Reading Check (10 minutes)

**Assigned reading:** Core 4.1 Affective Salience and Persistent Thought (opening paragraph, all three bullets, closing paragraph); Core 6.1 Closing Statement.

- **Why assigned:** Core 4.1 is the claim Plan WV-1 tests; Core 6.1 states the property — falsifiability — that obliges a study to say in advance what would count against TFL.
- **What to notice:** the bullets give directions and no sizes; "while ambiguity is held constant" fixes part of the design; Core 6.1 calls TFL "falsifiable", yet no passage in either edition lists a falsifying result.
- **Preparation question:** Write a result that would count against the first Core 4.1 bullet.
- **Effort:** 20 minutes before class.

**In class (10 minutes).** Four minutes on the preparation question. *Strong answer:* with ambiguity held fixed and a check showing that affective support really did increase (and that arousal did not), persistence across windows does not increase — the stakes effect is shown to be smaller than a declared minimum, or it reverses. Two weaker answers are common. *'The stakes effect is not significant'* — a non-significant result can come from a study too small to see anything; Session 17 shows when a null result counts. *'Persistence does not go up'* with no manipulation check — the obvious reply is 'your stakes never moved affective support', and the result counts against nothing. Write the strong answer on the board; the Short Lecture turns it into a region of a rule.

Six minutes on the opening problem (printout). The WV-1 draft's decision line reads: 'If p < .05 for the stakes effect, H1 is supported; otherwise H1 is not supported.' Pairs list two kinds of result this line handles badly. *Expected:* a tiny but significant effect counts as support; a non-significant result cannot favour any rival; a reliable reversal and a near miss get the same label; a significant stakes effect with arousal raised is credited to TFL. Keep the list on the board.

## Short Lecture (20 minutes)

**Script (about 7 minutes).** *A preregistration is a promise with a time stamp. It says, before data exist: here is what we will measure first and foremost, here is how big an effect has to be before we care, here is what each kind of result will mean, how many people, who gets excluded, how we analyse, and when we stop. Today we write the part that does most of the work: the decision rule. A good rule has a region for TFL, a region for each rival the design can favour, a region for a reversal and a region for 'we cannot tell'. If a rival has no region, it can never win, and the study cannot embarrass TFL.*

*The size line comes first, and the manuscripts will not draw it for you. Core 4.1 says 'more successive windows'. More by how much? The Core does not say. So the study says, and labels it as its own choice. Then the intervals do the sorting: is the 90% interval trapped inside the minimum? Negligible. If not, does the 95% interval sit wholly above zero? Present. Wholly below? Reversed. Neither? Inconclusive.*

### Worked example

**Plan WV-1** (Dr Priya Saltmarsh, Corrie Vale Lab; invented; full draft on the printout). Weather Vane Task. Within each participant, stakes (1 or 10 points, set by the program from a fixed schedule) are crossed with flicker (slow = clear, fast = ambiguous); 10 trials per cell, 40 trials per participant. Each of eight vane sequences is shown five times, balanced across the four cells by the schedule, so repetition is recorded. Checks after each block: rated intensity of the prediction (1–7; the target) and rated arousal (1–7; must not move). H1: higher stakes lengthen persistence (Core 4.1, "Persistence"), at each flicker level. The draft lists four candidate outcomes without choosing, gives no SESOI, has no inconclusive region and names no result that favours a rival.

**Step 1 — primary outcome.** The candidates: (A) persistence run, strict rule (consecutive M probes from the first, 0–6); (B) matched-probe count (all M probes, 0–6, not necessarily consecutive); (C) bias on later fast-flicker displays (% read toward the sealed prediction); (D) time to make the next prediction. Choose **(A)**. The first bullet predicts maintenance "across more successive windows", and a consecutive run from the first probe is the closest reading of "successive". (B) is defensible but must be chosen now, not after the data; it becomes a declared secondary outcome. (C) belongs to the second bullet ("Bias under ambiguity") and becomes H2's outcome. (D) has no stated link to any Core prediction: exploratory at most.

**Step 2 — SESOI.** The stakes effect is the mean of each participant's high-minus-low difference in mean persistence run, divided by the standard deviation of those differences (Session 14 names this dz). Corrie Vale's practice runs show persistence runs drifting by up to about a quarter of a probe per trial over a session, for reasons that have nothing to do with stakes (practice, tiredness); the standard deviation of participants' differences in those runs was about 1.0 probe. The lab sets **SESOI = .30** (about 0.3 probes per trial), so that any effect counted as mattering is larger than that drift. *The SESOI is this study's choice; the manuscripts give no magnitudes (tension 2).*

**Step 3 — the regions for H1** (template order; SESOI .30):

| Region | Condition on the stakes effect | Verdict for H1 |
|---|---|---|
| Negligible | 90% CI wholly inside (−.30, .30) | TFL's persistence prediction fails at the declared size; which rival is favoured depends on the rival checks (guided practice) |
| Present | otherwise, 95% CI wholly above 0 | favours TFL, if the intensity check passes and arousal is equated |
| Reversed | otherwise, 95% CI wholly below 0 | counts against Core 4.1's first bullet; no named rival predicted it |
| Inconclusive | anything else | no verdict on H1 |

**Step 4 — run five hypothetical results through the rule.** Each has standard error .10, about what 100 participants would give.

| Result | Estimate | 95% CI | 90% CI | Region | Verdict |
|---|---|---|---|---|---|
| R1 | .42 | [.224, .616] | [.255, .585] | present (90% CI reaches .585, so not negligible; 95% CI above 0) | favours TFL, checks passing |
| R2 | .04 | [−.156, .236] | [−.124, .205] | negligible (90% CI inside ±.30) | TFL's prediction fails; go to the rival checks |
| R3 | .14 | [−.056, .336] | [−.024, .304] | inconclusive (90% CI pokes out at .304; 95% CI includes 0) | no verdict |
| R4 | −.27 | [−.466, −.074] | [−.434, −.106] | reversed | counts against the first bullet |
| R5 | .21 | [.014, .406] | [.045, .374] | present — but the arousal check fails: high-minus-low arousal 0.6, 90% CI [0.3, 0.9] | TFL and arousal-only not separated |

R3 is why three decimals matter here (Convention 15 allows three where the comparison needs it): rounded to two decimals its 90% CI reads [−.02, .30] and looks negligible. Stated answer: the completed rule gives five different verdicts to five different results, and each verdict was fixed before any of them existed.

### Non-example

The draft's own line, 'If p < .05 for the stakes effect, H1 is supported; otherwise H1 is not supported', applied to the same five results: R1 supported; R2 not supported; R3 not supported; R4 not supported; R5 supported. Only the rule differs from the worked example; the results are identical. R2 and R3 get the same label although R2 shows the effect is smaller than anything that matters and R3 shows nothing. R4, a reliable reversal, is filed with them. R5 is credited to TFL although the arousal-only account predicts it just as well. And no result anywhere in the list can favour a rival.

## Problem Lab (40 minutes)

### Guided practice

(20 minutes, pairs.) **Complete WV-1's rival regions.** The negligible row in Step 3 does not yet say which rival wins. Recall Session 8's predicted patterns: uncertainty-only predicts no stakes effect at fixed ambiguity and longer persistence under fast flicker; arousal-only predicts a stakes effect only if stakes raise arousal; habit-based predicts no stakes effect and persistence that rises as the same sequence is repeated (and possibly a flicker effect, if fast flicker pushes participants back on a habitual direction). WV-1 records four things besides the stakes effect:

- **Intensity check** (the target): rated intensity higher at 10 points than at 1 point, 95% CI of the difference wholly above 0 (WV-1's own criterion, a study choice).
- **Flicker effect** on persistence (fast minus slow): "present" if its 95% CI lies wholly above 0.
- **Repetition trend** (change in persistence run per showing of the same sequence, 1st to 5th): "rising" if its 95% CI lies wholly above 0, "flat" otherwise.
- **Arousal check**: *Arousal is treated as equated if the 90% CI for the high-minus-low difference lies inside ±0.5 scale points (study convention).*

Support on the printout: the grid below with the verdict column blank, and the sentence starter "A negligible stakes effect favours ___ only if ___, because that account also predicts ___."

**Expected grid** (with the intensity check passing; if it fails, H1 is not tested, whatever the other rows show, because the manipulation did not move its target):

| Stakes effect | Arousal check | Flicker effect | Repetition trend | Verdict |
|---|---|---|---|---|
| present | equated | any | any | favours TFL over uncertainty-only, arousal-only and habit-based |
| present | not equated | any | any | TFL and arousal-only not separated; uncertainty-only and habit-based disfavoured |
| negligible | any | present | flat | favours uncertainty-only |
| negligible | any | not present | rising | favours habit-based |
| negligible | any | present | rising | favours uncertainty-only and habit-based jointly (not separated); counts against TFL |
| negligible | any | not present | flat | counts against TFL; no named rival's own prediction holds |
| reversed | any | any | any | counts against Core 4.1's first bullet; no named rival predicted it |
| inconclusive | any | any | any | inconclusive |

**Completeness check.** Ask pairs to count: four stakes regions, two arousal outcomes, two flicker outcomes, two repetition outcomes and two intensity outcomes give 64 combinations. Does every one land in exactly one row? (Yes: the "any" entries cover the rest, and the intensity gate comes first.) Then ask the question the grid exposes: *is there any row in which arousal-only beats TFL?* There is not. WV-1 can remove the arousal-only account (arousal equated) or leave it tied with TFL (not equated); it cannot favour it. The rule should say so in a sentence, because a rule that is honest about what the design cannot do is part of what makes the claim earnable.

### Independent application

(15 minutes, alone.) **Plan WV-1b** (Corrie Vale Lab; invented; on the printout). A follow-up aimed at the habit account. All trials use fast flicker. Within each participant, stakes (1 or 10 points, program-set) are crossed with sequence type: *repeated* (four familiar sequences, each shown six times) or *novel* (a new sequence on every trial). H1b: higher stakes lengthen persistence runs on novel-sequence trials. Supplied: the standard deviation of participants' high-minus-low differences in practice runs is about 0.9 probes; practice drift on novel sequences is about 0.15 probes per trial. Students write the full rule for H1b: a SESOI with its scale and a reason, the four regions, the habit-favouring condition, the checks, and one sentence on what the design cannot do.

**Expected answer** (any SESOI with an acceptable reason earns full credit; this one is illustrative):
- SESOI dz = .25, about 0.22 probes per trial, set above the 0.15-probe drift. *The SESOI is this study's choice; the manuscripts give no magnitudes (tension 2).*
- Present (95% CI above 0, not negligible), with the intensity check passing and arousal equated → favours TFL over all three rivals: habit-based (novel sequences), arousal-only (arousal equated) and uncertainty-only (ambiguity held constant).
- Negligible on novel trials, with persistence rising across showings of repeated sequences → favours habit-based. Negligible with no rise → counts against TFL; no named rival's prediction holds.
- Reversed → counts against Core 4.1's first bullet.
- Otherwise inconclusive; intensity check failing → H1b not tested.
- What the design cannot do: flicker never varies, so uncertainty-only's own prediction (an ambiguity effect) is never tested and WV-1b has no region in which uncertainty-only is favoured; it can only lose, in the present region. The rule must say so rather than claim to have tested all three rivals both ways.

Common errors: a SESOI 'because the pilot looked like .5' (data the claim rests on); a habit region that does not use the repeated-sequence trend (then nothing distinguishes "habit" from "no effect"); forgetting the reversal.

## Discussion (25 minutes)

**Prompt 1.** Core 6.1 calls TFL 'falsifiable'. Does that sentence tell WV-1 which result would count against TFL?
*Expected reasoning:* No. Core 6.1 asserts a property; it names no result. Neither edition lists falsification conditions. WV-1 makes TFL falsifiable *in this study* only by writing, before data, the regions in which TFL loses: negligible stakes effects with a rival's own prediction holding, and reliable reversals. Those regions depend on study choices the Core does not make: the outcome, the SESOI, the checks. A different study with different choices could make TFL lose on different results.
*Common wrong answer:* 'Yes — a non-significant stakes effect falsifies TFL, because the Core says it is falsifiable.'
*Response:* 'Point to R3 on the printout. Non-significant. Has TFL lost?' Let the class see that R3 is compatible with an effect of .30 or more. Then ask what result *would* count, and write the negligible and reversed rows on the board.

**Prompt 2.** A colleague objects: 'You cannot favour a rival with a null. Absence of evidence is not evidence of absence.' Is the negligible region guilty of that?
*Expected reasoning:* No, for two reasons. First, the negligible region does not accept any non-significant result: it requires the 90% CI to lie wholly inside ±.30, which is positive evidence that the stakes effect is smaller than anything the study declared would matter (Session 17 develops the logic). Second, a rival is favoured only when its *own* positive prediction also holds — a flicker effect for uncertainty-only, a repetition rise for habit-based — so the rival earns its region too; it does not win by default.
*Common wrong answer:* 'The colleague is right; only TFL can be supported, and the others can only be *not ruled out*.'
*Response:* 'Then TFL can never lose to a rival in this study. Read Core 4.5's first sentence aloud. What would *remain distinguishable* mean if no result could favour the alternatives?' Then show R2 next to R3 and ask which one tells us more.

**Prompt 3.** Where should WV-1's SESOI come from? Two suggestions are on the table: 'd = .5, because that is a medium effect', and 'whatever the pilot showed, halved, to be safe'.
*Expected reasoning:* Neither is a reason about this claim. A generic label says nothing about persistence runs in the Weather Vane Task. Halving a pilot still takes the size from data, and Session 14 shows how unreliable small pilots are. The manuscripts give no magnitudes, so the study must defend a size from what it knows about its measure and purpose — Corrie Vale used the size of the non-stakes drift in practice runs — and label it as its own choice (Convention 16). A reader may disagree with the number; what they cannot say is that it was chosen to suit the result.
*Common wrong answer:* 'The SESOI should come from the theory, so we should ask what Core 4.1 implies.'
*Response:* 'Find the number in Core 4.1.' There is none; that is tension 2. 'So what does *from the theory* mean here?' Steer the class to the honest version: the theory gives a direction; the study gives the size and owns it.

## Wrap-Up (5 minutes)

**Exit ticket**
1. Name two elements the WV-1 draft lacked that left some results without a defensible verdict.
2. SESOI .30. A result has 95% CI [−.10, .26] and 90% CI [−.07, .23]. Which region?
3. Why can WV-1 not take its SESOI from Core 4.1?

**Answers**
1. Any two of: a named primary outcome; a SESOI; an inconclusive region; a region favouring a named rival (accept "a reversal region" as a fifth).
2. Negligible: the 90% CI lies wholly inside ±.30. Whether a rival is favoured depends on the rival checks.
3. Core 4.1 gives directions and no magnitudes; Core 2.5 names its parameters without values (tension 2), so the size must be the study's declared choice.

Hand out the **Q3 project**, [Preregistration for the Market Scale Study](Project/Q3_Project.md), due after Session 18. Session 14 asks the next question a preregistration must answer: given this SESOI, how many participants?

## Support and extension

**Support.** For students who blur "negligible" and "inconclusive": draw a number line with −.30 and +.30 marked, place each result's 90% interval as a bar, and ask only "is the whole bar between the marks?" before anything else. For students whose rival regions just say "otherwise, the rivals": give the four-question card on the printout — Is every region written in numbers? Does each rival the design can favour have its own region, with that rival's own prediction in it? Is there a reversal region? Would two analysts put the same result in the same region?

**Extension.** With standard error .10, WV-1's rule can never return "different but negligible": that needs an estimate at least 1.96 × .10 = .196 (95% CI above 0) and at most .30 − 1.645 × .10 = .1355 (90% CI inside the bound). Find the largest standard error at which that verdict becomes possible (.30 / (1.96 + 1.645) = .083), say roughly how many more participants that needs (standard errors shrink with √n, so about (.10/.083)² = 1.44 times as many), and argue whether WV-1 should care.

## Homework notes

**Homework 13 (Railway Signal Task, dataset RS-13; 10 points).** The RS-13 study team's within-person plan: stakes (1 or 5 tokens) at fixed mist; H1: higher stakes lengthen persistence runs; SESOI dz = .25.

- **Task 1 (3 points): judge three SESOI justifications.** A ('the pilot found dz = .61, so we halve it') — not acceptable: the size comes from data the claim will rest on, and a small pilot's estimate is noisy (1). B ('a small effect by common convention') — not acceptable: a generic label is not a reason about persistence runs in this task (1). C (differences below 0.2 probes per trial lie within the amount by which the two coders' totals differ on misted trials, about 1 probe in 25, so the team does not treat them as interpretable; with an SD of differences of 0.8, 0.2 probes is dz = .25) — acceptable: it comes from the measure, states the scale and is fixed before data (1). Accept a student who also notes that C makes .25 a floor set by the measure rather than by the theory, as long as C is still judged acceptable.
- **Task 2 (4 points): six hypothetical results, SESOI .25.** Each result's region and verdict count as one unit: 6 units correct = 3 points, 4–5 = 2, 2–3 = 1, 0–1 = 0. The explanation of result d earns the fourth point: the team declared effects inside ±.25 too small to matter, and d's whole 90% CI lies inside that range, so a reliably non-zero effect has still been shown to be smaller than the size the claim needs.
  - a: .40, 95% [.204, .596], 90% [.236, .565] → present → favours TFL (checks pass).
  - b: .10, 95% [−.057, .257], 90% [−.032, .232] → negligible → TFL fails at the declared size; with the mist effect present and no repetition rise (as stated), favours uncertainty-only.
  - c: .12, 95% [−.096, .336], 90% [−.061, .301] → inconclusive (90% CI passes .25).
  - d: .14, 95% [.042, .238], 90% [.058, .222] → negligible, reported as "different but negligible".
  - e: −.30, 95% [−.516, −.084], 90% [−.481, −.119] → reversed → counts against the first bullet.
  - f: .35, 95% [.134, .566], 90% [.169, .531], arousal 90% CI [0.2, 0.8] → present, but arousal not equated → TFL and arousal-only not separated.
- **Task 3 (3 points).** Habit region: negligible stakes effect together with persistence rising across repetitions of the same route sequence (95% CI of the trend above 0) → favours habit-based (2: 1 for the negligible condition, 1 for the habit account's own positive prediction). A result against the first bullet: with the intensity check passing and mist fixed, a negligible or reversed stakes effect (1; 0 if no check is mentioned).
