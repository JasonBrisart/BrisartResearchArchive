# Quarter 4 Quiz — Reading and Writing Traces
**Grade 6** · Naming The System · **Quarter 4** · **15 minutes** · **20 points**

Name: ______________________  Date: ______________

Answer all four items. In every trace, windows are 200 ms and E(t) is written low / medium / high; both are classroom conventions, not manuscript values, and you should label them when you use them.

**1.** Tomas plays at the Harbourtown bowls club and watches his bowl roll toward the jack (the small white target ball). Here is a finished trace. Belief prior: not given. Find the persistence run of the simulation that the bowl will stop touching the jack. Give its first and last window, say whether window 3 belongs to it and why, and give its length in windows and in seconds. *(4 points)*

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 | bowl released, running wide of the jack | not given | not given | bowl running wide: watching | low |
| 2 | bowl curving in toward the jack | earlier this game a bowl curved in like this and stopped against the jack | the bowl will stop touching the jack | curving in, one stopped against the jack like this earlier, stopping against the jack: stay on the mat | medium |
| 3 | bowl slowing, still curving | not given | it'll come to rest against the jack | slowing and curving, resting against the jack: stay on the mat | medium |
| 4 | bowl 1 m short of the jack, still rolling | not given | the bowl will stop touching the jack | 1 m short, still rolling, stopping against the jack: lean forward | medium |
| 5 | bowl a hand's width from the jack | not given | the bowl will stop touching the jack | a hand's width away, stopping against the jack: crouch to watch | medium |
| 6 | bowl clips the jack and rolls on | not given | the bowl will roll on into the ditch | clipped the jack, rolling on, into the ditch: step toward the ditch | medium |

**2.** Wyn is the crossing patrol at the Mill Road school gate. Read the narration, then fill the four empty cells of the trace. *(6 points)*

> **Window 1.** A cyclist rides toward the crossing and lifts one hand from the bars. Wyn remembers that this cyclist stopped at the white line on Monday. He expects the cyclist to stop at the white line. He feels only slightly alert. He keeps his sign lowered and the children waiting on the kerb.
> **Window 2.** The cyclist looks away toward the shops and speeds up past the school sign. Wyn still remembers Monday's stop. He now expects the cyclist to ride straight through the crossing. His alarm jumps to its highest. He raises his stop sign high and holds the children back.

Belief prior: not given.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 | cyclist rides toward the crossing, one hand lifted from the bars | (a) | the cyclist will stop at the white line | cyclist coming, hand lifted, stopped at the line on Monday, will stop: sign lowered, children wait on the kerb | low |
| 2 | (b) | this cyclist stopped at the white line on Monday | (c) | (d) | high |

(a) ____________________________________________

(b) ____________________________________________

(c) ____________________________________________

(d) ____________________________________________

**3.** Dov cleans the high windows of the Harbourtown town hall from a ladder, on two windy mornings. Input(t) and Minfo(t) are exactly the same in every window of both traces: a gust hums along the wall, the ladder trembles, the gutter creaks; in window 1 Dov remembers that last spring a gust pushed this ladder sideways along the wall. *(5 points)*

| Window | Morning A: Sim(t) | Morning A: E(t) (persistence only) | Morning B: Sim(t) | Morning B: E(t) (persistence only) |
|---|---|---|---|---|
| 1 | the next gust will push the ladder sideways along the wall | low | the next gust will push the ladder sideways along the wall | high |
| 2 | the next gust will push the ladder sideways along the wall | low | the next gust will push the ladder sideways along the wall | high |
| 3 | no simulation active | low | the next gust will push the ladder sideways along the wall | high |
| 4 | no simulation active | low | the next gust will push the ladder sideways along the wall | high |
| 5 | no simulation active | low | the next gust will push the ladder sideways along the wall | high |

(a) Give the persistence run on each morning, in windows.
(b) Name one thing about Sim(t) that is the same on both mornings.
(c) Explain, with a Core section, why E(t) could not have changed what Dov's Sim(t) says.
(d) What makes these two mornings a fair test of E(t)'s effect on its own?

**4.** Rory's trace of Greer, the projectionist at the Harbourtown cinema, has two notation faults. Use the narration to find and fix them. *(5 points)*

> **Window 1.** A small dot flashes in the top corner of the screen. Greer remembers, from threading this reel, that the second dot comes about 8 seconds after the first. She expects the second dot to flash in about 8 seconds. She feels moderately nervous. She puts her hand on the changeover switch.
> **Window 2.** The picture runs on; the first dot has gone. She still expects the second dot to flash in about 8 seconds. She is still moderately nervous. She holds the switch, ready.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 | small dot flashes in the top corner of the screen | the second dot comes about 8 seconds after the first | nervous | dot flashed, second dot 8 s after the first, second dot in about 8 s: hand on the switch | medium |
| 2 | dot flashed, second dot 8 s after the first, second dot in about 8 s: hand on the switch | not given | the second dot will flash in about 8 seconds | picture running, first dot gone, second dot in about 8 s: holding the switch | medium |

For each fault, write where it is, what is wrong, and the repaired cell. Cite a Core section for at least one of them.
