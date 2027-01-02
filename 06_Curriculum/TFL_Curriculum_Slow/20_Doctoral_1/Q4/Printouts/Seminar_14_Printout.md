# Seminar 14 Printout — Testing a Critique
**Doctoral Year 1** · Specification Audit · **Quarter 4** · **3 hours**

Name: ______  Date: ______

## Opening problem

**Preparation question.** Compare every quotation in the Fenwright critique word for word with the manuscript.

| Quotation | Section the critique gives | Where the words really are | Words dropped or added |
|---|---|---|---|
| 1 | | | |
| 2 | | | |

**Prediction (in class).** For each critique below, which element of Card 14 do you expect to fail first? Drozdova ______ Fenwright ______ Quellbeck ______

## The three critiques (invented for this course)

### The Drozdova critique (by Dr Hanne Drozdova)

**Underdetermination critique: CL2 is not entailed.**

**Standard.** Determinacy for the purpose of Core 1.0's “bias interpretation under ambiguity”.

**Located premises.** Core 4.1 (CL2): “As simulation persistence increases, interpretation and behavioral selection are expected to drift more strongly toward outcomes that remain congruent with the active simulation.” Core 2.5: “Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window.”

**Demonstration.** Rendering D-1: weights 0.45/0.35/0.20; the call is read out from F(t) (X if F(t) > 0.5, not-X if F(t) < 0.5). Rendering D-2: weights 0.55/0.45/0; the call reports the input's lean (X if Input(t) > 0.5, not-X if Input(t) < 0.5). Test cycle in both: Input(t) = 0.45 and Minfo(t) = 0.5; compare a persisting simulation at 0.9 with a released one replaced by a new simulation at 0.5. In D-1, F(t) = 0.56 (X) with the persisting simulation and 0.48 (not-X) with the new one, so persistence drifts the call toward the simulation. In D-2 the call is not-X either way: no drift. Both renderings satisfy K1–K9.

**Conclusion.** CL2 holds in D-1 and fails in D-2, so it is rendering-dependent, and the “bias” part of Core 1.0's purpose cannot be settled from the Core.

**Scope.** The Core's CL2. The Exploratory Edition is not considered.

### The Fenwright critique (by Dr Lachlan Fenwright)

**Inconsistency critique: the Core both predicts and disowns group convergence.**

**Standard.** Consistency.

**Located premises.** Core 4.6: “This predicts measurable convergence of expectation or affect within groups exposed to a shared ambiguous situation, beyond what independent, uncoupled loops would produce.” Core 5.4: “it does not ... explain ... collective cognition”.

**Demonstration.** A framework that predicts group convergence thereby explains part of collective cognition, and a framework that does not explain collective cognition cannot predict group convergence. Every reading that satisfies the first passage violates the plain sense of the second.

**Conclusion.** The Core is inconsistent about collective phenomena.

**Scope.** The Core, and every claim TFL makes about groups.

### The Quellbeck note (unsigned)

**Closure critique: “affective support” is an undeclared quantity.**

**Standard.** Closure. Core 3.4: “It does not extend beyond the declared variables of sensory input, retrieved memory content, predictive simulation, affective intensity, integrated current state, and belief-based prior constraint.”

**Located premises.** Core 2.5: “Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced”. Core 3.3: “the point at which affective support is sufficient to carry a simulation forward”. Core 4.1: “When affective support attached to an active simulation increases while ambiguity is held constant, the model is expected to maintain that simulation across more successive windows and for longer durations.”

**Demonstration (closure row).** Quantity: affective support. Where used: Core 2.5, 3.3, 4.1, 4.2. Class: undeclared quantity. Reason: it is not among the six declared variables and not among the parameters Core 2.5 names, yet the passages treat it as a separate quantity that can increase, diminish and be sufficient.

**Conclusion.** The Core breaks its own closure condition.

**Scope.** Core 2.5, 3.3, 4.1 and 4.2, and every prediction that mentions affective support.

## Key idea

A **critique check** is verifying each element of a formal critique (locations, readings, the admissibility and design of its renderings, premises, scope) before accepting it. The **surviving core** is what a critique still demonstrates after a defective element is removed. A failed demonstration leaves a conclusion undemonstrated, not false. It also does not prove the opposite.

> **Card 14 (Convention 18) — Critique check.** Check every location and quotation word for word; the reading used, against the register; the admissibility of every rendering in the demonstration (K1–K9); that a witness varies one point only and that its consequence really differs; every premise; and the scope line. Then state the surviving core (what the critique still demonstrates once any defective element is removed) and, if its kind has changed, re-file it under the right kind. *Classroom convention: the manuscripts give no such rule.*

## Worked example — checking Drozdova

| Element | Result |
|---|---|
| Locations and quotations | Both verbatim and correctly located. |
| Reading | D-2's zero simulation weight is admissible only under RR3. The critique never names the reading. |
| Admissibility | D-1 is admissible. D-2 is admissible under RR3 and inadmissible under the positive-weight reading. A readout is an observational choice, not a Constraint Sheet statement. |
| One point varied? | **No.** The weights *and* the readout change. |
| Does the consequence differ because of the point? | D-1: F = 0.45 × 0.45 + 0.35 × 0.5 + 0.20 × 0.9 = 0.5575 (X) against 0.2025 + 0.175 + 0.10 = 0.4775 (not-X): drift. D-2: the call follows Input(t) = 0.45, not-X either way. With D-1's weights and D-2's readout: not-X either way. With D-2's weights and D-1's readout: F = 0.4725 either way (not-X). Either change alone removes the drift, so the difference cannot be attributed to the weight. |
| Premises | No hidden premise. |
| Scope line | Incomplete. No register reading is named; the point is not said to be open (Core 2.5 names the weights without values; Core 4.6 “parameter values”); 'not considered' is not a scope, since Exploratory 2.2 also leaves the weights unset (“assigns relative weight to Input(t), Minfo(t), and Sim(t)”). |

**Surviving core.** Repaired witness: D-1 against D-2′ (D-2's weights, D-1's readout from F(t)). D-1 gives 0.56 against 0.48: drift. D-2′ gives 0.47 against 0.47: no drift. **Under RR3** the conclusion survives (CL2 is rendering-dependent; the critique stays an underdetermination critique). **Under the positive-weight reading** D-2′ is inadmissible, no one-point witness exists, and CL2 holds in direction in every admissible rendering.

**Non-example.** 'Drozdova's witness changes two things at once, so her critique is refuted and CL2 is entailed.' The check stopped at the defect. A failed demonstration does not prove entailment, and under RR3 a repaired witness restores the conclusion.

**Support grid (optional): which change removes the drift?** Fill each cell with the call for the persisting simulation and for the new one.

| | Readout from F(t) | Readout from the input's lean |
|---|---|---|
| Weights 0.45/0.35/0.20 | | |
| Weights 0.55/0.45/0 | | |

## Practice — checking Fenwright

| Element | Check prompt | Your result |
|---|---|---|
| Locations | Which section is each quotation really from? | |
| Quotations | Does the assembled quotation say what the sentence says? Read the dropped words aloud. | |
| Reading | Once located correctly, are both passages in the same edition? | |
| Admissibility and witness | Are any renderings used? | |
| Premises | What does the critique assume about predicting and explaining? | |
| Scope line | Which edition and which claims does it name? Are they right? | |
| Surviving core, under which reading, and filed as … | | |

## On your own — checking and re-filing Quellbeck

1. Run Card 14 on the Quellbeck note, element by element.
2. State the surviving core.
3. Re-file it as a complete Card 13 critique with a new one-point witness on this background.

**Background (invented; every number is a rendering convention).** Persistence into t + 1 iff E(t) ≥ 4. An active simulation anticipates outcome X, and X carries a stake of 2 points. In the same cycle the display also shows an unrelated outcome Y, which carries a stake of 9 points. Nothing else differs.

| | Rendering 1 | Rendering 2 |
|---|---|---|
| What E(t) is attached to | | |
| E(t) this cycle | | |
| Persists into t + 1? | | |
| Consequence, and for which purpose | | |

## Exit ticket

1. Drozdova's scope line says 'The Exploratory Edition is not considered.' Give the Exploratory part of a correct scope line in one sentence, with a section.
2. Which element of Card 14 fails first in the Fenwright critique, and which element fails first in the Quellbeck note?
3. After the repair, D-2′ gives F = 0.47 in both comparisons. Under which reading is D-2′ inadmissible, and what does that do to the surviving core?

## Cards for this seminar

> **Card 1 (Conventions 1 and 2) — Audit entry and status test.** An audit entry gives, in this order: Section · Anchor (the exact words, at most 25, in quotation marks) · Edition · Status (declared, open, excluded or underdetermined, by the status test) · Consequence (which part of the stated purpose cannot be settled unless the point is fixed, or 'none for this purpose'). Status test, applied in order. (1) Excluded: a passage places the point outside what the edition explains or specifies. (2) Declared: a passage commits the edition to one answer, in prose or in a definition table, so every admissible rendering must agree. (3) Open: the edition leaves the point unfixed and a passage says so: it names the point as a parameter without a value (Core 2.5), lists it or a class containing it among permitted adaptations (Core 4.6), says it is not fixed (Core 4.4, 4.6), says a formula commits to nothing beyond the prose (Core 2.5), or calls it an open problem (Exploratory 5.0). (4) Underdetermined: the edition uses or needs the point, no passage acknowledges it as unfixed, and two admissible renderings can differ on it with a different consequence (from Seminar 4, shown by a witness). A point the edition neither uses nor needs is silent and is not an entry. Give the status separately for each edition. Where a passage has two plain readings, state both, classify under each, and name the reading adopted. *Classroom convention: the manuscripts give no such rule.*

> **Card 13 (Convention 17) — Formal critique.** A formal critique gives, in this order: Standard (consistency, determinacy for a named purpose, closure, or derivability) · Located premises (sections with verbatim anchors) · Demonstration (an inconsistency analysis, a witness with its consequence for the named purpose, a closure row, or a derivation audit) · Conclusion · Scope line (the edition, the claims affected and not affected, and any register reading used). An objection about TFL's evidential standing is a status objection; an objection about style is a complaint. Neither is a formal critique. *Classroom convention: the manuscripts give no such rule.*

> **Card 4 (Convention 7) — Witness.** A witness for a point: two admissible renderings that differ only in their setting of that point; one input sequence; the trace of each, cycle by cycle; the consequence on which they differ; and the Constraint Sheet statements both satisfy. A witness shows that the specification leaves a point undecided. It does not show that the point matters (Seminar 8), or that either setting is true. *Classroom convention: the manuscripts give no such rule.*

> **Card 3 (Conventions 5 and 6) — Core Constraint Sheet, admissibility, rendering format.**
> - K1 Core 2.1 (first table, Role column): Input(t), Minfo(t), Sim(t): “Integration input”; E(t): “Persistence control only — not an integration input”; F(t): “Output of integration”; belief prior: “Cross-cycle constraint, not a momentary variable”.
> - K2 Core 2.2: “At each cycle, sensory evidence is sampled, relevant memory is brought forward, affective intensity is registered, a predictive simulation is formed, and these elements are integrated into the current state. The resulting state is then propagated forward as a prior that conditions subsequent simulation and updating.”
> - K3 Core 2.3: “Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting.”
> - K4 Core 2.4: “Belief is treated as an affectively stabilized structural prior that constrains memory retrieval and simulation generation under ambiguity. It does not function as an independent stage within each cycle, but as a directional constraint on what retrieved content is reinstated and which simulations are preferentially sustained when input remains underdetermined.”
> - K5 Core 2.5: “F(t) = Integration[Input(t), Minfo(t), Sim(t)]” · “Affective state is deliberately absent from this relation.” · “Persistence of Sim(t) into the next cycle depends on E(t)”
> - K6 Core 2.5: “Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window. A persistence threshold determines whether a simulation remains active into the next cycle. Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced, while conditions of revision determine how strongly contradiction redirects the active simulation.”
> - K7 Core 3.4: “It does not extend beyond the declared variables of sensory input, retrieved memory content, predictive simulation, affective intensity, integrated current state, and belief-based prior constraint.”
> - K8 Core 3.4 (table and last paragraph): “Strong affective support tends to keep a simulation active across cycles.” · “Mismatch can trigger revision or release of the active simulation.” · “As contradiction intensifies, the active simulation becomes more likely to be revised or let go.” · “The framework remains coherent only if its defining conditions are preserved: bounded cycles, distinguishable simulation content, affective persistence, belief-constrained interpretation under ambiguity, and the possibility of contradiction-driven revision or release.”
> - K9 Core 4.6: “Adaptations are not permitted if they eliminate fixed temporal windows, content-identifiable simulation, affective persistence, belief-constrained retrieval, contradiction-driven updating or suppression, or meaningful comparison against uncertainty-only, arousal-only, and habit-based alternatives.” Its last item is a research-rendering condition.
>
> A rendering is admissible when it satisfies every statement on the Constraint Sheet under the reading register. The sheet is a classroom selection of the Core's mechanism statements. The predictions of Core 3.2, 4.1 and 4.2 are not on it: they are consequences, checked in Seminar 6. Renderings satisfy “bounded cycles” and “fixed temporal windows” by numbering their cycles.
>
> Rendering format: a rendering states, for cycles t = 1, 2, 3, …: the integration rule; how a simulation is formed; how E(t) is set; the persistence rule (the threshold and what it is compared with); the fading rule; the revision rule; the belief-prior rule; the readout. Every number in it is a rendering convention, not a manuscript value: neither edition gives one. Cycles are numbered only; no rendering gives them a length or a duration. Default scales: Input(t), Minfo(t), Sim(t) and F(t) run from 0 to 1 as evidence or expectation for outcome X (1 = X certain, 0 = not-X certain, 0.5 = no lean); ambiguity a(t) = 1 − |2·Input(t) − 1|; mismatch m(t) = |Sim(t) − Input(t)|; E(t) is a non-negative number; readout: X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5. *Classroom convention: the manuscripts give no such rule.*

> **Card 6 (Conventions 9 and 10) — Consequence List and consequence status.** A classroom selection of eight statements:
> - CL1 Core 4.1: “When affective support attached to an active simulation increases while ambiguity is held constant, the model is expected to maintain that simulation across more successive windows and for longer durations.” Renderings in this course check only the “more successive windows” clause, because cycles have no durations.
> - CL2 Core 4.1: “As simulation persistence increases, interpretation and behavioral selection are expected to drift more strongly toward outcomes that remain congruent with the active simulation.”
> - CL3 Core 4.1: “When contradiction intensifies, the model is expected to reduce the continuity of the active simulation unless belief and affective support maintain reinterpretation, in which case the loop shifts toward simulation revision rather than simple disappearance.”
> - CL4 Core 4.2: “Stronger priors are expected to channel retrieval toward memory content that remains consistent with the established belief structure.”
> - CL5 Core 4.2: “Under the same ambiguous input, active simulations are expected to shift toward outcomes that preserve belief-consistent continuity.”
> - CL6 Core 4.2: “Stronger priors are expected to preserve interpretation against mild contradiction, while stronger contradiction redirects the loop toward revision or suppression depending on the remaining affective support behind the active simulation.”
> - CL7 Core 3.2: “reentry is expected to depend on the affective intensity attached to the earlier simulation together with the degree of cue overlap at reactivation.”
> - CL8 Core 4.5: “TFL is intended to remain distinguishable from uncertainty-only, arousal-only, and habit-based accounts.”
>
> In a rendering, a consequence holds, fails, or is vacuous (its condition cannot occur in that rendering). A directional consequence holds when the stated quantity moves in the stated direction for some change of the stated condition and never in the opposite direction; otherwise it fails. A consequence is rendering-invariant when it fails in no admissible rendering (show this with a proof sketch). It is rendering-dependent when it holds in one admissible rendering and fails in another (show this with a witness). Report vacuity wherever it occurs; vacuity alone does not make a consequence dependent. *Classroom convention: the manuscripts give no such rule.*

> **Card 7 (Convention 11) — Consistency and precedence.** Two passages are consistent when some reading, or some admissible rendering, satisfies both. Record the consistency witness and its reading cost (the plain sense it strains). They are inconsistent when every reading that satisfies one violates the plain sense of the other. Precedence (classroom convention): when two passages of one edition conflict, prose that defines or restricts a variable's role governs a table offered as a restatement or an illustration; for any claim made as TFL's, the Core governs the Exploratory Edition. Precedence never decides what the Exploratory Edition itself claims, and the conflict is still recorded as a finding. The manuscripts give no precedence rule, only hints: “The table below restates each element's operational definition and functional role for reference” (Core 2.1); the column heading “Illustrative description” (Core 2.1, second table); “These boundary conditions rest on four structural requirements, restated here for direct reference” (Core 3.4); “This compact form is offered only as a notational summary of what the preceding subsections already state in full.” (Core 2.5). *Classroom convention: the manuscripts give no such rule.*

> **Reading register (Convention 4).**
> - RR1: Core 2.5's “depends on E(t)” says persistence varies with E(t) but not in which direction. The direction comes from the Core 3.4 table (“Strong affective support tends to keep a simulation active across cycles.”): no admissible persistence rule makes a simulation less likely to persist when affective support rises.
> - RR2: Core 3.4's “the possibility of contradiction-driven revision or release” and Core 4.6's “contradiction-driven updating or suppression” are kept when at least one of the named outcomes can occur. The both-possible reading is reported wherever it changes a verdict.
> - RR3: Core 2.5's “how strongly … contribute” allows any weight value, including zero. The positive-weight reading is reported wherever it changes a verdict.
> - RR4: In the Core, “simulation strength” is a description defined through persistence and influence (Core 5.1), not a separate state variable. A rendering may compute it, but may not use it as an extra quantity that drives persistence.
> - RR5: Where a consequence names ambiguous input, “ambiguous” means input the rendering's own rule treats as underdetermined (Core 2.4). Where a consequence names no input condition, it is checked for all inputs.
>
> An answer that argues the alternative reading earns full credit when it states the reading and follows it correctly. *Classroom convention: the manuscripts give no such rule.*

## Critique round — challenge cards for your H13 critique

> **Defence moves (recalled from Master's 2).** Concede and narrow the claim; cite evidence (here: a location, a witness or a derivation); change the analysis (reclassify an entry, replace a witness, re-file a critique); hold the position with a reason. Changing a hypothesis, Δ, outcome or decision rule after a challenge so that the claim can no longer fail is post-hoc rescue, not a defence move. *Classroom convention: the manuscripts give no such rule.*

- **Card 1.** 'Your rendering without a store is inadmissible: Core 3.2 requires reentry.' *Target answer:* Core 3.2's reentry sentence is a consequence (CL7), not a Constraint Sheet statement; the rendering satisfies K1–K9, and CL7 is vacuous in it (Card 6). Move: hold the position with a reason.
- **Card 2.** 'Your two renderings differ in more than the store.' *Target answer:* compare the rule lists line by line; if anything else differs, replace the witness. Move: change the analysis, or cite evidence if the lists match.
- **Card 3.** 'Your scope line says the Exploratory Edition is unaffected, but Exploratory 2.3 says content “can remain latent”.' *Target answer:* Exploratory 2.3 and 3.5 partly declare a store, so for that edition the point is partly settled; say so. Move: concede and narrow.
- **Card 4.** 'The store point is merely open, because Core 4.6 lists “retrieval functions” among permitted adaptations.' *Target answer:* retrieval functions concern how stored content is brought forward; whether a released simulation is kept at all, and with what intensity, is structural and unacknowledged. Move: hold the position with a reason (the status test, in order).
