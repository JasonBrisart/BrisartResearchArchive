# Session 11 — What Control Cannot Do
**Master's Year 1** · Validity, Identification and Replication · **Quarter 2** · **100 minutes**

| | |
|---|---|
| **Question** | Does adding an arousal covariate, or studying only "persistent" cases, rule the rivals out? |
| **By the end** | Students compute, in a single-confounder classroom model, how much of a confounder's influence an imperfectly measured covariate removes and how much remains; construct a collider from cell counts and show the association that selection on an outcome creates; tell selection on a common effect from selection on a variable only one cause affects; and rewrite 'controlled for' claims so they say what adjustment and selection can and cannot show about Core 4.5's rivals. |
| **Source** | Core 4.5 Distinguishing Criteria (second sentence); Core 4.6 Scope of Empirical Specification (first sentence); Exploratory 3.7 Distinguishing the Loop from Simpler Accounts (rival descriptions) |
| **Before** | [Session 10 — Which Rule Is Being Tested?](Session_10_Which_Rule_Is_Being_Tested.md) |
| **After** | [Session 12 — The Identification Audit](Session_12_The_Identification_Audit.md) |
| **Student material** | [Printout](Printouts/Session_11_Printout.md) · [Homework](Homework/Session_11_Homework.md) |
| **Materials** | Printout (opening abstract, Convention 9 card, Study OG-S table, Study OG-C count tables, non-example count table, Studies OG-S2 and OG-C2, exit ticket); calculators; clean copies of the Core Edition |
| **Timing** | Reading Check 10 · Short Lecture 20 · Problem Lab 40 · Discussion 25 · Wrap-Up 5 = 100 minutes |

## The idea

Sessions 8 and 9 separated TFL from its rivals by design: manipulate, check, counterbalance, remove repetition. Many proposals try to reach the same place by analysis instead: measure the rival's variable and adjust for it, or restrict the sample to the cases where 'the loop is running'. Core 4.5 sets the bar any such move has to clear: the phenomena must "remain attributable to the interaction of simulation continuity, affective persistence, and belief-constrained retrieval rather than to these simpler alternatives." "Rather than" asks for the rival's route to be excluded, not trimmed. Core 4.6 adds that the Core "does not fix a single observational scheme, exclusion logic, or comparison procedure", so a study's adjustment and exclusion rules are its own choices and carry their own risks.

- **Residual confounding**: *the part of a confounder's influence left after adjusting for an imperfect measure of it.*
- **Collider (selection) bias**: *an association created by selecting cases on an outcome that two causes both affect.*

Adjustment removes only what the measured covariate captures. This course uses one classroom model to make that concrete, stated exactly as follows wherever it is used: "In a single-confounder linear classroom model, adjusting for a confounder measured with reliability r removes r × (the confounded portion); the remainder (1 − r) × portion is residual confounding." The model is a simplification (one confounder, linear relations, measurement error the only defect); real adjustment can do worse, never better, than a perfect measure of the right construct.

Selection does something stranger. If persistence is raised by intensity and also by uncertainty, then among cases selected for being persistent, a case that is low on one cause must be high on the other to have been selected. The selection manufactures an association between the causes that does not exist in the full sample. A TFL study that analyses only persistent trials, or only participants whose probes named the prediction, can then find patterns between intensity and a rival's variable that the selection produced.

The misunderstanding this session exists to prevent: **"Adding arousal as a covariate removes the arousal-only rival."** "Controlled for" sounds complete. With an imperfect arousal measure, part of arousal's influence stays in the adjusted estimate, and nothing in the adjusted estimate shows how much.

## Reading Check (10 minutes)

**Assigned reading:** Core 4.5 Distinguishing Criteria, second sentence (with the first for context).

- **Why assigned:** it is the attribution claim that every design in this quarter serves; today the question is whether statistical adjustment can deliver it.
- **What to notice:** "remain attributable to"; "rather than to these simpler alternatives"; and that the sentence names an interaction of three things (simulation continuity, affective persistence, belief-constrained retrieval), not a single variable.
- **Preparation question:** What does 'attributable to' require that a covariate cannot give?
- **Effort:** 15 minutes before class.

**In class (10 minutes).** Three minutes on the preparation question. *Answer:* attribution requires that the rival's route to persistence be shut, so that what remains belongs to the TFL interaction. A covariate shuts only the part of the rival's route that its measure captures, and a measure captures its construct with error; so a covariate reduces the rival's contribution by an unknown amount instead of excluding it. Accept answers that say 'a covariate adjusts for a measured variable, not for the construct the rival names'.

Then the opening problem (printout, seven minutes): a one-paragraph abstract. *Halden's observational Orchard Gate study found that rated intensity predicts persistence runs (slope .45). After controlling for self-rated arousal, the slope remains substantial (.27), ruling out the arousal-only account.* Students write the one question they would ask before accepting 'ruling out'. Good questions: how reliable is the arousal rating? Is self-rated arousal the arousal the rival means? How much of the .45 ran through arousal in the first place? Keep them on the board.

## Short Lecture (20 minutes)

**Script (about 6 minutes).** *The board questions are the right ones, and the abstract cannot answer any of them. Today we use a dataset where we can, because the Halden unit built it by simulation and knows the truth. Then we turn to the other analytic shortcut, selection, and build a bias from nothing but counts.*

*Adjustment first. Suppose part of the intensity–persistence slope is there only because arousal raises both. That part is the confounded portion. Adjust for a perfect arousal measure and the portion disappears. Adjust for a measure with reliability .60 and, in our classroom model, 60% of the portion disappears and 40% stays, looking exactly like a direct effect.*

### Worked example

**Part 1 — Study OG-S** (Dr Elias Fenmore, Halden Methods Unit; invented). A simulated Orchard Gate dataset (400 simulated participants) built with a known truth, so that the effect of adjustment can be checked. In the simulation, arousal raises both rated intensity and persistence; the observed standardised slope of persistence on rated intensity is **.45**, of which **.30** is the confounded portion produced by arousal and **.15** is the direct relation. The study's arousal rating has reliability **.60**.

| Quantity | Working | Value |
|---|---|---|
| Removed by adjusting for the arousal rating | .60 × .30 | .18 |
| Adjusted slope | .45 − .18 | .27 |
| Residual confounding | (1 − .60) × .30 | .12 |
| Check: adjusted slope = direct + residual | .15 + .12 | .27 |

**Stated answer (Part 1).** *Adjusting for an arousal rating with reliability .60 removes .18 of the .30 confounded portion; the adjusted slope of .27 still contains .12 of arousal's influence, so it overstates the direct relation (.15) by 80%. In a real study the confounded portion is unknown, so the adjusted slope cannot be split into direct effect and residual at all. The arousal-only account is weakened by adjustment, not excluded.*

**Part 2 — Study OG-C** (Fenmore; invented). 200 Orchard Gate cases, crossing rated intensity (high or low) with uncertainty about the row (high or low), 50 per cell. In the full sample intensity and uncertainty are independent. The outcome 'persistent' (a persistence run of 3 or more under the strict rule; the threshold is a study convention) occurs, in this constructed example, whenever intensity or uncertainty is high.

| Full sample | Uncertainty high | Uncertainty low | P(uncertainty high) |
|---|---|---|---|
| Intensity high | 50 | 50 | 50/100 = .50 |
| Intensity low | 50 | 50 | 50/100 = .50 |

Select only the persistent cases (150): every cell except low intensity with low uncertainty.

| Persistent cases only | Uncertainty high | Uncertainty low | P(uncertainty high) |
|---|---|---|---|
| Intensity high | 50 | 50 | 50/100 = .50 |
| Intensity low | 50 | 0 | 50/50 = 1.00 |

**Stated answer (Part 2).** *Among persistent cases, every low-intensity case is high in uncertainty (1.00) while only half of the high-intensity cases are (.50): a negative association between intensity and uncertainty, created entirely by selecting on an outcome both affect. A study of persistent cases only would find that high-intensity cases are 'less uncertain' and might conclude that uncertainty cannot explain their persistence. The selection produced that pattern.*

### Non-example

Same 200 OG-C cases; one change: instead of selecting persistent cases, the team keeps only cases in which the participant later reported the view as foggy. In this example the report depends on uncertainty alone: 80% of high-uncertainty cases and 30% of low-uncertainty cases report fog, at either intensity.

| Fog-report cases only | Uncertainty high | Uncertainty low | P(uncertainty high) |
|---|---|---|---|
| Intensity high | 40 | 15 | 40/55 = .73 |
| Intensity low | 40 | 15 | 40/55 = .73 |

It looks like the same kind of selection and is not. The selection variable is affected by only one of the two causes, so within the selected cases intensity and uncertainty remain unrelated (.73 and .73). Collider bias needs a selection variable that both causes affect. Only the selection variable changed.

## Problem Lab (40 minutes)

### Guided practice

(20 minutes, pairs.) On the printout, with the convention card and empty tables only:

1. Redo OG-S's four rows from the card, then answer: *which row would a real study be unable to compute, and why?* (The residual and the check: they need the confounded portion, known here only because the data were simulated.)
2. Build OG-C's selected table from the full table, compute both conditional proportions, and state the association in one sentence.
3. Say, for the fog-report non-example, what feature of the selection variable keeps it from creating an association.

Circulate for the error of reporting the residual as 1 − r (a proportion) rather than (1 − r) × portion (a slope), and for students who compute P(intensity high | uncertainty high) in one table and P(uncertainty high | intensity high) in the other; insist on one conditional direction throughout.

### Independent application

(20 minutes, alone.) Two sub-cases from the same Halden simulation project (invented).

**OG-S2.** A second simulated dataset: observed slope **.52**, confounded portion through arousal **.36**, direct relation **.16**; this time the arousal measure is a composite with reliability **.75**. Compute what adjustment removes, the adjusted slope and the residual confounding, and say whether the more reliable measure solves the problem.

**OG-C2.** 160 cases crossing intensity (high or low) with practised content (practised or novel scene), 40 per cell, independent in the full sample. Persistence is now probabilistic: the chance a case is persistent is .20 for low intensity with a novel scene, .60 for high intensity with a novel scene, .60 for low intensity with a practised scene, and .90 for high intensity with a practised scene. Compute the expected number of persistent cases in each cell, then P(practised | high intensity) and P(practised | low intensity) among persistent cases, and say what a team studying persistent cases only might wrongly conclude about the habit-based account.

**Expected answer.** OG-S2: removed .75 × .36 = .27; adjusted .52 − .27 = .25; residual (1 − .75) × .36 = .09; check .16 + .09 = .25. The better measure shrinks the residual (from 40% to 25% of the portion) but does not remove it, and the classroom model assumes the composite measures the arousal the rival means; a reliable measure of the wrong construct leaves the whole portion. OG-C2: expected persistent cases: low/novel 40 × .20 = 8; high/novel 40 × .60 = 24; low/practised 40 × .60 = 24; high/practised 40 × .90 = 36; total 92. P(practised | high intensity) = 36/(24 + 36) = .60; P(practised | low intensity) = 24/(8 + 24) = .75. In the full sample both are .50. Among persistent cases, high-intensity cases are less often practised: a negative association made by selection, without any deterministic rule. A team studying persistent cases only might conclude that high-intensity persistence 'cannot be habit, because those cases are less often practised' — a pattern the selection produced.

## Discussion (25 minutes)

**Prompt 1.** OG-S's team writes: *the intensity effect survives adjustment for arousal (.27), so the arousal-only account is ruled out.* Respond.
*Expected reasoning:* With a reliability of .60, the classroom model says .12 of arousal's influence remains in the .27. A slope that survives adjustment by an imperfect measure is what both a direct effect and residual confounding produce, and the data cannot say in what mix, because the confounded portion is unknown outside a simulation. Core 4.5 asks for attribution "rather than to these simpler alternatives"; that is better delivered by a manipulation with an arousal check (Session 8), which does not depend on measuring arousal perfectly.
*Common wrong answer:* 'If the effect survives adjustment, it cannot be arousal.'
*Response:* Ask the student to compute how much arousal influence a .60-reliable measure leaves in OG-S. Then ask how a real study, without the simulated truth, would know whether its .27 is mostly direct or mostly residual.

**Prompt 2.** *Then measure arousal better. With reliability .95, control would work.* Is that right?
*Expected reasoning:* Under the classroom model, reliability .95 leaves .05 × .30 = .015 of OG-S's portion: much better. But the model assumes one confounder, linear relations, and a measure of the construct the rival names. Reliability is consistency, not validity (Quarter 1): a highly reliable self-rating can still miss the activation the arousal-only account is about, and the other two rivals are not adjusted for at all. Better measurement narrows residual confounding for the measured construct only.
*Common wrong answer:* 'Yes; at .95 the arousal-only rival is gone.'
*Response:* Ask *reliable measure of what?* Recall Session 2's method variance: a rating can be consistent because of the rating method. Then ask which covariate removes the habit-based account.

**Prompt 3.** A proposal says: *we will analyse only persistent cases, because that is where the loop is running.* What does OG-C show about this plan?
*Expected reasoning:* Persistence is an outcome that intensity and the rivals' variables (uncertainty, practice, arousal) all affect. Selecting on it creates associations among those causes that are absent in the full sample, negative in OG-C (.50 against 1.00) and in OG-C2 (.60 against .75). Any comparison of causes inside the selected set is biased, so the plan cannot adjudicate TFL against the rivals; it also removes the cases that would show a cause failing to produce persistence. The comparison must be made across all cases, with persistence as the outcome.
*Common wrong answer:* 'Selecting persistent cases just focuses the study on the relevant cases; it cannot create an effect.'
*Response:* Put OG-C's two tables side by side and ask the student to find the association in the first and in the second. Then ask where the second one came from.

## Wrap-Up (5 minutes)

**Exit ticket**
1. Observed slope .36, confounded portion .24, covariate reliability .50. Compute the amount removed, the adjusted slope and the residual confounding.
2. A study keeps only participants whose probes named their prediction at least twice. Is this selection on a collider for intensity and arousal? Why?
3. In one sentence: what can a manipulation with a manipulation check do that a covariate cannot?

**Answers**
1. Removed .50 × .24 = .12; adjusted .36 − .12 = .24; residual (1 − .50) × .24 = .12.
2. Yes: naming the prediction in probes is recurrence, an outcome both intensity and arousal affect, so selecting on it can create an association between them.
3. It removes the rival's route by design (stakes changed while arousal stays inside the tolerance) instead of subtracting an imperfectly measured share of it after the fact.

Closing sentence: *Analysis can weaken a rival but rarely exclude it; Session 12 puts every tool of the quarter into one audit of a full proposal, including an arm that no rival analysis can reach.*

## Support and extension

**Support.** For students who find the classroom model abstract, draw the .30 portion as a bar of 10 equal blocks; shade six for a .60-reliable measure and leave four, then read off .12. For the collider, have students physically remove the low–low cell from the count table and recompute the proportions; the association appears in front of them.

**Extension.** Generalise OG-C2: write the four selection probabilities as pᵢⱼ, with i = 1 for high intensity and j = 1 for a practised scene, and find the condition under which selecting on persistence creates no association between intensity and practice among the selected. *Answer:* with equal cell counts, p₁₁·p₀₀ = p₁₀·p₀₁. Check it against OG-C2's numbers (.90 × .20 = .18 against .60 × .60 = .36: the condition fails, so an association appears), and say what kind of joint effect would make the selection harmless (one in which high intensity multiplies the chance of persistence by the same factor for practised and novel scenes).

## Homework notes

**Homework 11 (Postal Sorter Task, dataset PS-11; 10 points).** Recap: a simulated Postal Sorter dataset with a known truth: observed slope .38, confounded portion through arousal .20, direct .18, arousal rating reliability .55; a selection dataset of 120 cases (intensity high or low × practised or novel parcel, 30 per cell) selected on 'mentioned the parcel when asked afterwards which parcel they remembered', with probabilities .10 (low, novel), .50 (high, novel), .50 (low, practised), .90 (high, practised).

- **Task 1 (3 points):** removed .55 × .20 = .11 (1); adjusted .38 − .11 = .27 (1); residual (1 − .55) × .20 = .09, so the adjusted slope overstates the direct .18 by .09 (1).
- **Task 2 (3 points):** expected selected counts 3, 15, 15, 27 (total 60) (1); P(practised | high) = 27/42 = .64 and P(practised | low) = 15/18 = .83 (1); a negative association created by selection, absent in the full sample (.50 and .50) (1).
- **Task 3 (2 points):** (i) sharp-label parcels only: not a collider (label clarity is a manipulated condition, not an outcome of intensity and practice); (ii) participants who mentioned the parcel afterwards: collider (mentioning is affected by both intensity and practice); (iii) participants whose session was not cut short by a timetable clash: not a collider (the clash is affected by neither cause). 2 points for all three; 1 point for two.
- **Task 4 (2 points):** the rewrite says the arousal rating was entered as a covariate (1) and that, with reliability .55, part of arousal's influence remains in the adjusted estimate, so the arousal-only account is weakened, not ruled out; a manipulation with an arousal check would be needed (1).
