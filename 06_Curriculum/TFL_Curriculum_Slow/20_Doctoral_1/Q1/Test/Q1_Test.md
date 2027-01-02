# Quarter 1 Test — Reading the Specification
**Doctoral Year 1** · Specification Audit · **Quarter 1** · **120 minutes** · **30 points**

Name: ______  Date: ______

Read the Gorsewick file, then answer all six items; clean copies of both editions and a calculator are permitted, and the cards you need are printed at the end of the paper.

## The Gorsewick rendering file

*Invented for this course; not a summary of any published model. Prepared by the Gorsewick modelling group.*

**Part A — The task.** A sluice keeper reads the river gauge at each cycle and calls whether X = 'the water rises at the next reading'. Input(t) is the gauge trend on the 0–1 scale (1 = clearly rising, 0 = clearly falling, 0.5 = no trend). Each cycle carries a flood-risk stake from the lock schedule, between 1 and 8. Cycles are numbered t = 1, 2, 3, …; the file gives them no length. The group states its aim as 'to render TFL for the sluice call and to audit our rendering against the Core'.

**Part B — Rules page** (as the file states them).

- **R1 Integration.** 'F(t) = 0.4·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t) + 0.1 × (E(t) ÷ 8), where 8 is the largest stake value on the schedule. The weights 0.4, 0.3 and 0.2 are the TFL weights, taken from the Core.'
- **R2 Formation.** 'Each cycle the keeper forms a fresh expectation. When the trend is unclear (a(t) ≥ 0.6) it is half-way between the last current state and the belief value; when the trend is clear it equals the last current state; either way it is given to one decimal. If an expectation is still running from the last cycle, the running one is used and the fresh one is set aside.'
- **R3 Affect.** 'E(t) is the stake value for the cycle.'
- **R4 Persistence.** 'The active simulation persists while F(t) ≥ 0.6.'
- **R5 Fading.** 'No fading beyond the schedule.'
- **R6 Revision.** 'Once the current state is computed, if the mismatch m(t) is 0.5 or more, the expectation is replaced by the gauge trend.'
- **R7 Belief.** 'Belief value 0.7, favouring a rise, fixed for the season. When the trend is unclear (a(t) ≥ 0.6) it sets what is recalled (Minfo(t) = 0.7; otherwise the record value 0.5) and enters formation (R2).'
- **R8 Readout.** 'X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5.'
- **Variant G-b** (used in the file's second run). 'Belief enters as a fourth integration input with weight 0.1, and the input weight falls to 0.3.'

**Part C — Glossary.**

| Term | The file's definition |
|---|---|
| current state | 'F(t), the keeper's overall reading of the river at the cycle' |
| readiness level | 'how ready the keeper is to keep an expectation going, scored 0–3 from the shift log; an expectation persists only if both E(t) and the readiness level are high enough' |
| surprise index | 'how far the gauge trend departs from what the active expectation anticipated' |
| lever pull | 'the keeper opening the sluice gate, recorded at the end of each cycle' |
| prior firmness | 'how strongly the keeper's standing expectation of a rise pulls recall and fresh expectations when the trend is unclear' |
| strength meter reading | 'the strength of the active simulation, read directly from the simulation at each cycle by the strength meter' |

**Part D — Audit annex** (the group's own entries; anchors are offered as the manuscript's exact words).

| Entry | Section | Anchor | Edition | Status | Consequence |
|---|---|---|---|---|---|
| G-1 | Core 5.4 | 'neurotransmitter systems' | Core | underdetermined | 'the file cannot say which chemistry drives the keeper's affect' |
| G-2 | Core Abstract | 'Loops in different individuals become partially coupled' | Core | declared | 'the keeper and the lock crew come to share expectations' |
| G-3 | Core 2.4 | 'belief is a slow filter' | Core | open | 'bias: the file chooses how the filter works' |
| G-4 | Core 2.5 | 'Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced' | Core | open | (none given) |
| G-5 | Core 5.4 | 'Nor does it prescribe therapeutic methods, behavioral interventions, or clinical protocols.' | Core | excluded | (none given) |

## Items

**1.** Repair annex entries G-1, G-2 and G-3. For each, say what is wrong and give the corrected entry, with the Core's and the Exploratory's statuses given separately wherever they differ. *(6 points)*

**2.** (a) Write the purpose statement for an audit of the Gorsewick file as a rendering of the Core, quoted with its section. (b) Write the consequence lines that G-4 and G-5 lack. *(4 points)*

**3.** Give the closure class of each of five glossary terms — readiness level, surprise index, lever pull, prior firmness, strength meter reading — with a reason for each, citing both editions where their wording decides the class. Then write the rule for one term you classify as derived, on the default scales. *(6 points)*

**4.** (a) Judge rule R1 against the Constraint Sheet, naming every statement it breaks. (b) Judge rule R4 in the same way. (c) The file calls 0.4, 0.3 and 0.2 'the TFL weights, taken from the Core'. Correct the claim, quoting the passages that decide it. *(6 points)*

**5.** The file is corrected: R1 becomes F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t); R4 becomes 'the active simulation persists into the next cycle exactly when E(t) ≥ 4'; R7 is unchanged, so the prior acts on retrieval and formation only (call this setting P-1). On the sequence Input 0.5, 0.45, 0.55, 0.5 (all treated as ambiguous) with stake values 3.5, 3.5, 5, 2, a belief-congruent simulation at 0.7 is formed at t = 1. Construct a second admissible setting, P-2, identical except that the prior also acts on "which simulations are preferentially sustained" (Core 2.4) through the persistence rule. Trace the t = 1 simulation under both settings (for each cycle: m(t), E(t), the threshold that applies, carried or not) and give its run under each. Name the Constraint Sheet statements both settings satisfy, the status of the point in the Core, and the consequence for Core 1.0's purpose. *(6 points)*

**6.** Judge Variant G-b against the Constraint Sheet: name the statements it breaks and say why. *(2 points)*

---

## Cards

- **Card 1 — Audit entry and status test**
  *Classroom convention: the manuscripts give no such rule.*
- **Audit entry.** An audit entry gives, in this order: Section · Anchor (the exact words, at most 25, in quotation marks) · Edition · Status (declared, open, excluded or underdetermined, by the status test) · Consequence (which part of the stated purpose cannot be settled unless the point is fixed, or 'none for this purpose'). The default purpose for the Core is Core 1.0's structural problem.
- **Status test.** Apply in order. (1) Excluded: a passage places the point outside what the edition explains or specifies. (2) Declared: a passage commits the edition to one answer, in prose or in a definition table, so every admissible rendering must agree. (3) Open: the edition leaves the point unfixed and a passage says so: it names the point as a parameter without a value (Core 2.5), lists it or a class containing it among permitted adaptations (Core 4.6), says it is not fixed (Core 4.4, 4.6), says a formula commits to nothing beyond the prose (Core 2.5), or calls it an open problem (Exploratory 5.0). (4) Underdetermined: the edition uses or needs the point, no passage acknowledges it as unfixed, and two admissible renderings can differ on it with a different consequence (shown by a witness). A point the edition neither uses nor needs is silent and is not an entry. Give the status separately for each edition. Where a passage has two plain readings, state both, classify under each, and name the reading adopted.

- **Card 2 — Closure classes**
  *Classroom convention: the manuscripts give no such rule.*
- Classify every quantity a passage uses as: declared variable (Input(t), Minfo(t), Sim(t), E(t), F(t), the belief prior); parameter (a dimension named in Core 2.5); derived quantity (give the rule that defines it from declared variables); observational term (something measured or done, whose link to the variables is left to observational renderings, Core 4.4, 4.6); or undeclared quantity (none of these: a finding under Core 3.4 and Exploratory 3.6).

- **Card 3 — Core Constraint Sheet and admissibility; rendering format and default scales**
  *Classroom convention: the manuscripts give no such rule. The sheet is a classroom selection of the Core's mechanism statements.*
- **K1** Core 2.1 (first table, Role column): Input(t), Minfo(t), Sim(t): "Integration input"; E(t): "Persistence control only — not an integration input"; F(t): "Output of integration"; belief prior: "Cross-cycle constraint, not a momentary variable".
- **K2** Core 2.2: "At each cycle, sensory evidence is sampled, relevant memory is brought forward, affective intensity is registered, a predictive simulation is formed, and these elements are integrated into the current state. The resulting state is then propagated forward as a prior that conditions subsequent simulation and updating."
- **K3** Core 2.3: "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting."
- **K4** Core 2.4: "Belief is treated as an affectively stabilized structural prior that constrains memory retrieval and simulation generation under ambiguity. It does not function as an independent stage within each cycle, but as a directional constraint on what retrieved content is reinstated and which simulations are preferentially sustained when input remains underdetermined."
- **K5** Core 2.5: "F(t) = Integration[Input(t), Minfo(t), Sim(t)]" · "Affective state is deliberately absent from this relation." · "Persistence of Sim(t) into the next cycle depends on E(t)"
- **K6** Core 2.5: "Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window. A persistence threshold determines whether a simulation remains active into the next cycle. Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced, while conditions of revision determine how strongly contradiction redirects the active simulation."
- **K7** Core 3.4: "It does not extend beyond the declared variables of sensory input, retrieved memory content, predictive simulation, affective intensity, integrated current state, and belief-based prior constraint."
- **K8** Core 3.4 (table and last paragraph): "Strong affective support tends to keep a simulation active across cycles." · "Mismatch can trigger revision or release of the active simulation." · "As contradiction intensifies, the active simulation becomes more likely to be revised or let go." · "The framework remains coherent only if its defining conditions are preserved: bounded cycles, distinguishable simulation content, affective persistence, belief-constrained interpretation under ambiguity, and the possibility of contradiction-driven revision or release."
- **K9** Core 4.6: "Adaptations are not permitted if they eliminate fixed temporal windows, content-identifiable simulation, affective persistence, belief-constrained retrieval, contradiction-driven updating or suppression, or meaningful comparison against uncertainty-only, arousal-only, and habit-based alternatives." Its last item concerns how a study is set up, not a single rendering.
- **Admissibility.** A rendering is admissible when it satisfies every statement on the Constraint Sheet under the reading register. Renderings satisfy bounded cycles and fixed temporal windows by numbering their cycles. **Rendering format:** the integration rule; how a simulation is formed; how E(t) is set; the persistence rule; the fading rule; the revision rule; the belief-prior rule; the readout — every number a rendering convention. **Default scales:** Input(t), Minfo(t), Sim(t), F(t) from 0 to 1 as evidence or expectation for X (0.5 = no lean); a(t) = 1 − \|2·Input(t) − 1\|; m(t) = \|Sim(t) − Input(t)\|; recurrence count = the number of cycles in which a content label is active; E(t) a non-negative number; readout X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5.
- **Reading register.** RR1: Core 2.5's 'depends on E(t)' says persistence varies with E(t) but not in which direction. The direction comes from the Core 3.4 table ('Strong affective support tends to keep a simulation active across cycles.'): no admissible persistence rule makes a simulation less likely to persist when affective support rises. RR4: In the Core, 'simulation strength' is a description defined through persistence and influence (Core 5.1), not a separate state variable. A rendering may compute it, but may not use it as an extra quantity that drives persistence.

- **Card 4 — Witness**
  *Classroom convention: the manuscripts give no such rule.*
- **Witness.** A witness for a point: two admissible renderings that differ only in their setting of that point; one input sequence; the trace of each, cycle by cycle; the consequence on which they differ; and the Constraint Sheet statements both satisfy. A witness shows that the specification leaves a point undecided. It does not show that the point matters, or that either setting is true.
