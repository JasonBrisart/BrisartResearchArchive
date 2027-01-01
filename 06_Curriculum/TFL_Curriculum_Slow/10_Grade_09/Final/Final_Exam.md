# Final Exam — The Formal System
**Grade 9** · The Formal System · **Quarter 4** · **50 minutes** · **50 points**

Name: ______________________  Date: ______________

Working time: 49 minutes, from one minute into the period to its end; answer all seven items and show your working; a calculator is allowed; all cases are invented, and every number is a classroom convention, not a manuscript value, unless it is quoted with a section; where an item asks for a passage, give its letter from the passage strip (you may also cite any other section you know), and note that not every passage on the strip is needed.

**The Core's two rules (Core 2.5).** `F(t) = Integration[Input(t), Minfo(t), Sim(t)]` · "Persistence of Sim(t) into the next cycle depends on E(t)"

**Tracing rules (classroom conventions, not manuscript values).** T1: `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)`, weights at least 0 and adding to 1; `E(t)` never appears in this line. T2: if `E(t)` ≥ θ the simulation persists, `Sim(t+1)` = `Sim(t)`; if `E(t)` < θ it is released, `Sim(t+1)` = `F(t)` rounded to the nearest whole number (halves round up). T3: no other term may be added. All values are coded on a 0–10 scale.

**Passage strip (the manuscript's exact words).**
- **A** — Core 2.1, second table, the integrated current state: "The current state reflects the best available integration of input, memory, simulation, and affect."
- **B** — Core 2.1, first table, the belief prior: "A stabilized, affectively reinforced constraint on retrieval and simulation under ambiguity, operating across cycles rather than within any single one." Its role in the same table: "Cross-cycle constraint, not a momentary variable".
- **C** — Core 2.2: "The resulting state is then propagated forward as a prior that conditions subsequent simulation and updating."
- **D** — Core 2.5: "Affective state is deliberately absent from this relation. It is not an argument of integration"
- **E** — Core 2.5: "This compact form is offered only as a notational summary of what the preceding subsections already state in full. It commits the framework to nothing beyond what has already been described"
- **F** — Core 3.4: "It does not extend beyond the declared variables of sensory input, retrieved memory content, predictive simulation, affective intensity, integrated current state, and belief-based prior constraint."
- **G** — Core 4.6: "Adaptations are permitted at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings. Adaptations are not permitted if they eliminate fixed temporal windows, content-identifiable simulation, affective persistence, belief-constrained retrieval, contradiction-driven updating or suppression, or meaningful comparison against uncertainty-only, arousal-only, and habit-based alternatives." (The last item, comparison with simpler accounts, is Grade 11 material.)
- **H** — Core 5.3: "Between-person variation may be understood as differences in how readily simulations persist, how quickly they fade, and how strongly contradiction redirects them."

**The case for items 1–5 and 7.** Invented relay runner **Juno** waits on the start line of a windy track for the starter's whistle. Scale: 0 = "the whistle is certainly not sounding now", 10 = "the whistle is certainly sounding now".

---

**1.** Juno's training group wrote five lines on a model card and put a section beside each one. For each line, decide whether the Core **states** it, **denies** it, places it **out of scope** (scope exclusion), or is **silent** on it (so that, if the course uses it, it is a classroom convention). Give the passage letter or Core section that settles each verdict, where there is one; it need not be the section the group wrote. *(6 points)*

(a) ‘Juno's affective state is one of the things her integrated current state is formed from (Core 2.1).’ For this line, also name the passage on the strip that seems to say the opposite of your verdict, and say which of the two the course follows, and why. *(2 of the 6 points)*
(b) ‘Core 2.5's compact relation commits TFL to something its prose does not state: that the three integration inputs are added with fixed weights (Core 2.5).’
(c) ‘When the whistle is hard to make out, Juno's long-built expectation steers which memories are brought forward (Core 2.4).’
(d) ‘In Juno's model, a released simulation is replaced by `F(t)` rounded to the nearest whole number (Core 2.3).’
(e) ‘TFL tells Juno's coach which pre-race routine will steady her nerves (Core 5.3).’

---

**2.** Two invented records from Juno's training sessions are coded on the 0–10 scale and are assumed to share one fixed set of weights that add to 1 (classroom conventions). *(9 points)*

| Record | `Input(t)` | `Minfo(t)` | `Sim(t)` | `F(t)` |
|---|---|---|---|---|
| P | 9 | 2 | 6 | 3.5 |
| Q | 3 | 8 | 4 | 6.7 |

(a) Find w1, w2 and w3, and check your weights on one record.
(b) Another cycle from the same session is coded `Input(t)` = 6, `Minfo(t)` = 4, `Sim(t)` = 2. Using your weights, which contribution is dominant?
(c) Keep w3 as it is. How much weight would have to move from w2 to w1 before `Input(t)` gave the largest contribution in that cycle? Show the value of w1 at which the two contributions tie, and check one value just beyond it.
(d) In two sentences, say what your estimate in (a) shows and what it does not show.

---

**3.** Juno's coach codes her start in a windy final. Weights (0.3, 0.2, 0.5), θ = 5, `Sim(1)` = 3. *(8 points)*

| Cycle | `Input(t)` | `Minfo(t)` | `Sim(t)` | `E(t)` | `F(t)` | Persist or release? | `Sim(t+1)` |
|---|---|---|---|---|---|---|---|
| 1 | 2 | 6 | 3 | 9 | | | |
| 2 | 6 | 9 | | 2 | | | |
| 3 | 9 | 8 | | 4 | | | |

(a) Complete the trace.
(b) The coach's report says: ‘The gusts rattled Juno at cycle 2. Her E(t) fell to 2, and that pushed her current state up from 3.3 to 6.8. The model always gives the same output for the same inputs, so TFL guarantees that Juno will react this way in every windy final.’ Rewrite the report as a bounded conclusion, and name the passage on the strip that rules out each of two of its claims.

---

**4.** The coach then proposes a new rule for Juno's model, with a reason: ‘A simulation is released only when E(t) has been below θ in this cycle *and* in the cycle before; otherwise it persists. Passage H (Core 5.3) says people differ "in how readily simulations persist", so the Core itself asks for a rule like mine.’ *(8 points)*

(a) Re-run cycles 2 and 3 of item 3 under the coach's rule. What changes?
(b) Decide whether the coach's rule is a permitted adaptation of the classroom model, and whether the coach's reason supports it. Justify your verdict with passages from the strip, say what the rule does to testability, and end with a bounded conclusion.

---

**5.** Three additions are proposed for Juno's model. For each, decide whether it can be absorbed (say into which declared variable, or the belief prior), whether it adds an undeclared variable (say what that costs), or whether it falls where the Core says TFL's explanatory reach becomes limited (name the condition). *(6 points)*

(a) The starter's arm, which Juno sees rising just before the whistle.
(b) A ‘nerves’ number N, added to `F(t)` and chosen after each race so that the run matches the coach's record.
(c) A heat collapse on the start line that leaves Juno barely conscious. For (c), also say whether placing this case outside TFL's reach is principled or a convenient dodge, and why.

---

**6.** In an invented card game at the track, a player marks ‘yes’ to ‘Were you expecting the whistle through the gusts?’, yet reads only 2 of 12 ambiguous whistle-tone cards as ‘whistle’. The game also kept two other columns: a wristband reading, coded 0–10, which stayed at 8 throughout; and a card-by-card record, which shows that the player never read two cards in a row as ‘whistle’. A report on the game says: ‘The wristband stayed at 8, which proves the player's whistle expectation persisted from card to card.’ Rewrite this as a bounded conclusion and give the two Core sections your rewrite depends on. *(3 points)*

---

**7.** Proposal: ‘let the belief prior enter the integration bracket as a fourth argument, with its own weight w4’. *(10 points)*

(a) Write a structural argument about the proposal in five labelled parts. Use passages from the strip where you state the manuscript's position, and end with a bounded conclusion.
(b) A challenger replies: ‘The belief prior already shapes `Minfo(t)` and `Sim(t)` whenever the whistle is unclear, and passage C (Core 2.2) says the resulting state "is then propagated forward as a prior" into every cycle. So belief is in the loop every cycle already — your argument changes nothing.’ Sum up the challenger's point in a few words, then reply to that point in two or three sentences.

---

End of paper. Use the end-of-paper check on your cover sheet.
