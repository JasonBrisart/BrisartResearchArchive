# Lesson 30 Homework — The Library Van Rounds
**Grade 7** · Persistence Is Not Accuracy · **Quarter 4** · **20 minutes** · **5 points**

Name: ______  Date: ______

Dov Brenner drives the Fernmouth library van. These are six invented cards from one week of his rounds. Every card was written before its outcome was known.

- The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ. (classroom convention, not a manuscript value)
- A simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it. The persistence run is the number of windows in which it is active. (classroom convention, not a manuscript value)
- With no reinforcement, E(t) in the next window = E(t) in this window − the fading rate (never below 0). In a reinforced window the record states E(t) and the fading rate is not applied in that window. (classroom convention, not a manuscript value)
- Long-running: a run of 4 windows or more. Short-lived: a run of 3 windows or fewer. (classroom convention, not a manuscript value)
- Row rate = accurate in the row ÷ episodes in the row; give the fraction and the percent rounded to the nearest whole percent. (classroom convention, not a manuscript value)

| Card | Sim(t) | E(1) | Fading rate | Record notes | Accuracy |
|---|---|---|---|---|---|
| DV1 | the Lock stop will have a queue when the van arrives | 7 | 3 | — | accurate |
| DV2 | the van will get through the market traffic before 10:00 | 8 | 1 | window 3 reinforced to 9 | accurate |
| DV3 | the box of large-print books will be empty by noon | 6 | 2 | window 2 reinforced to 9 | inaccurate |
| DV4 | the ramp will jam on the first try | 9 | 2 | window 2: E(t) recorded as 2 | accurate |
| DV5 | the allotments stop will be skipped because of roadworks | 5 | 1 | — | inaccurate |
| DV6 | the returns crate will be full at the Lock stop | 8 | 1 | window 3: a different Sim(t), "the returns crate will be half full", is active | inaccurate |

## Task 1 — Runs (3 points)

For each card, give E(t) in each window while the simulation is active, and the run.

## Task 2 — The table (1 point)

Build the four-box table and give both row rates.

## Task 3 — Conclusion (1 point)

Write one bounded conclusion about Dov's six cards.
