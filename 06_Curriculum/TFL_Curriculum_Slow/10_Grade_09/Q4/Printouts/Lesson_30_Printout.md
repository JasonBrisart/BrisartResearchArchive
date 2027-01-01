# Lesson 30 Printout — A New Harbour
**Grade 9** · The Formal System · **Quarter 4** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

**Gull Point** is an invented mountain hut. Invented warden **Ash** watches cloud on the pass. Scale (classroom convention): 0 = "the pass stays clear", 10 = "cloud arrives now".

Give each card a role: *integration input* (say which variable) / *persistence control* / *output* / *cross-cycle constraint* / *not a declared variable*.

| # | Card | Role |
|---|---|---|
| 1 | The cloud edge visible on the ridge this minute. | |
| 2 | The hut logbook: cloud reached the pass within an hour on three of the last five afternoons. | |
| 3 | Expecting cloud to cover the pass within the next few minutes. | |
| 4 | How intensely the moment registers. | |
| 5 | The combined current state. | |
| 6 | A long-held expectation that afternoon cloud always reaches the pass. | |
| 7 | The colour of the hut's front door. | |

## Key idea

Four headings, nothing else: **Variables · Trace · Argument · Bounded conclusion.** Use your Lesson 29 map. If you are inventing a new rule, stop — you have left the map.

**Tracing rules card**
- **T1** F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t) (C2). E(t) never appears.
- **T2** If E(t) ≥ 5, Sim(t+1) = Sim(t); if E(t) < 5, Sim(t+1) = F(t) rounded to the nearest whole number, halves up (C3, C4).
- **T3** No other term may be added.
All values are classroom conventions, not manuscript values.

## Worked example — a complete short write-up (Tamsin, Lesson 13, two cycles)

> **Variables.** Input(t): the faint horn and the fog now; Minfo(t): the remembered timetable; Sim(t): expecting departure within a minute; E(t): intensity, persistence only; belief prior: ferries are punctual — not in the bracket.
> **Trace.** Weights (0.5, 0.3, 0.2), Sim(1) = 6, θ = 5. c1: 1.0 + 2.4 + 1.2 = 4.6; E = 7 ≥ 5, persist, Sim(2) = 6. c2: 1.5 + 2.4 + 1.2 = 5.1; E = 6 ≥ 5, persist, Sim(3) = 6.
> **Argument** on ‘add fog thickness as a fourth argument’. (1) Fourth argument with weight w4. (2) Core 2.5 has three arguments; the Core 2.1 table's Input(t) includes "whatever environmental features constrain the system's present state". (3) As a fourth argument: not permitted (closure, Core 3.4). As part of Input(t): permitted, "feature mappings" (Core 4.6). (4) Absorbed: no new weight, testability unchanged.
> **Bounded conclusion.** Under weights (0.5, 0.3, 0.2) and θ = 5 (classroom conventions), fog thickness belongs inside Input(t); the trace says nothing about what Tamsin actually expects.

**Not like this:** ‘Ash will see cloud at 8.0 out of 10, which proves the Core's weights work for mountains.’

## Practice — Variables and Trace (Gull Point)

Weights (0.6, 0.2, 0.2), Sim(1) = 4, θ = 5 (classroom conventions, not manuscript values).

| Cycle | Input(t) | Minfo(t) | E(t) |
|---|---|---|---|
| 1 | 3 | 5 | 7 |
| 2 | 8 | 5 | 3 |
| 3 | 9 | 6 | 6 |

**Variables**

_________________________________________________________________________________

**Trace** (draw your own table)

_________________________________________________________________________________

_________________________________________________________________________________

## On your own — Argument and Bounded conclusion

Proposal: **add "wind speed" as a fourth argument of integration.**

**Argument** (five parts)

_________________________________________________________________________________

_________________________________________________________________________________

**Bounded conclusion**

_________________________________________________________________________________

## Exit ticket

1. Suppose E(2) had been 5 instead of 3. Sim(3) = ____ F(3) = ____
2. Which Core 2.1 phrase lets wind speed be coded into Input(t)? ______________________
3. One bounded sentence about the Gull Point trace: ______________________________
