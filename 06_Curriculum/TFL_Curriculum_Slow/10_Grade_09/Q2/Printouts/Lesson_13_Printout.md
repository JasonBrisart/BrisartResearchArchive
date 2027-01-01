# Lesson 13 Printout — Tracing Five Cycles
**Grade 9** · The Formal System · **Quarter 2** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

Pier 3, cycle 1. Tamsin's coded values: `Input(1)` = 2, `Minfo(1)` = 8, `Sim(1)` = 6, `E(1)` = 7. Weights (0.5, 0.3, 0.2), a classroom convention. So F(1) = 4.6.

What should `Sim(2)`, the simulation in cycle 2, be? Circle one and give a reason.

**4.6 · 5 · 6 · we can't know**

Reason: ________________________________________________________

## Key idea

**Tracing rules card**

- **T1 — Integration.** `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)` (classroom model; classroom convention). `E(t)` never appears in this line (Core 2.5: "Affective state is deliberately absent from this relation.").
- **T2 — Persistence and release.** If `E(t)` ≥ 5, the simulation persists: `Sim(t+1)` = `Sim(t)`. If `E(t)` < 5, it is released and replaced: `Sim(t+1)` = `F(t)` rounded to the nearest whole number, halves rounding up. (Threshold 5, release rule and rounding: classroom conventions, not manuscript values.)
- **T3 — Closure.** No other term may be added to any line (Core 3.4).

Show F to one decimal place. The 0–10 scale is a classroom convention; its meaning is given for each case.

**Trace:** A cycle-by-cycle table that computes F(t) and decides what Sim(t+1) is, using rules T1–T3.

**Propagation:** Carrying the cycle's integrated state forward as the prior for the next cycle (Core 2.2).

**Persistence threshold:** The level of E(t) at or above which a simulation is carried into the next cycle; the Core names it (Core 2.5); the value 5 is a classroom convention.

Order inside a cycle: first T1 (compute F), then T2 (use `E(t)` to decide the next `Sim`).

## Worked example

Tamsin's record (invented). Scale: 0 = "the ferry is certainly not leaving now", 10 = "the ferry is certainly leaving now". Weights (0.5, 0.3, 0.2), threshold 5, `Sim(1)` = 6: classroom conventions.

| Cycle | Input(t) | Minfo(t) | E(t) |
|---|---|---|---|
| 1 | 2 | 8 | 7 |
| 2 | 3 | 8 | 6 |
| 3 | 9 | 7 | 3 |
| 4 | 9 | 7 | 2 |
| 5 | 10 | 7 | 2 |

- **Cycle 1.** T1: F(1) = 0.5·2 + 0.3·8 + 0.2·6 = 1.0 + 2.4 + 1.2 = 4.6. T2: `E(1)` = 7 ≥ 5, persist, so `Sim(2)` = 6.
- **Cycle 2.** T1: F(2) = 0.5·3 + 0.3·8 + 0.2·6 = 1.5 + 2.4 + 1.2 = 5.1. T2: `E(2)` = 6 ≥ 5, persist, so `Sim(3)` = 6.

Not a correct trace: setting `Sim(t+1)` = rounded F(t) every cycle, ignoring `E(t)`. It writes `Sim(2)` = 5 and `Sim(3)` = 5, which breaks T2, even though its final F happens to come out at 8.7.

## Practice

Complete cycles 3–5 of Tamsin's trace. Say each row aloud: "T1 gives F = …; `E(t)` is …, which is (at least / below) 5, so T2 says …".

| Cycle | Input | Minfo | Sim | 0.5·Input | 0.3·Minfo | 0.2·Sim | F(t) | E(t) | ≥ 5? | Sim(t+1) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 8 | 6 | 1.0 | 2.4 | 1.2 | 4.6 | 7 | yes | 6 |
| 2 | 3 | 8 | 6 | 1.5 | 2.4 | 1.2 | 5.1 | 6 | yes | 6 |
| 3 | 9 | 7 | | | | | | 3 | | |
| 4 | 9 | 7 | | | | | | 2 | | |
| 5 | 10 | 7 | | | | | | 2 | | — |

## On your own

Tamsin, a second foggy morning (invented). Weights (0.3, 0.4, 0.3), threshold 5, `Sim(1)` = 4 (classroom conventions).

| Cycle | Input | Minfo | Sim | 0.3·Input | 0.4·Minfo | 0.3·Sim | F(t) | E(t) | ≥ 5? | Sim(t+1) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 5 | 6 | 4 | | | | | 6 | | |
| 2 | 6 | 6 | | | | | | 4 | | |
| 3 | 8 | 7 | | | | | | 5 | | |
| 4 | 8 | 7 | | | | | | 1 | | — |

## Exit ticket

1. `Sim(t)` = 6, F(t) = 7.3, `E(t)` = 4. What is `Sim(t+1)`? ______
2. Same, but `E(t)` = 5. What is `Sim(t+1)`? ______
3. Which parts of rule T2 are classroom conventions?

   _______________________________________________________________
