# Lesson 28 Printout — Answering a Challenge
**Grade 9** · The Formal System · **Quarter 4** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

> **Notice.** The 8:05 ferry always leaves on time.
> **Challenge.** It left late on two mornings last month.

| Reply | Answers the point? (yes / no) |
|---|---|
| (i) ‘The 8:05 always leaves on time.’ | |
| (ii) ‘Both late mornings had harbour fog warnings; on every morning without a warning it left on time.’ | |
| (iii) ‘True. The notice should say it leaves on time on mornings without a fog warning.’ | |

## Key idea

An **engaging response** is a reply to a challenge that answers the specific point raised.
- **Restating** repeats the original claim without touching the point. It never answers.
- **Conceding and bounding** accepts the point and narrows the conclusion to what survives.

Two steps: **underline the point** → **reply to that point** (defend it, or concede and bound).

## Worked example — a challenge to Cass's argument

Cass's argument: code `E(t)` only in steps of 2 (0, 2, 4, 6, 8 or 10), because two coders agree more often with fewer steps; this changes only a coding label, so it is permitted (Core 4.6) and costs no testability.

Challenge: ‘With steps of 2 no moment can be coded 5, so for a moment on the edge <u>the coder, not the record, decides which side of θ = 5 it falls</u>.’

| Reply | Type | Why |
|---|---|---|
| ‘Coding in steps is a coding label, and Core 4.6 permits coding labels.’ | Restating | Does not touch the edge point. |
| ‘My proposal comes with an edge rule fixed before any run: a moment between two steps takes the higher one, as halves do on release. So a written rule, not the coder, places it, and θ = 5 still sits between 4 and 6.’ | Engaging | Answers the edge point with a rule fixed in advance. |
| ‘Agreed: a moment a coder would have put at 5 must now go to 4 or 6, and that decides persist or release. My conclusion holds only with an edge rule written before the run.’ | Conceding and bounding | Accepts the point and narrows the claim. |

**Not engaging:** to a challenge about *content* (C1 below), a reply about how big the gap in F is answers a different point.

## Practice — Ola's argument

> (1) Start every trace at `Sim(1)` = 5, the middle of the 0–10 scale, instead of coding `Sim(1)` from the case; the weights, θ and rules T1–T3 are unchanged. (2) The Core gives no starting value: no passage says how the first simulation of a run is coded, and Core 4.6 says the account "does not fix a single observational scheme". (3) Permitted: a starting code fixed before the run sits at the level of "coding labels" (Core 4.6); no Core 3.4 defining condition is removed. (4) No cost to testability: a coder can no longer pick a start that suits the record, and the start washes out at the first release anyway. (5) Under the course conventions, a fixed start of 5 is a permitted adaptation that costs no testability.

Tegan (invented) waits below the Harbour Town swing bridge for it to open (0 = "the bridge is certainly not opening now", 10 = "the bridge is certainly opening now"). The case says she expects it to open within a minute, coded `Sim(1)` = 8. Weights (0.5, 0.3, 0.2), θ = 5 (classroom conventions, not manuscript values).

| Cycle | `Input(t)` | `Minfo(t)` | `E(t)` | F, coded start 8 | `Sim(t+1)` | F, fixed start 5 | `Sim(t+1)` |
|---|---|---|---|---|---|---|---|
| 1 | 3 | 5 | 7 | 4.6 | 8 (persist) | 4.0 | 5 (persist) |
| 2 | 5 | 6 | 3 | 5.9 | 6 (release) | 5.3 | 5 (release) |
| 3 | 7 | 6 | 6 | 6.5 | 6 (persist) | 6.3 | 5 (persist) |
| 4 | 8 | 7 | 2 | 7.3 | — | 7.1 | — |

**Challenge cards**
- **C1.** ‘Core 4.6 does not permit eliminating "content-identifiable simulation". A start of 5 for every case no longer says what anyone expects.’
- **C2.** ‘The start does not wash out. In Tegan's trace, the coded start 8 ends at F = 7.3 and the fixed start 5 at 7.1.’
- **C3.** ‘`Sim(t)` is a declared variable. Core 4.6 lists "coding labels" and "parameter values", not setting a variable's first value.’
- **C4.** ‘A start of 5 is just as much a choice as a coded start; you have only moved the choice from the coder to whoever wrote the rule.’
- **C5.** ‘If every trace starts at 5, the first cycle no longer tells two cases apart.’

| Reply | To | Text | Type | One-line reason |
|---|---|---|---|---|
| R1 | C1 | ‘What the simulation is about stays identified: on Tegan's scale, 5 means "the bridge is as likely to open now as not". The rule fixes how strong the expectation starts, not what it is an expectation of.’ | | |
| R2 | C1 | ‘Fixing the start is a coding label, which Core 4.6 permits.’ | | |
| R3 | C2 | ‘Agreed: here the start still changes the final F by 0.2. I withdraw "washes out" from part 4; part 4 now says only that a fixed start removes a value a coder could choose after seeing the record.’ | | |
| R4 | C2 | ‘The gap shrinks from 0.6 to 0.2 after the release and comes from 5.9 rounding up to 6. Both runs are fixed before any record is seen, so a record can contradict either; a difference between two runs is not a cost to testability.’ | | |
| R5 | C3 | ‘Core 4.6 permits coding labels, and fixing a start is coding.’ | | |
| R6 | C3 | ‘The course's 0–10 values are codes it chose (C1); fixing the first one is a coding choice made before the run. Even on a narrow reading of "coding labels", the change removes nothing on Core 4.6's not-permitted list, and silence is not prohibition.’ | | |

## On your own — reply to C4 and C5

| | C4 | C5 |
|---|---|---|
| The point (underlined phrase) | | |
| Type of reply I chose | | |
| My reply | | |
| Check: does my reply mention the point? | ☐ yes | ☐ yes |

## Exit ticket

1. Challenge: ‘Your trace used θ = 5, but the Core gives no threshold value.’ Reply: ‘Correct — θ = 5 is a classroom convention; my conclusion is stated for θ = 5 only.’ Type: ______________
2. Same challenge. Reply: ‘The Core names a persistence threshold in 2.5, so my trace follows the Core.’ Type and why: ______________
3. Define engaging response: ______________________________________________________
