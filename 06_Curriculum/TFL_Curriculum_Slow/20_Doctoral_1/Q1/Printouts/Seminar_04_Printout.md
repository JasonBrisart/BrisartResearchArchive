# Seminar 4 Printout — Underdetermination Witnesses
**Doctoral Year 1** · Specification Audit · **Quarter 1** · **3 hours**

Name: ______  Date: ______

## Opening problem

*Preparation question (bring your answer):* List the ways Exploratory 3.2 says a loop closes, and mark which of them the Core also states.

| Way a loop closes (Exploratory 3.2) | Also stated in the Core? Where? |
|---|---|
| | |
| | |
| | |
| | |

## Key idea

- A **witness** is two admissible renderings that differ only in their setting of one point, one input sequence, and the consequence on which their outputs differ, computed cycle by cycle, with the Constraint Sheet statements both satisfy. A **trace** is a cycle-by-cycle table of a rendering's quantities for a stated input sequence.
- A witness shows that the Core leaves a point undecided. It does not show that the point matters (Seminar 8), or that either setting is true.
- Vary one point only. Apply the status test in order: if a passage leaves the point free, it is open, whatever a computed pair shows. A declared point has no admissible witness.

> **Card 4 — Witness (Convention 7)**
> *Classroom convention: the manuscripts give no such rule.*
>
> A witness for a point: two admissible renderings that differ only in their setting of that point; one input sequence; the trace of each, cycle by cycle; the consequence on which they differ; and the Constraint Sheet statements both satisfy. A witness shows that the specification leaves a point undecided. It does not show that the point matters (Seminar 8), or that either setting is true.

> **Card 1 — Audit entry and status test** (from today, clause 4 requires a witness)
> *Classroom convention: the manuscripts give no such rule.*
>
> **Audit entry.** An audit entry gives, in this order: Section · Anchor (the exact words, at most 25, in quotation marks) · Edition · Status (declared, open, excluded or underdetermined, by the status test) · Consequence (which part of the stated purpose cannot be settled unless the point is fixed, or 'none for this purpose'). The default purpose for the Core is Core 1.0's structural problem.
>
> **Status test.** Apply in order. (1) Excluded: a passage places the point outside what the edition explains or specifies. (2) Declared: a passage commits the edition to one answer, in prose or in a definition table, so every admissible rendering must agree. (3) Open: the edition leaves the point unfixed and a passage says so: it names the point as a parameter without a value (Core 2.5), lists it or a class containing it among permitted adaptations (Core 4.6), says it is not fixed (Core 4.4, 4.6), says a formula commits to nothing beyond the prose (Core 2.5), or calls it an open problem (Exploratory 5.0). (4) Underdetermined: the edition uses or needs the point, no passage acknowledges it as unfixed, and two admissible renderings can differ on it with a different consequence (from Seminar 4, shown by a witness). A point the edition neither uses nor needs is silent and is not an entry. Give the status separately for each edition. Where a passage has two plain readings, state both, classify under each, and name the reading adopted.

> **Card 3 — Core Constraint Sheet and admissibility; rendering format and default scales**
> *Classroom convention: the manuscripts give no such rule. The sheet is a classroom selection of the Core's mechanism statements.*
>
> - **K1** Core 2.1 (first table, Role column): Input(t), Minfo(t), Sim(t): "Integration input"; E(t): "Persistence control only — not an integration input"; F(t): "Output of integration"; belief prior: "Cross-cycle constraint, not a momentary variable".
> - **K2** Core 2.2: "At each cycle, sensory evidence is sampled, relevant memory is brought forward, affective intensity is registered, a predictive simulation is formed, and these elements are integrated into the current state. The resulting state is then propagated forward as a prior that conditions subsequent simulation and updating."
> - **K3** Core 2.3: "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting."
> - **K4** Core 2.4: "Belief is treated as an affectively stabilized structural prior that constrains memory retrieval and simulation generation under ambiguity. It does not function as an independent stage within each cycle, but as a directional constraint on what retrieved content is reinstated and which simulations are preferentially sustained when input remains underdetermined."
> - **K5** Core 2.5: "F(t) = Integration[Input(t), Minfo(t), Sim(t)]" · "Affective state is deliberately absent from this relation." · "Persistence of Sim(t) into the next cycle depends on E(t)"
> - **K6** Core 2.5: "Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window. A persistence threshold determines whether a simulation remains active into the next cycle. Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced, while conditions of revision determine how strongly contradiction redirects the active simulation."
> - **K7** Core 3.4: "It does not extend beyond the declared variables of sensory input, retrieved memory content, predictive simulation, affective intensity, integrated current state, and belief-based prior constraint."
> - **K8** Core 3.4 (table and last paragraph): "Strong affective support tends to keep a simulation active across cycles." · "Mismatch can trigger revision or release of the active simulation." · "As contradiction intensifies, the active simulation becomes more likely to be revised or let go." · "The framework remains coherent only if its defining conditions are preserved: bounded cycles, distinguishable simulation content, affective persistence, belief-constrained interpretation under ambiguity, and the possibility of contradiction-driven revision or release."
> - **K9** Core 4.6: "Adaptations are not permitted if they eliminate fixed temporal windows, content-identifiable simulation, affective persistence, belief-constrained retrieval, contradiction-driven updating or suppression, or meaningful comparison against uncertainty-only, arousal-only, and habit-based alternatives." Its last item is a research-rendering condition (Seminar 5): it concerns how a study is set up, not a single rendering.
>
> **Admissibility.** A rendering is admissible when it satisfies every statement on the Constraint Sheet under the reading register. Renderings satisfy bounded cycles and fixed temporal windows by numbering their cycles; no length is ever given or discussed. **Rendering format:** the integration rule; how a simulation is formed; how E(t) is set; the persistence rule; the fading rule; the revision rule; the belief-prior rule; the readout — every number a rendering convention. **Default scales:** Input(t), Minfo(t), Sim(t), F(t) from 0 to 1 as evidence or expectation for X (0.5 = no lean); a(t) = 1 − \|2·Input(t) − 1\|; m(t) = \|Sim(t) − Input(t)\|; E(t) a non-negative number; readout X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5.
>
> **Reading register.** RR1: Core 2.5's 'depends on E(t)' says persistence varies with E(t) but not in which direction. The direction comes from the Core 3.4 table ('Strong affective support tends to keep a simulation active across cycles.'): no admissible persistence rule makes a simulation less likely to persist when affective support rises. RR4: In the Core, 'simulation strength' is a description defined through persistence and influence (Core 5.1), not a separate state variable. A rendering may compute it, but may not use it as an extra quantity that drives persistence.
>
> **Arithmetic.** Carry unrounded values through a calculation. Report F(t) to two decimals, giving a terminating third decimal where it decides a comparison. Round a newly formed simulation to one decimal where a rendering says so.

## Worked example

**The Haskerton traces** (invented): a signal-box call, X = 'the next train runs on the up line'. The point: *does confirmation close an active simulation?*

*Shared rules* (every number a rendering convention): F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t); belief value 0.5 (no lean), so Minfo(t) = 0.5; a new simulation is formed at every cycle — under ambiguity (F(t−1) + 0.5) ÷ 2, under clear input F(t−1), rounded to one decimal (halves round up) — and a carried simulation, if any, is Sim(t) in its place; at t = 1 the simulation formed is 0.9 (anticipating X); E(t) = the stake value; carried into t + 1 iff E(t) ≥ 4; after integration, if m(t) ≥ 0.5, the content becomes Input(t) rounded to one decimal. Input 0.6, 0.6, 0.9, 0.9, 0.9; stake values 6, 6, 6, 6, 2.

- **W-1:** confirmation plays no part.
- **W-2:** a simulation confirmed at t (m(t) ≤ 0.1) is not carried into t + 1.

| t | Input | m(t) vs 0.9 | F(t) under W-1 | E(t) | W-1: t = 1 simulation | W-2: t = 1 simulation |
|---|---|---|---|---|---|---|
| 1 | 0.6 | 0.3 | 0.63 | 6 | carried | carried |
| 2 | 0.6 | 0.3 | 0.63 | 6 | carried | carried |
| 3 | 0.9 | 0.0 | 0.78 | 6 | carried | confirmed: closed after cycle 3 |
| 4 | 0.9 | 0.0 | 0.78 | 6 | carried | — |
| 5 | 0.9 | 0.0 | 0.78 | 2 | released | — |

*Consequence:* the t = 1 simulation runs 5 cycles under W-1 and 3 under W-2 (*maintained*, *resolve*). *Both satisfy* K1–K9 (K5: an unconfirmed simulation is still carried iff E(t) ≥ 4). *Status:* Core underdetermined; Exploratory declared (3.2 "when the environment confirms it"; 3.4 "externally confirmed through matched sensory input").

**Non-example — the Haskerton threshold pair.** Same rules with W-1; Input 0.6 at every cycle; stake values 6, 4.5, 6, 2. Threshold 4 gives a run of 4; threshold 5 gives a run of 2. A real difference — but the point is open (Core 2.5 names the threshold without a value; Core 4.6 permits parameter values), so the pair is not a witness for an underdetermined point.

## Practice

**The Ilsworth clash** (invented): a ferry call, X = 'the ferry leaves on time'. Core 2.2 says that at each cycle "a predictive simulation is formed"; Core 2.5 lets a simulation persist into the next cycle. How do a carried simulation and a newly formed one combine?

*Shared rules:* F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t); belief value 0.5, so Minfo(t) = 0.5; a new simulation is formed at every cycle — under ambiguity (a(t) ≥ 0.6) it takes the belief value, 0.5; under clear input it is F(t−1) rounded to one decimal; carried into t + 1 iff E(t) ≥ 4; F(0) = 0.8. Input 0.9 at cycle 1, 0.4 at cycle 2; stake value 5 at cycle 1.

- **N-1:** a carried simulation replaces the newly formed one.
- **N-2:** a carried simulation and the newly formed one are averaged.

**Witness template**

| Slot | Your witness |
|---|---|
| The point | |
| Shared rules (written once) | |
| Setting 1 | |
| Setting 2 | |
| Input sequence | |
| The consequence on which they differ | |
| Constraint Sheet statements both satisfy | |
| Status: Core; Exploratory | |

| t | Input | a(t) | Minfo | New simulation | Sim under setting 1 | F under setting 1 | Sim under setting 2 | F under setting 2 |
|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | |
| 2 | | | | | | | | |

*Frame:* 'Both renderings satisfy K__ because ____; the only rule that differs is ____.'

## On your own

**The Jarrowfield candidates** (invented): a hill-farm weather call, X = 'rain before the next reading'. Classify each point with the status test, for the Core. Build the witness for the one point that has one.

- (a) Is affective intensity registered before the simulation is formed?
- (b) How fast does affective support fade?
- (c) Does the belief prior change from one episode to the next?

*Jarrowfield rules* (every number a rendering convention): F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t); under ambiguity (a(t) ≥ 0.6), Minfo(t) = the belief value and a new simulation = (Input(t) + belief value) ÷ 2, not rounded; under clear input, Minfo(t) = the record value 0.5; persistence iff E(t) ≥ 4; belief value 0.6 at the start, favouring X. Episode 1: three cycles, Input 0.8 at each (clear), stake 5 at each; a simulation at 0.7 is formed at cycle 1 and carried through cycle 3. Episode 2 begins with nothing carried; its cycle 1 has Input 0.4.

| Point | Status (Core) | Reason, with section |
|---|---|---|
| (a) | | |
| (b) | | |
| (c) | | |

Use a copy of the witness template above for the point that has a witness.

## Critique round

Each author presents the Jarrowfield work. Critics choose from these cards; the author answers with a named defence move.

- 'Your drift rule makes the belief a momentary variable.'
- 'Your two renderings differ in more than one point.'
- 'What you found is only a parameter value.'

> **Defence moves (Convention 21; recalled from Master's 2)**
> *Classroom convention: the manuscripts give no such rule.*
>
> Concede and narrow the claim; cite evidence (here: a location, a witness or a derivation); change the analysis (reclassify an entry, replace a witness, re-file a critique); hold the position with a reason. Changing a hypothesis, Δ, outcome or decision rule after a challenge so that the claim can no longer fail is post-hoc rescue, not a defence move.

## Exit ticket

1. Change the Haskerton stake at cycle 3 from 6 to 3 and keep everything else. Recompute the run of the t = 1 simulation under W-1 and under W-2. Does this sequence still show the difference on that consequence? What does your answer show about witnesses?
2. Jarrowfield (b) is open. Give a pair of fading rules that produce different runs, and say in one sentence why the pair is not a witness for an underdetermined point.
