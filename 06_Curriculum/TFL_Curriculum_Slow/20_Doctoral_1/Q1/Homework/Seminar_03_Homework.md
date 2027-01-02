# Seminar 3 Homework — Wyckhaven Renderings
**Doctoral Year 1** · Specification Audit · **Quarter 1** · **about 2 hours** · **10 points**

Name: ______  Date: ______

Use Card 3 (printed below) and the reading register. Show your working for every value you compute.

**The Wyckhaven renderings** (invented; not a summary of any published model). A lighthouse keeper reads the fog at each cycle and calls whether X = 'the fog lifts at the next reading'. Cycles are numbered only. A modelling group has written two renderings.

**Rendering 1**

| Format line | Rendering 1 |
|---|---|
| Integration rule | F(t) = 0.4·Input(t) + 0.4·Minfo(t) + 0.2·Sim(t) |
| How a simulation is formed | A new simulation is formed at every cycle: under ambiguity (a(t) ≥ 0.6), (F(t−1) + 0.3) ÷ 2; under clear input, F(t−1); either rounded to one decimal (halves round up). If a simulation is carried from t − 1, the carried one is Sim(t) and the new one is dropped; otherwise the new one is Sim(t) |
| How E(t) is set | E(t) = the shipping-risk rating the harbour schedule gives for cycle t |
| Persistence rule | carried into t + 1, content unchanged, if and only if E(t) ≥ 5; otherwise released |
| Fading rule | none beyond the schedule; a released simulation is not kept |
| Revision rule | after integration, if m(t) ≥ 0.5, the content becomes Input(t) rounded to one decimal; the persistence rule then applies to the revised simulation |
| Belief-prior rule | belief value 0.3 (leaning to not-X: the fog stays), fixed for the episode; acts only when a(t) ≥ 0.6, on retrieval (Minfo(t) = 0.3; otherwise the record value 0.5) and on formation |
| Readout | X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5 |
| Start and schedule | F(0) = 0.5; Input 0.6, 0.2, 0.9; risk ratings 7, 4, 6 |

**Rendering 2** is Rendering 1 with one added rule: 'when E(t) ≥ 6, the storm records are retrieved (Minfo(t) = 0.1), whatever the input'. The group's note says: 'High risk brings the storm nights to mind.'

> **Card 3 — Core Constraint Sheet and admissibility (Convention 5); rendering format and default scales (Convention 6)**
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
> **Admissibility.** A rendering is admissible when it satisfies every statement on the Constraint Sheet under the reading register. Renderings satisfy bounded cycles and fixed temporal windows by numbering their cycles; no length is ever given or discussed.
>
> **Default scales.** Input(t), Minfo(t), Sim(t) and F(t) run from 0 to 1 as evidence or expectation for outcome X (1 = X certain, 0 = not-X certain, 0.5 = no lean); ambiguity a(t) = 1 − \|2·Input(t) − 1\|; mismatch m(t) = \|Sim(t) − Input(t)\|; E(t) is a non-negative number; readout: X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5.
>
> **Reading register.** RR1: Core 2.5's 'depends on E(t)' says persistence varies with E(t) but not in which direction. The direction comes from the Core 3.4 table ('Strong affective support tends to keep a simulation active across cycles.'): no admissible persistence rule makes a simulation less likely to persist when affective support rises. RR4: In the Core, 'simulation strength' is a description defined through persistence and influence (Core 5.1), not a separate state variable. A rendering may compute it, but may not use it as an extra quantity that drives persistence.
>
> **Arithmetic.** Carry unrounded values through a calculation; report F(t) to two decimals.

## Task 1 — Is Rendering 1 admissible? (3 points)

Check Rendering 1 against K1–K9, line by line (one sentence per statement, or a table), and give your verdict.

## Task 2 — What is wrong with Rendering 2? (3 points)

Name the rule in Rendering 2 that makes it inadmissible, quote the Constraint Sheet statement it breaks, and explain how the rule breaks it.

## Task 3 — Trace Rendering 1 (3 points)

Trace Rendering 1 for its three cycles: for each cycle give a(t), Minfo(t), Sim(t) (formed or carried), m(t), F(t), the readout, and whether the simulation is carried into the next cycle.

| t | Input | a(t) | Minfo | Sim | m(t) | F(t) | Readout | E(t) | Carried into t + 1? |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.6 | | | | | | | 7 | |
| 2 | 0.2 | | | | | | | 4 | |
| 3 | 0.9 | | | | | | | 6 | |

## Task 4 — Label the numbers (1 point)

List every number in Rendering 1's rules and say what kind of number each one is.

## Optional, not scored — your project cluster

Draft the rendering of your cluster's mechanism in the format of Card 3. It will become the project's admissible rendering after Seminar 4's feedback.
