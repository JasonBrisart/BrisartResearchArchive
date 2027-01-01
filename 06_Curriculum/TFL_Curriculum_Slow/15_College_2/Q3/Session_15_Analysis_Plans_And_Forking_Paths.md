# Session 15 — Analysis Plans and Forking Paths
**College Year 2** · Operationalisation and First Critique · **Quarter 3** · **75 minutes**

| | |
|---|---|
| **Question** | What does it cost a study to leave its analysis choices open until after the data are in? |
| **By the end** | Students count the analysis paths a study leaves open, compute the chance of at least one false positive under the course's independence simplification, and write a prespecified analysis plan with exclusion rules that closes every fork. |
| **Source** | Core 4.6 Scope of Empirical Specification; Core 2.5 Core Integration and Persistence Structure (threshold named, no value); classroom convention (forking-path calculation) |
| **Before** | [Session 14 — The Measurement Map and the Dry Run](../Q2/Session_14_The_Measurement_Map_And_Dry_Run.md) |
| **After** | [Session 16 — The Measurement Critique](Session_16_The_Measurement_Critique.md) |
| **Student material** | [Printout](Printouts/Session_15_Printout.md) · [Homework](Homework/Session_15_Homework.md) |
| **Materials** | Printout (Brightwater decision list, the table of twelve invented p-values, plan template, bias-analysis decision list); clean copy of the Core Edition; calculators; the [Q3 project brief](Project/Q3_Project.md), handed out in the Wrap-Up |
| **Timing** | Reading Check 10 · Short Lecture 15 · Problem Lab 30 · Discussion 15 · Wrap-Up 5 = 75 minutes |

## The idea

Quarter 2 ended with a measurement map: every construct had an operation, a timing, a coder and a score. A map says *what* is recorded. It does not yet say *which comparison will be run on the records, on whom, after which exclusions*. This session closes that gap.

Core 4.6 is direct about who has to make these choices: "The present account does not fix a single observational scheme, exclusion logic, or comparison procedure." The Core leaves the choices open on purpose; a study cannot. Every choice the Core leaves open (window length, persistence criterion and cut, how unscoreable responses are handled, which test compares which scores) is a choice the study has to make, and the only honest time to make it is before the data exist.

The terms, defined here and used this way for the rest of the year:

- **analysis plan**: the prespecified statement of which scores will be compared, by which test, with which exclusions, before data are seen.
- **exclusion rule**: a prespecified rule saying which participants or trials are removed from analysis and why.
- **forking paths**: the set of different analyses that could be chosen after seeing the data; each extra path raises the chance of a false positive.

Why forks matter. A *false positive* is a result below the significance level when there is in fact no effect. With one prespecified analysis at α = .05, that chance is 0.05. If a team can choose among n analyses after looking, and reports whichever came out below .05, the chance that at least one of them does so by luck is larger. The course uses one calculation for this, always stated with its simplification:

> **Forking-path calculation (classroom convention).** Using α = .05 and treating the analyses as independent — a simplification for this calculation — P(at least one false positive) = 1 − 0.95ⁿ.

Real analyses of the same data are correlated (the 4-second and 5-second windows score mostly the same responses), so this figure overstates the risk. It is still the right order of warning: correlation shrinks the figure but does not bring it back to 0.05, and nobody reading a single reported result can tell how many paths were tried. Prespecification is the repair because it removes the choice, not because the arithmetic is exact.

The decisions the Brightwater team left open (this session's case) are all decisions the Core does not make. Their window lengths are study conventions: "The [N]-second window is a study convention, not a manuscript value: Core 4.6 requires fixed temporal windows but neither edition gives a length." Their persistence criteria are the course's C1 and C2, and Core 2.5 names "A persistence threshold" without giving a value (tension 2). Nothing in the manuscripts tells Brightwater which to choose; that is exactly why the choice has to be written down first.

**The misunderstanding this session prevents:** "If each analysis is reasonable, it does not matter which one we report." Each path may be reasonable on its own; the problem is choosing among them after the result is visible. A second version of the same mistake: *the Core does not fix exclusion logic, so any exclusion is allowed.* Core 4.6 leaves the logic open to the study; it does not license choosing it after the data.

## Reading Check (10 minutes)

**Assigned before the session:** Core 4.6, first sentence ("The present account does not fix a single observational scheme, exclusion logic, or comparison procedure.").
**Why this section:** it says which decisions the Core hands to every study; this session is about making them before the data exist.
**What to notice:** "exclusion logic" and "comparison procedure" are named alongside "observational scheme". The Core is not silent by accident: it declines to fix all three.
**Preparation question:** List three analysis choices a TFL study would have to make that the Core leaves open.
**Effort:** about 15 minutes.

**Check (4 minutes).** Students read out one choice each; collect a list on the board.
*Answer:* any three of: the operational window length; the probe interval; the persistence criterion (C1 or C2) and the cut ("persistent" = run of 3 or more); the partial-match rule; what happens to unscoreable responses; which participants are excluded (for example, too many unscoreable probes, or failing an attention check); which comparison and test are run; which outcome is primary. Accept "the persistence threshold value" with the note that Core 2.5 names the threshold but gives no value.

If a student offers "the variables to measure", ask: does the Core leave *which constructs* open? (No: Core 4.4 names what has to be made visible.) The open choices are about *how*, not *what*.

**Remaining 6 minutes.** Students read the Brightwater decision list on the printout and answer, alone, the opening question printed under it: *How many different analyses could the team run on the same data?*

Brightwater replication (invented). A team at Brightwater repeats the Wrenfield Tone Task persistence comparison (high-intensity versus low-intensity sequences) with new participants. Their draft methods leave three choices open:

| Decision | Options left open |
|---|---|
| Response window after each probe tone | 3 s, 4 s or 5 s (study conventions) |
| Persistence criterion | C1 (strict) or C2 (lenient) |
| Exclusion rule | E1: exclude participants with more than 2 of 8 unscoreable probes; E2: no exclusions |

*Likely answers:* "7" (adding 3 + 2 + 2): ask whether choosing the 4-second window stops you choosing C1 or C2 (no; every window goes with every criterion), so the counts multiply. "12": correct, 3 × 2 × 2. "3": the student is counting decisions, not combinations; draw the tree for one window.

## Short Lecture (15 minutes)

> Twelve analyses is twelve chances. If nothing is going on, each one has a 5 per cent chance of crossing p < .05 by luck. Pick after looking, and the chances add up. Here is how fast they add up, with one simplification I will say out loud.

Write the three definitions and the convention box on the board.

### Worked example

**Brightwater: twelve paths.**

1. Count the paths: 3 windows × 2 criteria × 2 exclusion rules = 12.
2. Under the convention, the chance that a single analysis gives no false positive is 0.95. The chance that all 12 give no false positive (treating them as independent) is 0.95¹² = 0.5404.
3. P(at least one false positive) = 1 − 0.95¹² = 0.4596, reported as **0.46**.
4. With one prespecified analysis: 1 − 0.95¹ = **0.05**.
5. Sentence: *If the Brightwater team chooses among 12 analyses after seeing the data, the chance of at least one p < .05 when there is no effect is about 0.46 under the independence simplification, against 0.05 for one analysis fixed in advance; because the 12 analyses share data, the true figure is lower than 0.46 but still well above 0.05.*

Then show the printout's table of the twelve invented p-values that the team's draft produced for the high- versus low-intensity comparison:

| Window | Criterion | E1 (exclude > 2 unscoreable) | E2 (no exclusions) |
|---|---|---|---|
| 3 s | C1 | .21 | .34 |
| 3 s | C2 | .09 | .17 |
| 4 s | C1 | .12 | .26 |
| 4 s | C2 | .04 | .11 |
| 5 s | C1 | .38 | .47 |
| 5 s | C2 | .07 | .15 |

The draft's results section reports only "4-second window, C2, E1: p = .04". Ask: what does a reader of that sentence not know? (That eleven other analyses were run and none crossed .05; that the chosen one was picked because it did.) One of twelve below .05 is about what luck alone would produce (12 × 0.05 = 0.6 expected by chance).

### Non-example

The Brightwater draft adds a line: *"Analysis plan: data will be analysed using the most appropriate window, criterion and exclusion rule."*

This looks like a plan and is not one. "Most appropriate" is decided after the data, so all twelve paths stay open; the sentence names the forks without closing any. A plan closes a fork only when it names one option and says it was fixed before data collection (with a date).

## Problem Lab (30 minutes)

### Guided practice (15 minutes)

Pairs write the Brightwater analysis plan on the printout template. Model the first two lines aloud, then let pairs complete the rest.

| Plan line | Brightwater (model answer) |
|---|---|
| Date fixed and where recorded | Before the first participant; date-stamped in the lab's protocol file |
| Primary score | Persistence run under C1 (stated in full: count consecutive probes coded M from probe 1, stopping at the first P or N) |
| Window | 4-second response window after each probe tone, labelled as a study convention |
| Primary comparison and test | Mean C1 run, high- versus low-intensity sequences, within participants; one paired test, α = .05 |
| Exclusion rule (participants) | Exclude a participant with more than 2 of 8 unscoreable probes in either condition; report how many were excluded and why |
| Exclusion rule (trials) | Unscoreable probes are excluded from coding and counted (as the codebook's partial-match rule requires) |
| Secondary analyses | C2 and the 3-s and 5-s windows reported as secondary, all twelve results shown in a table, none used for the main conclusion |

Supports: sentence starters on the printout ("Before data collection we fixed …", "A participant is excluded if … because …", "Any other analysis will be reported as secondary and shown in full").

Points to bring out:
- An exclusion rule needs a *reason* tied to the measurement (too many unscoreable probes means the persistence run is not computable from that person's record), not a reason tied to the result.
- Pairs may choose C2, 3 s or E2 instead; any single choice is acceptable if fixed in advance and the rest are declared secondary. The plan is judged on whether it closes forks, not on which option it picks.
- Reporting all twelve as secondary is honest only because the primary analysis was fixed first.

### Independent application (15 minutes)

Alone. Brightwater's second analysis, for bias under ambiguity, has its own open choices (printout):

| Decision | Options left open |
|---|---|
| Which sequences count as ambiguous | (a) the 16 designed ambiguous sequences; (b) the sequences that pilot listeners split 40–60% on |
| Exclusion rule | E1 or E2 as above |
| Outcome | (i) bias index (classroom convention: percentage of ambiguous trials resolved toward the induced outcome minus percentage of clear trials given that same response, in percentage points); (ii) ambiguous-trial percentage alone |

Tasks: (1) count the paths and compute the probability; (2) write a four-line analysis plan for this analysis; (3) say which of the outcome options you would make primary and why.

*Expected answer:* (1) 2 × 2 × 2 = 8 paths; 1 − 0.95⁸ = 0.3366, reported **0.34**. (2) A plan that fixes one definition of ambiguous (the designed 16 is the stronger choice because it is set before any listener data; the pilot definition is acceptable only if the pilot was run and frozen before the main study), one exclusion rule with a reason, one outcome and one test, and declares the others secondary. (3) The bias index, because ambiguous-trial percentage alone cannot separate bias under ambiguity from a plain preference for one response (Session 12's clear-trial control). A student who picks the ambiguous-only percentage loses the reasoning mark but not the plan marks if the plan is otherwise closed.

## Discussion (15 minutes)

**Prompt 1.** *Core 4.6 says the account does not fix exclusion logic. So isn't any exclusion rule acceptable?*
*Expected reasoning:* Core 4.6 hands the choice to the study; it does not say every choice is equally good or that it may be made after the data. Any rule is acceptable as a TFL study's rule if it is fixed before the data, stated with its reason, and applied identically; a rule chosen after looking turns the open choice into a fork.
*Common wrong answer:* "Yes: the Core does not care, so we can use whichever rule fits our data best."
*Response:* "Read the sentence again: it is about what the account fixes, not about what a study may do. Which Brightwater cell would 'whichever fits best' have chosen?" (4 s, C2, E1, the only p below .05.)

**Prompt 2.** "Our twelve analyses are not independent, so the 0.46 is wrong and we can ignore it."
*Expected reasoning:* The figure is an overstatement because the analyses share data; that is why the convention names the simplification. But correlated paths still give more than one chance, so the real figure lies above 0.05; and the reader cannot recover it without knowing how many paths were tried. The repair (prespecify; report the rest as secondary) does not depend on the exact number.
*Common wrong answer:* "Correlated analyses are basically the same analysis, so there is really only one chance."
*Response:* "If they were the same analysis they would all give p = .04. Look at the table: they range from .04 to .47. Different results mean different chances."

**Prompt 3.** "A team prespecifies C1, gets p = .19, then reports C2 (p = .03) as 'more sensitive'. What has happened, and is there any honest way to report C2?"
*Expected reasoning:* The primary result is p = .19 and must be reported as such; switching after seeing results reopens the fork the plan had closed. C2 can be reported honestly as a secondary or exploratory analysis, labelled as chosen after the data and not used for the main conclusion; a future study can prespecify C2.
*Common wrong answer:* "If C2 really is more sensitive, using it is just good science."
*Response:* "Maybe C2 is better. When did they find that out? Write the sentence the team could have written *before* the data that would have made C2 the primary score." (Then it would have been a plan, not a switch.)

## Wrap-Up (5 minutes)

**Exit ticket**
1. A study leaves open 2 window lengths and 2 persistence criteria. How many paths, and what is P(at least one false positive) under the course convention?
2. Rewrite "Participants will be excluded where appropriate" as an exclusion rule.

**Answers**
1. 2 × 2 = 4 paths; 1 − 0.95⁴ = 0.1855, reported 0.19.
2. Any rule naming a condition, a reason tied to the measurement and the time it was fixed; for example: *Fixed before data collection: a participant with more than 2 of 8 unscoreable probes is excluded from the persistence analysis, because their run cannot be computed; the number excluded is reported.*

Close: "A plan is a promise made before you can see what would be convenient. Next session we read a whole study report and ask whether its operations support its claim; an analysis chosen after the data will be one of the threats you find."

Hand out the [Q3 project brief](Project/Q3_Project.md) (the Thornbury Lane referee report, due after Session 21). Point out that its forking-path question uses today's calculation.

## Support and extension

**Support.** For students who add instead of multiply, draw the full tree for Brightwater on the board (one trunk, three window branches, each splitting into C1/C2, each splitting into E1/E2) and count the leaves. For students who stall on 0.95ⁿ, compute it as repeated multiplication for n = 1, 2, 3 (0.95, 0.9025, 0.8574) so the shrinking is visible. For plan writing, the template's left column is the checklist: a plan line left blank is an open fork.

**Extension.** Take two of the Brightwater analyses that differ only in window (3 s and 4 s, both C2, E1) and suppose they agree on 90% of participants' runs. Explain in a paragraph why the chance that at least one of the two crosses .05 by luck lies between 0.05 and 1 − 0.95² = 0.0975, and which end it is closer to. Then explain why a reader still cannot use this to forgive an unreported choice. (The Student_Activities extension for this quarter works the two-path case exactly.)

## Homework notes

Penhallow analysis paths (invented; [homework](Homework/Session_15_Homework.md)). The Penhallow team studies persistence in a cable-car clip task and leaves open 3 operational windows (2 s, 3 s, 4 s) and 3 persistence criteria (C1, C2, and a third "total matches out of 8").

- **Task 1 (3 points).** Paths 3 × 3 = 9 (1); 1 − 0.95⁹ = 0.3698, reported 0.37 (1); one sentence comparing with 0.05 and naming the simplification (1).
- **Task 2 (2 points).** Adding 3 exclusion rules: 9 × 3 = 27 paths (1); 1 − 0.95²⁷ = 0.7497, reported 0.75 (1).
- **Task 3 (3 points).** A plan fixing one window labelled as a study convention (1), one criterion stated in full (1), one exclusion rule with a measurement reason and the date it was fixed (1). Any single option is acceptable.
- **Task 4 (2 points).** The team's defence ("our analyses are highly correlated, so the risk is small"): concede that correlation lowers the figure below 0.75 (1); explain that it stays above 0.05 and that the reader cannot know how many paths were tried, so prespecification is still required (1).
