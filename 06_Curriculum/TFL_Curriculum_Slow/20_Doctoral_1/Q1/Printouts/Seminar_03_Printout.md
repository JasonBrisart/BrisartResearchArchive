# Seminar 3 Printout — The Notational Summary and Its Renderings
**Doctoral Year 1** · Specification Audit · **Quarter 1** · **3 hours**

Name: ______  Date: ______

## Opening problem

*Preparation question (bring your answer):* Copy the two Core 2.5 relations and the sentence that follows them; underline every word in Core 2.5 that names something without giving it a value.

Relations: ____________________________________________

Sentence that follows: ____________________________________________

## Key idea

- Core 2.5's two relations are a **notational summary**: Core 2.5's own description of its two relations, a compact restatement that "commits the framework to nothing beyond what has already been described". They fix the three arguments of integration and that persistence depends on E(t). They give no function form and no values (source tension 2).
- A **rendering** is a fully specified model of TFL that states every rule and number in the rendering format. A **rendering convention** is a number or rule choice made by a rendering that neither edition gives.
- An **admissible rendering** satisfies every statement on the Core Constraint Sheet under the reading register. Admissibility is judged on the rules, line by line — not on whether the output looks right.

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
> **Admissibility.** A rendering is admissible when it satisfies every statement on the Constraint Sheet under the reading register. The sheet is a classroom selection of the Core's mechanism statements. The predictions of Core 3.2, 4.1 and 4.2 are not on it: they are consequences, checked in Seminar 6. Renderings satisfy bounded cycles and fixed temporal windows by numbering their cycles; no length is ever given or discussed.
>
> **Rendering format.** A rendering states, for cycles t = 1, 2, 3, …: the integration rule; how a simulation is formed; how E(t) is set; the persistence rule (the threshold and what it is compared with); the fading rule; the revision rule; the belief-prior rule; the readout. Every number in it is a rendering convention, not a manuscript value: neither edition gives one. Cycles are numbered only; no rendering gives them a length or a duration. Default scales: Input(t), Minfo(t), Sim(t) and F(t) run from 0 to 1 as evidence or expectation for outcome X (1 = X certain, 0 = not-X certain, 0.5 = no lean); ambiguity a(t) = 1 − \|2·Input(t) − 1\|; mismatch m(t) = \|Sim(t) − Input(t)\|; E(t) is a non-negative number; readout: X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5.

> **Arithmetic and rounding (Convention 22)**
> *Classroom convention: the manuscripts give no such rule.*
>
> Carry unrounded values through a calculation. Report F(t), SE and interval limits to two decimals, giving a terminating third decimal where it decides a comparison (e.g. 0.075). Round a newly formed simulation to one decimal where a rendering says so. Always round n up.

> **Reading register (Convention 4)**
> *Classroom convention: the manuscripts give no such rule.*
>
> - **RR4** (Seminar 2): In the Core, 'simulation strength' is a description defined through persistence and influence (Core 5.1), not a separate state variable. A rendering may compute it, but may not use it as an extra quantity that drives persistence.
> - **RR1** (Seminar 3): added after the Rendering D discussion — see the box at the end of Practice.
>
> Keys apply the register. An answer that argues the alternative reading earns full credit when it states the reading and follows it correctly.

## Worked example

**The Elskirk renderings** (invented): a glassworks call. At each cycle a gaffer reads the furnace and calls whether X = 'the next gather comes out clear'. Cycles t = 1, 2, 3 are numbered only.

**Rendering A**

| Format line | Rendering A |
|---|---|
| Integration rule | F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t) |
| How a simulation is formed | A new simulation is formed at every cycle: under ambiguity (a(t) ≥ 0.6), (F(t−1) + 0.7) ÷ 2; under clear input, F(t−1); either rounded to one decimal (halves round up). If a simulation is carried from t − 1, the carried one is Sim(t) and the new one is dropped; otherwise the new one is Sim(t) |
| How E(t) is set | E(t) = the stake value the furnace schedule gives for cycle t |
| Persistence rule | carried into t + 1, content unchanged, if and only if E(t) ≥ 4; otherwise released |
| Fading rule | none beyond the schedule; a released simulation is not kept |
| Revision rule | after integration, if m(t) ≥ 0.5, the content becomes Input(t) rounded to one decimal; the persistence rule then applies to the revised simulation |
| Belief-prior rule | belief value 0.7 (leaning to X), fixed for the episode; acts only when a(t) ≥ 0.6, on retrieval (Minfo(t) = 0.7; otherwise the record value 0.5) and on formation |
| Readout | X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5 |
| Start and schedule | F(0) = 0.7; Input 0.8, 0.5, 0.3; stake values 6, 6, 2 |

Every number above is a rendering convention; the inputs and stakes are the task's schedule. Checked line by line against K1–K9, Rendering A is admissible.

| t | Input | a(t) | Minfo | Sim | m(t) | F(t) | Readout | E(t) | Carried into t + 1? |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.8 | 0.4 (clear) | 0.5 | 0.7 (formed: F(0)) | 0.1 | 0.69 | X | 6 | yes (6 ≥ 4) |
| 2 | 0.5 | 1.0 | 0.7 | 0.7 (carried) | 0.2 | 0.60 | X | 6 | yes |
| 3 | 0.3 | 0.6 | 0.7 | 0.7 (carried) | 0.4 | 0.50 | no call | 2 | no: released |

**Non-example — Rendering B:** Rendering A plus 'raise F(t) by 0.1 when E(t) ≥ 6'. The readouts do not change (F = 0.79, 0.70, 0.50), but the rule gives E(t) a content role: it breaks K1, K3 and K5.

## Practice

**Guided (in pairs).** Check each rendering line by line against K1–K9 and name the statement it breaks, if any.

- **Rendering C:** Rendering A, except that the belief value is recomputed at every cycle from t = 2 as the mean of F(t−1) and F(t−2) (at t = 1 it is 0.7).
- **Rendering D:** Rendering A, except that the simulation is carried into t + 1 if and only if E(t) ≤ 3.

| Statement | Question to ask | Rendering C | Rendering D |
|---|---|---|---|
| K1 | Does E(t) reach F(t)? Is the prior momentary? | | |
| K2 | Is the Core 2.2 order kept? | | |
| K3 | Does E(t) do anything but decide carrying? | | |
| K4 | Is the prior a step of its own? Does it act only under ambiguity? | | |
| K5 | Three arguments only? Does persistence depend on E(t)? | | |
| K6 | Is every parameter set? | | |
| K7 | Any quantity outside the declared set? | | |
| K8 | Which way does persistence move when support rises? Can mismatch trigger revision or release? | | |
| K9 | Is any non-permitted item eliminated? | | |
| Verdict | | | |

> **RR1** (adopted in Seminar 3, after Rendering D): Core 2.5's 'depends on E(t)' says persistence varies with E(t) but not in which direction. The direction comes from the Core 3.4 table ('Strong affective support tends to keep a simulation active across cycles.'): no admissible persistence rule makes a simulation less likely to persist when affective support rises.

## On your own

**The Fennisham bell-casting task** (invented). At each cycle a founder listens to a test strike and calls whether X = 'the casting rings true'. Input 0.7, 0.5, 0.4, 0.2; stake values 5, 5, 3, 3; belief value 0.6, favouring X; F(0) = 0.6.

1. Write your own admissible rendering: fill every format line and label every number as a rendering convention.

| Format line | Your rendering (label each number: *rendering convention*) |
|---|---|
| Integration rule | |
| How a simulation is formed | |
| How E(t) is set | |
| Persistence rule | |
| Fading rule | |
| Revision rule | |
| Belief-prior rule | |
| Readout | |

2. Trace four cycles.

| t | Input | a(t) | Minfo | Sim | m(t) | F(t) | Readout | E(t) | Carried into t + 1? |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.7 | | | | | | | 5 | |
| 2 | 0.5 | | | | | | | 5 | |
| 3 | 0.4 | | | | | | | 3 | |
| 4 | 0.2 | | | | | | | 3 | |

3. Check your rendering against K1–K9: one sentence per statement.

## Critique round

Exchange renderings with a partner, check the partner's against K1–K9, then challenge with these cards. Answer each challenge with a named defence move.

- 'Your fading rule lets E(t) shape F(t).'
- 'Your belief rule is a stage inside the cycle.'
- 'Your threshold runs the wrong way.'
- 'You called a number the TFL value.'

> **Defence moves (Convention 21; recalled from Master's 2)**
> *Classroom convention: the manuscripts give no such rule.*
>
> Concede and narrow the claim; cite evidence (here: a location, a witness or a derivation); change the analysis (reclassify an entry, replace a witness, re-file a critique); hold the position with a reason. Changing a hypothesis, Δ, outcome or decision rule after a challenge so that the claim can no longer fail is post-hoc rescue, not a defence move.

## Exit ticket

1. Rendering E: Rendering A, except that a revised simulation takes the value F(t) instead of Input(t). Is Rendering E admissible? Name the statement you checked first.
2. Rendering A starts from F(0) = 0.7. Is that a rendering convention? Why does a rendering need it?
