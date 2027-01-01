# Lesson 30 Printout — The Year in One Case
**Grade 10** · The Gate and the Commitments · **Quarter 4** · **50 minutes**

Name: ______  Date: ______

## The case — Orchard Street bakery (invented)

Theo, the counter assistant, is a model character. At cycle 1 a simulation forms: *the 8:00 queue will be long* (8 on a 0–10 *long queue expected* scale). E(t) is given.

| Cycle | Input(t) | Minfo(t) | Fresh Sim | E(t) | Mismatch |
|---|---|---|---|---|---|
| 1 | 3 | 6 | 8 (forms) | 5 | high |
| 2 | 2 | 6 | 4 | 6 | high |
| 3 | 3 | 5 | 3 | 6 | high |
| 4 | 2 | 5 | 3 | 7 | high |
| 5 | 2 | 4 | 2 | 8 | high |
| 6 | 3 | 4 | 3 | 9 | high |

## Conventions card (classroom convention, not a manuscript value)

- F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t), all on 0–10 scales.
- Sim(t) is carried into cycle t+1 if and only if E(t) ≥ 4; otherwise cycle t+1 uses the fresh simulation in the table.
- The Core's own relations: "F(t) = Integration[Input(t), Minfo(t), Sim(t)]" and "Persistence of Sim(t) into the next cycle depends on E(t)" (Core 2.5).

## Opening problem

The window keeps showing short queues. Why is the simulation still there at cycle 6? ______________________________

## Key idea — six tools, in order

| Tool | Uses |
|---|---|
| 1. Compute F | conventions card; carry-over decisions from E(t) |
| 2. Persistence route | tool 1: compare carried with fresh |
| 3. Regime (Core 3.1) | recurrence from tool 1; E column; mismatch column |
| 4. Adaptation ruling (Core 4.6) | permitted: task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, signal-processing settings; not permitted: eliminating fixed temporal windows, content-identifiable simulation, affective persistence, belief-constrained retrieval, contradiction-driven updating or suppression, or comparison against simpler alternatives |
| 5. Counter-observation (Core 4.1 persistence) | the prediction's held-constant condition: ambiguity |
| 6. Bounded conclusion | everything above, plus which numbers were ours |

## Worked example — tools 1 and 2, cycles 1–2

| Step | Working | Result |
|---|---|---|
| F(1) | 0.5×3 + 0.3×6 + 0.2×8 = 1.5 + 1.8 + 1.6 | 4.9 |
| Carry-over | E(1) = 5 ≥ 4 | Sim(1) = 8 carried |
| F(2), carried | 0.5×2 + 0.3×6 + 0.2×8 = 1.0 + 1.8 + 1.6 | 4.4 |
| F(2), if not carried | 0.5×2 + 0.3×6 + 0.2×4 = 1.0 + 1.8 + 0.8 | 3.6 |
| Route | 0.8 = 0.2 × (8 − 4), through the Sim term only | persistence route |

**Not right:** *E rose from 5 to 9, so affect pushed F up.* E is in no F calculation; only the carried simulation moved F.

## Working grid — tool 1 for cycles 3–6

| Cycle | E(t−1) ≥ 4? | Sim used | 0.5·Input | 0.3·Minfo | 0.2·Sim | F(t) | F if fresh |
|---|---|---|---|---|---|---|---|
| 3 | | | | | | | |
| 4 | | | | | | | |
| 5 | | | | | | | |
| 6 | | | | | | | |

## Practice — tools 3 and 4

Regime grid:

| Cycle | Sim recurs? | E change | Mismatch |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | |
| 6 | | | |

*Across the six windows the simulation …, E …, and the mismatch … ; this matches … because …*

____________________________________________________________

Proposals from an invented school team:

- **A1.** Measure the queue with a tally counter at the door and map the count onto the 0–10 scale.
- **A2.** The queue is always short, so drop the rule that a mismatch can lead Theo to revise or let go of his expectation.

| Proposal | Permitted? | Core 4.6 category or what it eliminates |
|---|---|---|
| A1 | | |
| A2 | | |

## On your own — tools 5 and 6, and one more ruling

1. **A3.** Change the persistence threshold from 4 to 6. Rule on it and recompute F(2). ______________________________
2. Counter-observation for the Core 4.1 persistence prediction in a version of this case. State what is held constant. ______________________________
3. Bounded conclusion for the six-cycle trace (what it shows, under which conventions, what it does not show).

____________________________________________________________

____________________________________________________________

## Exit ticket

1. If E(3) had been 2 instead of 6, which cycle would first use a fresh simulation, and what would F be in that cycle? ______________________
2. Name the regime of the six-cycle trace and the two columns that decide it. ______________________
3. One proposal Core 4.6 would not permit in this case, with its reason. ______________________
