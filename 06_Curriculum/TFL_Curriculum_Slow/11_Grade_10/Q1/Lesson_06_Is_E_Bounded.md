# Lesson 6 — Is E(t) Bounded?
**Grade 10** · The Gate and the Commitments · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | Do the manuscripts put a ceiling on affective intensity, and what would adding one buy and cost? |
| **By the end** | Students search the relevant passages and report that neither edition states a maximum for E(t); compute escalation and fading series with and without an added bound; and state one thing a bound buys, one thing it costs, and why E must be traced independently of persistence. |
| **Source** | Core 2.5 Core Integration and Persistence Structure; Core 3.1 Stability, Recurrence, and Escalation; Core 3.3 Conditions of Discernibility; Exploratory 3.4 Stability, Escalation, and Resolution |
| **Before** | [Lesson 5 — Within or Across?](Lesson_05_Within_Or_Across.md) |
| **After** | [Lesson 7 — Three Regimes](Lesson_07_Three_Regimes.md) |
| **Student material** | [Printout](Printouts/Lesson_06_Printout.md) · [Homework](Homework/Lesson_06_Homework.md) |
| **Materials** | Printout (passage-search table with five passages, series tables, the invented modeller's note, exit ticket); one printed copy of Core 2.5, 3.1, 3.3 and Exploratory 3.4 per pair from the Sources folder |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

It is easy to assume that a model's quantities must have a ceiling. The manuscripts do not supply one. Core 2.5 lists the controllable dimensions — "relative influence in integration, a persistence boundary for simulation carry-over, conditions of fading, conditions of revision, and a belief-based constraint on retrieval and simulation under ambiguity" — and none is a maximum for E(t). Core 3.1 names "escalation under unresolved contradiction" as one possible regime, defined by "changes across windows in simulation recurrence, affective intensity, and the degree of alignment or mismatch". The Exploratory Edition says "A loop escalates when recurrence, affective intensity, or behavioral pull increases across successive cycles" (Exploratory 3.4). Neither edition says how far E can rise. The honest answer to "Is E(t) bounded?" is: **the manuscripts do not say.** (This is part of a wider gap: the Core gives no numbers at all, and our 0–10 scale is itself a classroom convention.)

- **added bound** — an assumption that E(t) cannot exceed a stated maximum; a modelling addition, not a manuscript claim.

**What a bound buys.** Values stay on the scale the model uses, so every E is interpretable and comparable across cases; calculations cannot run off to numbers with no meaning on the scale; a simulation of the model cannot overflow.

**What a bound costs.** It is an assumption neither edition makes, so a model with it says more than TFL does. Once E reaches the cap, E can no longer show further escalation: an escalating trace and a sustained one can look the same in the E column, and the other Core 3.1 dimensions (recurrence, mismatch) have to carry the classification. And a cap does **not** end persistence: if the cap is above the threshold, a capped escalating series stays above the threshold for ever.

**The circularity risk.** If E is only ever inferred from how long a simulation persisted, then *it persisted because E was high* explains any persistence whatever. Core 3.3 requires that "some way of tracing active simulation, ambiguity-sensitive response, and affective intensity must remain available in principle". E must be recorded independently for the persistence relation to forbid anything.

Classroom conventions used today (not manuscript values): threshold 4; escalation adds 1 per cycle under unresolved contradiction; fading subtracts 1 per cycle when the loop is not reinforced; optional cap 10.

**The misunderstanding this lesson prevents:** "A cap on E(t) stops a loop running forever" (misconception 3) — confusing a bound on a quantity with a bound on how long something lasts.

## Opening Problem (7 minutes)

Board: *A student writes: "TFL says affective intensity is bounded, so loops can't escalate for ever." Find the sentence that says so.* Pairs get the printed passages and 4 minutes.

Likely answers. Pairs point to "bounded cycles" (Core 3.4) — that bounds the *cycles* (each is a bounded window), not E. Pairs point to "conditions of fading" — fading says E can fall, not that it cannot rise. Pairs report "not found" — correct; ask what they would need to see for the student's sentence to be supported (a stated maximum).

## Mini-Lesson (11 minutes)

*Script.* "Absence is a finding, but only if you looked in the right places. We looked where E's controls are listed (Core 2.5), where escalation is named (Core 3.1, Exploratory 3.4), and where tracing E is discussed (Core 3.3). No maximum. So if a model caps E, that cap belongs to the model. Let us see what a cap changes, and what it does not."

### Worked example

**Escalation**, start E = 6, +1 per cycle for 8 cycles (convention).

| Cycle | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| E, no bound | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
| E, added bound at 10 | 6 | 7 | 8 | 9 | 10 | 10 | 10 | 10 |
| Carried into next cycle? (≥ 4) | yes | yes | yes | yes | yes | yes | yes | yes |

In both rows E ≥ 4 at every cycle, so the simulation is carried every cycle. The bound changed E's values from cycle 6 on; it changed nothing about persistence.

**Fading**, start E = 9, −1 per cycle.

| Cycle | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| E | 9 | 8 | 7 | 6 | 5 | 4 | 3 |
| Carried into next cycle? | yes | yes | yes | yes | yes | yes | no |

The simulation is carried into cycles 2–7 and released at cycle 7 (E = 3 < 4), so cycle 8 uses a fresh simulation. Fading ends persistence; a cap does not.

### Non-example

*"With a cap at 10, the loop is guaranteed to end."* It sounds like a safety rule. The capped series 7, 8, 9, 10, 10, 10, … never drops below 4, so the simulation is carried in every cycle. A cap limits how large E gets, not how long it stays above the threshold. Only fading, contradiction-driven revision or release would end it.

## Workshop (20 minutes)

### Guided practice

**Part 1 — passage search.** Pairs complete the table; the teacher checks row by row.

| Passage | Does it state a maximum for E(t)? | What does it actually limit or describe? |
|---|---|---|
| Core 2.5 parameter list | | |
| Core 3.1 "escalation under unresolved contradiction" | | |
| Core 3.3 "the pace at which unsupported continuity diminishes across windows" | | |
| Core 3.4 "bounded cycles" | | |
| Exploratory 3.4 "A loop escalates when recurrence, affective intensity, or behavioral pull increases across successive cycles" | | |

*Expected.* No maximum in any row. Core 2.5: names the dimensions that can be set, with no values. Core 3.1: escalation is a possible regime. Core 3.3: how fast unsupported continuity fades. Core 3.4: the cycles are bounded windows, not E. Exploratory 3.4: escalation includes rising affective intensity.

**Part 2 — compute.** Escalation from E = 8, +1 per cycle, 5 cycles, without and with a bound at 10. *Expected.* 8, 9, 10, 11, 12 and 8, 9, 10, 10, 10; carried every cycle in both.

### Independent application

An invented modelling note from the Harrow Quay planning office proposes: *Cap E at 7, so that Ines's model cannot run away.* The trace to test starts at E = 5 and escalates (+1 per cycle) for 6 cycles.

1. Write the series with no bound and with the cap at 7.
2. Does the cap stop the simulation being carried? Give the cycles.
3. Write two sentences: one thing the cap buys, one thing it costs.

*Expected answers.* (1) 5, 6, 7, 8, 9, 10 and 5, 6, 7, 7, 7, 7. (2) No: E ≥ 4 in every cycle of both series, so the simulation is carried every cycle. (3) Buys: E stays within a stated range, so values are comparable and calculations stay on the scale. Costs: an assumption not in either edition; from cycle 3 on the capped E is flat, so the trace's escalation is hidden in the E column and the cap does not achieve the note's aim of stopping a runaway loop.

## Discussion (8 minutes)

1. *What would happen to the model if the cap were set at 3?*

   *Expected reasoning:* E could never reach the threshold of 4, so nothing would ever be carried: affective persistence would vanish, and Core 3.4 lists "affective persistence" among the defining conditions without which "the resulting account no longer preserves TFL". A bound is not harmless; its value matters.

   *Common wrong answer:* A lower cap is just safer.

   *Response:* Ask what the persistence relation would ever do.

2. *A defender says: "This simulation lasted twelve cycles, so E must have been high." What is wrong?*

   *Expected reasoning:* E is being inferred from the persistence it is meant to explain; the claim cannot fail. Core 3.3 requires that affective intensity can be traced "in principle" — separately.

   *Common wrong answer:* It is a reasonable inference.

   *Response:* Ask what persistence pattern would ever show E was *low*.

3. *Is "the manuscripts do not say" a weakness or just a gap?*

   *Expected reasoning:* Either reading can be argued: it leaves modellers free (Core 4.6 permits adapting "parameter values"), but it means a bound, if used, must be declared as the modeller's.

   *Common wrong answer:* If the manuscripts do not say, the model is wrong.

   *Response:* A silence is not an error; misreporting it would be.

## Exit and Close (4 minutes)

**Exit ticket**
1. Escalation from E = 7, +1 per cycle, 5 cycles, with a cap at 10. Write the series. Is the simulation carried in every cycle?
2. Fading from E = 6, −1 per cycle. At which cycle is the simulation released?
3. Complete: "An added bound on E(t) is ______, not ______."

**Answers**
1. 7, 8, 9, 10, 10; yes (all ≥ 4).
2. Series 6, 5, 4, 3: released at cycle 4 (E = 3 < 4), so cycle 5 starts fresh.
3. "… a modelling addition, not a manuscript claim."

Close: *Escalation, fading, steady recurrence — next lesson we learn to tell these patterns apart in a record.*

## Support and extension

- **Support.** For students who mix up *bounded cycles* and *bounded E*: give a two-row card — row 1, what is bounded in Core 3.4 (each cycle, a window); row 2, what a bound on E would limit (the size of E) — and ask them to place the phrase *cannot exceed 10* in one row.
- **Extension.** Propose a different kind of limit — for example, E rises by a smaller amount each cycle as it gets larger — and compare what it buys and costs against a hard cap. State that both are modelling additions.

## Homework notes

Invented modeller's note for the Kestrel Hill signal box: *cap E at 8*.
- Task 1 (2 points): escalation from 5, +1, 7 cycles: no bound 5, 6, 7, 8, 9, 10, 11 (1); capped 5, 6, 7, 8, 8, 8, 8 (1).
- Task 2 (1 point): fading from 7, −1: 7, 6, 5, 4, 3 — carried into cycles 2–5, released at cycle 5 (E = 3), cycle 6 fresh.
- Task 3 (2 points): the note's claim "this keeps Dov's loop from going on for ever" is wrong because the capped series stays ≥ 4 (1); one cost, e.g. hides escalation after cycle 4 or adds an assumption neither edition makes (1).
