# Lesson 15 Printout — Repair and Re-run
**Grade 9** · The Formal System · **Quarter 2** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

Two single-row slips, weights (0.5, 0.3, 0.2), threshold 5 (classroom conventions). In both, a student wrote F 0.6 too high in cycle 1 by adding 0.1·E(1) with E(1) = 6.

- Slip A: `E(1)` = 6, so the simulation persisted.
- Slip B: the same, except the student also misread `E(1)` as 4 and released the simulation.

In which slip can the wrong F reach cycle 2? Why?

_______________________________________________________________

## Key idea

**Tracing rules card**

- **T1 — Integration.** `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)` (classroom model; classroom convention). `E(t)` never appears in this line (Core 2.5).
- **T2 — Persistence and release.** If `E(t)` ≥ 5, `Sim(t+1)` = `Sim(t)`. If `E(t)` < 5, `Sim(t+1)` = F(t) rounded to the nearest whole number, halves rounding up. (Classroom conventions, not manuscript values.)
- **T3 — Closure.** No other term may be added to any line (Core 3.4).

**Carried error:** A mistake in one cycle that changes values in later cycles.

- An error travels only through `Sim(t+1)`. Persist: the next `Sim` ignores F, so a wrong F stays put. Release: the next `Sim` is F rounded, so a wrong F moves on (unless rounding hides it).
- Repair = start at the first broken row and re-run **every** row after it.
- A final value alone cannot show that a trace is right.

## Worked example

Orla's trace (invented student) of an invented record: Ianto waits at the Harbour Town dry dock for the dock gate to open (0 = "the gate is certainly not opening now", 10 = "the gate is certainly opening now"). Weights (0.5, 0.2, 0.3), threshold 5, `Sim(1)` = 4 (classroom conventions). Rows (Input, Minfo, E): (5, 8, 8), (3, 8, 4), (9, 5, 5), (7, 5, 3). Breaks: row 2 T1 (+0.1·E), row 3 T2 (released at E = 5), row 4 T3 (+0.5 for the swell).

| Cycle | Orla's Sim | Orla's F | Correct Sim | Correct F | What happened |
|---|---|---|---|---|---|
| 1 | 4 | 5.3 | 4 | 5.3 | no break |
| 2 | 4 | 4.7 | 4 | 4.3 | T1 break; released, so the wrong F becomes the next Sim |
| 3 | 5 | 7.0 | 4 | 6.7 | carried error (Sim 5 instead of 4) plus T2 break: E = 5 is at the threshold, so persist |
| 4 | 7 | 7.1 | 4 | 5.7 | carried error (Sim 7 instead of 4: 0.3·3 = 0.9) plus T3 break (+0.5) |

Check: 5.7 + 0.9 + 0.5 = 7.1.

Not a repair: correcting row 2's F to 4.3 and deleting the 0.5 in row 4, but leaving row 3 as Orla wrote it (final 6.6). Row 3 was never re-run.

## Practice

Partial repairs of Orla's trace. Re-run from row 2: "Row 2: F = …, so `Sim(3)` = …; row 3: F = …, decision …, so `Sim(4)` = …; row 4: F = …".

| Breaks fixed | Row 2 F → Sim(3) | Row 3 F → Sim(4) | Final F(4) |
|---|---|---|---|
| none | 4.7 → 5 | 7.0 → 7 (released) | 7.1 |
| T3 only | | | |
| T1 only | | | |
| T2 only | | | |
| T1 and T2 | | | |
| T1 and T3 | | | |
| T2 and T3 | | | |
| all three | | | |

Which partial repair leaves the final value unchanged? Why?

_______________________________________________________________

## On your own

Jory's trace (invented student) of an invented record: Seren waits at the Harbour Town weighbridge for the barrier to lift (0 = "the barrier is certainly not lifting now", 10 = "the barrier is certainly lifting now"). Weights (0.3, 0.3, 0.4), threshold 5, `Sim(1)` = 2 (classroom conventions). Rows (Input, Minfo, E): (3, 4, 9), (7, 7, 8), (9, 9, 2), (7, 9, 3). Jory's breaks: row 1 T1 (+0.1·E), row 3 T2 (kept the simulation although E = 2). Jory's values: F 3.8, 5.0, 6.2, 5.6; `Sim(t+1)` 2, 2, 2.

| Cycle | Jory's Sim | Jory's F | Correct Sim | Correct F | Note (break / carried error / none) |
|---|---|---|---|---|---|
| 1 | 2 | 3.8 | | | |
| 2 | 2 | 5.0 | | | |
| 3 | 2 | 6.2 | | | |
| 4 | 2 | 5.6 | | | |

Final F if only the T1 break is fixed: ______ If only the T2 break is fixed: ______

Which break travelled, and which did not? Why? _______________________________

## Exit ticket

1. Define *carried error*.

   _______________________________________________________________

2. A row has a T1 break and `E(t)` = 7. Can the error reach the next row's `Sim`? Why?

   _______________________________________________________________

3. Orla's trace: fixing only the T2 break gives 6.5. Fixing only the swell term gives 6.6. Which single fix moves the final value more, and by how much?

   _______________________________________________________________
