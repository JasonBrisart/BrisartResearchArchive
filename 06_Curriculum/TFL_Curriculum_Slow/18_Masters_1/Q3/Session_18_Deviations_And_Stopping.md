# Session 18 — Deviations and Stopping
**Master's Year 1** · Validity, Identification and Replication · **Quarter 3** · **100 minutes**

| | |
|---|---|
| **Question** | Which of the WV-D report's claims are still confirmatory? |
| **By the end** | Students audit a final report against its preregistration: list every deviation, classify each as disclosed or undisclosed and as consequential or inconsequential, trace which claims each deviation touches, and decide which claims keep confirmatory status; distinguish planned interim looks from optional stopping and read simulated false-positive rates for each; and explain why a change that Core 4.6 permits as an adaptation can still cost a claim its confirmatory status. |
| **Source** | Core 4.6 Scope of Empirical Specification (first and third paragraphs); Core 6.1 Closing Statement ("falsifiable"); Convention 11; the decision-rule template (Session 13) and Convention 13 (Session 17) |
| **Before** | [Session 17 — Supporting a Null](Session_17_Supporting_A_Null.md) |
| **After** | [Session 19 — What Counts as a Replication?](../Q4/Session_19_What_Counts_As_A_Replication.md) |
| **Student material** | [Printout](Printouts/Session_18_Printout.md) · [Homework](Homework/Session_18_Homework.md) |
| **Materials** | Printout (WV-D preregistration excerpt; WV-D report excerpt by Mira Castellan; the reanalysis table; the stopping-rule simulation box; deviation audit table; claims table; WV-Db documents; exit ticket); clean copies of the Core Edition; Q3 projects are collected at the end of this session |
| **Timing** | Reading Check 10 · Short Lecture 20 · Problem Lab 40 · Discussion 25 · Wrap-Up 5 = 100 minutes |

## The idea

A preregistration earns a claim its confirmatory status only if the study then does what it said. Real studies rarely run exactly to plan: coders leave, software changes, recruitment stalls. The question is never "was there a deviation?" but "which claims does each deviation touch, and does it change what they can say?" This session audits a finished report line by line against its preregistration.

- **Optional stopping**: *deciding whether to collect more data after looking at the result, which inflates false positives.*
- **Planned interim look**: *a prespecified analysis part-way through data collection with its own α (Convention 11).*
- **Deviation**: *any difference between the preregistration and what was done; classified disclosed/undisclosed and consequential/inconsequential.*
- **Confirmatory status**: *a claim keeps it only if the test behind it ran as registered or every deviation is disclosed and inconsequential.*

**Convention 11 (planned looks).** *Two planned looks, each tested at α = .025 — a conservative classroom convention (an even split of .05).*

**The two axes, and one rule for applying them.** *Disclosed* means the report itself says what differed from the preregistration; a reader should not have to find it. *Consequential* means the deviation could change a verdict: it moves a result across a decision threshold, changes which test carries a claim, or breaks the error control the decision rule assumed. This course applies the confirmatory-status definition in one way, everywhere: an undisclosed deviation removes confirmatory status from the claims it touches *as reported*, even if it later proves inconsequential, because no reader could have checked it; disclosing it, with a reanalysis showing the verdict unchanged, restores the status. Disclosure is necessary but not sufficient: a disclosed consequential deviation still removes the status.

**Why stopping rules matter.** A p-value's error rate assumes the sample size was fixed in advance, or fixed by a rule set in advance. Looking at the data and stopping when the result looks good gives the result extra chances to cross the threshold. Simulation makes the cost concrete (method: 200,000 simulated studies with no true effect, normally distributed paired differences, z-tests on the cumulative data):

| Stopping rule | Chance of at least one false positive |
|---|---|
| One test at n = 120, α = .05 | .05 |
| Registered WV-D scheme: looks at n = 60 and n = 120, each at α = .025 (Convention 11) | .043 (exact bivariate-normal value .0428) |
| WV-D as run: look at 60 (α = .025), unplanned look at 92 (stop if p < .05), otherwise 120 (α = .025) | .068 |
| Peeking after every 10 participants from 20 to 120, stopping at the first p < .05 | .18 |

Convention 11's even split is conservative: it keeps the familywise rate a little under .05. Sharper splits exist and are beyond this course.

**Where Core 4.6 comes in.** Core 4.6 opens: "The present account does not fix a single observational scheme, exclusion logic, or comparison procedure." Its third paragraph lists the permitted adaptations: "task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings." So a study may choose its exclusion rule and still test TFL. Core 4.6 answers *whether a rendering still tests the framework*. It says nothing about error control. A choice the Core leaves open must be fixed by the study before data; changing it afterwards keeps the study a test of TFL and still costs the claim its confirmatory status. Core 6.1's "falsifiable" (Session 13) needs both: a study that can embarrass TFL, and a record showing it did not move the goalposts.

**Scope note.** No study in this course is run on people; every study is invented. A real study like WV-D, which recruits participants, would need institutional approval before any recruitment began.

**The misunderstanding this session exists to prevent:** *"a disclosed deviation is a harmless deviation."*

## Reading Check (10 minutes)

**Assigned reading:** Core 4.6 Scope of Empirical Specification, first paragraph, and the list of permitted and non-permitted adaptations in its third paragraph.

- **Why assigned:** most deviations in a TFL study change something Core 4.6 leaves open; students must separate "still a test of TFL" from "still confirmatory".
- **What to notice:** "exclusion logic" and "comparison procedure" are named as things the account "does not fix"; "parameter values" and "coding labels" are permitted adaptations; nothing in the section mentions error rates, preregistration or timing.
- **Preparation question:** Which deviations would Core 4.6 call adaptations, and does that make them harmless?
- **Effort:** 20 minutes before class.

**In class (10 minutes).** Four minutes on the preparation question, using the WV-D deviations listed on the printout. *Strong answer:* changing the outlier rule falls under the "exclusion logic" the account leaves open, and relabelling codes would be "coding labels"; both are permitted renderings of TFL. That does not make them harmless: Core 4.6 decides whether the study still tests TFL, not whether its claims kept their error control. A student who says "Core 4.6 permits it, so the claim is fine" has merged the two questions; ask what Core 4.6 says about *when* the choice is made. Six minutes for pairs to read the preregistration and report excerpts on the printout and mark every difference they can find before the lecture.

## Short Lecture (20 minutes)

**Script (about 6 minutes).** *An audit has three columns. What did the preregistration say? What did the report do? And did the report tell us? Then a fourth: could it change a verdict? Only then do we look at claims. Every claim rests on one test; every deviation touches some tests and not others. A claim keeps its status if its test ran as registered, or if everything that touched it was disclosed and could not change its verdict.*

### Worked example

**Report WV-D** (Dr Priya Saltmarsh, Corrie Vale Lab; report written by the lab's analyst, Mira Castellan; invented; excerpts on the printout). Registered: H1, primary and confirmatory: higher stakes lengthen persistence runs (Core 4.1, "Persistence"), paired test on participant means; bias on later fast-flicker displays registered as a secondary outcome, reported descriptively with its CI and not used for any confirmatory verdict; outlier rule 3 SD (a study convention); N = 120 with looks at 60 and 120 at α = .025 each; two coders, κ ≥ .80 on a double-coded subset (study convention); no covariates. The audit uses the shared data, reanalysed under the registered rules:

| Analysis | Bias | Persistence |
|---|---|---|
| Registered interim look, n = 60 (as registered) | — | p = .09 → continue |
| n = 92, report's 2.5 SD rule (4 excluded) | p = .03 | p = .21 |
| n = 92, registered 3 SD rule (2 excluded) | p = .07 | p = .24 |

Two deviations, worked fully:

| # | Registered | Done | Disclosed? | Consequential? | Claims touched |
|---|---|---|---|---|---|
| 1 | exclude beyond 3 SD | excluded beyond 2.5 SD | **no**: Methods state 2.5 SD without mentioning the registered 3 SD | **yes**: bias p moves from .07 to .03, across .05 (persistence .24 → .21 changes no verdict) | the bias claim; the persistence claim touched, verdict unchanged |
| 5 | persistence primary; bias descriptive | bias reported as "primary outcome" with a test; persistence called "secondary" | **no**: the switch is not mentioned | **yes**: the headline claim now rests on an outcome registered as descriptive only | the headline bias claim |

**Stated answer for these two.** The report's headline — 'higher stakes increased bias, p = .03' — has lost confirmatory status twice over: its outcome was never registered for a confirmatory test, and the exclusion change that produced p = .03 was not disclosed. Under the registered rule it is p = .07, and as a registered descriptive outcome it carries no test at all.

### Non-example

Deviation 3, read the wrong way. The report says 'recruitment was stopped at 92 because the effect was clear'. A reader concludes: 'they told us, so it is fine.' Everything else matches the worked example (the same table, the same audit columns); only the reasoning about disclosure differs. Disclosure tells the reader what happened; it does not restore the error control the registered stopping rule provided. The look at 92 was unplanned, and the decision to stop depended on the data. The realised rule has a false-positive rate of about .068, not the registered .043. Disclosed, consequential: every inferential claim computed on the 92 loses confirmatory status.

## Problem Lab (40 minutes)

### Guided practice

(20 minutes, pairs.) Pairs complete the audit table on the printout for the remaining deviations, then the claims table. Support: the four audit columns with headings; the confirmatory-status definition and this course's rule for undisclosed deviations printed above the table; the starter "This deviation touches ___; it is ___ and ___, so ___ keeps / loses confirmatory status."

**Expected audit.**

| # | Registered | Done | Disclosed? | Consequential? | Claims touched |
|---|---|---|---|---|---|
| 2 | no covariates | stakes effect on bias re-estimated with baseline vane-reading accuracy as a covariate (p = .02), labelled exploratory | yes | no: the registered unadjusted analysis still exists; the new analysis claims only exploratory status | none; the covariate result stays exploratory |
| 3 | looks at 60 and 120 at α = .025 | stopped at 92 "because the effect was clear" | yes (reason given) | yes: unplanned look; error control lost (.068 against .043) | every inferential claim on the 92 |
| 4 | κ ≥ .80 on a double-coded subset | coder 2 replaced after participant 50; κ .86 on the subset | yes | no: the registered agreement criterion is met | none |
| 6 | — | Table 2 low-stakes value transposed; erratum posted | yes (erratum) | no: no test or verdict depends on it | none |

**Expected claims table.**

| Claim in the report | Keeps confirmatory status? | Why |
|---|---|---|
| 'Higher stakes increased bias (p = .03)' | no | deviations 5 and 1 (undisclosed, consequential) and 3 (disclosed, consequential); at most exploratory, and p = .07 under the registered rule |
| 'Persistence runs did not differ (p = .21)' | no | the registered primary test, but run at an unplanned stop (3) and under an undisclosed exclusion change (1); and as a claim of no effect it would need an equivalence test (Session 17), so at best inconclusive |
| 'Exploratory: with the accuracy covariate, p = .02' | not applicable | exploratory as labelled; deviation 2 is harmless |
| 'Coding agreement κ = .86' | yes, as a measurement statement | deviation 4 disclosed and inconsequential |

**Expected conclusion.** No inferential claim in WV-D keeps confirmatory status. The only part that ran as registered is the interim look at n = 60, which correctly said "continue"; that is a decision, not a verdict on H1. Deviations 2, 4 and 6 were harmless; 1, 3 and 5 each sink claims; and 3 alone would have sunk every inferential claim on the 92.

### Independent application

(15 minutes, alone.) **Report WV-Db** (Corrie Vale Lab; invented; documents on the printout). Registered: fixed N = 80, no interim looks; a confirmatory family of two, Holm at α = .05: H1 stakes → bias, H2 stakes → persistence; paired tests. The report: (a) 'After 80 participants the stakes effect on bias was p = .06; we tested 12 more participants to reach adequate power; with N = 92, p = .04.' (b) 'The probe software was updated after participant 30; timing logs show the same 15-second spacing before and after.' (*Probes every 15 seconds — a study convention.*) (c) The abstract says 'baseline accuracy moderated the stakes effect (p = .02)' without saying the analysis was unregistered. The report gives H2 as p = .008 on all 92. An auditor's reanalysis of the first 80 participants with the registered tests gives H1 p = .06 and H2 p = .011. Simulation (same method as above): testing at 80 and adding 12 participants whenever .05 ≤ p < .10 gives a false-positive rate of .061. Tasks: classify (a)–(c); decide which claims keep confirmatory status; say what the report must present.

**Expected answers.**
- (a) Disclosed (the report says it), consequential: optional extension after looking (.061, not .05), and it moves H1 across .05. The report's H1 and H2 analyses on 92 lose confirmatory status.
- (b) Disclosed, inconsequential: the logs show the registered timing was kept.
- (c) Undisclosed (the abstract presents it as a finding without the exploratory label), consequential for how that claim reads: it was never confirmatory and must be labelled exploratory.
- Claims: the registered analysis of the first 80 ran as registered. Holm over {.011, .06}: .011 ≤ .025, rejected; .06 > .05, retained. So **H2 (stakes → persistence) keeps confirmatory status, through the registered analysis of the first 80**; **H1's confirmatory result is "not supported at N = 80"** (a non-rejection, not evidence of no effect). The report's 'H1 supported at N = 92' is exploratory, and so is the moderator.
- What the report must present: the registered analysis of the first 80 as the confirmatory result, with the extension and the abstract's moderator claim listed as deviations.

Common errors: calling the extension "undisclosed" (it was disclosed; disclosure is not the problem); concluding that nothing in WV-Db is confirmatory (the registered first-80 analysis survives); counting the software update against the study.

## Discussion (25 minutes)

**Prompt 1.** Mira Castellan disclosed why recruitment stopped at 92. Why does the stakes claim still lose its confirmatory status?
*Expected reasoning:* Disclosure tells the reader what happened; it does not change what happened. The registered error rate (.043 with two planned looks) assumed the study would look only at 60 and 120. Stopping at an unplanned point because the result looked clear gave the data an extra chance to cross the threshold; the realised rule's false-positive rate is about .068. The p-value at 92 no longer means what the decision rule assumed. Disclosure keeps the report honest and lets readers treat the result as exploratory; it cannot make it confirmatory.
*Common wrong answer:* 'Transparency is the whole point of preregistration, so a disclosed stop is fine.'
*Response:* 'Transparent about what?' Put the stopping table on the board and ask which row WV-D's procedure belongs to. Then ask whether the row would change if the report had been silent: it would not, which is why disclosure and consequence are separate columns.

**Prompt 2.** Core 4.6 says the account "does not fix a single observational scheme, exclusion logic, or comparison procedure". So changing the outlier rule from 3 SD to 2.5 SD is permitted. Where is the problem?
*Expected reasoning:* Core 4.6 permits a study to *choose* its exclusion logic and still count as a test of TFL. WV-D chose 3 SD, in advance, in its preregistration. Changing the choice after seeing the data is not a different rendering of TFL; it is a second chance at the analysis, and here it moved bias from p = .07 to .03. The framework-level question (still TFL?) and the error-control question (still confirmatory?) are different questions, and Core 4.6 answers only the first.
*Common wrong answer:* 'If the Core allows any exclusion logic, the 2.5 SD analysis is as valid as the 3 SD one.'
*Response:* 'As valid as a rendering, yes. Which one did the lab promise before seeing the data?' Then show the two p-values side by side and ask whether the choice would have been made if the 3 SD analysis had given .03.

**Prompt 3.** What should Corrie Vale do now with WV-D's data?
*Expected reasoning:* Report the deviations table in full; present the registered analyses where they exist (the interim decision at 60; the 3 SD results at 92, labelled as following an unplanned stop); label every inferential result as exploratory; and test the bias claim, now a hypothesis suggested by these data, in a new preregistered study with its own SESOI, sample-size justification and stopping rule. Recruiting the remaining 28 and running the "registered" test at 120 does not repair the study: an unplanned look has already been taken, so the 120 test would not have its registered error rate either.
*Common wrong answer:* 'Recruit the last 28 participants and run the registered analysis at 120; then the study is back on plan.'
*Response:* 'Which row of the stopping table would that be?' Point to the third row: the look at 92 already happened. Then ask what a new study gains that finishing this one cannot: a clean error rate and a bias hypothesis stated before its data. Quarter 4 starts from exactly that question, replication.

## Wrap-Up (5 minutes)

**Exit ticket**
1. A preregistration says 'exclude beyond 2.5 SD', and the report excludes beyond 2.5 SD. Is that a deviation?
2. Give the false-positive rates for two planned looks at α = .025 each and for peeking every 10 participants at α = .05.
3. An undisclosed deviation turns out, on reanalysis, not to change any verdict. Does the claim keep confirmatory status as reported?

**Answers**
1. No: the rule was applied as registered. (A tighter rule is not a deviation; a changed rule is.)
2. About .043 and about .18.
3. No: an undisclosed deviation removes the status as reported; disclosing it with the reanalysis showing the verdict unchanged restores it.

Collect the Q3 projects. The Q3 test follows in its own period. Session 19 asks which proposed replications of a finished study still test TFL.

## Support and extension

**Support.** For students who classify on one axis only: give them the 2 × 2 grid (disclosed/undisclosed × consequential/inconsequential) with one WV-D deviation already placed in each of three cells, and ask them to place the rest. For students who stop at classification: insist on the "claims touched" column before any verdict; most errors come from assuming every deviation touches every claim.

**Extension.** Using the stopping table, explain why the WV-D-as-run rate (.068) exceeds .05 although only one of its three looks used α = .05, and why the registered scheme (.043) falls below .05 although its two looks' α values add up to .05 (hint: the looks share data, so their chances of a false positive overlap). Then argue whether Corrie Vale should prefer Convention 11's even split or a split that keeps more α for the final look, and say what each choice gives up.

## Homework notes

**Homework 18 (Railway Signal Task, dataset RS-18; 10 points).** Registered: H1 stakes → persistence runs; planned looks at n = 40 and n = 120, each at α = .025 (Convention 11); probes every 12 seconds; mist levels coded '1' and '2'. Report: stopped at the interim look with p = .031; probe interval 10 seconds for the last 8 participants (not reported; the team's reanalysis without them gives the same verdict); mist levels relabelled 'light' and 'heavy' (footnoted); the abstract gives N = 41 (erratum posted). Simulation box: registered scheme .045; the team's actual rule (stop at 40 if p < .05, otherwise test at 120 at .025) .068.

- **Task 1 (3 points).** (a) No: the registered interim threshold was .025 and p = .031 does not meet it, so the registered rule said continue (1). (b) The registered scheme's familywise false-positive rate is about .045; the rule actually used gives about .068, above the .05 the claim implies (1). (c) Disclosed (the report states why it stopped), consequential (the stop broke the registered rule and the error control) (1).
- **Task 2 (4 points).** Probe interval: undisclosed, inconsequential (1). Relabelled mist levels: disclosed, inconsequential; coding labels are a permitted adaptation under Core 4.6 and the mapping is one to one (1). Abstract typo: disclosed, inconsequential (1). The rule: as reported, the undisclosed probe-interval change removes confirmatory status from the claims it touches; disclosing it with the reanalysis restores it (1).
- **Task 3 (3 points).** No inferential claim keeps confirmatory status: the stop at 40 breaks the registered stopping rule for H1 (1). The team should report the n = 40 analysis as an interim result that, under its registered rule, required continuing, and label the claim of support exploratory (1); then either complete recruitment to 120 with every deviation disclosed and the changed error rate stated, or test H1 in a new preregistered study; the second is cleaner (1).
