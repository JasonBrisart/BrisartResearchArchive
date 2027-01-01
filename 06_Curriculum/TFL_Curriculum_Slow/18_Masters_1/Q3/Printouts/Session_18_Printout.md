# Session 18 Printout — Deviations and Stopping
**Master's Year 1** · Validity, Identification and Replication · **Quarter 3** · **100 minutes**

Name: ______  Date: ______

## Reading check and opening problem

**Preparation question.** Which deviations would Core 4.6 call adaptations, and does that make them harmless?

______________________________________________________________

Core 4.6 (first paragraph): "The present account does not fix a single observational scheme, exclusion logic, or comparison procedure."

Core 4.6 (third paragraph): "Adaptations are permitted at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings."

**Opening problem.** Read the WV-D preregistration and report excerpts below. Mark every difference you can find.

## Key idea

- **Optional stopping** — deciding whether to collect more data after looking at the result, which inflates false positives.
- **Planned interim look** — a prespecified analysis part-way through data collection with its own α (Convention 11).
- **Deviation** — any difference between the preregistration and what was done; classified disclosed/undisclosed and consequential/inconsequential.
- **Confirmatory status** — a claim keeps it only if the test behind it ran as registered or every deviation is disclosed and inconsequential.

Convention 11: *Two planned looks, each tested at α = .025 — a conservative classroom convention (an even split of .05).*

**How this course applies the definition.** *Disclosed* = the report itself says what differed from the preregistration. *Consequential* = the deviation could change a verdict (moves a result across a threshold, changes which test carries a claim, or breaks the error control the decision rule assumed). An undisclosed deviation removes confirmatory status from the claims it touches *as reported*, even if it later proves inconsequential; disclosing it with a reanalysis showing the verdict unchanged restores the status. A disclosed consequential deviation still removes the status.

**Stopping rules** (simulation: 200,000 studies with no true effect, normally distributed paired differences, z-tests on the cumulative data):

| Stopping rule | Chance of at least one false positive |
|---|---|
| One test at n = 120, α = .05 | .05 |
| Looks at n = 60 and n = 120, each at α = .025 | .043 |
| Look at 60 (α = .025), unplanned look at 92 (stop if p < .05), otherwise 120 (α = .025) | .068 |
| Peeking after every 10 participants from 20 to 120, stopping at the first p < .05 | .18 |
| Test at 80; add 12 participants whenever .05 ≤ p < .10, then test again at α = .05 | .061 |

## WV-D preregistration (Dr Priya Saltmarsh, Corrie Vale Lab; invented; filed before data; excerpt)

1. **H1 (primary, confirmatory).** Higher stakes (10 vs 1 point, program-set) lengthen persistence runs (Core 4.1, "Persistence"); fast flicker throughout; paired t-test on participant means, two-sided.
2. **Secondary outcome.** Bias on later fast-flicker displays: reported descriptively with its 95% CI; not used for any confirmatory verdict.
3. **Sample and looks.** N = 120. Planned looks at n = 60 and n = 120, each at α = .025 (Convention 11). Stop at 60 only if H1's p < .025.
4. **Exclusions.** Participants whose mean persistence run lies more than 3 SD from the sample mean, decided before stakes are unblinded. *This value is a study convention, not a manuscript value: neither edition gives thresholds.*
5. **Coding.** Two coders blind to stakes and to the sealed prediction; κ ≥ .80 on a 20% double-coded subset, otherwise recode. *This value is a study convention, not a manuscript value: neither edition gives thresholds.*
6. **Analysis.** No covariates.
7. **Deviations.** Every deviation will be listed in a deviations table.

## WV-D report (written by Mira Castellan, analyst, Corrie Vale Lab; invented; excerpt)

- 'Ninety-two participants completed the study. At n = 60 the interim analysis was run (persistence, p = .09) and recruitment continued. Recruitment was stopped at 92 because the effect was clear.'
- 'Participants more than 2.5 SD from the mean were excluded (n = 4).'
- 'Primary outcome: bias toward the sealed prediction on later fast-flicker displays was higher at 10 points, t(87) = 2.21, p = .03.'
- 'Secondary outcome: persistence runs did not differ reliably, p = .21.'
- 'Exploratory: with baseline vane-reading accuracy as a covariate, the stakes effect on bias was p = .02.'
- 'Coder 2 was replaced after participant 50 (see Methods); κ on the double-coded subset = .86.'
- 'An erratum posted on 9 June corrects a transposed value in Table 2's low-stakes column.'

**Reanalysis of the shared data under the registered rules**

| Analysis | Bias | Persistence |
|---|---|---|
| Registered interim look, n = 60 (as registered) | — | p = .09 → continue |
| n = 92, report's 2.5 SD rule (4 excluded) | p = .03 | p = .21 |
| n = 92, registered 3 SD rule (2 excluded) | p = .07 | p = .24 |

## Worked example

| # | Registered | Done | Disclosed? | Consequential? | Claims touched |
|---|---|---|---|---|---|
| 1 | exclude beyond 3 SD | excluded beyond 2.5 SD | no | yes: bias p .07 → .03 | bias claim; persistence claim touched, verdict unchanged |
| 5 | persistence primary; bias descriptive | bias reported as primary with a test | no | yes: the headline rests on an outcome registered as descriptive | headline bias claim |

**Non-example.** 'They told us why they stopped at 92, so it is fine.' What does this reasoning miss? ______________________________________________

## Practice — finish the audit

Starter: "This deviation touches ___; it is ___ and ___, so ___ keeps / loses confirmatory status."

| # | Registered | Done | Disclosed? | Consequential? | Claims touched |
|---|---|---|---|---|---|
| 2 | no covariates | | | | |
| 3 | looks at 60 and 120 at α = .025 | | | | |
| 4 | κ ≥ .80 on a double-coded subset | | | | |
| 6 | — | | | | |

| Claim in the report | Keeps confirmatory status? | Why |
|---|---|---|
| 'Higher stakes increased bias (p = .03)' | | |
| 'Persistence runs did not differ (p = .21)' | | |
| 'Exploratory: with the accuracy covariate, p = .02' | | |
| 'Coding agreement κ = .86' | | |

What, if anything, in WV-D ran exactly as registered? ______________________________________________

## On your own — Report WV-Db (Corrie Vale Lab; invented)

**Registered:** fixed N = 80, no interim looks; a confirmatory family of two, Holm at α = .05 (H1 stakes → bias; H2 stakes → persistence); paired tests.

**Report:**
- (a) 'After 80 participants the stakes effect on bias was p = .06; we tested 12 more participants to reach adequate power; with N = 92, p = .04.'
- (b) 'The probe software was updated after participant 30; timing logs show the same 15-second spacing before and after.' (*Probes every 15 seconds — a study convention.*)
- (c) The abstract: 'baseline accuracy moderated the stakes effect (p = .02)', with no mention that the analysis was unregistered.
- H2 reported as p = .008 on all 92 participants.

**Auditor's reanalysis of the first 80 participants with the registered tests:** H1 p = .06; H2 p = .011.

1. Classify (a), (b) and (c) on both axes.
2. Which claims keep confirmatory status? (Apply Holm to the registered analysis.)
3. What must the report present as its confirmatory result?

## Exit ticket

1. A preregistration says 'exclude beyond 2.5 SD', and the report excludes beyond 2.5 SD. Is that a deviation?
2. Give the false-positive rates for two planned looks at α = .025 each and for peeking every 10 participants at α = .05.
3. An undisclosed deviation turns out, on reanalysis, not to change any verdict. Does the claim keep confirmatory status as reported?
