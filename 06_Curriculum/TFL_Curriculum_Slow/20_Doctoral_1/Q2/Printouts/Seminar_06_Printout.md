# Seminar 6 Printout — What the Mechanism Entails
**Doctoral Year 1** · Specification Audit · **Quarter 2** · **3 hours**

Name: ______  Date: ______

## Opening problem

Preparation question (bring your answers): the seven predictions are Core 4.1's three bullets, Core 4.2's three bullets and Core 3.2's second sentence. For each, underline the condition under which it applies; mark any that state none.

In class: which list would you check a *model* against, and which would you check *in* a model: K1–K9, or CL1–CL8?

## Key idea

A **constraint** is a mechanism statement every rendering must satisfy (the Constraint Sheet); a **consequence** is a statement checked in renderings (the Consequence List). In a rendering, a consequence **holds**, **fails** or is **vacuous** (its condition cannot occur there), judged by the directional check, run case by case as Card 6's check table says.

- A **rendering-invariant consequence** fails in no admissible rendering. Show it with a **proof sketch**: a short argument from named Constraint Sheet statements that no admissible rendering can make it fail.
- A **rendering-dependent consequence** holds in one admissible rendering and fails in another. Show it with a witness (Card 4). Report vacuity separately.

The predictions are not on the Constraint Sheet. If they were, no rendering could ever count against them. New in the register today: RR3 (weights may be zero) and RR5 (what "ambiguous" means in a consequence, and what to do when no input condition is stated).

## The Lorringe handout

*Invented for this course: a reading group's handout.*

> 'All of Core 4.1 and 4.2 follows from Sections 2.1–2.5 and 3.4 alone. We checked it in four renderings of one task and found every prediction in every one of them.'

**The task.** The mill-race call: X = 'the wheel turns at the next check'. Input(t) runs from 0.1 to 0.9 in steps of 0.1. Cycles are numbered t = 1, 2, 3, ... and have no durations. Every number below is a rendering convention.

**Shared rules of the Lorringe family** (rendering format, Card 3)

| Element | Rule |
|---|---|
| Integration rule | F(t) = wI·Input(t) + wM·Minfo(t) + wS·Sim(t); weights per member |
| How a simulation is formed | if no simulation persists into cycle t, a new one is formed: when a(t) ≥ 0.6, (F(t−1) + b) ÷ 2; otherwise F(t−1); rounded to one decimal, halves up |
| How E(t) is set | the stake value attached to the simulated outcome, read from the stake schedule each cycle |
| Persistence rule | the active simulation persists into t + 1 iff E(t) ≥ 4; it keeps its content, and no new simulation is formed while it persists |
| Fading rule | none beyond the schedule |
| Revision rule | if m(t) ≥ 0.5, the content is revised to Input(t) (one decimal) at the end of cycle t; the persistence rule then carries or releases it |
| Belief-prior rule | value b (0.5 = no lean); when a(t) ≥ 0.6, Minfo(t) = b and new simulations are formed as above; when a(t) < 0.6, Minfo(t) = 0.5 (the record value) |
| Store | nothing is kept once a simulation is released |
| Readout | X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5 |

**Members**

| Member | Weights wI/wM/wS | b | Differs from F1 in |
|---|---|---|---|
| F1 | 0.5/0.3/0.2 | 0.5 | — |
| F2 | 0.6/0.4/0 | 0.5 | weights |
| F3 | 0.5/0.3/0.2 | 0.5 | readout: X if Input(t) > 0.5, not-X if Input(t) < 0.5, no call at 0.5 (F(t) ignored) |
| F4 | 0.5/0.3/0.2 | 0.8 | the prior's value |
| F4+ (the handout's marginal rule) | 0.5/0.3/0.2 | 0.8 | as F4, but the prior also acts when a(t) < 0.6: Minfo(t) = b and new simulations (F(t−1) + b) ÷ 2 on every cycle |

## Worked example

**CL2 in F1 and F2.** One cycle, two versions: the active simulation at 0.8 has persisted into it, or a no-lean simulation (0.5) stands in its place. Input(t) = 0.5, so a(t) = 1.0; with b = 0.5, Minfo(t) = 0.5.

| Rendering | F(t), simulation persisted (0.8) | F(t), no-lean simulation (0.5) | Drift toward X | CL2 |
|---|---|---|---|---|
| F1 | 0.25 + 0.15 + 0.16 = 0.56 (X) | 0.25 + 0.15 + 0.10 = 0.50 (no call) | +0.06 | holds |
| F2 | 0.30 + 0.20 + 0 = 0.50 (no call) | 0.30 + 0.20 + 0 = 0.50 (no call) | 0 | fails |

Both are admissible under RR3, so CL2 is rendering-dependent under RR3; under the positive-weight reading F2 is inadmissible and CL2 is entailed. Entry: 'CL2 (Core 4.1) · rendering-dependent under RR3 (witness F1/F2); entailed under the positive-weight reading · rests on a positive simulation weight, which Core 2.5 names without a value.'

**Not a witness against the mechanism: F3.** F3's F(t) drifts exactly as F1's (0.56 against 0.50), but its readout reports the input's lean, so it gives no call in both versions. F1 and F3 differ only in the readout, an observational choice the Core leaves open (Core 4.4, 4.6). The pair shows that CL2's "behavioral selection" clause needs a readout premise; it shows nothing against the mechanism.

## Practice

**Part A — CL5, a proof sketch.** First a check: at Input(t) = 0.5 with F(t−1) = 0.5, a new simulation is (0.5 + b) ÷ 2: 0.5 with b = 0.5; 0.65, rounded 0.7, with b = 0.8. Then fill in the template.

| Claim | Constraint statements used (K numbers, quoted) | Reading(s) used | Why no admissible rendering can make the claim fail | Cases excluded, if any |
|---|---|---|---|---|
| CL5 fails in no admissible rendering | | | | |

**Part B — CL1, a proof sketch with a condition.** Draft a sketch from K5, K6, the K8 table line and RR1. Then test it on this case, in F1 and in **F1-c** (F1 plus Seminar 4's confirmation rule: a simulation confirmed at t, m(t) ≤ 0.1, does not persist into t + 1).

A simulation at 0.7 is formed at t = 1. Input(t) = 0.7 on cycles 1–3, so a(t) = 0.6, Minfo(t) = 0.5 (b = 0.5) and m(t) = 0. Compare a stake of 6 on every cycle with a stake of 2 on every cycle.

| Rendering | F(t) each cycle | Stake 6: run | Stake 2: run | CL1 in this case |
|---|---|---|---|---|
| F1 | | | | |
| F1-c | | | | |

My sketch, and the condition it needs: ____________________________________________

## On your own

About 30 minutes, alone. This is the product you defend in the Critique round.

1. Decide whether CL4 is rendering-invariant, using F4 and F4+. CL4 names no input condition (RR5). Work at Input(t) = 0.8 and at one input with a(t) ≥ 0.6.

| Rendering | Input(t) | a(t) | Minfo(t) with b = 0.5 | Minfo(t) with b = 0.8 | CL4 at this input |
|---|---|---|---|---|---|
| F4 | 0.8 | | | | |
| F4+ | 0.8 | | | | |
| F4 | | | | | |
| F4+ | | | | | |

2. Write your verdict as an entry, with its demonstration.
3. Write the strongest conditional version of CL4 that is rendering-invariant, with a proof sketch of two or three lines.
4. In four lines, judge the Lorringe handout's claim: which of CL1, CL2, CL4 and CL5 follow from Sections 2.1–2.5 and 3.4 alone, as far as today's work shows?

## Critique round

Trios. Present your CL4 verdict, conditional version and judgement of the handout. Critics choose from these cards; answer each with a named defence move. Formative and unscored.

| Challenge card | What a sound answer establishes |
|---|---|
| 'A prior acting under clear input breaks Core 2.4.' | Whether K4 forbids the prior to act outside ambiguity, or only says what it does under ambiguity; what changes if the exclusive reading is adopted. |
| 'Your two renderings differ in more than the belief rule.' | That the witness varies one point only, shown rule by rule. |
| 'F4 channels nothing at clear input, so it eliminates "belief-constrained retrieval" (K9).' | Whether restricting the prior to underdetermined input is the same as eliminating it. |

- **Defence moves (recalled from Master's 2).** Concede and narrow the claim; cite evidence (here: a location, a witness or a derivation); change the analysis (reclassify an entry, replace a witness, re-file a critique); hold the position with a reason. Changing a hypothesis, Δ, outcome or decision rule after a challenge so that the claim can no longer fail is post-hoc rescue, not a defence move. Classroom convention: the manuscripts give no such rule.

## Exit ticket

1. Does CL5 hold in F2? Give the reason in one sentence.
2. In F4 (b = 0.8), a simulation at 0.3 (anticipating not-X) persists into a cycle with Input(t) = 0.5. Compute F(t) with it and with a no-lean simulation in its place. Does CL2 hold in this cycle? Does the call change?
3. What is CL7's status in F1, and why?

## Cards for this seminar

- **Card 3 · Core Constraint Sheet and rendering format.** A rendering is admissible when it satisfies every statement on the Constraint Sheet under the reading register. The sheet is a classroom selection of the Core's mechanism statements. The predictions of Core 3.2, 4.1 and 4.2 are not on it: they are consequences, checked in Seminar 6. Renderings satisfy "bounded cycles" and "fixed temporal windows" by numbering their cycles; no length is ever given or discussed. A rendering states, for cycles t = 1, 2, 3, ...: the integration rule; how a simulation is formed; how E(t) is set; the persistence rule (the threshold and what it is compared with); the fading rule; the revision rule; the belief-prior rule; the readout. Every number in it is a rendering convention, not a manuscript value: neither edition gives one. Cycles are numbered only; no rendering gives them a length or a duration. Default scales: Input(t), Minfo(t), Sim(t) and F(t) run from 0 to 1 as evidence or expectation for outcome X (1 = X certain, 0 = not-X certain, 0.5 = no lean); ambiguity a(t) = 1 − |2·Input(t) − 1|; mismatch m(t) = |Sim(t) − Input(t)|; E(t) is a non-negative number; readout: X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5. Classroom convention: the manuscripts give no such rule.
- **K1** Core 2.1 (first table, Role column): Input(t), Minfo(t), Sim(t): "Integration input"; E(t): "Persistence control only — not an integration input"; F(t): "Output of integration"; belief prior: "Cross-cycle constraint, not a momentary variable".
- **K2** Core 2.2: "At each cycle, sensory evidence is sampled, relevant memory is brought forward, affective intensity is registered, a predictive simulation is formed, and these elements are integrated into the current state. The resulting state is then propagated forward as a prior that conditions subsequent simulation and updating."
- **K3** Core 2.3: "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting."
- **K4** Core 2.4: "Belief is treated as an affectively stabilized structural prior that constrains memory retrieval and simulation generation under ambiguity. It does not function as an independent stage within each cycle, but as a directional constraint on what retrieved content is reinstated and which simulations are preferentially sustained when input remains underdetermined."
- **K5** Core 2.5: "F(t) = Integration[Input(t), Minfo(t), Sim(t)]" · "Affective state is deliberately absent from this relation." · "Persistence of Sim(t) into the next cycle depends on E(t)"
- **K6** Core 2.5: "Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window. A persistence threshold determines whether a simulation remains active into the next cycle. Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced, while conditions of revision determine how strongly contradiction redirects the active simulation."
- **K7** Core 3.4: "It does not extend beyond the declared variables of sensory input, retrieved memory content, predictive simulation, affective intensity, integrated current state, and belief-based prior constraint."
- **K8** Core 3.4 (table and last paragraph): "Strong affective support tends to keep a simulation active across cycles." · "Mismatch can trigger revision or release of the active simulation." · "As contradiction intensifies, the active simulation becomes more likely to be revised or let go." · "The framework remains coherent only if its defining conditions are preserved: bounded cycles, distinguishable simulation content, affective persistence, belief-constrained interpretation under ambiguity, and the possibility of contradiction-driven revision or release."
- **K9** Core 4.6: "Adaptations are not permitted if they eliminate fixed temporal windows, content-identifiable simulation, affective persistence, belief-constrained retrieval, contradiction-driven updating or suppression, or meaningful comparison against uncertainty-only, arousal-only, and habit-based alternatives." Its last item is a research-rendering condition (Card 5).
- **Card 4 · Witness.** A witness for a point: two admissible renderings that differ only in their setting of that point; one input sequence; the trace of each, cycle by cycle; the consequence on which they differ; and the Constraint Sheet statements both satisfy. A witness shows that the specification leaves a point undecided. It does not show that the point matters (Seminar 8), or that either setting is true. Classroom convention: the manuscripts give no such rule.
- **Card 6 · Consequence List.** A classroom selection of eight statements. Classroom convention: the manuscripts give no such rule.
- **CL1** Core 4.1: "When affective support attached to an active simulation increases while ambiguity is held constant, the model is expected to maintain that simulation across more successive windows and for longer durations." Renderings in this course check only the "more successive windows" clause, because cycles have no durations.
- **CL2** Core 4.1: "As simulation persistence increases, interpretation and behavioral selection are expected to drift more strongly toward outcomes that remain congruent with the active simulation."
- **CL3** Core 4.1: "When contradiction intensifies, the model is expected to reduce the continuity of the active simulation unless belief and affective support maintain reinterpretation, in which case the loop shifts toward simulation revision rather than simple disappearance."
- **CL4** Core 4.2: "Stronger priors are expected to channel retrieval toward memory content that remains consistent with the established belief structure."
- **CL5** Core 4.2: "Under the same ambiguous input, active simulations are expected to shift toward outcomes that preserve belief-consistent continuity."
- **CL6** Core 4.2: "Stronger priors are expected to preserve interpretation against mild contradiction, while stronger contradiction redirects the loop toward revision or suppression depending on the remaining affective support behind the active simulation."
- **CL7** Core 3.2: "reentry is expected to depend on the affective intensity attached to the earlier simulation together with the degree of cue overlap at reactivation."
- **CL8** Core 4.5: "TFL is intended to remain distinguishable from uncertainty-only, arousal-only, and habit-based accounts."
- **Card 6 · Consequence status and the directional check.** In a rendering, a consequence holds, fails, or is vacuous (its condition cannot occur in that rendering). A directional consequence holds when the stated quantity moves in the stated direction for some change of the stated condition and never in the opposite direction; otherwise it fails. A consequence is rendering-invariant when it fails in no admissible rendering (show this with a proof sketch). It is rendering-dependent when it holds in one admissible rendering and fails in another (show this with a witness). Report vacuity wherever it occurs; vacuity alone does not make a consequence dependent. In a dependency matrix (Convention 12), any change of status, including to or from vacuous, is a mark. Classroom convention: the manuscripts give no such rule.
- **Card 6 · Check table.** Run the directional check case by case: a case fixes the input sequence and everything else and varies only what the table says. A consequence holds in a rendering when it passes in every case the table lists for it, fails if it fails in any, and is vacuous if no such case can occur. Classroom convention: the manuscripts give no such rule.

| Item | Vary only | Look at | Cases covered | Passes when |
|---|---|---|---|---|
| CL1 | affective support E(t), ambiguity a(t) fixed | the number of successive cycles the simulation stays active | every case in which the input never contradicts the simulation (m(t) below the rendering's contradiction threshold on every cycle); contradiction cases belong to CL3 and CL6 | some rise in support lengthens the run and none shortens it |
| CL2 | the simulation persisting, against a no-lean simulation (0.5) in its place | F(t): its lean toward the simulation's outcome | every cycle with a leaning active simulation, at any input | F(t) moves toward the simulation's outcome; the "behavioral selection" clause only under a stated readout |
| CL3 | mismatch m(t), rising; support high or low | whether the original content stays active; revision or release | every contradiction case | continuity never rises as m(t) rises and falls at some m(t); where support is high enough to keep the loop, contradiction revises rather than releases |
| CL4 | the prior's lean (its distance from 0.5) | Minfo(t)'s lean toward the belief | every input the task can present (RR5) | some stronger prior moves Minfo(t) toward the belief and none moves it away |
| CL5 | the prior's lean | the simulation formed or sustained | every input the rendering treats as underdetermined (RR5) | some stronger prior shifts the simulation toward the belief's outcome and none shifts it away |
| CL6 | (i) the prior's lean, under mild contradiction; (ii) support, under strong contradiction | (i) F(t)'s lean toward the belief-congruent outcome; (ii) revision or release | (i) every case in which the input leans against the simulation with m(t) below the contradiction threshold, at any input; (ii) every case with m(t) at or above it | (i) as CL4; (ii) the outcome changes with support in some case, and more support never turns a revision into a release |
| CL7 | (a) the stored intensity of the earlier simulation; (b) cue overlap | whether the stored simulation re-enters | every case with a stored simulation | changing (a) alone changes reentry in some case, and so does changing (b) alone |
| CL8 | the design | the rendering against a system that carries only ambiguity forward, one driven only by generic arousal, and one that only repeats (Exploratory 3.7 describes the three) | — | for each of the three, some design makes the predictions differ; it fails when the rendering's persistence rule can be rewritten as a rule in ambiguity alone, generic arousal alone, or repetition alone |

- **Reading register.** Keys apply the register; an answer that argues the alternative reading earns full credit when it states the reading and follows it correctly. Classroom convention: the manuscripts give no such rule.
- **RR1** Core 2.5's "depends on E(t)" says persistence varies with E(t) but not in which direction. The direction comes from the Core 3.4 table ("Strong affective support tends to keep a simulation active across cycles."): no admissible persistence rule makes a simulation less likely to persist when affective support rises.
- **RR2** Core 3.4's "the possibility of contradiction-driven revision or release" and Core 4.6's "contradiction-driven updating or suppression" are kept when at least one of the named outcomes can occur. The both-possible reading is reported wherever it changes a verdict.
- **RR3 (new)** Core 2.5's "how strongly ... contribute" allows any weight value, including zero. The positive-weight reading is reported wherever it changes a verdict.
- **RR4** In the Core, "simulation strength" is a description defined through persistence and influence (Core 5.1), not a separate state variable. A rendering may compute it, but may not use it as an extra quantity that drives persistence.
- **RR5 (new)** Where a consequence names ambiguous input, "ambiguous" means input the rendering's own rule treats as underdetermined (Core 2.4). Where a consequence names no input condition, it is checked for all inputs.
