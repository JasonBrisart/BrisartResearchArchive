# Lesson 8 Printout — Checking A Run Calculation
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

Jonah's final answer: *"Arlo's run = 3 windows = 0.6 s."* The correct answer is 7 windows = 1.4 s.

Is that one mistake or several? What would you check first?

______________________________________________________________________

## Key idea

**audit** (from Grade 6): checking a record entry by entry against stated rules and writing a specific fix for each fault.

**Fault types:** rule application · counting (including conversion) · source label.

**Audit routine**
1. **Recompute first**, from the task alone.
2. **Compare line by line.** Mark the first line that differs.
3. **Name** the convention broken (C-number) and the fault type.
4. **Fix** the line and follow its effect forward.
5. **Write** the corrected answer with every convention labelled.

**Conventions card** (each a classroom convention, not a manuscript value)

| | Wording |
|---|---|
| C1 | E(t) is coded from 0 (no intensity described) to 10 (the highest intensity in the case). |
| C2 | The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ. |
| C3 | A simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it. The persistence run is the number of windows in which it is active. |
| C4 | With no reinforcement, E(t) in the next window = E(t) in this window − the fading rate (never below 0). In a reinforced window the record states E(t) and the fading rate is not applied in that window. |
| C5 | Decayed: E(t), falling by the fading rate, dropped below θ. Released: E(t) dropped below θ in one recorded fall larger than the fading rate. Replaced: a different Sim(t) was active in the next window. These labels are our reading of Core 2.3's words 'released, replaced, or allowed to decay'; the Core does not say how to tell them apart. |
| C6 | One window is treated as 200 ms; seconds = windows × 0.2. |

## Worked example — Jonah's Arlo worksheet

**The task:** Arlo Penn, tram Line 2. `Sim(t)`: "the Beacon Stop shelter light will be off". E(1) = 7, fading rate 1, the record states E(3) = 8. θ = 5. Find the persistence run in windows and in seconds at 200 ms.

| Line | Jonah wrote |
|---|---|
| 1 | θ = 5 (Core 2.5) |
| 2 | E(t): 7, 6, 5, 4 |
| 3 | Carried out of windows 1, 2, 3. Window 4 is below θ. |
| 4 | Run = 3 windows = 0.6 s |

**Step 1 — recompute:**

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| E(t) | 7 | 6 | 8 (stated) | 7 | 6 | 5 | 4 |
| Carried out? | yes | yes | yes | yes | yes | yes | no |

Run = 7 windows; 7 × 0.2 = 1.4 s.

**First fault (line 2):** E(3) written as 5. The record states 8, so the fading rate is not applied in window 3. Rule: C4. Type: rule application. Effect: lines 3 and 4 change.

Not this: *"Wrong. Should be 7 windows, 1.4 s."* No line, no rule, no type — and it misses line 1.

## Practice — finish the Arlo audit

| Line | What Jonah wrote | Fault | Rule broken | Type | Fix | Effect forward |
|---|---|---|---|---|---|---|
| 1 | | | | | | |
| 2 | 7, 6, 5, 4 | faded window 3 | C4 | rule application | 7, 6, 8, 7, 6, 5, 4 | lines 3, 4 |
| 4 | | | | | | |

Corrected answer (with labels): ________________________________________________

## On your own — Jonah's Felix worksheet

**The task:** Felix Moreau, chess club. `Sim(t)`: "my opponent will resign before move 20". E(1) = 8, fading rate 2, no recorded windows. **θ = 7** for this task. Find the run in windows and in seconds at 200 ms, and name how it ended.

| Line | Jonah wrote |
|---|---|
| 1 | E(t): 8, 6, 4 |
| 2 | Carried out of windows 1 and 2; window 3 below θ. |
| 3 | Run = 3 windows = 0.6 ms |
| 4 | Ending: released, because E(t) went below θ. |

Step 1 — your recompute: E(t) ______________ Run ______ Seconds ______ Ending ______________

| Line | Fault | Rule broken | Type | Fix |
|---|---|---|---|---|
| | | | | |
| | | | | |
| | | | | |

Corrected answer (with labels): ________________________________________________

## Exit ticket

1. A worksheet: *E(1) = 9, rate 3, the record states E(2) = 9, θ = 5. E(t): 9, 6, 3. Run = 3.* First faulty line, rule broken, and the correct run:

   ______________________________________________________________________

2. Name the three fault types: ______________ · ______________ · ______________
