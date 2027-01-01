# Quarter 1 Quiz — Will It Carry?
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **15 minutes** · **20 points**

Name: ______________________  Date: ______________

Answer every item on this paper; all the rules you need are printed in the box below.

**Rules for this quiz** (each a classroom convention, not a manuscript value)
- **Threshold.** θ is the persistence threshold. A simulation is carried into the next window when E(t) is at or above θ. θ = 5 unless an item says otherwise.
- **Run.** A simulation is active in the window where it forms. It is active in the next window only if it was active in this window and E(t) in this window is at or above θ. The persistence run is the number of windows in which it is active.
- **Fading.** With no reinforcement, E(t) in the next window = E(t) in this window − the fading rate (never below 0).

> *Rosa Vance rings the bell at the chapel on Gull Island. At noon she stands with the bell rope in her hands, listening to the tower clock's gears whirr. She remembers that last Sunday the clock struck a moment before she pulled. She expects "the tower clock will strike before I pull the rope". Her E(t) is described as high.*

The persistence rule (Core 2.5): "Persistence of Sim(t) into the next cycle depends on E(t)".

---

**1.** Put each statement about Rosa in one bin: **consistent** with the persistence rule and Core 2.3, **inconsistent** with them, or **the rule is silent**. *(4 points)*

| Statement | Bin |
|---|---|
| (a) Because Rosa's E(t) was high, her simulation came out as "the clock will strike first" rather than "I will pull first". | |
| (b) Rosa's high E(t) makes it more likely that "the tower clock will strike before I pull the rope" is still active in the next window. | |
| (c) The persistence rule tells us how high Rosa's E(t) must be for her simulation to be carried forward. | |
| (d) Rosa's E(t) is combined into her F(t) together with the whirring she hears and the Sunday she remembers. | |

---

**2.** Later, Rosa expects "the bell will swing back faster than usual". Her E(t) in windows 1–4 is **7, 6, 5, 4**. θ = 5. *(4 points)*

(a) For each window, is the simulation carried into the next window?

| Window | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| E(t) | 7 | 6 | 5 | 4 |
| Carried into the next? | | | | |

(b) What is the persistence run? Explain why window 4 does or does not count.

______________________________________________________________________

______________________________________________________________________

---

**3.** A visitor's guidebook says: *"Core 2.5 sets the persistence threshold at 5."* Correct the sentence, and label the number correctly. *(3 points)*

______________________________________________________________________

______________________________________________________________________

---

**4.** Rosa expects "the rope will slip on the third pull". E(1) = 8 and E(t) falls by 1 each window (fading rate 1). *(5 points)*

(a) Find the run at θ = 4. Show the E(t) values while the simulation is active.

______________________________________________________________________

(b) Find the run at θ = 6. Show the E(t) values while the simulation is active.

______________________________________________________________________

(c) Which way did raising θ move the run? Explain why, using the "at or above" rule.

______________________________________________________________________

______________________________________________________________________

---

**5.** Rosa expects "the visitors will ask to climb the tower". E(1) = 10, θ = 5. *(4 points)*

| Fading rate | E(t) while active | Run |
|---|---|---|
| 3 | | |
| 2 | | |
