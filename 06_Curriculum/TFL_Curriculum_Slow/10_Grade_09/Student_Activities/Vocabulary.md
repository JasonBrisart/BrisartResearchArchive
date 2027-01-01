# Vocabulary
**Grade 9** · The Formal System · **Student Activities** · **Quarters 1–4**

Every term the year defines, with the definition exactly as the lesson gives it, the lesson where it is taught, and one example and one non-example from Harbour Town (the invented ferry port of the year's cases: Tamsin at Pier 3, the ticket office, Platform 2 station, the quay). Numbers in the examples are classroom conventions, not manuscript values.

## Quarter 1

| Term | Definition | Lesson | Example | Non-example |
|---|---|---|---|---|
| declared variable | One of the five quantities the Core names for every cycle: `Input(t)`, `Minfo(t)`, `Sim(t)`, `E(t)`, `F(t)` (Core 2.1). | 1 | `Minfo(t)` for Tamsin: last week the 8:05 left on time. | ‘Tamsin's mood today’ listed as a sixth variable. |
| belief prior | A stabilized, affectively reinforced constraint on retrieval and simulation under ambiguity that operates across cycles; it is not a momentary variable (Core 2.1, 2.4). | 1 | A long-held expectation that Harbour Town ferries are always punctual. | A value recomputed for Tamsin every cycle and written inside the bracket. |
| integration input | A declared variable that is an argument of integration: `Input(t)`, `Minfo(t)` or `Sim(t)` (Core 2.1 table, "Integration input"). | 1 | A faint horn through the fog, coded as `Input(t)`. | `E(t)`, how intensely the moment registers. |
| integration relation | `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`: the Core's compact statement of how the current state is formed (Core 2.5). | 2 | Tamsin's current state formed from the horn, last week's departure and her expectation. | `F(t) = Integration[Input(t), Minfo(t), Sim(t), E(t)]` (Dev's second note). |
| argument (of a relation) | A quantity written inside the brackets of a relation; the relation takes it as input. | 2 | `Sim(t)` in the integration relation. | `E(t)` in the persistence rule's sentence, which is not a bracket of integration. |
| persistence rule | "Persistence of Sim(t) into the next cycle depends on E(t)" (Core 2.5). | 2 | Tamsin's expectation is carried into the next cycle because `E(t)` is high. | ‘`E(t)` adds to `F(t)`.’ |
| notational summary | The Core's own description of its compact form: a restatement of the prose that commits the framework to nothing more (Core 2.5). | 2 | Reading `Integration[…]` as shorthand for Core 2.1–2.4. | Reading `Integration[…]` as a formula with hidden numbers. |
| source tension | Two passages in the manuscripts that say incompatible things about the same point. | 2 | The two Core 2.1 tables on affect (tension 1). | Two passages that say the same thing in different words. |
| classroom convention | A number or rule the course adds so that calculation is possible, which the manuscripts do not give; it is always labelled. | 3 | The 0–10 scale for Tamsin's ferry (0 = the ferry is certainly not leaving now). | "A persistence threshold" — Core 2.5 names it; only its value 5 is a convention. |
| classroom model | The weighted-sum version `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)` on a 0–10 scale, with weights that are at least 0 and add to 1 (classroom conventions). | 3 | Tamsin (2, 8, 6) with weights (0.5, 0.3, 0.2) gives 4.6. | A worksheet that writes ‘Core 2.5: w1 = 0.5’. |
| integration weight | In the classroom model, the number w1, w2 or w3 that multiplies one integration input; the Core names "relative integration weights" but gives no values (Core 2.5). | 3 | w2 = 0.3 on `Minfo(t)` in Tamsin's run. | θ = 5, which is a threshold, not a weight. |
| contribution | In the classroom model, weight × value for one integration input in one cycle. | 4 | 0.3 × 8 = 2.4 from `Minfo(t)` for Tamsin. | The weight 0.3 on its own. |
| dominant contribution | The largest contribution in a cycle. | 4 | `Minfo(t)`'s 1.6 under weights (0.6, 0.2, 0.2), larger than `Input(t)`'s 1.2. | `Input(t)` because w1 = 0.6 is the largest weight. |
| conditional determinism | The property of the fixed-weight classroom model that the same inputs with the same weights and conventions always give the same `F(t)`; neither edition makes this claim. | 5 | Groups North and South both get 4.6 once they use the same weights on (2, 8, 6). | ‘TFL guarantees Tamsin will always expect the same thing.’ |
| model-added assumption | Something true of the classroom model only because the course built it that way. | 5 | Weights stay fixed for a whole run. | `E(t)` is absent from integration — that is a Core commitment. |
| run | One calculation of the classroom model on one set of inputs, with one set of weights and conventions. | 6 | Group Gull's calculation of Tamsin's cycle with (0.5, 0.3, 0.2). | The whole Harbour Town case, which many runs can use. |
| underdetermined | Said of parameter values when the available records fit more than one set of values. | 8 | Pier 3 record (4, 6, 8, F 6.0) fits both (0.4, 0.2, 0.4) and (0.2, 0.6, 0.2). | Weights after two records with independent inputs (Lesson 24). |

## Quarter 2

| Term | Definition | Lesson | Example | Non-example |
|---|---|---|---|---|
| variable closure | The commitment that TFL explains with its declared variables and the belief prior only, adding no undeclared variables or latent stages (Core 2.1, 3.4; Exploratory 3.6). | 9 | Explaining Tamsin's lingering expectation through `E(t)` and the persistence rule. | Adding ‘ferry luck’ to explain it. |
| latent stage | An unnamed extra processing step; the Core says its dynamics do not come from "unspecified latent stages" (Core 1.0). | 9 | ‘A hidden worry module’ switching on between memory and expectation. | Retrieval of last week's timetable — that is `Minfo(t)`. |
| absorption | Expressing a proposed factor entirely through the declared variables and the belief prior. | 10 | The thickness of the fog expressed as part of `Input(t)`. | Relabelling the ferry's reputation as `Input(t)` although it is not sensed now. |
| testable claim | A claim that some possible record could contradict. | 11 | ‘Under weights (0.5, 0.3, 0.2), Tamsin's coded F is 4.6’ — a record of 7.0 contradicts it. | ‘F = 4.6 + X, with X free’ — every record fits. |
| boundary condition | A condition under which the Core says the framework applies; where it falls away, the framework's "explanatory reach becomes limited" (Core 3.4). | 12 | At the quay, predictive content stays distinguishable: an expectation of the ferry can be identified from cycle to cycle. | A storm making every signal at the quay chaotic is a case where that condition falls away, not a condition itself; nor is a run missing its record on a calm morning, then blamed on ‘chaos’. |
| trace | A cycle-by-cycle table that computes F(t) and decides what Sim(t+1) is, using rules T1–T3. | 13 | Tamsin's five cycles: F 4.6, 5.1, 7.8, 8.2, 8.7. | A single `F(t)` calculation. |
| propagation | Carrying the cycle's integrated state forward as the prior for the next cycle (Core 2.2). | 13 | After release, Tamsin's `F(3)` = 7.8 becomes `Sim(4)` = 8. | `E(t)` being added into the next `F(t)`. |
| persistence threshold | The level of E(t) at or above which a simulation is carried into the next cycle; the Core names it (Core 2.5); the value 5 is a classroom convention. | 13 | `E(2)` = 6 ≥ 5, so Tamsin's `Sim(3)` = 6. | ‘Core 2.5 sets the threshold at 5.’ |
| carried error | A mistake in one cycle that changes values in later cycles. | 15 | Orla's wrong `F(2)` = 4.7, released into `Sim(3)` = 5 instead of 4. | Jory's wrong `F(1)` = 3.8 in a cycle that persists, which never reaches `Sim(2)`. |
| bounded conclusion | A conclusion that says what the evidence shows, under which conventions, and what it does not show. | 16 | ‘In this run (weights 0.4, 0.2, 0.4; θ = 5; release with rounding — classroom conventions) on an invented record, F rose from 4.8 to 6.8, mainly through the `Input(t)` contribution; it shows nothing about any person or about TFL's values.’ | ‘The model proves the grey evening made Mabli lose hope.’ |

## Quarter 3

| Term | Definition | Lesson | Example | Non-example |
|---|---|---|---|---|
| parameter | One of the controllable dimensions the Core lists in 2.5: relative integration weights, persistence threshold, conditions of fading, conditions of revision, belief-based constraint. | 17 | The persistence threshold in the Harbour Town model. | The rounding rule (halves up), a convention with no Core 2.5 dimension. |
| fading rate | In the classroom model, the amount E(t) falls in each cycle without reinforcement (classroom convention modelling Core 2.5 "conditions of fading"). | 18 | d = 2 for Corin's unreinforced expectation of the supply boat: `E(t)` 8, 6, 4, released after cycle 3. | A value given in the Core. |
| empirical translation | Turning the framework into a study with records (Core 4.4: "Any later empirical translation of TFL would need some way of making visible…"). | 19 | The Fog Signal card game as a study design. | Running the classroom model on invented numbers. |
| observable sign | Something that could be recorded in a task and that would make one of the Core 4.4 tendencies visible. | 19 | How often ambiguous horn tones are tapped ‘departure’. | ‘The exact w2 inside a player.’ |
| simulation strength | In the Core, described "only through the persistence of identifiable content across windows and its influence on ambiguity-sensitive behavior" (Core 5.1). | 20 | Fog Signal player P1's repeated ‘departure’ readings of ambiguous cards. | A player saying ‘I was strongly expecting it’, on its own. |
| introspective report | What a participant says about their own active content; it "cannot bear the full interpretive weight of the model on its own" (Core 5.2). | 20 | P2's ‘yes, I kept expecting departure’. | P2's 3 of 10 ambiguous cards read as ‘departure’ — that is behaviour. |
| silence | A manuscript is silent on a point when no passage states anything about it. | 21 | How many milliseconds a cycle lasts at Pier 3. | Whether affect is an argument of integration — Core 2.5 denies it. |
| denial | A passage states that something is not so (e.g. affect "is not an argument of integration", Core 2.5). | 22 | ‘The belief prior is recomputed every cycle’ — denied by Core 2.1. | ‘A cycle lasts 200 ms’ — no passage denies it; it is silence. |
| scope exclusion | A passage states that the framework does not explain or cover something (e.g. Core 5.4). | 22 | ‘TFL prescribes therapy for nervous ferry passengers’ — excluded by Core 5.4. | ‘Affect is an argument of integration’ — a denial, not an exclusion. |
| estimate | A parameter value worked out from records under a stated model. | 23 | Pier 3 records A and B give w = (0.4, 0.2, 0.4) under the classroom model. | ‘TFL's weights are (0.4, 0.2, 0.4).’ |

## Quarter 4

| Term | Definition | Lesson | Example | Non-example |
|---|---|---|---|---|
| structural argument | An argument about a proposed modification with five parts: the change, the manuscript's position, permitted-or-not (Core 4.6, 3.4), cost to testability, bounded conclusion. | 25 | Dev's proposal ‘let E(t) scale the weights’ argued in five parts, ending with a bounded verdict. | ‘E(t) scaling weights is bad because it feels wrong.’ |
| permitted adaptation | A change the Core allows "at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings" (Core 4.6). | 25 | Re-coding Harbour Town inputs on a 0–100 scale (coding labels). | Removing the persistence rule from the model. |
| steelman | The strongest version of the opposing case, one its supporters would sign. | 26 | The case for a 200 ms window built on window-count arithmetic and Core 4.6 "parameter values". | ‘Some people like 200 ms because it is a round number.’ |
| engaging response | A reply to a challenge that answers the specific point raised. | 28 | Answering ‘re-coding changes the trace’ by recomputing with the rounding rule re-stated. | Repeating that re-coding is a coding label. |
