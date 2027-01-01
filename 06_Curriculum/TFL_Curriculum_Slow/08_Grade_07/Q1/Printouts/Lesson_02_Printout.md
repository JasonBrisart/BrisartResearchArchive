# Lesson 2 Printout — A Threshold With No Number
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

> Core 2.5: "A persistence threshold determines whether a simulation remains active into the next cycle."
>
> *Arlo Penn, tram Line 2. Window 1 of his expectation "the tram ahead will be held at Mill Junction": he is described as **tense**.*

Will Arlo's expectation be carried into window 2? Use only the Core sentence and the record.

______________________________________________________________________

## Key idea

Core 2.5 **names** a persistence threshold but gives it **no value**. Its compact form "is offered only as a notational summary" (Core 2.5). Core 4.6 permits adapting "parameter values". So we choose numbers and label them.

- **coding scale**: a classroom convention that turns a described level into a number; this year E(t) is coded from 0 (no intensity described) to 10 (the highest intensity in the case).
- **persistence threshold**: the level of E(t) at or above which a simulation is carried into the next window; Core 2.5 names it but gives no value.

**Conventions box**

| | Wording |
|---|---|
| C1 | E(t) is coded from 0 (no intensity described) to 10 (the highest intensity in the case). (classroom convention, not a manuscript value) |
| C2 | The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ. (classroom convention, not a manuscript value) |
| C3 | A simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it. The persistence run is the number of windows in which it is active. (classroom convention, not a manuscript value) |
| C6 | One window is treated as 200 ms; seconds = windows × 0.2. (classroom convention, not a manuscript value) |

- The window where E(t) drops below θ **is still in the run**. It just does not carry the simulation out.
- If the record stops while E(t) is still at or above θ, write "at least *n* windows in this record".

## Worked example — Arlo

`Sim(t)`: "the tram ahead will be held at Mill Junction". θ = 5.

Coding card, Arlo's shift (classroom convention, not a manuscript value): 0 no intensity described · 2 calm · 4 watchful · 5 uneasy · 6 tense · 7 very tense · 8 alarmed · 10 the sharpest alarm in his shift account (a cyclist crossing the rails at Beacon Stop earlier that morning).

| Window | Described | E(t) coded | At or above θ = 5? | Active in this window? | Carried into the next? |
|---|---|---|---|---|---|
| 1 | alarmed | 8 | yes | yes (forms here) | yes |
| 2 | very tense | 7 | yes | yes | yes |
| 3 | tense | 6 | yes | yes | yes |
| 4 | uneasy | 5 | yes (at) | yes | yes |
| 5 | watchful | 4 | no | yes (carried in from 4) | no |

**Run = 5 windows. 5 × 0.2 = 1.0 s** (classroom convention, not a manuscript value).

Not this: *"Run = 4, because window 5 is below the threshold."* Window 5 is active (carried in from window 4); it just does not carry the simulation out.

## Practice — Priya (partly completed)

Priya Desai, cheese seller at the Saturday market. `Sim(t)`: "the cheese wire will snap on the next cut". θ = 5.

Coding card, Priya's morning (classroom convention, not a manuscript value): 0 no intensity described · 3 settled · 5 edgy · 6 nervous · 8 very nervous · 10 the strongest moment in her morning account (a stack of crates toppling at 8:10).

| Window | Described | E(t) coded | At or above θ? | Active? | Carried into the next? |
|---|---|---|---|---|---|
| 1 | nervous | 6 | yes | yes (forms) | yes |
| 2 | nervous | 6 | yes | yes | |
| 3 | edgy | | | yes | |
| 4 | settled | | | | |

*The simulation is active in window __ because E(__) = __ is at or above θ. It is not carried out of window __ because E(__) = __ is below θ. Run = __ windows = __ s at 200 ms (classroom convention, not a manuscript value).*

## On your own

**(a)** Felix Moreau, 12, at Fernmouth Junior Chess Club. `Sim(t)`: "the clock will be pressed before I write my move". θ = 5.
Coding card, Felix's game (classroom convention, not a manuscript value): 0 no intensity described · 2 relaxed · 4 a little uneasy · 7 anxious · 10 the strongest moment in his game account (his flag nearly falling in the last round).
Window 1: *a little uneasy*.

E(1) = ____  Carried into window 2? ____  Run = ____ window(s) = ____ s

**(b)** Priya, later that morning. `Sim(t)`: "the next customer will ask to taste the blue cheese". Windows 1–3 described *edgy*, *edgy*, *nervous*; the record ends after window 3. Use Priya's card. θ = 5.

E(t) = ____, ____, ____   Run = ________________________________

## Exit ticket

1. E(t) by window: 7, 5, 6, 2. θ = 5. Which windows carry the simulation forward? What is the run?

   ______________________________________________________________________

2. Fill the label: "θ = 5 ( ____________________________________ )."

3. A record ends after window 3 with E(3) = 6 and θ = 5. How do we write the run?

   ______________________________________________________________________
