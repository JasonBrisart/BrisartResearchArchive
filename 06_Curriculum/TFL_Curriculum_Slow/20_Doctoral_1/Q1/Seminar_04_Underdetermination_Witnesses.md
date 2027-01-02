# Seminar 4 — Underdetermination Witnesses
**Doctoral Year 1** · Specification Audit · **Quarter 1** · **3 hours**

| | |
|---|---|
| **Question** | How is it shown, rather than asserted, that the specification leaves a point undecided? |
| **By the end** | Students build and check witnesses: they trace the Haskerton pair for whether confirmation closes a simulation and give the point its edition-indexed status; tell an open point (a threshold value) from an underdetermined one; compute the Ilsworth witness for how a carried and a newly formed simulation combine; and classify the three Jarrowfield candidates, building the witness for the one that has one. |
| **Source** | Core 1.0 Introduction; Core 2.1 Core Variables; Core 2.2 Loop Structure; Core 2.4 Belief as Structural Prior; Core 2.5 Core Integration and Persistence Structure; Core 4.6 Scope of Empirical Specification; Exploratory 3.2 The Four Phases of a Loop Cycle; Exploratory 3.4 Stability, Escalation, and Resolution |
| **Before** | [Seminar 3 — The Notational Summary and Its Renderings](Seminar_03_The_Notational_Summary_And_Its_Renderings.md) |
| **After** | [Seminar 5 — Scope Conditions and Identity Conditions](../Q2/Seminar_05_Scope_Conditions_And_Identity_Conditions.md) |
| **Student material** | [Printout](Printouts/Seminar_04_Printout.md) · [Homework](Homework/Seminar_04_Homework.md) |
| **Materials** | Printout (Card 4; Card 1 and Card 3 again; the reading register with RR1 and RR4; the arithmetic rule; the Haskerton shared rules with the W-1/W-2 trace tables and the threshold pair; the Ilsworth clash; the Jarrowfield candidates with their rules; a blank witness template; the challenge cards and defence moves; exit ticket); a calculator per student; clean copies of both editions |
| **Timing** | Reading Check 15 · Framing 20 · Workshop 60 · Break 10 · Critique 60 · Wrap-Up 15 = 180 minutes |

## The idea

The fourth clause of the status test has waited since Seminar 1: a point is underdetermined when the edition uses or needs the point, no passage acknowledges it as unfixed, and two admissible renderings can differ on it with a different consequence (Card 1). So far students have asserted the last part with a witness idea in words. Seminar 3 made "admissible rendering" exact, so the assertion can now be shown.

A **witness** is *two admissible renderings that differ only in their setting of one point, one input sequence, and the consequence on which their outputs differ, computed cycle by cycle, with the Constraint Sheet statements both satisfy.* Its raw material is the **trace**: *a cycle-by-cycle table of a rendering's quantities for a stated input sequence.* Card 4 states the format, and from today the status test requires a witness for every underdetermined entry.

Three limits of a witness are worth saying aloud, because each one is a mistake students make.

- **A witness shows undecidedness, nothing more.** It does not show that the point matters for the purpose — that is Seminar 8's dependency count — and it does not show that either setting is true. An underdetermined point is a finding about the text, not a defect of TFL and not a prediction.
- **A witness varies one point only.** If the two renderings differ in two rules, the difference in output cannot be attributed to the point under audit.
- **A computed difference does not decide the status.** Two renderings with different threshold values also give different runs, but the Core names the threshold without a value and Core 4.6 lists "parameter values" among the permitted adaptations: the point is open. The test is applied in order, and acknowledgement is tested before a witness is ever built. Conversely, a declared point has no admissible witness at all: any rendering that differs from the declared answer breaks a Constraint Sheet statement.

Witnesses are built edition by edition. The Exploratory Edition sometimes declares what the Core leaves undecided. Today's worked example is such a point: the Exploratory Edition claims that a loop closes "when the environment confirms it" (Exploratory 3.2), while Core 1.0's purpose names resolution only "when contradicted". The Exploratory's declaration settles the Exploratory's status. It does not settle the Core's, and importing the setting into the Core has costs, which the Q2 project examines.

**The misunderstanding this seminar prevents:** *'Underdetermined means wrong.'* A witness is a demonstration that the Core permits two behaviours. Whether that is a weakness depends on whether anything the Core claims rests on the point.

## Reading Check (15 minutes)

**Assigned reading:** Core 2.2, 2.4, 2.5, 4.6; Exploratory 3.2, 3.4.

- **Why assigned:** what a witness may vary, and what Core 4.6 already leaves open.
- **What to notice:** Exploratory 3.2's list of ways a loop closes; Core 1.0's purpose names only contradiction.
- **Preparation question:** List the ways Exploratory 3.2 says a loop closes, and mark which of them the Core also states.
- **Effort:** about 40 minutes.

**Check on the preparation question (4 minutes).** *Answer:* Exploratory 3.2 (Resolution): "The loop closes when the simulation is behaviorally enacted, when the environment confirms it — directly or through an observed equivalent event — when its affective charge decays below the threshold needed to sustain it, or when accumulating contradiction pushes the loop toward revision or suppression." Four ways: enactment; confirmation by the environment; decay of affective charge below the threshold; contradiction, by revision or suppression. The Core also states two of them: decay (Core 2.5's persistence threshold; Core 2.3: "released, replaced, or allowed to decay") and contradiction (Core 3.4: "Mismatch can trigger revision or release of the active simulation."). It states neither enactment nor confirmation. A student who marks confirmation as Core because Core 3.4 says mismatch "can trigger revision or release" has read the contradiction clause twice; ask where the Core says a *match* does anything.

**Reading notes (remaining minutes).** Students read Card 4 and mark, in Core 4.6's list of permitted adaptations, the items a witness may vary without making a point underdetermined (parameter values, retrieval functions, feature mappings, coding labels…).

## Framing (20 minutes)

**Script (about 6 minutes).** The Exploratory closes a loop when the world confirms the simulation. The Core never says so. Does that mean the Core says confirmation does nothing? No — the Core says nothing either way. To show that this silence is a real undecidedness and not just an omission we could fill in one obvious way, we build two admissible renderings, identical except for one rule, run both on one input sequence, and show that an output differs. That pair is a witness. Then we classify: the Core needs the point, no passage leaves it free, and the witness shows two admissible answers — underdetermined.

### Worked example

**The Haskerton traces** (invented): a signal-box call. At each cycle a signaller reads the track circuit and calls whether X = 'the next train runs on the up line'. The point: *does confirmation close an active simulation?*

*Shared rules* (every number a rendering convention): F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t); belief value 0.5 (no lean), so Minfo(t) = 0.5 whether or not input is ambiguous; a new simulation is formed at every cycle — under ambiguity (a(t) ≥ 0.6) (F(t−1) + 0.5) ÷ 2, under clear input F(t−1), rounded to one decimal (halves round up) — and a carried simulation, if there is one, is Sim(t) in its place; at t = 1 the simulation formed is given: 0.9, anticipating X; E(t) = the stake value; carried into t + 1 iff E(t) ≥ 4; after integration, if m(t) ≥ 0.5, the content becomes Input(t) rounded to one decimal; readout as on Card 3. Input 0.6, 0.6, 0.9, 0.9, 0.9; stake values 6, 6, 6, 6, 2.

*The one rule that differs:*

- **W-1:** confirmation plays no part.
- **W-2:** a simulation confirmed at t — m(t) ≤ 0.1 — is not carried into t + 1.

| t | Input | m(t) vs 0.9 | F(t) under W-1 | E(t) | W-1: t = 1 simulation | W-2: t = 1 simulation |
|---|---|---|---|---|---|---|
| 1 | 0.6 | 0.3 | 0.63 | 6 | carried | carried (not confirmed) |
| 2 | 0.6 | 0.3 | 0.63 | 6 | carried | carried |
| 3 | 0.9 | 0.0 | 0.78 | 6 | carried | confirmed: closed after cycle 3 |
| 4 | 0.9 | 0.0 | 0.78 | 6 | carried | — |
| 5 | 0.9 | 0.0 | 0.78 | 2 | released (2 < 4) | — |

Working: F(1) = F(2) = 0.30 + 0.15 + 0.18 = 0.63; F(3) = 0.45 + 0.15 + 0.18 = 0.78, and the same at cycles 4–5 under W-1. Under W-2, from cycle 4 a newly formed simulation (F(3) = 0.78, rounded to 0.8) is Sim(t); F(4) = 0.45 + 0.15 + 0.16 = 0.76, still X, and that new simulation is itself confirmed (m = 0.1) and closed. It is a new simulation, not part of the t = 1 simulation's run.

*Consequence:* the run of the t = 1 simulation is 5 cycles under W-1 and 3 under W-2. This bears on the *maintained* and *resolve* sub-questions of Core 1.0.

*Statements both satisfy:* K1–K9. The ones worth checking aloud: K5 — persistence still "depends on E(t)": under W-2 an unconfirmed simulation is carried iff E(t) ≥ 4, and "depends on E(t)" does not mean *on E(t) alone*, since K8 already lets mismatch end a simulation whatever its support; K8 with RR1 — under W-2 a rise in support never makes carrying less likely, and "tends to keep a simulation active" states a tendency that W-2 keeps for every simulation not yet confirmed; K3 — E(t) has no new role. Neither rule changes anything else.

*Status:* **Core — underdetermined.** The Core needs the point (every rendering must say what happens to a simulation once input matches it); no passage acknowledges it as unfixed (Core 4.6's list does not name it, and Core 1.0's purpose names resolution only in the words "and resolve when contradicted"); and the witness shows two admissible settings with different consequences. **Exploratory — declared:** 3.2 closes the loop "when the environment confirms it", and 3.4 lists among the resolution conditions that the simulation "is externally confirmed through matched sensory input".

*The entry:* Core 2.5 · "Persistence of Sim(t) into the next cycle depends on E(t)" · Core: underdetermined (witness: Haskerton W-1/W-2, runs 5 and 3); Exploratory: declared (3.2, 3.4) · bears on *maintained* and *resolve*: how long a confirmed simulation is maintained cannot be settled from the Core.

### Non-example

**The Haskerton threshold pair.** Same shared rules and W-1's confirmation rule; the simulation formed at t = 1 is again 0.9; Input 0.6 at every cycle (m = 0.3, never a confirmation or a revision); stake values 6, 4.5, 6, 2. T-4 carries iff E(t) ≥ 4; T-5 carries iff E(t) ≥ 5.

T-4 carries the t = 1 simulation after cycles 1, 2 and 3 and releases it after cycle 4: run 4. T-5 carries it after cycle 1 and releases it after cycle 2 (4.5 < 5): run 2.

The pair looks like a witness — two renderings, one rule different, a computed difference in a consequence. It is not a witness for an underdetermined point. The status test is applied in order, and the point is open before the question of a witness arises: Core 2.5 names the threshold without a value ("A persistence threshold determines whether a simulation remains active into the next cycle.") and Core 4.6 lists parameter values among the permitted adaptations. The computation shows how much the open value matters on this schedule; the status comes from acknowledgement.

## Workshop (60 minutes)

### Guided practice

**About 25 minutes, in pairs, with Card 4 and the witness template.** The **Ilsworth clash** (invented; a ferry call, X = 'the ferry leaves on time').

*The point.* Core 2.2 says that at each cycle "a predictive simulation is formed". Core 2.5 lets a simulation persist "into the next cycle". When a simulation is carried into a cycle in which a new one is also formed, how do the two combine? Rendering A in Seminar 3 chose one answer without comment: the carried one replaces the new one.

*Shared rules:* F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t); belief value 0.5 (no lean), so Minfo(t) = 0.5; a new simulation is formed at every cycle — under ambiguity (a(t) ≥ 0.6) it takes the belief value, 0.5; under clear input it is F(t−1) rounded to one decimal; carried into t + 1 iff E(t) ≥ 4; F(0) = 0.8. Input 0.9 at cycle 1, 0.4 at cycle 2; stake value 5 at cycle 1.

- **N-1:** a carried simulation replaces the newly formed one.
- **N-2:** a carried simulation and the newly formed one are averaged.

Pairs fill the template: the two settings, the traces, the consequence, the statements both satisfy, the status.

*Expected witness.*

| t | Input | a(t) | Minfo | New simulation | Sim under N-1 | F under N-1 | Sim under N-2 | F under N-2 |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.9 | 0.2 (clear) | 0.5 | 0.8 (F(0)) | 0.8 | 0.76 (X) | 0.8 | 0.76 (X) |
| 2 | 0.4 | 0.8 | 0.5 | 0.5 (belief value) | 0.8 (carried) | 0.51 (X) | (0.8 + 0.5) ÷ 2 = 0.65 | 0.48 (not-X) |

Working: F(1) = 0.45 + 0.15 + 0.16 = 0.76, and E(1) = 5 carries the simulation into cycle 2 under both. F(2) under N-1 = 0.20 + 0.15 + 0.16 = 0.51; under N-2 = 0.20 + 0.15 + 0.13 = 0.48. For comparison, with no carried simulation (had E(1) been below 4), F(2) = 0.20 + 0.15 + 0.10 = 0.45.

*Consequence:* the readout at cycle 2 flips — X under N-1, not-X under N-2 — on an ambiguous cycle. It bears on *bias* (how strongly a carried simulation pulls the interpretation of ambiguous input) and *generated*.

*Statements both satisfy:* K2 (a simulation is formed at every cycle in both), K5 (three arguments; persistence by E(t)), K3, K4 (the prior acts only through retrieval and formation under ambiguity), K8 (a carried simulation keeps its identity: under N-2 its content value moves, as under revision, while its coding label stays — Core 4.6 permits "coding labels").

*Status:* underdetermined in the Core — the Core needs the point as soon as anything persists, no passage says how carried and new simulations combine, and Core 4.6's list does not name it. The Exploratory is no more specific (register: underdetermined in both).

**Support written out.** The witness template on the printout has the five Card 4 slots. For the statements slot, the sentence frame: 'Both renderings satisfy K__ because ____; the only rule that differs is ____.'

### Independent application

**About 30 minutes, alone.** The **Jarrowfield candidates** (invented): a hill-farm weather call, X = 'rain before the next reading'. Classify each of three candidate points with the status test, for the Core. For the one point that has a witness, build it on the printed rules and sequence.

- (a) Is affective intensity registered before the simulation is formed?
- (b) How fast does affective support fade?
- (c) Does the belief prior change from one episode to the next?

*Jarrowfield rules* (every number a rendering convention): F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t); under ambiguity (a(t) ≥ 0.6), Minfo(t) = the belief value and a new simulation = (Input(t) + belief value) ÷ 2, not rounded; under clear input, Minfo(t) = the record value 0.5; persistence iff E(t) ≥ 4; belief value 0.6 at the start, favouring X. Episode 1: three cycles, Input 0.8 at each (clear), stake 5 at each; a simulation at 0.7 is formed at cycle 1 and carried through cycle 3. Episode 2 begins with nothing carried; its cycle 1 has Input 0.4.

*Expected answers (teacher).*

(a) **Declared.** K2 gives the order: "affective intensity is registered, a predictive simulation is formed". A rendering that forms the simulation first and registers intensity afterwards breaks K2, so no admissible witness exists.

(b) **Open.** Core 2.5 names "Conditions of fading" without a value; Core 4.6 lists parameter values among the permitted adaptations. A pair with different fading rates would differ, but the status is settled by acknowledgement.

(c) **Underdetermined.** The Core needs the point whenever a rendering runs more than one episode. It calls the prior "affectively reinforced" (Core 2.1) and "affectively stabilized" (Core 2.4) but gives no rule for how it changes, and no passage acknowledges the point as free. The witness:

- **B-fixed:** the belief value stays 0.6.
- **B-drift:** between episodes, the belief value rises by 0.1 for each cycle of the previous episode whose input was at least 0.6 and whose readout was X.

| | Episode 1, each of cycles 1–3 | Belief value entering episode 2 | Episode 2, cycle 1 (Input 0.4, a = 0.8) |
|---|---|---|---|
| B-fixed | Minfo 0.5, Sim 0.7, F = 0.40 + 0.15 + 0.14 = 0.69 (X) | 0.6 | Minfo 0.6; Sim (0.4 + 0.6) ÷ 2 = 0.50; F = 0.20 + 0.18 + 0.10 = 0.48 (not-X) |
| B-drift | the same | 0.6 + 3 × 0.1 = 0.9 | Minfo 0.9; Sim (0.4 + 0.9) ÷ 2 = 0.65; F = 0.20 + 0.27 + 0.13 = 0.60 (X) |

*Consequence:* the first call of episode 2 flips (not-X against X) on an ambiguous cycle — a consequence for *bias*. *Statements both satisfy:* K1 — in both the prior is a "Cross-cycle constraint, not a momentary variable"; B-drift changes it only between episodes, never within a cycle or an episode (contrast Seminar 3's Rendering C, which recomputed it inside every cycle); K4 — no stage of its own, acting only under ambiguity on retrieval and formation; K3 and K5 untouched. If a student objects that B-drift ignores affect although Core 2.1 says "affectively reinforced", accept the repair 'count only cycles with stake at least 4': all three episode-1 cycles had stake 5, so the numbers do not change. *Exploratory status* (for students who add it): partly declared — 3.4 says "each partial confirmation feeds back into the belief structure that generated the simulation in the first place", and 4.2 that a belief is "reinforced enough times with sufficient affective backing", but neither gives a rule.

## Break (10 minutes)

## Critique (60 minutes)

### Critique round

**About 35 minutes; trios.** Each author presents the Jarrowfield classifications and witness. Critics challenge with the cards; authors answer with a named defence move. Formative and unscored.

| Challenge card | Target answer |
|---|---|
| 'Your drift rule makes the belief a momentary variable.' | Hold the position with a reason: the value changes only between episodes; within a cycle and within an episode it is fixed, so it stays a "Cross-cycle constraint, not a momentary variable" (K1). Cite the contrast with Rendering C, which recomputed it inside every cycle. If the author's drift rule does update within an episode, concede and change the analysis. |
| 'Your two renderings differ in more than one point.' | Compare the rule lists line by line. If only the belief rule differs, hold with the list as evidence. If, say, the formation rule also changed, concede and replace the witness: with two differences the flip cannot be attributed to the point. |
| 'What you found is only a parameter value.' | Apply the test in order. For (b), concede: fading rates are named without values (Core 2.5) and permitted (Core 4.6) — open. For (c), hold with a reason: no passage names a rule for the prior's change between episodes as a parameter or an adaptation; the belief-based constraint's degree is a parameter, but whether the prior itself changes across episodes is a different point. |

### Discussion prompts

**About 25 minutes, whole group.**

**1. If a witness's consequence changes nothing the Core predicts, is the point still worth an entry?**
*Expected reasoning:* Yes, as underdetermined. The status records what the text leaves undecided; whether the point is load-bearing — whether any of the Core's consequences rests on it — is a separate question, which Seminar 8 measures against a stated list of consequences.
*Common wrong answer:* 'No — then it doesn't matter.'
*Response:* Ask 'matters for what?' A point idle for one list of consequences can carry another. Recording it costs one line; dropping it loses the finding.

**2. Can the Exploratory's declaration settle a Core underdetermined point?**
*Expected reasoning:* It settles the Exploratory's status. For the Core the point stays underdetermined: the Core does not say what the Exploratory says. Importing the Exploratory's setting into a Core rendering is a choice with costs (for confirmation: an operation that recognises a match), which the Q2 project examines.
*Common wrong answer:* 'Yes — the editions are one framework.'
*Response:* The Core is the authority for TFL's claims, and Exploratory-only claims are taught as that edition's. Put the two status columns of the Haskerton entry side by side: the audit records both because they differ.

**3. Why must a witness vary one point only?**
*Expected reasoning:* Otherwise the difference in output cannot be attributed to the point. A witness is a controlled comparison: everything except the setting under audit is held fixed.
*Common wrong answer:* 'More differences make the witness stronger.'
*Response:* Change both the belief rule and the formation rule in the Jarrowfield pair and ask which change produced the flip. Nobody can say — and neither can the witness.

## Wrap-Up (15 minutes)

**Exit ticket** (alone, 7 minutes)

1. Change the Haskerton stake at cycle 3 from 6 to 3 and keep everything else. Recompute the run of the t = 1 simulation under W-1 and under W-2. Does this sequence still show the difference on that consequence? What does your answer show about witnesses?
2. Jarrowfield (b) is open. Give a pair of fading rules that produce different runs, and say in one sentence why the pair is not a witness for an underdetermined point.

**Answers**

1. Both runs are now 3: under W-1 the simulation is released after cycle 3 (stake 3 < 4); under W-2 it is confirmed at cycle 3 and closed. On this sequence the two settings do not come apart on that consequence. A witness needs a sequence on which they do; failing to find a difference on one sequence shows nothing about the point. *Also accepted:* a student who notices that the new simulation formed at cycle 4 (0.8) is carried into cycle 5 under W-1 (stake 6) but closed under W-2 (confirmed, m = 0.1) has found a consequence on which this sequence still separates the settings.
2. For example, with threshold 4 and support starting at 6: support falling by 1 per cycle (6, 5, 4, 3) gives a run of 4; falling by 2 per cycle (6, 4, 2) gives a run of 3. The pair is not a witness for an underdetermined point because the fading rate is open: Core 2.5 names the conditions of fading without a value and Core 4.6 permits parameter values.

**Closing.** The Q1 toolkit is complete: a purpose and an entry format (Seminar 1), a closure audit (Seminar 2), renderings and the Constraint Sheet (Seminar 3), and witnesses (today). Seminar 5 begins Q2 by asking what the Core's conditions say about where TFL applies and what counts as TFL.

**Test and project.** The Q1 test (120 minutes, 30 points) runs in its own period after this seminar. It covers Seminars 1–4 on one supplied invented rendering file; clean copies of both editions are permitted, and every card the items need is printed on the paper. The Q1 project, the audit of one cluster, is due after this seminar on the date the teacher has set.

## Support and extension

**Support.**

- For students whose two renderings drift apart: write the shared rules once, in a box, and the differing rule twice, one line each; nothing else may be written twice.
- For arithmetic: fill the trace columns left to right (Input, a(t), Minfo, Sim, F) before deciding carrying.
- For status errors: before building anything, have the student answer 'Which passage leaves this free?' If one exists, stop: the point is open.

**Extension.** Build a witness for whether a simulation released by low support can be re-formed with the same content in the next cycle and count as the *same* simulation. Vary only the identity rule (same label if the content value is equal; new label every time a simulation is formed) and compute a consequence that depends on it, such as a recurrence count on a five-cycle sequence of your own. Then say what the witness shows about Core 3.4's "Simulation coding" requirement ("Active content must remain distinguishable at the conceptual level."). *Expected:* the recurrence count differs between the identity rules while every K-statement holds, because Core 3.4 requires that content be distinguishable and Core 4.6 permits coding labels, but neither says when a re-formed simulation is the same one; the point is underdetermined unless a student argues that coding labels make it open, with that reading's cost stated.

## Homework notes

**Homework:** [Yarrowdene candidates](Homework/Seminar_04_Homework.md) — an invented orchard frost watch (X = 'frost forms before the next reading'). Task 1 (3 points): classify three candidate points. Task 2 (5 points): build the witness for point (c) on the printed rules. Task 3 (2 points): the edition-indexed status of (c).

**Task 1 (3 points; 1 each).**

| Point | Status (Core) | Reason |
|---|---|---|
| (a) The belief prior operates across cycles rather than within one | declared | Core 2.1: "Cross-cycle constraint, not a momentary variable"; no admissible witness exists, since a rendering with a momentary prior breaks K1 |
| (b) How strongly contradiction redirects the active simulation | open | Core 2.5 names "conditions of revision" without a value; Core 4.6 permits parameter values |
| (c) Whether the belief prior raises the revision threshold for belief-congruent simulations under ambiguity | underdetermined | the Core needs a revision rule for every simulation, no passage says whether the prior enters it, and no passage acknowledges the point as free; the witness in Task 2 shows two admissible answers |

**Task 2 (5 points).** The homework prints Rendering Y-1: F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t); a new simulation formed every cycle, a carried one taking its place; at cycle 1 the simulation formed is 0.9 (anticipating X); E(t) = the frost-risk rating; carried iff E(t) ≥ 4; after integration, if m(t) ≥ 0.5, the content becomes Input(t); belief value 0.7 favouring X, acting when a(t) ≥ 0.6 on retrieval (Minfo(t) = 0.7; otherwise the record value 0.5) and on formation; Input 0.8, 0.35, 0.4; ratings 6, 6, 3. Students write Y-2. Reference Y-2 (called R-bel below; Y-1 is R-flat): for a simulation on the belief's side (Sim > 0.5) at an ambiguous cycle, revise only when m(t) ≥ 0.6; otherwise as Y-1.

| t | Input | a(t) | Minfo | m(t) | R-flat: Sim, F | R-bel: Sim, F |
|---|---|---|---|---|---|---|
| 1 | 0.8 | 0.4 (clear) | 0.5 | 0.1 | 0.9; 0.40 + 0.15 + 0.18 = 0.73 (X) | 0.9; 0.73 (X) |
| 2 | 0.35 | 0.7 | 0.7 | 0.55 | 0.9; 0.175 + 0.21 + 0.18 = 0.565 (X); then revised to 0.35 | 0.9; 0.565 (X); kept (0.55 < 0.6) |
| 3 | 0.4 | 0.8 | 0.7 | R-flat 0.05; R-bel 0.5 | 0.35; 0.20 + 0.21 + 0.07 = 0.48 (not-X) | 0.9; 0.20 + 0.21 + 0.18 = 0.59 (X); kept (0.5 < 0.6) |

| Element | Points |
|---|---|
| Y-2 stated as a full rendering that differs from Y-1 only in the revision rule, with the prior entering it only for belief-congruent simulations at ambiguous cycles (any threshold above 0.55 separates the two on this sequence) | 2 |
| The traces computed correctly (the revision at cycle 2 under R-flat; the cycle-3 values 0.48 and 0.59) | 2 |
| The statements both satisfy: K6 (conditions of revision set), K8 (mismatch can trigger revision; greater mismatch never makes revision less likely for a given simulation), K4 (the prior acts only under ambiguity and is not a stage), K1–K3 and K5 untouched | 1 |

Consequence to be named: the cycle-3 call differs (not-X against X) — a consequence for *resolve* and *bias*. Error carried forward applies to the cycle-3 values. A student who revises before integrating at cycle 2 (F(2) = 0.175 + 0.21 + 0.07 = 0.455 under R-flat) has misread 'revision replaces the content' as acting within the cycle; give the trace points if the cycle-3 values follow correctly from that misreading and the misreading is noted. Any other admissible pair that differs only on (c) and changes a computed consequence earns full marks.

**Task 3 (2 points).**

| Element | Points |
|---|---|
| Core: underdetermined (the mechanism is silent on whether the prior enters revision), with the witness cited | 1 |
| Exploratory: declared that the prior enters the contradiction response — 3.3: which of revision and suppression occurs "depends jointly on how much affective support the simulation still carries and how strongly the belief prior favors reinterpretation over abandonment" | 1 |

*Alternative accepted for the second element:* a student who argues that Exploratory 3.3 settles revision *versus suppression*, not the threshold at which contradiction triggers any change, and so classifies the threshold question as underdetermined in the Exploratory too, earns the point if that reading is stated and 3.3 is quoted.
