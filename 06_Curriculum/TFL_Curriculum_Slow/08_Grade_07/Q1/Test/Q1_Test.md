# Quarter 1 Test — Will It Carry?
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **45 minutes** · **46 points**

Name: ______________________  Date: ______________

Answer every item; the rules you need are printed in the box, and every number they contain is a classroom convention, not a manuscript value.

**Rules for this test** (each a classroom convention, not a manuscript value)

- **Coding.** E(t) is coded from 0 (no intensity described) to 10 (the highest intensity in the case), using the coding card given in the item.
- **Threshold.** θ is the persistence threshold; θ = 5 unless an item says otherwise. A simulation is carried into the next window when E(t) is at or above θ.
- **Run.** A simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it. The persistence run is the number of windows in which it is active.
- **Fading.** With no reinforcement, E(t) in the next window = E(t) in this window − the fading rate (never below 0). In a reinforced window the record states E(t) and the fading rate is not applied in that window.
- **Endings.** Decayed: E(t), falling by the fading rate, dropped below θ. Released: E(t) dropped below θ in one recorded fall larger than the fading rate. Replaced: a different Sim(t) was active in the next window. A simulation that forms with E(1) below θ is labelled decayed.
- **Seconds.** One window is treated as 200 ms; seconds = windows × 0.2.

The cases: **Declan Frost** is the warden of the Gull Island campsite. **Ama Boateng** teaches kayaking from the Gull Island slipway.

---

**1.** Here are four sentences from the Core Edition, without their section numbers. *(4 points)*

- A. "Affective intensity functions exclusively as a persistence condition."
- B. "Persistence of Sim(t) into the next cycle depends on E(t)"
- C. "F(t) = Integration[Input(t), Minfo(t), Sim(t)]"
- D. "A persistence threshold determines whether a simulation remains active into the next cycle."

(a) Which one is the persistence rule as this course defines it? Why is D not it, even though it is about persistence?

______________________________________________________________________

(b) Name two things the persistence rule does **not** say.

______________________________________________________________________

---

**2.** Two passages of the Core Edition: *(3 points)*

| Core 2.1, second table, Integrated current state row | Core 2.5 |
|---|---|
| "The current state reflects the best available integration of input, memory, simulation, and affect." | "Affective state is deliberately absent from this relation." (the relation is `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`) |

(a) What exactly do the two passages disagree about?
(b) Which one does the course follow when it writes F(t)?
(c) Give a reason for that choice from the Core.

______________________________________________________________________

______________________________________________________________________

---

**3.** At dusk Declan sees a thin line of smoke behind the dunes and expects "the group at pitch 12 will light a fire on the dunes". **θ = 6 for this item.** *(5 points)*

Coding card, Declan's evening: 0 no intensity described · 3 calm · 5 wary · 6 uneasy · 8 worried · 9 alarmed · 10 the strongest moment in his evening account (a tent pole snapping in the gale).

| Window | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Described | alarmed | worried | uneasy | wary |
| E(t) coded | | | | |
| Carried into the next? | | | | |

Give the persistence run in windows and in seconds. Label every convention you use.

______________________________________________________________________

---

**4.** Ama, on the water, expects "the tide will turn before the group reaches the point". E(1) = 10, fading rate 2. *(6 points)*

| θ | E(t) while active | Run |
|---|---|---|
| 3 | | |
| 5 | | |
| 7 | | |

Describe the pattern in the runs and explain it from the "at or above" rule.

______________________________________________________________________

______________________________________________________________________

---

**5.** At the slipway Ama expects "a kayak will tip over on the launch". E(1) = 8, fading rate 2, θ = 5, and the record states **E(3) = 9**. *(6 points)*

(a) List E(t) for every window in which the simulation is active, then give the run.

______________________________________________________________________

(b) Without the stated value in window 3 (fading every window), what would the column and the run be?

______________________________________________________________________

(c) What did you do differently in window 3 in part (a), and why?

______________________________________________________________________

---

**6.** Three of Declan's simulations from one night. θ = 5, fading rate 3. For each, give the run, the ending (decayed, replaced or released), and the detail in the record that decides the ending. *(6 points)*

| Simulation | Record | Run | Ending | Deciding detail |
|---|---|---|---|---|
| (a) "the late camper will pitch on the dunes" | E(1) = 7; nothing else recorded | | | |
| (b) "the gate code will be forgotten" | E(t) 9, 6; window 3 states E = 2 | | | |
| (c) "the storm will reach the island before dusk" | E(t) 8, 5; in window 3 "the storm will pass north of the island" is active | | | |

---

**7.** Ama's simulation "the current will push the kayak toward the weir" is recorded on two days. θ = 5, fading rate 5 both days. *(5 points)*

- Day A: a grey morning; the water was choppy, so the current lines were hard to read. E(1) = 10.
- Day B: a bright, calm afternoon; the current lines were clearly visible. E(1) = 7.

A trainee instructor writes: *Day A's simulation lasted longer than Day B's because E(1) was higher.*

Core 4.1 (Persistence bullet): "When affective support attached to an active simulation increases while ambiguity is held constant, the model is expected to maintain that simulation across more successive windows and for longer durations."

(a) Give both runs.
(b) Is this a fair comparison? Name the second difference and say which phrase of the Core 4.1 bullet above it breaks.
(c) Describe a fair comparison of E(1) for this simulation.

______________________________________________________________________

______________________________________________________________________

______________________________________________________________________

---

**8.** Three sentences from the campsite noticeboard: *(4 points)*

- (a) *Ama is a persistent coach who never gives up on a nervous paddler.*
- (b) *The persistent drizzle kept the campsite muddy all week.*
- (c) *Declan's Sim(t) "the gate will be left open" persisted for 3 windows at θ = 5.*

Rewrite (a) and (b) without *persist* or *persistent*. Leave (c) as it is and explain why it uses the course's technical sense. Then say why the course never uses its technical term the way (a) does.

______________________________________________________________________

______________________________________________________________________

______________________________________________________________________

---

**9.** A junior ranger at the campsite handed in this worksheet. *(7 points)*

**The task:** Declan expects "the generator will cut out before 22:00". E(1) = 9, fading rate 2, the record states E(2) = 10. **θ = 6.** Find the persistence run in windows and in seconds.

| Line | The ranger wrote |
|---|---|
| 1 | E(t): 9, 7, 5 |
| 2 | Windows 1 and 2 pass θ; window 3 fails, so the simulation stops there. |
| 3 | Run = 2 windows = 0.4 s |

(a) Recompute: the correct E(t) column, run in windows and run in seconds (labelled).

______________________________________________________________________

(b) Name each fault on the worksheet: which line, which rule it breaks, and the fix.

| Line | Fault | Rule broken | Fix |
|---|---|---|---|
| | | | |
| | | | |
