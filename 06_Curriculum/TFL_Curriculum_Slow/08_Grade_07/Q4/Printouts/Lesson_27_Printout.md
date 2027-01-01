# Lesson 27 Printout — Same Deck, Different Convention
**Grade 7** · Persistence Is Not Accuracy · **Quarter 4** · **45 minutes**

Name: ______  Date: ______

## Opening problem

| Card | Run (θ = 5) | Accuracy |
|---|---|---|
| C10 | 3 | inaccurate |
| C1 | 4 | inaccurate |
| C3 | 5 | accurate |

Which row is each card in?

| Card | Cut-off 3 | Cut-off 4 | Cut-off 5 |
|---|---|---|---|
| C10 | | | |
| C1 | | | |
| C3 | | | |

## Key idea

A result is **convention-dependent** when it changes when a classroom convention changes.

- **New cut-off:** keep every run; re-sort; recount; recompute the row rates.
- **New threshold:** recompute every run with the new θ first; then sort; recount; recompute.

Conventions:
- The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ. (classroom convention, not a manuscript value)
- A simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it. The persistence run is the number of windows in which it is active. (classroom convention, not a manuscript value)
- With no reinforcement, E(t) in the next window = E(t) in this window − the fading rate (never below 0). (classroom convention, not a manuscript value)
- Long-running: a run of 4 windows or more. Short-lived: a run of 3 windows or fewer. (classroom convention, not a manuscript value) — today we also try other cut-offs.
- Row rate = accurate in the row ÷ episodes in the row; give the fraction and the percent rounded to the nearest whole percent. (classroom convention, not a manuscript value)

What the sources say about the threshold:
- Core 2.5: "A persistence threshold determines whether a simulation remains active into the next cycle."
- Core 4.6: adaptations are permitted at the level of "parameter values".
- Core 5.3: between-person variation "may be understood as differences in how readily simulations persist, how quickly they fade".

## The Fernmouth Casebook (16 invented cards; no card is reinforced or replaced)

| Card | Character | Sim(t) | E(1) | Fading rate | Run at θ = 5 | Accuracy |
|---|---|---|---|---|---|---|
| C1 | Nell | the barge Kittiwake will reach the lock before 10:00 | 9 | 2 | 4 | inaccurate |
| C2 | Arlo | the points at Mill Junction will be set to the left track | 3 | 1 | 1 | accurate |
| C3 | Priya | the 9:00 delivery van will bring two crates, not three | 8 | 1 | 5 | accurate |
| C4 | Otto | the ferry will dock on the east side of the pontoon | 10 | 2 | 4 | inaccurate |
| C5 | Marisol | the rain gauge will read more than 4 mm at 12:00 | 4 | 1 | 1 | accurate |
| C6 | Felix | his opponent will move her bishop next | 6 | 2 | 2 | inaccurate |
| C7 | Nell | the upstream gate will need two turns of the wheel to free | 7 | 1 | 4 | accurate |
| C8 | Arlo | passengers at Beacon Stop will be waiting under the shelter | 5 | 3 | 2 | accurate |
| C9 | Priya | the customer in the green coat will buy the smoked cheddar | 9 | 1 | 6 | inaccurate |
| C10 | Otto | the mooring rope will reach the bollard on the first throw | 6 | 1 | 3 | inaccurate |
| C11 | Marisol | the wind vane will point north-west at 15:00 | 8 | 1 | 5 | accurate |
| C12 | Felix | his opponent's clock will run out before her next move | 10 | 1 | 7 | inaccurate |
| C13 | Nell | the towpath lamp at bridge 3 will be lit when she passes | 2 | 1 | 1 | inaccurate |
| C14 | Arlo | the 8:20 tram will leave the depot on time | 9 | 2 | 4 | accurate |
| C15 | Priya | rain will start before the market closes at 14:00 | 7 | 2 | 3 | inaccurate |
| C16 | Otto | the fuel gauge will show the tank half full | 8 | 1 | 5 | accurate |

At θ = 5 and cut-off 4: long-running 5/9 = 56%, short-lived 3/7 = 43%.

## Worked example — cut-off 3 (θ = 5)

Long-running (run 3 or more): C1, C3, C4, C7, C9, C10, C11, C12, C14, C15, C16 → 11 cards, 5 accurate.
Short-lived (run 2 or fewer): C2, C5, C6, C8, C13 → 5 cards, 3 accurate.

| | Accurate | Inaccurate | Row rate |
|---|---|---|---|
| Long-running (3 or more) | 5 | 6 | 5/11 = 45% |
| Short-lived (2 or fewer) | 3 | 2 | 3/5 = 60% |

The direction has flipped. C10 and C15 (both inaccurate) moved into the long-running row. All four boxes are still used.

**Not right:** *Under θ = 6 the table is the same, because the runs are printed on the cards.* (The printed runs were found with θ = 5. A new θ means new runs. C1: E(t) 9, 7, 5 — at θ = 6, E(3) = 5 is below 6, so the run is 3, not 4.)

## Worked example — partly completed: cut-off 5 (θ = 5)

Long-running (run 5 or more): C3 (A), C9 (I), C11 (A), C12 (I), C16 (A) → 5 cards, 3 accurate.
Short-lived (run 4 or fewer): ______________________________________ → ___ cards, ___ accurate.

| | Accurate | Inaccurate | Row rate |
|---|---|---|---|
| Long-running (5 or more) | 3 | 2 | 3/5 = 60% |
| Short-lived (4 or fewer) | | | |

## On your own — θ = 6, cut-off 4

Recompute every run with θ = 6, then sort and compute the row rates.

| Card | E(t) while active at θ = 6 | Run at θ = 6 | Row (cut-off 4) | Accuracy |
|---|---|---|---|---|
| C1 | | | | I |
| C2 | | | | A |
| C3 | | | | A |
| C4 | | | | I |
| C5 | | | | A |
| C6 | | | | I |
| C7 | | | | A |
| C8 | | | | A |
| C9 | | | | I |
| C10 | | | | I |
| C11 | | | | A |
| C12 | | | | I |
| C13 | | | | I |
| C14 | | | | A |
| C15 | | | | I |
| C16 | | | | A |

| | Accurate | Inaccurate | Row rate |
|---|---|---|---|
| Long-running | | | |
| Short-lived | | | |

1. Convention-dependent: which Casebook results changed across the four settings?

________________________________________________

2. Not convention-dependent: which results did not change?

________________________________________________

## Exit ticket

1. Define *convention-dependent*.
2. Card C5 has E(1) = 4, fading rate 1. What is its run at θ = 3, and in which row at cut-off 4?
3. Finish the sentence using the sources: *The Core names a persistence threshold, but …*
