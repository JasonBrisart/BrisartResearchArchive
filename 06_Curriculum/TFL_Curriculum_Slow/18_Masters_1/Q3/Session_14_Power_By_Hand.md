# Session 14 — Power by Hand
**Master's Year 1** · Validity, Identification and Replication · **Quarter 3** · **100 minutes**

| | |
|---|---|
| **Question** | How many participants does WV-2 need — and what goes wrong if it plans on its pilot? |
| **By the end** | Students compute participants per group for a between-person design and participants for a paired design from a SESOI with the classroom normal approximation (Convention 10); compute the power a planned sample has for a stated effect and the smallest effect a fixed sample can detect; show with numbers why planning on a small pilot's estimate inflates expectations; and say on which scale (d or dz) a SESOI is declared and which assumption links the two scales. |
| **Source** | Core 4.4 Minimal Empirical Outline (last sentence); Core 4.6 Scope of Empirical Specification (first paragraph); Core 4.1 Affective Salience and Persistent Thought (the bullets give no sizes; tension 2) |
| **Before** | [Session 13 — Writing the Decision Rules](Session_13_Writing_The_Decision_Rules.md) |
| **After** | [Session 15 — Trials Nested in People](Session_15_Trials_Nested_In_People.md) |
| **Student material** | [Printout](Printouts/Session_14_Printout.md) · [Homework](Homework/Session_14_Homework.md) |
| **Materials** | Printout (formula card with Convention 10; normal-curve table; calculation warm-up; Pilot WV-2 summary; worked-example step table; power and smallest-detectable-effect frames; Pilot WV-2b; exit ticket); a calculator per student; clean copies of the Core Edition |
| **Timing** | Reading Check 10 · Short Lecture 20 · Problem Lab 40 · Discussion 25 · Wrap-Up 5 = 100 minutes |

## The idea

Session 13 fixed what result would earn which verdict. A rule is only as good as the study's chance of producing a result that lands somewhere informative. A study too small for its SESOI will usually land in "inconclusive", and when it does produce a significant result, the estimate is likely to be too large. Today's tool is the sample-size calculation, done by hand so that every number in it can be questioned.

- **Statistical power**: *the probability a study detects an effect of a stated size at a stated α.*
- **Standardised mean difference (d)**: *a difference in means divided by the pooled standard deviation; dz for paired differences.*
- **Pilot inflation**: *the tendency of an effect size chosen because a small pilot looked promising to overstate the true effect.*

**Convention 10 (power, normal approximation, classroom).** α = .05 two-sided (z = 1.96); power .80 (z = 0.84) or .90 (z = 1.28). Between groups: n per group = 2(z_α + z_β)²/d² (15.68/d² at .80; 20.995/d² at .90). Paired: n = (z_α + z_β)²/dz² (7.84/dz² at .80; the same rule gives 10.50/dz² at .90). Round **up**. SE of d ≈ √(2/n per group) for pilot discussion only.

**Where the formula comes from.** With n per group, an estimate of d has standard error of about √(2/n). For a two-sided test at .05, the estimate must land 1.96 standard errors from zero. For that to happen in 80% of studies, the true d must sit 1.96 + 0.84 = 2.80 standard errors from zero: d = 2.80·√(2/n), so n = 2(2.80)²/d² = 15.68/d². Run backwards, the same line gives two more tools. The power a given n has for a given d is about Φ(d·√(n/2) − 1.96) between groups and Φ(dz·√n − 1.96) paired (the far tail is ignored). The smallest effect a given n detects with power .80 is √(15.68/n) between groups and √(7.84/n) paired.

**Why the Core gives no effect size to plan on.** Core 4.4 ends: "These are described here as interpretive contours rather than as a fixed observational scheme." Core 4.6 opens: "The present account does not fix a single observational scheme, exclusion logic, or comparison procedure." An effect size belongs to a particular task, measure and scale. The manuscripts fix none of these and report no results, so there is nothing to take a planning value from. That is tension 2 again: the planning value is the study's declared SESOI, and the calculation shows what that declaration costs.

**Pilot inflation, with numbers.** A pilot with 12 per group estimates d with a standard error near .41, so its 95% interval is about 1.6 units of d wide. And pilots that look promising are the ones that get continued. A simulation makes the size of the problem concrete. Method: 200,000 simulated pilots, 12 participants per group, normally distributed scores, true d = .35; a pilot "looks promising" if its estimate is at least .50. Result: 36.5% of pilots look promising; their average estimate is .81, more than twice the truth; planning on each one's estimate gives a median of 29 per group; and the average real power of those plans, at the true .35, is .28.

**Two scales.** A between-person d divides by the pooled SD of scores. A paired dz divides by the SD of each person's difference between conditions. They are linked by the correlation ρ between a person's scores in the two conditions: dz = d / √(2(1 − ρ)). At ρ = .50 the two are equal. ρ is a planning assumption, so a paired plan must state it: *This value is a study convention, not a manuscript value: neither edition gives effect sizes.* A SESOI must be declared on the scale of the analysis the study will actually run.

**The misunderstanding this session exists to prevent:** *a study planned for power .80 has an 80% chance of finding the effect.* Power is a property of a design *together with a stated effect size*. A plan built on an inflated pilot estimate has .80 power only for an effect that probably is not there.

## Reading Check (10 minutes)

**Assigned reading:** Core 4.4 Minimal Empirical Outline (especially its last sentence), with Core 4.6's first paragraph for context; then the calculation warm-up on the printout.

- **Why assigned:** a power calculation needs an effect size, and these two passages explain why the manuscripts cannot supply one.
- **What to notice:** "interpretive contours rather than as a fixed observational scheme" (Core 4.4); "does not fix a single observational scheme, exclusion logic, or comparison procedure" (Core 4.6). No task, unit or scale is named, so no magnitude could be stated.
- **Preparation question:** Why does the Core give no effect size to plan on?
- **Effort:** 10 minutes of reading plus a 20-minute calculation warm-up (three items on the printout).

**In class (10 minutes).** Four minutes on the preparation question. *Strong answer:* the Core defines the framework's structure and leaves empirical renderings open; an effect size exists only for a specific operationalisation; and neither edition reports any result. A student who says "because TFL is not yet tested" has half of it; ask whether a tested framework would give an effect size *for every possible task*. Six minutes checking the warm-up in pairs:

| Warm-up item | Working | Answer |
|---|---|---|
| W1 between groups, d = .70, power .80 | 15.68 / .49 = 32.0 | 32 per group |
| W2 paired, dz = .60, power .80 | 7.84 / .36 = 21.8 | 22 participants |
| W3 between groups, d = .70, power .90 | 20.995 / .49 = 42.8 | 43 per group |

The usual slip is rounding 21.8 to 21 or reporting W1 as a total. Insist on "per group" or "participants" every time.

## Short Lecture (20 minutes)

**Script (about 6 minutes).** *Every sample-size number answers a question with an 'if' in it: if the true effect is this big, how many people do we need to see it four times in five? The 'if' is where the arguments are. Today we put two different 'ifs' into the same formula — the pilot's estimate and the study's SESOI — and look at what each one promises. Then we turn the formula around: given the people we can afford, what is the smallest effect we would see?*

### Worked example

**Pilot WV-2** (Dr Priya Saltmarsh, Corrie Vale Lab; invented; summary on the printout). WV-2 is a planned between-person study: each participant plays all 12 trials at one stake (1 or 10 points, set by the program's fixed schedule), all with fast flicker. Outcome: each participant's mean persistence run (strict rule) over the 12 trials. Analysis: a two-group comparison of participant means. The pilot ran 12 per group and found d = .62. The lab's SESOI is d = .35: about 0.3 probes in participants' mean persistence run, the smallest difference it judged would stand clear of the session-to-session drift seen in practice runs, given a between-participant SD of about 0.85 probes. *The SESOI is this study's choice; the manuscripts give no magnitudes (tension 2).*

| Step | Working | Result |
|---|---|---|
| Standard error of the pilot's d | √(2/12) | .41 |
| Pilot 95% interval | .62 ± 1.96 × .408 | [−.18, 1.42] |
| Per group, planning on the pilot | 15.68 / .62² = 15.68 / .3844 = 40.8 | **41 per group** |
| Per group, planning on the SESOI | 15.68 / .35² = 15.68 / .1225 = 128.0 | **128 per group** (256 participants) |
| Power of the 41-per-group plan if the true effect is .35 | Φ(.35 × √20.5 − 1.96) = Φ(1.585 − 1.96) = Φ(−.375) | **.35** |
| The pilot's own power at .35 | Φ(.35 × √6 − 1.96) = Φ(−1.10) | .14 |

**Stated answer.** WV-2 needs 128 participants per group for power .80 at its SESOI. Planning on the pilot gives 41 per group, which has only about a 35% chance of detecting the smallest effect the lab says matters. The pilot's interval runs from slightly negative to very large; it cannot tell the lab which of those worlds it is in.

### Non-example

The draft plan's justification line: 'With 41 participants per group the study has 80% power.' Everything else matches the worked example — the formula, α = .05 and the .80 target; only the planning effect differs (.62 instead of .35). The sentence is true only if the true effect is .62, and nothing supports that: the pilot's interval includes .35 and even zero, and the simulation shows that pilots chosen because they looked promising overstate the effect on average by more than double. A plan's power statement must name the effect it is computed for, and that effect must be the SESOI.

## Problem Lab (40 minutes)

### Guided practice

(20 minutes, pairs.) **A paired version of WV-2, and what it rests on.** Corrie Vale could instead give every participant both stakes (6 trials each, counterbalanced). Pairs work through the step table on the printout.

| Step | Working | Answer |
|---|---|---|
| Paired SESOI if ρ = .50 (planning assumption) | dz = .35 / √(2 × .50) | .35 |
| Participants needed, power .80 | 7.84 / .1225 = 64.0 | **64 participants** |
| Between-person design at power .90 | 20.995 / .1225 = 171.4 | 172 per group |
| Paired design at power .90 | 10.50 / .1225 = 85.7 | 86 participants |
| If ρ = .70 instead | dz = .35 / √0.6 = .452; 7.84 / .204 = 38.4 | 39 participants |
| If ρ = .30 instead | dz = .35 / √1.4 = .296; 7.84 / .0875 = 89.6 | 90 participants |

Then two questions, answered in writing:
1. *Why does the paired plan need so many fewer people?* Each person serves as their own comparison, so stable differences between people drop out of the error. Here 64 participants against 256 in total.
2. *What does the paired plan rest on that the between plan does not?* The value of ρ (the plan changes from 39 to 90 participants across ρ = .70 to .30), and the assumption that playing both stakes does not change how either is experienced (Session 9's carryover and order effects). Both belong in the preregistration, labelled as assumptions.

Support on the printout: the sentence starter "The paired plan needs ___ participants if ρ = ___; if ρ is lower, it needs ___, because ___."

### Independent application

(15 minutes, alone.) **Pilot WV-2b** (Corrie Vale Lab; invented; on the printout). A between-person pilot on the bias outcome (share of later fast-flicker displays read toward the sealed prediction): 16 per group, d = .55. The lab's SESOI for bias is d = .28, stated with a measurement reason (study choice). Tasks: (a) the pilot's standard error and 95% interval; (b) per-group n planning on the pilot and planning on the SESOI; (c) the power of the pilot-based plan at the SESOI; (d) the paired alternative at the SESOI with ρ = .50; (e) the lab can afford 60 per group in a between design: the smallest effect it detects with power .80, and a judgment.

**Expected answers.**
- (a) √(2/16) = .35; 95% interval .55 ± .69 = [−.14, 1.24].
- (b) Pilot: 15.68 / .3025 = 51.8 → **52 per group**. SESOI: 15.68 / .0784 = 200.0 → **200 per group**.
- (c) Φ(.28 × √26 − 1.96) = Φ(1.428 − 1.96) = Φ(−.53) ≈ **.30**.
- (d) 7.84 / .0784 = 100.0 → **100 participants**.
- (e) √(15.68 / 60) = **.51**. Judgment: 60 per group detects only effects about 1.8 times the SESOI; at d = .28 its power is about Φ(.28 × √30 − 1.96) = Φ(−.43) ≈ .33. A non-significant result would usually land in "inconclusive", and the study would rarely be able to show the effect negligible either. Either fund the paired design (100 participants) or say plainly that the study cannot test the bias claim at the declared size.

Accept table-interpolated power values within .02. Common errors: using the pilot's d in (e) instead of the SESOI; reporting 200 as the total (it is per group); rounding 51.8 down.

## Discussion (25 minutes)

**Prompt 1.** WV-2's final plan will say 'power .80'. A reader concludes: 'So the study has an 80% chance of supporting TFL.' What is wrong with that sentence?
*Expected reasoning:* Power is conditional on a stated effect. With 128 per group, the probability of a significant result is .80 *if* the true effect is exactly .35; it is higher if the effect is larger and lower if smaller, and if the true effect is zero the probability of a significant result is α, .05 — every one of those would be a false positive. "Supporting TFL" also needs more than significance under Session 13's rule: the checks must pass and the effect must not be negligible. Power at the SESOI says nothing about the study's chance of showing an effect *negligible* when it is absent; that is a different calculation (Session 17 returns to it).
*Common wrong answer:* 'Yes — that is what 80% power means: an 80% chance the study works.'
*Response:* 'An 80% chance of what, if what is true?' Write the conditional on the board: P(significant | true d = .35) = .80. Then ask for P(significant | true d = 0). The class should produce .05 and see that power says nothing about which world we are in.

**Prompt 2.** The paired plan needs 64 people instead of 256. Why not pair every design?
*Expected reasoning:* The saving depends on ρ, which is assumed, not known. Within-person stakes can change the manipulation itself: after a 10-point trial a 1-point trial may feel smaller than it would alone (a contrast, a form of carryover from Session 9), so the paired dz may estimate a different effect from the between-person d. Some claims are about differences *between* people (Core 5.3; Session 15), which a within-person contrast does not estimate. And a paired SESOI has to be declared on the dz scale, so the study must defend ρ when it converts.
*Common wrong answer:* 'Pairing is always more efficient, so between-person designs are a mistake.'
*Response:* 'Efficient for estimating which effect, under which assumption?' Put ρ = .30 and ρ = .70 side by side (90 against 39 people), then ask what Session 9 would say about stakes alternating within a session.

**Prompt 3.** A team argues that because Core 4.4 offers only "interpretive contours rather than as a fixed observational scheme", power calculations are pointless for TFL studies. Agree or disagree?
*Expected reasoning:* Disagree. The absence of manuscript magnitudes moves the size question to the study; it does not remove it. Once the SESOI is declared, the calculation answers a clear question: can this design detect the smallest effect the study says matters? Without it, a null result cannot be read (Session 13's inconclusive region swallows most outcomes) and a significant one is likely to overstate the effect. The contours tell the study *what* must be made visible; the power calculation tells it whether its design can make it visible at the size it chose.
*Common wrong answer:* 'Yes — with no numbers in the theory, any sample size is as defensible as any other.'
*Response:* Point to the worked example: 41 per group gives about a 35% chance of detecting the declared SESOI. 'Would the team accept a design that misses the effect it says matters about two times in three?' Then ask the team to name their SESOI; the rest follows.

## Wrap-Up (5 minutes)

**Exit ticket**
1. Participants per group for d = .60 at power .80?
2. A pilot with 10 per group found d = .70. Give one numerical reason not to plan on .70.
3. Participants needed for a paired design with dz = .50 at power .80?

**Answers**
1. 15.68 / .36 = 43.6 → **44 per group**.
2. SE ≈ √(2/10) = .45, so the 95% interval is about [−.18, 1.58]; the pilot cannot distinguish a negligible effect from a very large one (accept any correct use of the SE or the interval; accept the selection argument if it is tied to a number).
3. 7.84 / .25 = 31.4 → **32 participants**.

Session 15 adds the complication every Weather Vane study actually has: each participant gives many trials, and trials from the same person are not independent observations.

## Support and extension

**Support.** Many errors come from using the right formula for the wrong question. Have students write the question first, in one of three forms — *n from d?*, *power from n?*, *d from n?* — and only then choose the line from the formula card. For students who forget to round up: the rule is about guaranteeing at least the target power, so 40.8 people becomes 41, never 40.

**Extension.** For WV-2 at SESOI .35, show that the paired design needs 7.84 × 2(1 − ρ) / .1225 = 128(1 − ρ) participants, so even at ρ = 0 it needs 128 people against the between design's 256. Explain where that factor of two comes from, and then argue what the saving costs in this task (carryover between stakes, the paired effect estimating a different quantity).

## Homework notes

**Homework 14 (Railway Signal Task, dataset RS-14; 10 points).** A between-person pilot: each participant plays all trials at one stake (1 or 5 tokens) under mist; outcome: each participant's mean persistence run. Pilot: 10 per group, d = .80. The team's SESOI: d = .32 (0.25 probes against a between-participant SD of 0.78; study choice).

- **Task 1 (3 points).** SE = √(2/10) = **.45** (1). 95% interval .80 ± 1.96 × .447 = **[−.08, 1.68]** (1). The interval is compatible with no effect and with an enormous one, so .80 is not a planning value; if the pilot was continued because it looked good, it is likely to be inflated (1).
- **Task 2 (4 points).** Planning on .80: 15.68 / .64 = 24.5 → **25 per group** (1). Planning on the SESOI: 15.68 / .1024 = 153.1 → **154 per group** (1). Power of the 25-per-group plan at .32: Φ(.32 × √12.5 − 1.96) = Φ(−.83) ≈ **.20** (1; accept .19–.22). Smallest effect detectable with power .80 at 50 per group: √(15.68 / 50) = **.56** (1).
- **Task 3 (3 points).** Paired at ρ = .50: dz = .32; 7.84 / .1024 = 76.6 → **77 participants** (1). At ρ = .30: dz = .32 / √1.4 = .27; 7.84 / .0731 = 107.2 → **108 participants** (1; accept 107–109 from rounding dz). One reason a paired design may not suit this claim: alternating 1- and 5-token trials may change how each stake is experienced (carryover or contrast), so the paired effect may not estimate the between-person one; or ρ is an assumption the team must defend (1).
- Error carried forward: a wrong SE or wrong n used correctly in later steps earns the later points.
