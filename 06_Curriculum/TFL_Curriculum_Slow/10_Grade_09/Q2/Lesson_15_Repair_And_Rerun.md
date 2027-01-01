# Lesson 15 — Repair and Re-run
**Grade 9** · The Formal System · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | How far does an early error travel, and which errors change the result? |
| **By the end** | Students repair a flawed trace by re-running every row from the first break onward, mark each carried error and how far it travelled, compute the final F under each partial repair, and explain why a partial repair can leave the final value unchanged, so that a final value alone cannot show a trace is right. |
| **Source** | Core 2.2 Loop Structure; Core 2.5 Core Integration and Persistence Structure |
| **Before** | [Lesson 14 — Find the Broken Rule](Lesson_14_Find_The_Broken_Rule.md) |
| **After** | [Lesson 16 — What a Trace Can Show](Lesson_16_What_A_Trace_Can_Show.md) |
| **Student material** | [Printout](Printouts/Lesson_15_Printout.md) · [Homework](Homework/Lesson_15_Homework.md) |
| **Materials** | Printout (tracing rules card, Orla's flawed trace of the dry-dock record, repair table, partial-repair table, Jory's flawed trace of the weighbridge record); calculators |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Lesson 14 found breaks in a trace. Today students repair one, and that turns out to be more than correcting the broken cells. Because the loop carries each cycle forward (Core 2.2: the resulting state "is then propagated forward as a prior that conditions subsequent simulation and updating"), a wrong value in one cycle can change every later cycle. In the classroom model the carrier is `Sim(t+1)`: if a break changes the next simulation, every later F that uses it changes too.

**Carried error:** A mistake in one cycle that changes values in later cycles.

Two consequences students should discover by calculation, not be told:

1. **Not every break travels.** A T1 break in a row where the simulation persists changes that row's F but not the next `Sim`, because persistence keeps `Sim(t)` regardless of F. A T1 break in a row where the simulation is released does travel, because the wrong F becomes the next `Sim`.
2. **Breaks interact.** Fixing one break while leaving another can leave the final value exactly where it was. So "the final number came out right" (or "unchanged") cannot certify a repair; every row must be re-run.

Today's material is new. Invented student **Orla** traced an invented record: **Ianto** waits at the Harbour Town dry dock for the dock gate to open (0 = "the gate is certainly not opening now", 10 = "the gate is certainly opening now"). Weights (0.5, 0.2, 0.3), threshold 5, `Sim(1)` = 4 (classroom conventions). Rows (Input, Minfo, E): (5, 8, 8), (3, 8, 4), (9, 5, 5), (7, 5, 3). Orla's breaks: row 2 T1 (she added 0.1·E(2) = 0.4), row 3 T2 (she released at `E(3)` = 5, which is at the threshold, so the simulation should persist), row 4 T3 (she added "+0.5 for the swell"). Orla's values: F 5.3, 4.7, 7.0, 7.1; `Sim(t+1)` 4, 5, 7.

Correct trace:

| Cycle | Sim(t) | Contributions | F(t) | E(t) | Decision | Sim(t+1) |
|---|---|---|---|---|---|---|
| 1 | 4 | 2.5 + 1.6 + 1.2 | 5.3 | 8 | persist | 4 |
| 2 | 4 | 1.5 + 1.6 + 1.2 | 4.3 | 4 | release | 4 |
| 3 | 4 | 4.5 + 1.0 + 1.2 | 6.7 | 5 | persist (at the threshold) | 4 |
| 4 | 4 | 3.5 + 1.0 + 1.2 | 5.7 | 3 | — | — |

Orla's final F was 7.1; the correct final F is 5.7; she is 1.4 too high.

Every partial repair (computed; the teacher's reference):

| Breaks fixed | Final F(4) |
|---|---|
| none (Orla's trace) | 7.1 |
| T3 only (remove the swell term) | 6.6 |
| T1 only (remove E from row 2) | **7.1** |
| T2 only (persist in row 3) | 6.5 |
| T1 and T2 | 6.2 |
| T1 and T3 | 6.6 |
| T2 and T3 | 6.0 |
| all three | 5.7 |

Why does fixing T1 alone change nothing at the end? Fixing row 2 makes F(2) = 4.3 and `Sim(3)` = 4. But row 3 still wrongly releases, and F(3) = 4.5 + 1.0 + 1.2 = 6.7 rounds to 7, the same `Sim(4)` = 7 that Orla's wrong route produced (her 7.0 rounded to 7). The row-3 break overwrote the row-2 error's effect, and row 4 is unchanged. The T1 break was real, and it was carried into row 3, but its effect stopped there.

**The misunderstanding this lesson prevents:** "If fixing an error doesn't change the final answer, it wasn't really an error." Breaks are judged against the rules, not against the final value.

## Opening Problem (7 minutes)

On the board (also on the printout):

> Two single-row slips, weights (0.5, 0.3, 0.2), threshold 5 (classroom conventions). In both, a student wrote F 0.6 too high in cycle 1 by adding 0.1·E(1) with E(1) = 6.
> Slip A: `E(1)` = 6, so the simulation persisted.
> Slip B: the same, except the student also misread E(1) as 4 and released the simulation.
> In which slip can the wrong F reach cycle 2?

Pairs, 3 minutes.

- *"Both, because the F was wrong."* Ask: in slip A, what is `Sim(2)`? It is `Sim(1)`; F(1) is not used. The wrong F stays in cycle 1.
- *"Only B, because release turns F into the next Sim."* Correct. A release carries F forward.
- *"Neither, it's only 0.6."* Ask: could 0.6 change a rounding? (Yes: for example, 5.2 rounds to 5, but 5.8 rounds to 6.)

Close: "Whether an error travels depends on what the loop does next. Today we chase the errors in a new flawed trace, Orla's, row by row."

## Mini-Lesson (11 minutes)

Script:

> Repair has three steps. One: start at the first broken row. Two: re-run that row and *every row after it* with the rules, not just the circled cells. Three: compare old and new, row by row, and mark each carried error: where it started, where it stopped.

> A break travels only through `Sim(t+1)`. Persist means the next `Sim` ignores F, so a wrong F stays put. Release means the next `Sim` *is* F rounded, so a wrong F moves on, unless rounding hides it.

> Then we ask a harder question: what if we fix only some of the breaks?

### Worked example

Repair Orla's trace, row by row, starting at row 2 (the first break).

| Cycle | Orla's Sim | Orla's F | Correct Sim | Correct F | What happened |
|---|---|---|---|---|---|
| 1 | 4 | 5.3 | 4 | 5.3 | no break |
| 2 | 4 | 4.7 | 4 | 4.3 | T1 break in this row; released, so the wrong F becomes the next Sim (4.7 rounds to 5, 4.3 to 4) |
| 3 | 5 | 7.0 | 4 | 6.7 | carried error from row 2 (Sim 5 instead of 4); plus a T2 break: E = 5 is at the threshold, so the simulation should persist |
| 4 | 7 | 7.1 | 4 | 5.7 | carried error from row 3 (Sim 7 instead of 4, worth 0.3·3 = 0.9) plus T3 break (+0.5) |

Check: 5.7 + 0.9 + 0.5 = 7.1. The final gap of 1.4 is the carried error from row 3 (0.9) plus the swell term (0.5).

### Non-example

A "repair" that corrects row 2's F to 4.3 and row 4's F by deleting the 0.5, but leaves `Sim(3)` = 5, F(3) = 7.0 and `Sim(4)` = 7 as Orla wrote them, giving a final F of 3.5 + 1.0 + 2.1 = 6.6.

This looks like a careful repair because both circled cells were fixed. But row 3 was never re-run: with F(2) = 4.3, `Sim(3)` must be 4, not 5; and row 3's T2 break is still there. A repair that edits cells without re-running the rows after them leaves carried errors in place.

## Workshop (20 minutes)

### Guided practice

The class fills the partial-repair table together (printout). Each pair is assigned one row of the table to compute; the class pools results. Support: for each partial repair, students re-run from row 2 using the frame "Row 2: F = …, so `Sim(3)` = …; row 3: F = …, decision …, so `Sim(4)` = …; row 4: F = …".

| Breaks fixed | Row 2 F → Sim(3) | Row 3 F → Sim(4) | Final F(4) |
|---|---|---|---|
| none | 4.7 → 5 | 7.0 → 7 (released) | 7.1 |
| T3 only | 4.7 → 5 | 7.0 → 7 (released) | 6.6 |
| T1 only | 4.3 → 4 | 6.7 → 7 (released) | 7.1 |
| T2 only | 4.7 → 5 | 7.0 → 5 (persist) | 6.5 |
| T1 and T2 | 4.3 → 4 | 6.7 → 4 (persist) | 6.2 |
| T1 and T3 | 4.3 → 4 | 6.7 → 7 (released) | 6.6 |
| T2 and T3 | 4.7 → 5 | 7.0 → 5 (persist) | 6.0 |
| all three | 4.3 → 4 | 6.7 → 4 (persist) | 5.7 |

Draw out: the T1-only row. Its final value equals Orla's. Ask: was the T1 break therefore harmless? (No. It changed rows 2 and 3; the row-3 break then happened to produce the same `Sim(4)`.) Ask also: which single break moves the final value most on its own? (Fixing T2 alone: 0.6. Fixing T3 alone: 0.5. Fixing T1 alone: nothing.)

### Independent application

Repair a second new trace. Invented student **Jory** traced an invented record: **Seren** waits at the Harbour Town weighbridge for the barrier to lift (0 = "the barrier is certainly not lifting now", 10 = "the barrier is certainly lifting now"). Weights (0.3, 0.3, 0.4), threshold 5, `Sim(1)` = 2 (classroom conventions). Rows (Input, Minfo, E): (3, 4, 9), (7, 7, 8), (9, 9, 2), (7, 9, 3). Jory's breaks: row 1 T1 (he added 0.1·E(1) = 0.9), row 3 T2 (he kept the simulation although `E(3)` = 2). Jory's values: F 3.8, 5.0, 6.2, 5.6; `Sim(t+1)` 2, 2, 2.

Students produce the repaired trace, mark which break travelled and which did not, and compute the two partial repairs.

Expected answers:

| Cycle | Jory's Sim | Jory's F | Correct Sim | Correct F | Note |
|---|---|---|---|---|---|
| 1 | 2 | 3.8 | 2 | 2.9 | T1 break; the row persists (E = 9), so `Sim(2)` = 2 either way: this error goes nowhere |
| 2 | 2 | 5.0 | 2 | 5.0 | no break, no carried error |
| 3 | 2 | 6.2 | 2 | 6.2 | T2 break: E = 2 is below 5, so the simulation is released and `Sim(4)` = 6, not 2 |
| 4 | 2 | 5.6 | 6 | 7.2 | carried error from row 3 (Sim 2 instead of 6, worth 0.4·4 = 1.6) |

Partial repairs: fix T1 only → 5.6 (unchanged: the T1 break never travelled); fix T2 only → 7.2, the correct final value, although row 1 still reads 3.8. Jory's gap of 1.6 is all carried error from row 3.

Note for the teacher: this trace shows the mirror image of Orla's. There, a real repair left the final value unchanged; here, a trace with a wrong row (the T2-only repair) ends on exactly the right final value. Either way, only a row-by-row re-run certifies a repair.

## Discussion (8 minutes)

1. *Fixing Orla's T1 break alone left her final F at 7.1. Does that mean the T1 break did not matter?*
   *Expected reasoning:* It mattered: rows 2 and 3 had wrong values. Its effect on the final value was cancelled by a second break. Strong answers add that a break is defined by the rules (Lesson 14), not by whether it changes the final value. Common wrong answer: "It didn't matter because the answer was the same." Respond: with the row-3 break fixed too, does T1 still change the final value? (Yes: T2-only gives 6.5, T1-and-T2 gives 6.2.)

2. *Which kinds of break can never travel?*
   *Expected reasoning:* A T1 or T3 break in a row where the simulation persists, or in the last row, cannot change any later `Sim` — Jory's row 1 is today's example. A break in a releasing row travels unless rounding gives the same whole number. A T2 break almost always travels, because it changes the next `Sim` directly; it does not when `Sim(t)` equals the rounded F. Students should support each claim with a row from today. Common wrong answer: "T1 breaks never travel." Respond: look at Orla's row 2, a releasing row; the wrong F is rounded into the next `Sim`, so it travels.

3. *A classmate checks a repaired trace by comparing only the final F with the answer key. What could go wrong?*
   *Expected reasoning:* Two breaks can cancel, as in Orla's T1-only row; and a trace with a wrong row can still end on the right value, as Jory's T2-only repair does (row 1 still 3.8). Check every row. Common wrong answer: "Nothing; if the last value is right, the trace is right." Respond: Jory's T2-only repair ends on 7.2, the key's value; is row 1 right?

## Exit and Close (4 minutes)

**Exit ticket**

1. Define *carried error*.
2. A row has a T1 break and `E(t)` = 7. Can the error reach the next row's `Sim`? Why?
3. Orla's trace: fixing only the T2 break gives 6.5. Fixing only the swell term gives 6.6. Which single fix moves the final value more, and by how much?

**Answers**

1. A mistake in one cycle that changes values in later cycles.
2. No: with `E(t)` ≥ 5 the simulation persists, so `Sim(t+1)` = `Sim(t)` whatever F was.
3. Fixing the T2 break: 7.1 → 6.5, a change of 0.6 (removing the swell term changes it by 0.5).

Close: "We can now produce a correct trace and know how far each error travels. Next lesson asks what a correct trace actually tells us, and what it does not."

## Support and extension

**Support.** Give students an "arrow sheet": the four rows of Orla's trace as boxes, with an arrow from each row to the next labelled `Sim(t+1)`. Students write the old and new `Sim` value on each arrow. Where the two differ, the error is travelling; where they are the same, it has stopped.

**Extension.** Using Orla's rows, find a single change to *one* `E(t)` value (keeping all other numbers and conventions) that would make the T1 break in row 2 unable to travel at all. (Answer: make `E(2)` 5 or more, so row 2 persists; then the wrong F(2) is not carried.) Then explain whether that change also changes the correct trace's final F. (With `E(2)` ≥ 5, the correct trace keeps `Sim(3)` = 4, the same value the correct release gave (4.3 rounds to 4); the final correct F is still 5.7.)

## Homework notes

The homework ([Homework](Homework/Lesson_15_Homework.md)) uses a new invented case: Ottar at the Scarth Moor trailhead, expecting rain. Weights (0.6, 0.2, 0.2), threshold 5, `Sim(1)` = 5. Rows (Input, Minfo, E): (4, 6, 8), (7, 6, 4), (8, 5, 7), (9, 5, 3). A supplied trace has two breaks: row 2 adds "+1 for the dark sky" (T3), and row 3 releases although `E(3)` = 7 (T2). Supplied values: F 4.6, 7.4, 7.2, 7.8; `Sim(t+1)` 5, 7, 7.

- **Task 1 (2 points).** Correct trace: F 4.6 (persist → 5), 6.4 (release → 6), 7.0 (persist → 6), 7.6. Half a point per correct F from row 2 to row 4, half a point for all three `Sim(t+1)` values correct; carry forward an arithmetic slip once.
- **Task 2 (2 points).** The T3 break in row 2 travels because row 2 releases: `Sim(3)` = 7 instead of 6 (1 point). It reaches row 3 (F 7.2 instead of 7.0); the row-3 T2 break then sets `Sim(4)` = 7 instead of 6, so row 4's F is 7.8 instead of 7.6 (1 point for following both into row 4).
- **Task 3 (1 point).** Fixing only the "+1" gives row 2 F 6.4 → `Sim(3)` 6, row 3 F 7.0, wrongly released → `Sim(4)` 7, final 7.8. Fixing only the T2 break gives row 3 F 7.2, persist → `Sim(4)` 7, final 7.8. Both partial repairs leave the final value at 7.8, the same as the broken trace; so the final value alone cannot show a repair is complete. Half a point for the two values, half for the conclusion.
