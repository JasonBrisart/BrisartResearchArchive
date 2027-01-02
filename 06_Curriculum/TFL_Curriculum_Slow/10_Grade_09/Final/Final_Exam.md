# Final Exam — The Formal System
**Grade 9** · The Formal System · **Quarter 4** · **50 minutes** · **50 points**

Name: ______________________  Date: ______________

Working time: 49 minutes. Show your working; a calculator is allowed. Cases are invented, and numbers are classroom conventions unless quoted with a section. For a passage, give its strip letter or a section; not every passage is needed.

**The Core's two rules (Core 2.5).** `F(t) = Integration[Input(t), Minfo(t), Sim(t)]` · "Persistence of Sim(t) into the next cycle depends on E(t)"

**Tracing rules (classroom conventions, not manuscript values).** T1: `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)`, weights at least 0 and adding to 1; `E(t)` never appears in this line. T2: if `E(t)` ≥ θ the simulation persists, `Sim(t+1)` = `Sim(t)`; if `E(t)` < θ it is released, `Sim(t+1)` = `F(t)` rounded to the nearest whole number (halves round up). T3: no other term may be added. All values are coded on a 0–10 scale.

**Passage strip (the manuscript's exact words).**
- **A** — Core 2.1, second table: "The current state reflects the best available integration of input, memory, simulation, and affect."
- **B** — Core 2.1, first table (belief prior): "A stabilized, affectively reinforced constraint on retrieval and simulation under ambiguity, operating across cycles rather than within any single one."
- **C** — Core 2.2: "The resulting state is then propagated forward as a prior that conditions subsequent simulation and updating."
- **D** — Core 2.5: "Affective state is deliberately absent from this relation. It is not an argument of integration"
- **E** — Core 2.5: "This compact form is offered only as a notational summary of what the preceding subsections already state in full. It commits the framework to nothing beyond what has already been described"
- **F** — Core 3.4: "It does not extend beyond the declared variables of sensory input, retrieved memory content, predictive simulation, affective intensity, integrated current state, and belief-based prior constraint."
- **G** — Core 4.6: "Adaptations are permitted at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings. Adaptations are not permitted if they eliminate fixed temporal windows, content-identifiable simulation, affective persistence, belief-constrained retrieval, contradiction-driven updating or suppression …"
- **H** — Core 5.3: "Between-person variation may be understood as differences in how readily simulations persist, how quickly they fade, and how strongly contradiction redirects them."

**The case for items 1–5 and 7.** Invented relay runner **Juno** waits on a windy start line for the starter's whistle. Scale: 0 = "the whistle is certainly not sounding now", 10 = "certainly sounding now".

---

**1.** Juno's training group wrote five model-card lines, each with a section. Decide whether the Core **states**, **denies**, **excludes from scope** or is **silent** on each line (if silent, any course use is a classroom convention), and give the passage letter or section that settles it — not necessarily the group's. *(6 points)*

(a) ‘Juno's affective state is one of the things her integrated current state is formed from (Core 2.1).’ Also name the strip passage that seems to say the opposite, and which one the course follows and why. *(2 of the 6 points)*
(b) ‘Core 2.5's relation commits TFL to adding the three integration inputs with fixed weights (Core 2.5).’
(c) ‘When the whistle is hard to make out, Juno's long-built expectation steers which memories are brought forward (Core 2.4).’
(d) ‘In Juno's model, a released simulation is replaced by `F(t)` rounded to the nearest whole number (Core 2.3).’
(e) ‘TFL tells Juno's coach which pre-race routine will steady her nerves (Core 5.3).’

---

**2.** Two invented records from Juno's training share one fixed set of weights that add to 1 (classroom conventions). *(9 points)*

| Record | `Input(t)` | `Minfo(t)` | `Sim(t)` | `F(t)` |
|---|---|---|---|---|
| P | 9 | 2 | 6 | 3.5 |
| Q | 3 | 8 | 4 | 6.7 |

(a) Find w1, w2 and w3, and check your weights on one record.
(b) Another cycle is coded `Input(t)` = 6, `Minfo(t)` = 4, `Sim(t)` = 2. With your weights, which contribution is dominant?
(c) Keep w3 fixed. How much weight must move from w2 to w1 before `Input(t)` gives the largest contribution in that cycle? Show the tie value of w1 and check a value just beyond it.
(d) In two sentences, say what your estimate in (a) shows and what it does not show.

---

**3.** Juno's coach codes her start in a windy final. Weights (0.3, 0.2, 0.5), θ = 5, `Sim(1)` = 3. *(8 points)*

| Cycle | `Input(t)` | `Minfo(t)` | `Sim(t)` | `E(t)` | `F(t)` | Persist or release? | `Sim(t+1)` |
|---|---|---|---|---|---|---|---|
| 1 | 2 | 6 | 3 | 9 | | | |
| 2 | 6 | 9 | | 2 | | | |
| 3 | 9 | 8 | | 4 | | | |

(a) Complete the trace.
(b) The coach's report: ‘The gusts rattled Juno at cycle 2. Her E(t) fell to 2, which pushed her current state up from 3.3 to 6.8. The model always gives the same output for the same inputs, so TFL guarantees Juno will react this way in every windy final.’ Rewrite it as a bounded conclusion, naming the strip passage that rules out each of two of its claims.

---

**4.** The coach proposes a new rule for Juno's model: ‘A simulation is released only when E(t) has been below θ in this cycle *and* the cycle before; otherwise it persists. Passage H says people differ "in how readily simulations persist", so the Core itself asks for a rule like mine.’ *(8 points)*

(a) Re-run cycles 2 and 3 of item 3 under this rule. What changes?
(b) Decide whether the rule is a permitted adaptation of the classroom model and whether the coach's reason supports it. Justify your verdict with strip passages, say what the rule does to testability, and end with a bounded conclusion.

---

**5.** Three additions are proposed for Juno's model. For each, decide whether it can be absorbed (into what), adds an undeclared variable (at what cost), or falls where TFL's explanatory reach becomes limited (which condition). *(6 points)*

(a) The starter's arm, which Juno sees rising just before the whistle.
(b) A ‘nerves’ number N, added to `F(t)` and chosen after each race so that the run matches the coach's record.
(c) Heatstroke on a very hot race day, so severe that Juno cannot take in what is happening. Also say whether placing this case outside TFL's reach is principled or a convenient dodge, and why.

---

**6.** In an invented card game at the track, a player answers ‘yes’ to ‘Were you expecting the whistle through the gusts?’ but reads only 2 of 12 ambiguous whistle-tone cards as ‘whistle’. A wristband reading (0–10) stayed at 8, and the card-by-card record shows no two ‘whistle’ readings in a row. A report says: ‘The wristband stayed at 8, so the player's whistle expectation persisted from card to card.’ Rewrite this as a bounded conclusion, giving the two Core sections it depends on. *(3 points)*

---

**7.** Proposal: ‘let the belief prior enter the integration bracket as a fourth argument, with its own weight w4’. *(10 points)*

(a) Write a structural argument about the proposal in five labelled parts, using strip passages for the manuscript's position and ending with a bounded conclusion.
(b) A challenger: ‘The belief prior already shapes `Minfo(t)` and `Sim(t)` when the whistle is unclear, and passage C says the resulting state "is then propagated forward as a prior". So belief is in every cycle already; your argument changes nothing.’ State the challenger's point in a few words, then reply to it in two or three sentences.

---

End of paper. Use the end-of-paper check on your cover sheet.
