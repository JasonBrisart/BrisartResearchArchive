# Final Exam
**Grade 6** · Naming The System · **Quarter 4** · **45 minutes** · **50 points**

Name: ______________________  Date: ______________

Write your answers on the answer sheets. Each section has its own time; you may go back to any section in the last four minutes. Short phrases are enough in trace cells.

On this paper, 200 ms and 250 ms windows and the low / medium / high E(t) scale are classroom conventions, not manuscript values. Label them whenever you use them: the label is a marked element.

Every case is invented. Bea drives the number 4 bus in Harbourtown.

---

## Section A — 6 minutes — item 1 (5 points)

> Rain is pouring as Bea turns the bus into Quay Street. Through the wipers she sees someone under the shelter raise an arm. Bea remembers that the kerb at this stop floods in heavy rain. She also remembers that the last time she drove this route, the stop was closed for roadworks. She expects the passenger to step back from the kerb as the bus pulls in. It all comes together: someone waiting, a flooded kerb, the passenger stepping back, so pull in slowly and stop short of the water.

**1.** Rory and Anya, two fictional classmates, mapped this moment. Their maps differ only in these rows. For each difference, say whose entry the account supports, and why. Underline the words in the account that decide it, and number them 1 and 2. *(5 points)*

| Row | Rory's map | Anya's map |
|---|---|---|
| Belief prior line | the stop was closed for roadworks last time | not given |
| Minfo(t) | the kerb floods in heavy rain | the kerb floods in heavy rain; the stop was closed for roadworks last time |
| Sim(t) | pull in slowly and stop short of the water | the passenger will step back from the kerb |

---

## Section B — 10 minutes — items 2–3 (15 points)

**2.** Rory wrote one of Bea's windows at the Quay Street stop as six steps. Two are wrong. Say what is wrong with each, with a Core section, and write the step numbers in Core 2.2's order. *(5 points)*

1. Puddle and raised arm taken in.
2. Kerb-flood memory brought forward.
3. Belief prior registered: wet evenings make the bus late.
4. Bea expects the passenger to step back.
5. Tension registered: medium.
6. Input, memory and expectation combined: stop short of the puddle.

**3.** At the Quay Street stop the doors open at 0.0 s and close at 8.0 s. At 1.8 s a man with a pushchair reaches the door, and Bea's Sim(t) "the pushchair will catch on the step" becomes active. It stays active until 6.0 s. *(10 points)*

> **Edge rule (Lesson 11).**
> 1. Window *n* runs from (*n* − 1) × 0.2 s up to, but not including, *n* × 0.2 s.
> 2. A moment exactly on an edge belongs to the window that starts there.
> 3. A stretch that runs until an edge time ends in the window that finishes there.

(a) How many windows are in the whole stop at 200 ms, and at 250 ms?

(b) At 200 ms, in which window does the simulation start, and in which is it last active? Show each division.

(c) For how many windows, and how many seconds, is it active?

(d) Anya says: "At 250 ms the stop has fewer windows, so the simulation was shorter too." Correct her, using the update rate under each convention and the simulation's windows' worth at 250 ms.

---

## Section C — 18 minutes — items 4–6 (21 points)

**4.** Build a three-window five-column trace from this narration. Write the belief prior on one line above the table, write "not given" where the narration is silent, and give each window's times under the 200 ms convention. *(10 points)*

> Bea has long held that passengers at Quay Street wait inside the shelter when it rains.
> **Window 1.** Bea sees a blurred figure near the shelter, about 40 m ahead. She remembers that the kerb at this stop floods in heavy rain. She expects the figure to stay under the shelter until the bus has stopped. She feels calm. She eases off the accelerator.
> **Window 2.** The figure steps to the edge of the shelter, one foot beside the puddle. Bea remembers that last winter a passenger here stepped into the road to wave a bus down. She now expects the figure to step into the road. Her tension rises to a moderate level. She brakes firmly.
> **Window 3.** The figure stops at the very edge of the kerb, arm raised. She still expects the figure to step into the road. Her tension stays moderate. She stops short of the puddle.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |

**5.** Use the identifiability rule (a classroom test for Core 3.4's "Simulation coding" requirement) on Bea's logbook entries for the next day, a rainy Thursday. Pass or fail each. Sharpen the failing entry that her depot-book note supports, using only the note. Say what you write for the other failing entry, and why. *(6 points)*

> **Sharpening rule (Lesson 18).**
> 1. Use only an expectation that the account gives as the character's own.
> 2. It must be on the same topic as the entry: about the same thing, place or event.
> 3. Keep only the details the account gives with it.
> 4. An entry about only a stretch of time ("tonight") can be sharpened only if the account says what it expects of that stretch, in the entry's own terms.
> 5. If nothing fits, write "not given".
> 6. A rewrite that still fails the identifiability rule has not been sharpened.

> **Bea's depot-book note** (every line is her own). Quay Street stop: drain blocked again. Tomorrow's rain will put water over the kerb there by 5 pm.

> (A) "The number 4 will reach Harbour Square before the 5:30 ferry leaves."
> (B) "The Quay Street stop will be a mess."
> (C) "The evening shift will be a bad one."

**6.** Later, as Bea pulls away, a cyclist comes up behind the bus. Here are the Sim(t) and E(t) rows of a finished trace (200 ms windows). *(5 points)*

| Window | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Sim(t) | the cyclist will stop behind the bus | the cyclist will pass before I pull out | the cyclist will pass before I pull out | the cyclist is about to get past | the cyclist will pass before I pull out | the cyclist will wait for my wave |
| E(t) (persistence only) | low | medium | medium | high | high | high |

(a) Give the persistence run of "the cyclist will pass before I pull out": first and last window, length in windows and in seconds, and why window 6 is not in it.

(b) Suppose E(t) had been low in every window, with the same input, memories and ambiguity. What would Core 4.1 lead us to expect to change, and what could not change?

---

## Section D — 7 minutes — item 7 (9 points)

**7.** After the shift, Bea told a colleague: "I never once thought that figure would leave the shelter." A classmate writes about the item 4 narration: "The Core sets each window at 100 milliseconds, so Bea's 'step into the road' expectation lasted exactly 0.2 seconds in her mind. Her own words prove she expected the figure to stay in the shelter all along, so the item 4 trace is wrong. And the trace proves TFL is right about how bus drivers think." Rewrite this as a bounded conclusion of two or three sentences. Keep what the narration shows, put right each claim, and name a Core section for each limit. *(9 points)*
