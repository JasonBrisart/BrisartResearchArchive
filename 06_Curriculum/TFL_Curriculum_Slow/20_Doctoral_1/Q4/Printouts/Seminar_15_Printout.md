# Seminar 15 Printout — The Research Prospectus
**Doctoral Year 1** · Specification Audit · **Quarter 4** · **3 hours**

Name: ______  Date: ______

## Opening problem

**Preparation question.** For the Castellane draft's point, write the two rendering settings and what each predicts for the pilot's two conditions.

| Setting | Weights (rendering conventions) | F(t) in 'persist' blocks | F(t) in 'release' blocks | Predicted difference in X calls |
|---|---|---|---|---|
| | | | | |
| | | | | |

## The Castellane prospectus draft

*Invented for this course; by Ione Castellane, doctoral candidate; draft 1, for supervision. Mark every sentence that claims more than its evidence could carry, and every number presented as if the manuscripts gave it.*

**Title.** Does persistence bias interpretation? A programme on the simulation weight.

**1. Background.** TFL predicts that persisting simulations bias interpretation: “As simulation persistence increases, interpretation and behavioral selection are expected to drift more strongly toward outcomes that remain congruent with the active simulation.” (Core 4.1). Weight positivity is the most load-bearing point in the Core, and nobody has tested it.

**2. The specification problem.** The Core gives no weights, so whether the simulation's weight is positive is a gap in the Core that this programme will fill.

**3. Renderings.** My rendering uses the TFL weights, as near as I can reconstruct them: 0.45 for input, 0.30 for memory and 0.25 for the simulation. A persisting simulation sits at 0.7; a released one is replaced by a new simulation at 0.5; the probes carry Input 0.5, and Minfo is 0.5. The comparison rendering gives the simulation a weight of zero (0.60/0.40/0).

**4. Readout.** The probability of calling X equals F(t).

**5. Pilot.** The Ruskholme pilot (sheet below) found a positive difference, so it supports TFL's bias prediction.

**6. Main study.** The same within-person design with 126 volunteers, which separates 0.05 from 0 with 80% power.

**7. Decision rule.** If p < .05, CL2 is confirmed; otherwise TFL is refuted.

**8. What the programme will show.** A positive main-study result will settle that the simulation weight is positive in every rendering of TFL. It will also support the Exploratory Edition's account of intrusive loops, which depends on simulations dominating interpretation.

## The Ruskholme pilot sheet

*Summary data invented for this course; hypothetical volunteers.*

- **Design.** 25 hypothetical volunteers, within-person. A cue worth 10 points induces an expectation of X. Ambiguous probes follow (Input 0.5: evidence with no lean). In 'persist' blocks the stake on X stays at 10 points through the probes; in 'release' blocks it drops to 0 after the cue. Block order is counterbalanced.
- **Outcome.** Proportion of X calls on the probes in each block; the within-person difference is persist − release.
- **Result.** Mean difference 0.04; SD of the differences 0.20; n = 25.
- **Planning figure.** Expected loss in a main study: 20%.

## Key idea

A **research prospectus** is a plan for a programme of studies to settle a load-bearing specification point: positioning, the specification problem, the renderings compared, a pilot discrimination check, proposed studies, a decision rule and an inference ceiling. A programme separates two admissible settings of one point, not 'TFL'. The **readout convention** is a stated mapping from a rendering's integrated state to a response; it is an observational choice, not a TFL claim, and the ceiling must name it. The **pilot discrimination check** computes each compared rendering's predicted value for the pilot design and asks which predictions the pilot's 95% interval excludes. A pilot checks feasibility and discrimination; it never supports a hypothesis.

> **Card 15 (Conventions 19 and 20) — Prospectus template, readout convention and recalled statistics.** Sections: positioning (a ledger excerpt); the specification problem (audit entries, witness, dependency count); aims (which settings the programme will separate); renderings compared (admissible, formal); the pilot discrimination check (each rendering's predicted value for the pilot design, the pilot estimate with its 95% interval, and which predictions the interval excludes); proposed studies (design, manipulation checks, sample size within the Protocol Constraints); the decision rule; the inference ceiling (what each result would and would not show, edition by edition); risks, and what would end the programme. Readout convention (an observational choice, not a TFL claim): the probability of calling X equals F(t), so predicted differences in X calls are differences in F(t).
> Recalled Master's 2 statistics: SE = SD of the within-person differences ÷ √n. 95% CI = estimate ± 1.96 × SE; 90% CI = estimate ± 1.645 × SE. To separate two predicted differences d1 and d2 with SD s (normal approximation, α = .05 two-sided, power .80): dz = (d1 − d2) ÷ s, and n = 7.84 ÷ dz², rounded up to the next whole number. Attrition allowance: recruit n ÷ (1 − expected loss rate), rounded up. Decision rule with a stated Δ, applied in order: (1) if the 90% CI lies entirely inside (−Δ, +Δ): counts against (smaller than Δ); (2) otherwise, if the 95% CI lies entirely above 0: supports; (3) otherwise, if the 95% CI lies entirely below 0: counts against (opposite direction); (4) otherwise: inconclusive. These are classroom conventions. *Classroom convention: the manuscripts give no such rule.*

> **Protocol Constraints (recalled from Master's 2).** Hypothetical adult volunteers, at most 160 per study; one session of at most 60 minutes, or two of at most 40 minutes; invented stimuli; stakes in points only; no personal material, clinical scales or neural recording; students design, and no one runs anything. *Classroom convention: the manuscripts give no such rule.*

## Worked example — the pilot discrimination check on Ruskholme

| Step | Working | Result |
|---|---|---|
| 1. Predictions | Positive weight: 0.225 + 0.15 + 0.175 = 0.55 against 0.225 + 0.15 + 0.125 = 0.50. Zero weight (0.60/0.40/0): 0.50 against 0.50. | **0.05** and **0** |
| 2. Interval | SE = 0.20 ÷ √25 = 0.04; 0.04 ± 1.96 × 0.04 = 0.04 ± 0.0784 | 95% CI **(−0.04, 0.12)** |
| 3. Excluded? | 0 and 0.05 both lie inside | **Neither: the pilot cannot discriminate** |
| 4. Real study | dz = 0.05 ÷ 0.20 = 0.25; n = 7.84 ÷ 0.0625 = 125.44 | **126**; recruit 126 ÷ 0.8 = 157.5, so **158** (within 160) |
| 5. Auxiliary assumptions | the stakes keep the simulation active in persist blocks and release it in release blocks (a manipulation check is needed); the readout convention; the pilot's SD | named in the ceiling |

**Non-example.** Paragraph 5: 'The pilot found a positive difference, so it supports TFL's bias prediction.' The interval contains 0 as well as 0.05. A pilot asks which predictions are already excluded, and here none is.

## Practice — rebuilding the draft into the template

| Card 15 section | Prompt | Draft paragraph to repair | Your text |
|---|---|---|---|
| Positioning (ledger excerpt) | Which sub-question of Core 1.0's problem claim does CL2 serve? Is distinctness (CL8) at stake? | 1 | |
| Specification problem: entry | Section · anchor · edition · status by the status test (open or underdetermined?) · consequence | 2 | |
| Specification problem: witness | Which two renderings differ only in the point? | 3 | |
| Specification problem: dependency | A weight row on the Seminar 8 list: how many marks? Relative to what? | 1 | |
| Aims | Which settings will the programme separate? | — | |
| Renderings compared | In the rendering format; every number labelled | 3 | |
| Pilot check | From the worked example | 5 | |
| Proposed study | Design, manipulation check, n with attrition, within the Protocol Constraints | 6 | |
| Decision rule | The four-outcome rule; Δ fixed without the pilot; can each outcome occur at the planned n? | 7 | |
| Inference ceiling | Each outcome, Core and Exploratory separately | 8 | |
| Risks; what would end the programme | | — | |

**Sentence starter for the ceiling.** 'A result in category … would count against / for the … setting of [point], in this task, under [readout]; it would not show …'

## On your own — the Tarrowmere pilot

*Summary data invented for this course; hypothetical volunteers.*

- **Point.** How a persisting simulation and a newly formed one combine.
- **Shared rules (rendering conventions).** Weights 0.5/0.3/0.2; Input 0.4 on the probes; Minfo 0.5; a persisting simulation at 0.9; a newly formed simulation at 0.5; readout convention as on Card 15. **Replacement:** the persisting simulation replaces the newly formed one. **Averaging:** the two are averaged. Baseline blocks have no persisting simulation.
- **Outcome.** X calls in persisting-simulation blocks minus baseline blocks, within person.
- **Result.** 36 hypothetical volunteers; mean difference 0.05; SD 0.18. Planning figure: 20% expected loss.

Tasks: (1) each rendering's predicted difference; (2) SE, 95% CI and which predictions it excludes; (3) n to separate the two renderings, with the attrition allowance; (4) the budget consequence and one honest option.

| Step | Working | Result |
|---|---|---|
| Baseline F(t) | | |
| Replacement: F(t) and difference | | |
| Averaging: F(t) and difference | | |
| SE and 95% CI | | |
| Excluded? | | |
| dz, n, recruitment | | |
| Budget consequence; one honest option | | |

## Exit ticket

1. Suppose the Ruskholme pilot had had n = 100, with the same mean difference (0.04) and SD (0.20). Give the 95% interval and say which prediction, if any, it excludes.
2. The Ruskholme and Tarrowmere checks share one auxiliary assumption that no manuscript supplies. Name it.
3. With Castellane's Δ = 0.05, n = 126 and SD 0.20, what is the half-width of the 90% interval, and can the outcome 'counts against (smaller than Δ)' occur?

## Cards for this seminar

> **Card 8 (Convention 12) — Dependency rule.** Fix a background rendering and a consequence list. Mark point P and consequence C when changing only P's setting (to another admissible setting) changes C's status (holds, fails, vacuous). P's dependency count is its number of marks. Rank points by count. Equal counts share a rank, and any further ordering is a labelled judgement. A count of zero makes the point idle for that list and background. State the background and the list with every ranking. *Classroom convention: the manuscripts give no such rule.*

> **Card 6 (Conventions 9 and 10), the items used today.** CL2 Core 4.1: “As simulation persistence increases, interpretation and behavioral selection are expected to drift more strongly toward outcomes that remain congruent with the active simulation.” CL8 Core 4.5: “TFL is intended to remain distinguishable from uncertainty-only, arousal-only, and habit-based accounts.” In a rendering, a consequence holds, fails, or is vacuous (its condition cannot occur in that rendering). A directional consequence holds when the stated quantity moves in the stated direction for some change of the stated condition and never in the opposite direction; otherwise it fails. A consequence is rendering-invariant when it fails in no admissible rendering (show this with a proof sketch). It is rendering-dependent when it holds in one admissible rendering and fails in another (show this with a witness). *Classroom convention: the manuscripts give no such rule.*

> **From Card 3.** K6 Core 2.5: “Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window. A persistence threshold determines whether a simulation remains active into the next cycle. Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced, while conditions of revision determine how strongly contradiction redirects the active simulation.” A rendering is admissible when it satisfies every statement on the Constraint Sheet under the reading register. Every number in a rendering is a rendering convention, not a manuscript value: neither edition gives one. Cycles are numbered only. Default scales: Input(t), Minfo(t), Sim(t) and F(t) run from 0 to 1 as evidence or expectation for outcome X; readout X if F(t) > 0.5. *Classroom convention: the manuscripts give no such rule.*

> **From the reading register.** RR3: Core 2.5's “how strongly … contribute” allows any weight value, including zero. The positive-weight reading is reported wherever it changes a verdict. *Classroom convention: the manuscripts give no such rule.*

> **Arithmetic and rounding (Convention 22).** Carry unrounded values through a calculation. Report F(t), SE and interval limits to two decimals, giving a terminating third decimal where it decides a comparison (e.g. 0.075). Round a newly formed simulation to one decimal where a rendering says so. Always round n up. *Classroom convention: the manuscripts give no such rule.*

## Critique round — challenge cards

> **Defence moves (recalled from Master's 2).** Concede and narrow the claim; cite evidence (here: a location, a witness or a derivation); change the analysis (reclassify an entry, replace a witness, re-file a critique); hold the position with a reason. Changing a hypothesis, Δ, outcome or decision rule after a challenge so that the claim can no longer fail is post-hoc rescue, not a defence move. *Classroom convention: the manuscripts give no such rule.*

- **Card 1.** 'Your readout convention decides the answer.' *Target answer:* it fixes the size of each prediction, not which setting holds; both settings use it, and the ceiling names it (Core 4.4 and 4.6 leave observational renderings open). Move: concede and narrow.
- **Card 2.** 'Your n ignores attrition.' *Target answer:* 159 ÷ 0.8 = 198.75, so 199, over the cap; redesign or declare the study infeasible. Move: concede and change the analysis.
- **Card 3.** 'The pilot's 0.05 is closer to averaging's 0.04 than to replacement's 0.08, so averaging is favoured.' *Target answer:* both predictions lie inside the interval; a point estimate between them favours neither. Move: hold the position with a reason.
- **Card 4.** 'Just test 0.08 against 0; that needs only 40 volunteers.' *Target answer:* true (dz 0.444, n = 39.69, so 40), but both settings predict a positive difference, so that study cannot separate them; a narrowed aim must be stated as such. Move: hold the aim with a reason, or concede and narrow explicitly.
