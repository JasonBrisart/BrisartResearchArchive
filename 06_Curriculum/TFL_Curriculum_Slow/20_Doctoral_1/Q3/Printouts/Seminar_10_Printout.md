# Seminar 10 Printout — Rivals as Specifications
**Doctoral Year 1** · Specification Audit · **Quarter 3** · **3 hours**

Name: ______  Date: ______

## Opening problem

Preparation question: for each of Exploratory 3.7's three descriptions (the system that "simply carries generic uncertainty forward", the one "merely aroused without any content-specific memory", the one "only repeating a habituated response"), write what that system would do when stakes rise while ambiguity is held constant. Then write what a TFL rendering whose affective support is tied to the simulated outcome would do.

## Key idea

A **rival specification** is a TFL background rendering with its persistence or recurrence driver replaced as Exploratory 3.7 describes the family. Its relation to TFL is **nested** (it is itself an admissible rendering), **adjacent** (exactly one forbidden change away from an admissible rendering) or **disjoint** (neither). Count changes by what the rival removes, reverses or adds against the sheet, not by the number of sheet statements it breaks.

If an admissible rendering reproduces the rival, no design can separate TFL as such from it. Distinctness then holds only for a class of renderings, fixed by a premise:
- **separability premise:** affective support can vary while ambiguity is held constant (presupposed by Core 4.1's "while ambiguity is held constant"; declared by no mechanism statement);
- **content-tie premise:** affective support is attached to the simulation's content rather than registered as generic arousal (Core 4.1's final paragraph states this as the intended reading; Core 2.1 defines E(t) as "the felt intensity attached to the current cycle").

A **discriminating consequence** holds in every admissible rendering of the stated class and fails in the rival, for a stated design.

All three sketches are invented for this course and are not summaries of any published theory. Every number in them is a rendering convention.

## Table 1 — the Maunsby background (an orchard keeper's frost call; X = 'frost forms before the next reading')

| Rule | Maunsby background |
|---|---|
| Integration | F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t) |
| Formation | The task cue forms the simulation under test at t = 1 with the value the design states. When no simulation is active, a new one forms: under ambiguity (a(t) ≥ 0.6), (Input(t) + 0.6) ÷ 2, rounded to one decimal; under clear input, Input(t) rounded to one decimal |
| How E(t) is set | E(t) = the stake value, in points, attached to the outcome the active simulation anticipates |
| Persistence | the active simulation is carried into cycle t + 1, content unchanged, iff E(t) ≥ 4 |
| Fading | none beyond the persistence rule: E(t) is read from the stake schedule on every cycle |
| Revision | if m(t) ≥ 0.5 the simulation is revised: its content becomes Input(t) (this rule does not use E(t)) |
| Belief prior | value 0.6 favouring X; acts only when a(t) ≥ 0.6: retrieval returns Minfo(t) = 0.6 (otherwise the record value 0.5), and formation uses it as above; it does not change within a run |
| Readout | X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5 |

## Worked example — the Maunsby sketch (uncertainty-only)

Sketch: the background with the persistence rule replaced by 'the active simulation persists into t + 1 iff a(t) ≥ 0.6'. No affect variable.

1. **Admissibility.** Inadmissible: persistence no longer depends on E(t) (K5), and affective persistence is removed (K8, K9).
2. **Relation.** One change (the persistence driver becomes ambiguity), which removes one defining condition. K5 and K9 fail for the same reason. **Adjacent.**
3. **Admissible twin.** The background with E(t) = 10 × a(t) and persistence iff E(t) ≥ 6 (call it M-a). E(t) ≥ 6 exactly when a(t) ≥ 0.6, and every other rule is shared, so M-a predicts what Maunsby predicts for every input sequence.
4. **Premise.** In M-a, support cannot change while ambiguity is fixed (CL1 vacuous). The separability premise excludes M-a.
5. **Discriminating consequence and design.** Class: renderings satisfying the separability premise, with stakes moving E(t). With ambiguity fixed, raising stakes never shortens persistence and over some range lengthens it; Maunsby ignores stakes. Design: Input 0.4 on cycles 1–3 (a = 0.8), a simulation for X at 0.7 formed at t = 1 (m = 0.3), stakes 7 versus 2.

| Rendering, stake | t = 1 | t = 2 | t = 3 | Run |
|---|---|---|---|---|
| Background, stake 7 | Minfo 0.6, Sim 0.7, F 0.52 (X); persists | F 0.52 (X) | F 0.52 (X) | 3 |
| Background, stake 2 | F 0.52 (X); released | new Sim 0.5, F 0.48 (not-X) | F 0.48 (not-X) | 1 |
| Maunsby, either stake | F 0.52 (X); persists | F 0.52 (X) | F 0.52 (X) | 3 |
| M-a, either stake | F 0.52 (X); E 8, persists | F 0.52 (X) | F 0.52 (X) | 3 |

Positioning line: 'Uncertainty-only (Maunsby): adjacent; TFL is distinguishable from it only for renderings that satisfy the separability premise.'

**Not a discriminating consequence:** 'TFL is distinct from the Maunsby account because TFL has a variable called E(t).' M-a has a variable called E(t) and predicts exactly what Maunsby predicts.

## Practice — Table 2, the Neskeld sketch (arousal-only)

The Maunsby background with E(t) replaced by a generic arousal level G(t): one value per cycle, the same whatever the simulation anticipates. G(t) = 2 on a cycle with no salient event before it; G(t) = 6 on a cycle preceded by a salient event (a loud noise, a climb of stairs). The active simulation persists into t + 1 iff G(t) ≥ 4 and keeps its content. Nothing ties G(t) to the content.

**Relation worksheet**

| Rule replaced | Sheet statements broken | Changes counted | Relation | Admissible twin? | Premise that excludes the twin | Design |
|---|---|---|---|---|---|---|
| | | | | | | |

**Design:** stakes fixed at 3 points; Input 0.4 on cycles 1–3; a simulation for X at 0.7 formed at t = 1. Condition R: rest. Condition S: a climb of stairs before each of cycles 1–3.

| Rendering, condition | Calls at t = 1, 2, 3 (with F) | Run |
|---|---|---|
| Neskeld, R | | |
| Neskeld, S | | |
| Background (E = stake 3), R | | |
| Background (E = stake 3), S | | |

Positioning line: ______________________________________________

## On your own — Table 3, the Orwinstead sketch (habit-based)

The Maunsby background with two rules replaced. (1) Persistence and recurrence: each content has a repetition count k, raised by 1 on each cycle it is active; once k ≥ 3, the content recurs at the next cycle and at every cycle after that. There is no affect variable. (2) The revision rule is removed: contradicting input changes neither the content nor its recurrence. In the design, the cue keeps the content active on cycles 1–3.

(a) Admissibility, with the sheet statements. (b) The relation, with the changes counted. (c) A discriminating consequence, with the premise it needs or 'none'. (d) A design with computed predictions, using the Maunsby background as the TFL comparison. (e) One design that would not discriminate, and why.

| Test input on cycles 4–6 (a simulation for X at 0.9 active on cycles 1–3; Input 0.9; stake 6) | Maunsby background: cycles of 4–6 with the original content active | Orwinstead: cycles of 4–6 with the original content active |
|---|---|---|
| 0.9 | | |
| 0.6 | | |
| 0.1 | | |

## Exit ticket

1. The Maunsby sketch is changed so that persistence needs a(t) ≥ 0.8. Write the admissible rendering that reproduces it, and name the premise that rendering violates.
2. In the Neskeld design, why must stakes be held fixed?
3. Under strong contradiction, Orwinstead and the Maunsby background both call not-X on cycles 4–6. What must a study record to separate them?

## Critique round

Present your Orwinstead analysis. Answer the card a critic reads you, and name your defence move. The round is not scored.

**Challenge cards**
1. 'Distinctness is a fact about TFL, not about premises.'
2. 'Nesting means the rival is right.'
3. 'Orwinstead breaks K5, K8 and K9, so it is three changes away, not two.'

**For critics — target answers (read only after the author has replied)**
1. Hold the position with a reason, citing evidence: M-a is admissible and equivalent to Maunsby, and Neskeld is itself admissible, so distinctness holds only for a class fixed by a premise; for Orwinstead the premise is 'none'.
2. Hold the position with a reason: nesting says the specification contains the rival as one admissible rendering; it says nothing about which rendering describes any system. It shows that distinctness from arousal-only accounts rests on the content-tie premise.
3. Cite evidence (the counting note): the three statements fail for two reasons (affective persistence removed; contradiction handling removed), so two changes, and disjoint either way.

## Cards

> **Card 10 — Positioning relations (Convention 14, Seminar 10).** A rival specification is a TFL background rendering with its persistence or recurrence driver replaced as Exploratory 3.7 describes the family. Nested: the rival is itself an admissible TFL rendering. Adjacent: it is obtained from an admissible rendering by exactly one change the Constraint Sheet forbids. Disjoint: neither. A discriminating consequence holds in every admissible TFL rendering of a stated class and fails in the rival for a stated design. Name the premise that defines the class (e.g., the separability premise or the content-tie premise), or say that none is needed.
> *Counting note (part of this convention).* Count one change for each element the rival removes, reverses or adds against the Constraint Sheet: one of Core 3.4's five defining conditions (bounded cycles, distinguishable simulation content, affective persistence, belief-constrained interpretation under ambiguity, the possibility of contradiction-driven revision or release) removed or reversed, or any other sheet violation (for example, affect entering integration, or the prior acting as a stage within a cycle). List every statement a change breaks as evidence; statements broken by the same change count once.
> *Classroom convention: the manuscripts give no such rule.*

> **Card 3 — Core Constraint Sheet, admissibility and rendering format (Conventions 5–6, Seminar 3).**
> - K1 Core 2.1 (first table, Role column): Input(t), Minfo(t), Sim(t): "Integration input"; E(t): "Persistence control only — not an integration input"; F(t): "Output of integration"; belief prior: "Cross-cycle constraint, not a momentary variable".
> - K2 Core 2.2: "At each cycle, sensory evidence is sampled, relevant memory is brought forward, affective intensity is registered, a predictive simulation is formed, and these elements are integrated into the current state. The resulting state is then propagated forward as a prior that conditions subsequent simulation and updating."
> - K3 Core 2.3: "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting."
> - K4 Core 2.4: "Belief is treated as an affectively stabilized structural prior that constrains memory retrieval and simulation generation under ambiguity. It does not function as an independent stage within each cycle, but as a directional constraint on what retrieved content is reinstated and which simulations are preferentially sustained when input remains underdetermined."
> - K5 Core 2.5: "F(t) = Integration[Input(t), Minfo(t), Sim(t)]" · "Affective state is deliberately absent from this relation." · "Persistence of Sim(t) into the next cycle depends on E(t)"
> - K6 Core 2.5: "Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window. A persistence threshold determines whether a simulation remains active into the next cycle. Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced, while conditions of revision determine how strongly contradiction redirects the active simulation."
> - K7 Core 3.4: "It does not extend beyond the declared variables of sensory input, retrieved memory content, predictive simulation, affective intensity, integrated current state, and belief-based prior constraint."
> - K8 Core 3.4 (table and last paragraph): "Strong affective support tends to keep a simulation active across cycles." · "Mismatch can trigger revision or release of the active simulation." · "As contradiction intensifies, the active simulation becomes more likely to be revised or let go." · "The framework remains coherent only if its defining conditions are preserved: bounded cycles, distinguishable simulation content, affective persistence, belief-constrained interpretation under ambiguity, and the possibility of contradiction-driven revision or release."
> - K9 Core 4.6: "Adaptations are not permitted if they eliminate fixed temporal windows, content-identifiable simulation, affective persistence, belief-constrained retrieval, contradiction-driven updating or suppression, or meaningful comparison against uncertainty-only, arousal-only, and habit-based alternatives." Its last item is a research-rendering condition (Convention 8).
>
> A rendering is admissible when it satisfies every statement on the Constraint Sheet under the reading register. The sheet is a classroom selection of the Core's mechanism statements. The predictions of Core 3.2, 4.1 and 4.2 are not on it: they are consequences, checked in Seminar 6. Renderings satisfy "bounded cycles" and "fixed temporal windows" by numbering their cycles; no length is ever given or discussed.
> Rendering format: a rendering states, for cycles t = 1, 2, 3, …: the integration rule; how a simulation is formed; how E(t) is set; the persistence rule (the threshold and what it is compared with); the fading rule; the revision rule; the belief-prior rule; the readout. Every number in it is a rendering convention, not a manuscript value: neither edition gives one. Cycles are numbered only; no rendering gives them a length or a duration. Default scales: Input(t), Minfo(t), Sim(t) and F(t) run from 0 to 1 as evidence or expectation for outcome X (1 = X certain, 0 = not-X certain, 0.5 = no lean); ambiguity a(t) = 1 − |2·Input(t) − 1|; mismatch m(t) = |Sim(t) − Input(t)|; E(t) is a non-negative number; readout: X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5.
> *Classroom convention: the manuscripts give no such rule.*

> **Card 6 — Consequence List and the directional check (Conventions 9–10, Seminar 6).**
> - CL1 Core 4.1: "When affective support attached to an active simulation increases while ambiguity is held constant, the model is expected to maintain that simulation across more successive windows and for longer durations." Renderings in this course check only the 'more successive windows' clause, because cycles have no durations.
> - CL2 Core 4.1: "As simulation persistence increases, interpretation and behavioral selection are expected to drift more strongly toward outcomes that remain congruent with the active simulation."
> - CL3 Core 4.1: "When contradiction intensifies, the model is expected to reduce the continuity of the active simulation unless belief and affective support maintain reinterpretation, in which case the loop shifts toward simulation revision rather than simple disappearance."
> - CL4 Core 4.2: "Stronger priors are expected to channel retrieval toward memory content that remains consistent with the established belief structure."
> - CL5 Core 4.2: "Under the same ambiguous input, active simulations are expected to shift toward outcomes that preserve belief-consistent continuity."
> - CL6 Core 4.2: "Stronger priors are expected to preserve interpretation against mild contradiction, while stronger contradiction redirects the loop toward revision or suppression depending on the remaining affective support behind the active simulation."
> - CL7 Core 3.2: "reentry is expected to depend on the affective intensity attached to the earlier simulation together with the degree of cue overlap at reactivation."
> - CL8 Core 4.5: "TFL is intended to remain distinguishable from uncertainty-only, arousal-only, and habit-based accounts."
>
> In a rendering, a consequence holds, fails, or is vacuous (its condition cannot occur in that rendering). A directional consequence holds when the stated quantity moves in the stated direction for some change of the stated condition and never in the opposite direction; otherwise it fails. A consequence is rendering-invariant when it fails in no admissible rendering (show this with a proof sketch). It is rendering-dependent when it holds in one admissible rendering and fails in another (show this with a witness). Report vacuity wherever it occurs; vacuity alone does not make a consequence dependent. In a dependency matrix (Convention 12), any change of status, including to or from vacuous, is a mark.
> *Classroom convention: the manuscripts give no such rule.*

> **Reading register (Convention 4).**
> - RR1: Core 2.5's "depends on E(t)" says persistence varies with E(t) but not in which direction.
>   The direction comes from the Core 3.4 table ("Strong affective support tends to keep a simulation active across cycles."): no admissible persistence rule makes a simulation less likely to persist when affective support rises.
> - RR2: Core 3.4's "the possibility of contradiction-driven revision or release" and Core 4.6's "contradiction-driven updating or suppression" are kept when at least one of the named outcomes can occur. The both-possible reading is reported wherever it changes a verdict.
> - RR3: Core 2.5's "how strongly … contribute" allows any weight value, including zero. The positive-weight reading is reported wherever it changes a verdict.
> - RR4: In the Core, "simulation strength" is a description defined through persistence and influence (Core 5.1), not a separate state variable. A rendering may compute it, but may not use it as an extra quantity that drives persistence.
> - RR5: Where a consequence names ambiguous input, "ambiguous" means input the rendering's own rule treats as underdetermined (Core 2.4). Where a consequence names no input condition, it is checked for all inputs.
>
> Keys apply the register. An answer that argues the alternative reading earns full credit when it states the reading and follows it correctly.
> *Classroom convention: the manuscripts give no such rule.*

> **Defence moves (Convention 21).** Concede and narrow the claim; cite evidence (here: a location, a witness or a derivation); change the analysis (reclassify an entry, replace a witness, re-file a critique); hold the position with a reason. Changing a hypothesis, Δ, outcome or decision rule after a challenge so that the claim can no longer fail is post-hoc rescue, not a defence move.
> *Classroom convention: the manuscripts give no such rule.*

> **Arithmetic and rounding (Convention 22).** Carry unrounded values through a calculation. Report F(t), SE and interval limits to two decimals, giving a terminating third decimal where it decides a comparison (e.g. 0.075). Round a newly formed simulation to one decimal where a rendering says so. Always round n up.
> *Classroom convention: the manuscripts give no such rule.*
