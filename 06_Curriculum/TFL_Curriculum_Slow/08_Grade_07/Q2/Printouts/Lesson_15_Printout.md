# Lesson 15 Printout — Short Lived And Right
**Grade 7** · Persistence Is Not Accuracy · **Quarter 2** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

> **C2.** Arlo Penn, tram driver, approaching Mill Junction. `Sim(t)`: 'the points at Mill Junction will be set to the left track'. E(t) while active: 3. Run: 1 window. Outcome record: the points were set left — known about 40 seconds later, when the tram reached them.

Timeline: | window 1 (simulation ends) | … about 200 windows (at 200 ms per window) … | outcome known |

Arlo was right. Did being right make the simulation stop so quickly?

____________________________________________________________________

## Key idea

- **Run-counting rule** (classroom convention, not a manuscript value): a simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different `Sim(t)` replaces it.
- θ = 5 (classroom convention, not a manuscript value). One window = 200 ms, seconds = windows × 0.2 (classroom convention, not a manuscript value).
- Core 2.3 names three ways out: "released, replaced, or allowed to decay".
- **Discriminating record:** a record that would come out differently depending on which explanation is right.
- Something that happens later cannot be what ended a simulation earlier.

## Worked example (C2)

| Explanation | What it needs | What the record shows | Verdict |
|---|---|---|---|
| A. Being right ended it. | the outcome known by window 1 | outcome known ≈ 40 s (≈ 200 windows) later | impossible |
| B. E(1) was below θ. | E(1) < 5 | E(1) = 3 | fits |

Not this: "C2 was short because it was right, and C12 was long because it was wrong." Neither run was caused by accuracy.

## Practice

> **Y1.** Marisol Reyes at Beacon Hill, watching the anemometer. `Sim(t)`: 'the next gust will spin the anemometer above 30 km/h'. E(t): window 1 = 6, window 2 = 6, window 3 = 6. Window 3: a 34 km/h gust is recorded. Window 4: the simulation is not active; no other `Sim(t)` is recorded.

| Explanation | What it needs | What the record shows | Verdict |
|---|---|---|---|
| 1. It fell below θ. | E(3) < 5 | | |
| 2. It ended because it was confirmed. | a closure rule for confirmation | | |

The Exploratory Edition (not the Core) lists among its resolution conditions that a loop closes "when it is externally confirmed through matched sensory input or an affectively recognized equivalent event" (Exploratory 3.4).

Which record would discriminate between "ended because confirmed" and "a different simulation took over in window 4 and wasn't written down"? ______________________

Finish: 'The Core alone does not say why Y1 ended; ________________________________________________'

## On your own

> **Y2.** Priya Desai at her stall. `Sim(t)`: 'the next customer will pay with exact coins'. E(1) = 7. E(2): not recorded (the record-keeper's pen ran out). Window 3: the simulation is not active. Outcome record: the customer paid with exact coins (accurate).

Explanation **R**: E(t) fell below θ in window 2 in one big drop (released). Explanation **P**: a different `Sim(t)` replaced it in window 3.

1. One discriminating record, and how it would come out under R and under P: ______________________
2. One record that would not discriminate, and why: ______________________
3. Does Y2 being accurate help decide between R and P? ______________________

## Exit ticket

Felix: 'she will resign before move 40'. E(1) = 4. Run 1. Outcome: she resigned at move 38, about six minutes later (accurate).
1. Why did the simulation not carry into window 2? ______________________
2. Could its being right have ended it? Why? ______________________
3. One record that would not help decide why it ended: ______________________
