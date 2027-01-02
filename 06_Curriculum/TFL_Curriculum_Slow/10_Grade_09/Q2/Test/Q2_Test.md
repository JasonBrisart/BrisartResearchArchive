# Quarter 2 Test — Closure and the Trace
**Grade 9** · The Formal System · **Quarter 2** · **50 minutes** · **46 points**

Name: ______________________  Date: ______________

Answer every item; show every calculation, give Core sections where asked, and remember that all weights, thresholds and scales below are classroom conventions, not manuscript values.

**Tracing rules (for items 5–8).** **T1** `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)`; `E(t)` never appears in this line. **T2** If `E(t)` is at or above the threshold (5 unless an item states another value), `Sim(t+1)` = `Sim(t)` (persist). If `E(t)` is below the threshold, `Sim(t+1)` = F(t) rounded to the nearest whole number, halves rounding up (release). **T3** No other term may be added. Show F to one decimal place.

**1.** An invented revision card reads as follows; answer (a)–(c) below it. *(4 points)*

> *Variable closure (Core 3.4): TFL says that nothing exists in a mind except sensory input, memory, simulation, affect and the integrated state. So illness cannot change anyone's expectations.*

(a) Name one thing the card gets right. (b) Name two things it gets wrong, using what Core 2.1 or Core 3.4 actually says. (c) Rewrite the card's first sentence so that it is accurate.

**2.** Invented case: Wilmer, night porter at the Harbour Town railway hotel, waits at the door for the late coach from the station. Two factors are proposed. For each, give a verdict (absorbed / partly absorbed / not absorbed — reach limited) and the mapping, with the reason it fits the Core's definition. *(4 points)*

(a) The floodlight over the coach park is flickering, so the outline of any vehicle turning in is hard to make out.
(b) A long-held view, built up over many winters, that the late coach never arrives before midnight.

**3.** A new context (invented). The Harbour Town tide club predicts each morning's water level at the quay, in metres, with the rule *Level = 0.5 × yesterday's level + 0.5 × the tide-table value*. Two members propose changes. Pia adds a term K that is set each morning *after* the level has been measured, "to cover local effects". Sol adds a term K = +0.3 that is fixed for the whole month *before* any measurement is taken. The club treats a gap of 0.1 m or more between prediction and measurement as a contradiction (club convention). One morning: yesterday's level 2.0 m, tide-table value 3.0 m, measured level 3.4 m. *(5 points)*

(a) What value of K makes Pia's version fit this morning's measurement?
(b) What does Sol's version predict, and does the measurement contradict it?
(c) Define *testable claim*. Which version makes a testable claim, and why can no measurement ever contradict the other?
(d) The classroom model of TFL forbids Pia's kind of term. Name the commitment that forbids it, with a Core section.

**4.** Two invented Debate Club members disagree: Wynn says closure is a convenient excuse; Cato says it is a principled limit. Three observations are offered. *(4 points)*

- **O1.** Suppose an invented Debate Club member called a case "outside TFL's reach" only after the model's output failed to match its record.
- **O2.** Core 3.4 names the situations where its conditions fall away (chaotic input, absent simulation content, extreme physiological disruption) before any case is examined, and some of them can be checked without knowing whether the model's output matched.
- **O3.** The Exploratory Edition uses different words from the Core for what happens in those situations.

(a) Which observation bears most directly on whether the limit *itself* is principled? Explain. (b) Which observation is about how people *use* the limit, and why does it not settle the question on its own? (c) Name the Core 3.4 condition that comes with no test, and say which side it helps.

**5.** Invented case: Petrus, night watchman at the Harbour Town grain wharf, expecting the grain barge to come alongside. Scale: 0 = "the barge is certainly not coming alongside now", 10 = "the barge is certainly coming alongside now". Weights (0.4, 0.4, 0.2), threshold 5, `Sim(1)` = 5. Complete the trace, showing the three contributions in each row. *(10 points)*

| Cycle | Input | Minfo | Sim | Contributions | F(t) | E(t) | Persist or release? | Sim(t+1) |
|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 6 | 5 | | | 8 | | |
| 2 | 4 | 6 | | | | 3 | | |
| 3 | 7 | 8 | | | | 6 | | |
| 4 | 10 | 6 | | | | 2 | | |

**6.** Dev (an invented student) traced an invented record from the Harbour Town boat-lift, where a crew waits for the lift to start raising their boat (scale: 0 = "the lift is certainly not starting now", 10 = "the lift is certainly starting now"), with weights (0.5, 0.3, 0.2), threshold 5 and `Sim(1)` = 4. His trace breaks the rules twice. Name the row of each break, the rule it breaks (T1, T2 or T3) and the Core passage behind that rule. *(6 points)*

| Cycle | Input | Minfo | Sim | E | Dev's working | Dev's F | Dev's decision | Dev's Sim(t+1) |
|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 5 | 4 | 6 | 1.5 + 1.5 + 0.8 + 0.6 | 4.4 | persist | 4 |
| 2 | 8 | 6 | 4 | 3 | 4.0 + 1.8 + 0.8 | 6.6 | persist | 4 |
| 3 | 8 | 6 | 4 | 4 | 4.0 + 1.8 + 0.8 | 6.6 | — | — |

**7.** Repair Dev's trace from item 6. *(7 points)*

(a) Give the correct F for each row and the correct `Sim(3)`.
(b) One of Dev's two breaks did not change any later value. Which one, and why not?
(c) The other break did change the final F. Which one, and by how much?

**8.** Invented case: Solvei, on the Harbour Town east pier, expecting the fishing fleet to come in. Scale: 0 = "the fleet is certainly not coming in now", 10 = "the fleet is certainly coming in now". The completed trace below uses weights (0.2, 0.3, 0.5), **threshold 6** and `Sim(1)` = 8, all classroom conventions. *(6 points)*

| Cycle | Input | Minfo | Sim | Input contribution | Minfo contribution | Sim contribution | F(t) | E(t) | Persist or release? | Sim(t+1) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 6 | 7 | 8 | 1.2 | 2.1 | 4.0 | 7.3 | 8 | persist | 8 |
| 2 | 3 | 7 | 8 | 0.6 | 2.1 | 4.0 | 6.7 | 5 | release | 7 |
| 3 | 2 | 5 | 7 | 0.4 | 1.5 | 3.5 | 5.4 | 4 | release | 5 |
| 4 | 2 | 5 | 5 | 0.4 | 1.5 | 2.5 | 4.4 | 3 | release | 4 |
| 5 | 2 | 5 | 4 | 0.4 | 1.5 | 2.0 | 3.9 | 7 | persist | — |

An invented newsletter writes: *Solvei's hope collapsed in cycle 3 because her worry dropped to 4. The model shows that anyone watching for the fleet gives up within three cycles.*

(a) F fell from 6.7 to 5.4 in cycle 3. Using the contributions, say what caused that fall inside the model, and what `E(3)` = 4 changed instead.
(b) Name two other faults in the newsletter's sentences.
(c) Rewrite the newsletter's claim as a bounded conclusion.
