# Quarter 4 Quiz — Reading and Writing Traces
**Grade 6** · Naming The System · **Quarter 4** · **15 minutes** · **20 points**

Name: ______________________  Date: ______________

Answer all four items. Windows are 200 ms and E(t) is written low / medium / high: both are classroom conventions, not manuscript values, so label them when you use them. Short phrases are enough in trace cells.

**1.** At the Harbourtown bowls club, Tomas watches his bowl roll toward the jack (the small white target ball). From the trace rows below, give the persistence run of "the bowl will stop touching the jack": first and last window, whether window 3 belongs to it and why, and its length in windows and in seconds. *(4 points)*

| Window | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Sim(t) | not given | the bowl will stop touching the jack | it'll come to rest against the jack | the bowl will stop touching the jack | the bowl will roll on into the ditch |
| E(t) (persistence only) | low | medium | medium | medium | medium |

**2.** Nessa runs the coconut shy at the Harbourtown summer fair. Read the narration, then fill the four empty cells (a)–(d). *(6 points)*

> **Window 1.** A ball thuds into the coconut on the end post. Nessa remembers that this coconut fell after one hard hit last Saturday. She expects it to topple off its post. She feels a flutter of excitement.
> **Window 2.** The coconut rocks, then settles back in its cup. She now expects it to stay on the post. She relaxes.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 | ball thuds into the coconut on the end post | (a) | the coconut will topple off its post | ball hit the coconut, it fell after one hard hit last Saturday, will topple | medium |
| 2 | (b) | not given | (c) | (d) | low |

**3.** Dov cleans the town hall's high windows from a ladder on two windy mornings. Both mornings have the same input in every window (a gust hums along the wall) and the same memory (in window 1, a gust pushed this ladder sideways last spring). Only E(t) differs. *(5 points)*

| Window | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Morning A: Sim(t) | the next gust will push the ladder sideways | no simulation active | no simulation active | no simulation active |
| Morning A: E(t) | low | low | low | low |
| Morning B: Sim(t) | same as Morning A | same as window 1 | same as window 1 | no simulation active |
| Morning B: E(t) | high | high | high | high |

(a) Give each morning's persistence run, in windows.
(b) Why could E(t) not change what Dov's Sim(t) says? Give a Core section.
(c) What makes the two mornings a fair test of E(t) on its own?

**4.** Rory's trace of Greer, the Harbourtown cinema's projectionist, has two notation faults. For each, say where it is and what is wrong, and write the repaired cell from the narration. Cite a Core section for at least one. *(5 points)*

> **Window 1.** A dot flashes on the screen. Greer remembers that the second dot comes about 8 seconds after the first, and she expects it in about 8 seconds. She feels moderately nervous.
> **Window 2.** The picture runs on and the dot has gone. She still expects the second dot in about 8 seconds, and she is still moderately nervous.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 | a dot flashes on the screen | second dot comes 8 s after the first | nervous | dot flashed, second dot 8 s after the first, expected in 8 s | medium |
| 2 | dot flashed, second dot 8 s after the first, expected in 8 s | not given | the second dot will flash in about 8 s | picture running, dot gone, second dot in about 8 s | medium |
