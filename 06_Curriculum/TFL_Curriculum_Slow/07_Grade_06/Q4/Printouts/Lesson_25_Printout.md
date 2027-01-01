# Lesson 25 Printout — The Five Column Trace
**Grade 6** · Naming The System · **Quarter 4** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

Rory and Anya each recorded the first two windows of Esme coxing a rowing four.

- Rory's layout: Window | Input(t) | Minfo(t) | E(t) | Sim(t) | F(t) | Belief
- Anya's layout: Belief prior written on one line above the table, then Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only)

Which layout makes a mistake about E(t) easier to spot? Give one reason about E(t) and one about the belief prior.

______________________________________________________________________

______________________________________________________________________

## Key idea

A **five-column trace** is a trace with the columns Window, Input(t), Minfo(t), Sim(t), F(t) and E(t), with E(t) set apart as persistence only.

```
Belief prior: ________________________ (or: not given)

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
```

- F(t) is made from the three columns to its left: F(t) = Integration[Input(t), Minfo(t), Sim(t)] (Core 2.5).
- E(t) goes last. It affects whether Sim(t) carries into the next window. It adds nothing to what Sim(t) or F(t) says.
- The belief prior is a cross-cycle constraint, so it is written once, above the table, never as a column.
- If the narration does not give a cell, write **not given**. Never copy a cell down from the row above.
- Our classroom conventions (not manuscript values): one window = 200 ms, so window n covers (n−1)×0.2 s to n×0.2 s; E(t) is written low / medium / high; window 1 is the first window the trace records.

## Worked example — Kerra, the 100 m final

Kerra is in the blocks for the 100 m final at the Harbourtown school sports day. Window 1 starts as the starter calls "Set".

> **Window 1 (0.0–0.2 s).** The starter calls "Set" and raises the pistol. Kerra remembers that in the heats this starter held everyone in "set" for a long time before firing. She expects the gun not to fire until at least two seconds after "set". She feels the pressure as enormous. She lifts her hips and keeps her weight back.
> **Window 2 (0.2–0.4 s).** The starter's arm is still and the crowd goes quiet. She still remembers the long hold in the heats. She still expects the gun not to fire until at least two seconds after "set". The pressure still feels enormous. She holds still, weight back.
> **Window 3 (0.4–0.6 s).** A gull cries over the track. She still expects the gun not to fire until at least two seconds after "set". The pressure still feels enormous. She keeps her eyes down and stays still.
> **Window 4 (0.6–0.8 s).** The runner in the next lane twitches. She still expects the gun not to fire until at least two seconds after "set". The pressure still feels enormous. She stays in her blocks.

Belief prior: not given. (The heats are one remembered event, so they go in Minfo(t), not on the belief-prior line.)

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 (0.0–0.2 s) | starter calls "Set" and raises the pistol | in the heats this starter held "set" for a long time before firing | the gun will not fire until at least two seconds after "set" | "set" called, pistol up, long hold in the heats, no gun for two seconds: hips up, weight back | high |
| 2 (0.2–0.4 s) | starter's arm still; crowd quiet | in the heats this starter held "set" for a long time before firing | the gun will not fire until at least two seconds after "set" | arm still, crowd quiet, long hold in the heats, no gun for two seconds: hold still, weight back | high |
| 3 (0.4–0.6 s) | a gull cries over the track | not given | the gun will not fire until at least two seconds after "set" | gull crying, no gun for two seconds: eyes down, stay still | high |
| 4 (0.6–0.8 s) | runner in the next lane twitches | not given | the gun will not fire until at least two seconds after "set" | next runner twitching, no gun for two seconds: stay in the blocks | high |

**Not like this** (Rory's window 3):

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 3 | a gull cries | in the heats this starter held "set" for a long time | the gun will not fire for two seconds, because the pressure is so high | gull crying, long hold in the heats, no gun for two seconds: stay still | high |

Two faults: Minfo(3) is copied down (the narration does not mention the memory in window 3), and Sim(3) uses E(t) as the reason for what it says.

## Practice — Esme coxes the rowing four (partly completed)

> **Window 8 (1.4–1.6 s).** Esme is coxing the Harbourtown Rowing Club four in the harbour sprint. The finish buoy is about 20 m ahead and the rival boat is half a length behind. Esme expects her crew to cross the line first. She feels calm. She calls a steady stroke.
> **Window 9 (1.6–1.8 s).** The rival crew lifts its stroke rate and draws level; the buoy is about 19 m ahead. Esme remembers that this crew sprinted past them in the last 20 m of the spring race. She expects the rival boat to cross the line first. Her alarm jumps to a moderate level. She calls "Push!"
> **Window 10 (1.8–2.0 s).** The rival bow edges ahead; the buoy is about 18 m ahead. She still remembers that this crew sprinted past them in the spring race. She still expects the rival boat to cross first. Her alarm stays at the same moderate level. She calls "Push!" again.
> **Window 11 (2.0–2.2 s).** The rival bow is a quarter of a length ahead; the buoy is about 16 m ahead. She still expects the rival boat to cross first. Her alarm stays at the same moderate level. She keeps calling the sprint.

Belief prior: ______________________________

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 8 (1.4–1.6 s) | finish buoy about 20 m ahead; rival half a length behind | not given | my crew will cross the line first | buoy 20 m ahead, rival half a length behind, crossing first: steady stroke | low |
| 9 (1.6–1.8 s) | rival lifts its rate and draws level; buoy about 19 m ahead | this crew sprinted past us in the last 20 m of the spring race | | | |
| 10 (1.8–2.0 s) | | | | | |
| 11 (2.0–2.2 s) | | | | | |

Sentence starters: "Input(t) is what is available now: …" · "Minfo(t) is what the narration says she remembers: … (or not given)" · "Sim(t) is what she expects next: …" · "F(t) combines Input, Minfo and Sim: …" · "E(t): the narration's word is … → low / medium / high".

☐ Belief prior on one line above the table  ☐ E(t) last  ☐ no Sim(t) or F(t) cell mentions a feeling

## On your own — Juno at the frisbee final

> Juno has long held that a cross-wind always carries a disc toward the side it is blowing to.
> **Window 1 (0.0–0.2 s).** The disc leaves the thrower's hand about 25 m away, spinning flat. The wind is blowing across the pitch from Juno's right to her left. Juno remembers that in the warm-up a disc in this wind drifted left before dropping. She expects the disc to drift to her left. She feels steady. She takes a step to her left.
> **Window 2 (0.2–0.4 s).** The disc is level and curving slightly; it is hard to tell whether it is drifting or holding straight. She still expects it to drift to her left. Her excitement rises. She takes a second step left.
> **Window 3 (0.4–0.6 s).** The disc tilts and slides to her left. She now expects it to come down at her left shoulder. Her excitement is at its peak. She raises her hands to her left shoulder.
> **Window 4 (0.6–0.8 s).** The disc is about 3 m away at her left-shoulder height. She expects it to land in her hands at her left shoulder. Her excitement stays at its peak. She closes her hands.

Belief prior: ______________________________

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 (0.0–0.2 s) | | | | | |
| 2 (0.2–0.4 s) | | | | | |
| 3 (0.4–0.6 s) | | | | | |
| 4 (0.6–0.8 s) | | | | | |

## Exit ticket

1. A trace has the column order Window | Input(t) | E(t) | Minfo(t) | Sim(t) | F(t). Name the problem.

   ____________________________________________________________________

2. A narration says "Olu has lived in Harbourtown for one week." Should a trace of Olu at the foggy bus stop have a belief-prior line? What should it say?

   ____________________________________________________________________

3. Where in a five-column trace does "not given" go, and when?

   ____________________________________________________________________
