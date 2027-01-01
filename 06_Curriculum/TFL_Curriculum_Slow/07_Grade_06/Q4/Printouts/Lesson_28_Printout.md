# Lesson 28 Printout — Checking The Notation
**Grade 6** · Naming The System · **Quarter 4** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

Lio crews a dinghy in the Harbourtown sailing-club race. One cell from a trace of him: **F(1) = what he saw + remembered + expected + steadiness**

Which word should not be there? Which Core sentence says so?

______________________________________________________________________

## Key idea

An **audit** checks a record entry by entry against stated rules and writes a specific fix for each fault. Today the rules are the Core's definitions.

| Symbol | What the Core says it is | Fault it rules out |
|---|---|---|
| Sim(t) | "the internally generated expectation of what may happen next" (Core 2.1) | a mood or feeling in the Sim(t) column |
| F(t) | F(t) = Integration[Input(t), Minfo(t), Sim(t)]; "Affective state is deliberately absent from this relation." (Core 2.5) | F(t) written as a sum that includes a feeling |
| Input(t) | "the information available from the environment during the current cycle" (Core 2.1) | the previous window's F(t) copied into Input(t) |
| belief prior | "Cross-cycle constraint, not a momentary variable" (Core 2.1 table) | a "Belief" column with a new entry every window |

The Core 2.1 first table, for reference:

| Term | Symbol | Role |
|---|---|---|
| Sensory evidence | Input(t) | Integration input |
| Retrieved memory content | Minfo(t) | Integration input |
| Predictive simulation | Sim(t) | Integration input |
| Affective state | E(t) | Persistence control only — not an integration input |
| Integrated current state | F(t) | Output of integration |
| Belief prior | — | Cross-cycle constraint, not a momentary variable |

Leave correct cells alone: a Sim(t) that changes between windows, or a "not given" cell, is not a fault.

## The narration (Lio in the sailing-club race)

> Lio has long held that a dark patch on the water always means a gust is coming.
> **Window 1.** A dark patch of ripples spreads across the water about 40 m upwind. Lio remembers that at the start, an hour ago, a patch like this hit the boat as a hard gust. He expects a gust to heel the boat over. He feels steady. He leans out over the side.
> **Window 2.** The patch is closer, but it is hard to tell whether it is ripples from the wind or the shadow of a cloud. He still expects a gust to heel the boat over. His excitement rises. He hooks his feet under the toe strap.
> **Window 3.** The ripples reach the bow and the sail fills hard. He now expects the boat to tip until the rail touches the water. His excitement is at its peak. He leans fully out.
> **Window 4.** The rail is about 10 cm above the water. He expects the rail to touch the water in the next moment. His excitement stays at its peak. He eases the sail rope.

## Rory's trace of Lio (to audit)

200 ms windows and low / medium / high E(t) (classroom conventions, not manuscript values).

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) | Belief |
|---|---|---|---|---|---|---|
| 1 | dark patch of ripples about 40 m upwind | at the start a patch like this hit the boat as a hard gust | a gust will heel the boat over | what he saw + remembered + expected + steadiness | low | wind is unpredictable |
| 2 | patch closer; ripples or a cloud shadow, hard to tell | not given | excited | patch closer, unclear, read as a gust to heel us over: feet under the strap | medium | a gust will heel the boat over |
| 3 | patch closer, unclear, read as a gust to heel us over: feet under the strap | not given | the boat will tip until the rail touches the water | sail filling hard at the bow, tipping to the rail: lean fully out | high | Lio is a strong sailor |
| 4 | rail about 10 cm above the water | not given | the rail will touch the water in the next moment | rail 10 cm up, touching the water next: ease the sail rope | high | racing is easy in a breeze |

## Worked example — fault 1

| Fault | Where | Definition broken (section) | Repair |
|---|---|---|---|
| a feeling written as a simulation | Sim(2) | Sim(t) is an expectation of what may happen next (Core 2.1) | a gust will heel the boat over |

"His excitement rises" is the evidence for E(2) = medium, which Rory already has.

**Not faults:** Sim(3) changes from Sim(2) because the narration says he now expects the rail to touch the water. Minfo(2)–Minfo(4) say "not given" because the narration gives no memory there.

## Practice — faults 2 and 3

Frame: "In ___ (cell), Rory wrote ___. The Core defines ___ as ___ (section). The repair from the narration is ___."

Check your F(1) repair with the F test: does it hold something from the input, the memory and the expectation?

| Fault | Where | Definition broken (section) | Repair |
|---|---|---|---|
| | F(1) | | |
| | Input(3) | | |

## On your own

**Part A — fault 4 in Rory's trace.** Name it, give the definition it breaks, and write the repair.

| Fault | Where | Definition broken (section) | Repair |
|---|---|---|---|
| | | | |

**Part B — Anya's trace of Femi.** Femi referees the Harbourtown junior basketball final. Narration:

> **Window 5.** The shot clock shows 4.0 seconds; the attacking team passes the ball back to half-court. Femi remembers that this team has let the clock run down to zero twice already this game. She expects the clock to reach zero before anyone shoots. Her unease jumps to a moderate level. She lifts the whistle toward her mouth.
> **Window 6.** The clock shows 3.8 seconds; the ball is passed sideways. She still remembers that the team has run the clock down twice. She still expects the clock to reach zero before anyone shoots. Her unease stays at the same moderate level. She holds the whistle at her lips.

| Window | Input(t) | E(t) | Minfo(t) | Sim(t) | F(t) |
|---|---|---|---|---|---|
| 5 | shot clock at 4.0 s; ball passed back to half-court | medium | the team has run the clock down to zero twice this game | the clock will reach zero before anyone shoots | 4.0 s + ran it down twice + zero coming + unease: whistle up |
| 6 | clock at 3.8 s; ball passed sideways | medium | the clock will reach zero before anyone shoots | the clock will reach zero before anyone shoots | 3.8 s, sideways pass, ran it down twice, zero before a shot: whistle at her lips |

There are three faults and one thing that only looks like a fault.

| Fault | Where | Definition broken (section) | Repair |
|---|---|---|---|
| | | | |
| | | | |
| | | | |

The thing that looks like a fault but is not: ____________________________________________

## Exit ticket

1. A trace of Hana rowing into the Harbourtown slipway has Sim(3) = "nervous". Name the fault and the section.

   ____________________________________________________________________

2. A trace has F(2) = "kettle rattling, boil coming: reach for the handle", and Input(3) = "kettle rattling, boil coming: reach for the handle". What is wrong with Input(3)?

   ____________________________________________________________________

3. True or false, with a reason: "A trace in which Sim(t) changes between window 2 and window 3 has a notation fault."

   ____________________________________________________________________
