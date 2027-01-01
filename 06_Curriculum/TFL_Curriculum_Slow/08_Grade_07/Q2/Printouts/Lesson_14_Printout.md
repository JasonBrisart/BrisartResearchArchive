# Lesson 14 Printout — Long Running And Wrong
**Grade 7** · Persistence Is Not Accuracy · **Quarter 2** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

> **C4.** Otto Lind, deckhand, approaching the Gull Island pontoon in thick fog. `Sim(t)`: 'the ferry will dock on the east side of the pontoon'. E(t) while active: 10, 8, 6, 4. In each of windows 1–4 the input is a blurred light that could be the east or the west berth lamp; the record notes Otto's reading each time as 'east lamp'. Outcome record: docked at the west berth.

Otto read 'east lamp' four times. Doesn't that show he was right?

____________________________________________________________________

## Key idea

Three questions, three colours:
1. **Why did it last?** "Persistence of Sim(t) into the next cycle depends on E(t)" (Core 2.5). Threshold θ = 5: a simulation is carried into the next window when E(t) is at or above θ (classroom convention, not a manuscript value).
2. **What did it do while it lasted?** **Bias under ambiguity:** Core 4.1's expectation that as a simulation persists, unclear input is read more and more in its favour. Core 4.1: "As simulation persistence increases, interpretation and behavioral selection are expected to drift more strongly toward outcomes that remain congruent with the active simulation."
3. **Was it right?** Only the outcome record answers.

A reading made while the simulation is active is **not** an outcome record.

Core 5.1: "Simulation strength is described only through the persistence of identifiable content across windows and its influence on ambiguity-sensitive behavior."

## Worked example (C4)

- *Lasted:* E(t) was 10, 8 and 6 in windows 1–3, at or above θ = 5, so the simulation was carried forward three times; E(4) = 4 was below θ, so the run was 4 windows.
- *Shaped the reading:* in every window the lamp could have been either berth, and Otto read it as east each time — what Core 4.1 expects as persistence increases.
- *Right?:* the outcome record says the ferry docked west, so the simulation was inaccurate.

Not this: "Otto read the east lamp four times, so the record supports his simulation." Those readings were shaped while the simulation was active.

## Practice (partly completed)

> **C9.** Priya Desai at her cheese stall. `Sim(t)`: 'the customer in the green coat will buy the smoked cheddar'. E(t) while active: 9, 8, 7, 6, 5, 4. The customer is standing at the stall, pointing at the cheeses; nothing unclear is recorded. Outcome record: she bought brie.

- *Lasted:* E(t) was at or above θ = 5 in windows ___ to ___, so the run was ___ windows.
- *Shaped the reading:* The card records ______ unclear input, so ______________________.
- *Right?:* The outcome record says ______, so ______________________.

## On your own

> **C1.** Nell Ashby at Fernmouth Lock, morning haze over the canal bend. `Sim(t)`: 'the barge Kittiwake will reach the lock before 10:00'. E(t) while active: 9, 7, 5, 3. In windows 1–4 a dark hull shape at the bend could be Kittiwake or one of the moored barges; the record notes Nell's reading each time as 'Kittiwake'. Outcome record: Kittiwake entered the lock at 10:25.

- *Lasted:* ____________________________________________
- *Shaped the reading:* ____________________________________________
- *Right?:* ____________________________________________
- Why are Nell's 'Kittiwake' readings not evidence that she was right? ____________________________________________

## Exit ticket

Write L (why it lasted), S (how it shaped a reading) or R (whether it was right):
1. 'E(3) was 6, which is at or above θ = 5.' ___
2. 'The ferry docked at the west berth.' ___
3. 'Each blurred light was taken as the east lamp.' ___
