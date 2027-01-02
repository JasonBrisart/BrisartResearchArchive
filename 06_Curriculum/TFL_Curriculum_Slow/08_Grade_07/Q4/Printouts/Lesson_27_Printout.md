# Lesson 27 Printout — Same Deck, Different Convention
**Grade 7** · Persistence Is Not Accuracy · **Quarter 4** · **45 minutes**

Name: ______  Date: ______

## Opening problem

| Card | Run (θ = 5) | Accuracy |
|---|---|---|
| ED6 | 3 | inaccurate |
| ED10 | 4 | inaccurate |
| ED11 | 5 | accurate |

Which row is each card in?

| Card | Cut-off 3 | Cut-off 4 | Cut-off 5 |
|---|---|---|---|
| ED6 | | | |
| ED10 | | | |
| ED11 | | | |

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

## The Estuary Deck (14 invented cards from one Saturday; all written before the outcome; no card is reinforced or replaced)

| Card | Character | Sim(t) | E(1) | Fading rate | Run at θ = 5 | Accuracy |
|---|---|---|---|---|---|---|
| ED1 | Marisol | the 12:00 rain reading will be above 3 mm | 4 | 1 | 1 | accurate |
| ED2 | Felix | his opponent will open with the queen's pawn | 3 | 2 | 1 | inaccurate |
| ED3 | Priya | the flower stall next to hers will open late | 6 | 2 | 2 | accurate |
| ED4 | Arlo | the depot clock will be running fast | 5 | 1 | 2 | accurate |
| ED5 | Otto | the ferry will need a second rope at the island pontoon | 6 | 1 | 3 | inaccurate |
| ED6 | Nell | the narrowboat will ask to go through before the dredger | 9 | 3 | 3 | inaccurate |
| ED7 | Marisol | the thermometer will read above 18 °C at 15:00 | 7 | 2 | 3 | inaccurate |
| ED8 | Felix | the club's new clock will stop during his game | 10 | 2 | 4 | accurate |
| ED9 | Priya | the last wheel of brie will sell before 13:00 | 7 | 1 | 4 | accurate |
| ED10 | Otto | the island bus will be waiting at the pier | 9 | 2 | 4 | inaccurate |
| ED11 | Arlo | the 18:40 from the depot will run with two cars | 8 | 1 | 5 | accurate |
| ED12 | Nell | the top paddle will need greasing | 8 | 1 | 5 | inaccurate |
| ED13 | Marisol | the evening fog will reach the station before 19:00 | 9 | 1 | 6 | accurate |
| ED14 | Otto | the last crossing will carry more than forty passengers | 10 | 1 | 7 | accurate |

At θ = 5 and cut-off 4: long-running 5/7 = 71%, short-lived 3/7 = 43%.

## Worked example — cut-off 3 (θ = 5)

Long-running (run 3 or more): ED5, ED6, ED7, ED8, ED9, ED10, ED11, ED12, ED13, ED14 → 10 cards, 5 accurate.
Short-lived (run 2 or fewer): ED1, ED2, ED3, ED4 → 4 cards, 3 accurate.

| | Accurate | Inaccurate | Row rate |
|---|---|---|---|
| Long-running (3 or more) | 5 | 5 | 5/10 = 50% |
| Short-lived (2 or fewer) | 3 | 1 | 3/4 = 75% |

The direction has flipped. ED5, ED6 and ED7 (all inaccurate) moved into the long-running row. All four boxes are still used.

**Not right:** *Under θ = 6 the table is the same, because the runs are printed on the cards.* (The printed runs were found with θ = 5. A new θ means new runs. ED9: E(t) 7, 6, 5 — at θ = 6, E(3) = 5 is below 6, so the run is 3, not 4.)

## Worked example — partly completed: cut-off 5 (θ = 5)

Long-running (run 5 or more): ED11 (A), ED12 (I), ED13 (A), ED14 (A) → 4 cards, 3 accurate.
Short-lived (run 4 or fewer): ______________________________________ → ___ cards, ___ accurate.

| | Accurate | Inaccurate | Row rate |
|---|---|---|---|
| Long-running (5 or more) | 3 | 1 | 3/4 = 75% |
| Short-lived (4 or fewer) | | | |

## On your own — θ = 6, cut-off 4

Recompute every run with θ = 6, then sort and compute the row rates.

| Card | E(t) while active at θ = 6 | Run at θ = 6 | Row (cut-off 4) | Accuracy |
|---|---|---|---|---|
| ED1 | | | | A |
| ED2 | | | | I |
| ED3 | | | | A |
| ED4 | | | | A |
| ED5 | | | | I |
| ED6 | | | | I |
| ED7 | | | | I |
| ED8 | | | | A |
| ED9 | | | | A |
| ED10 | | | | I |
| ED11 | | | | A |
| ED12 | | | | I |
| ED13 | | | | A |
| ED14 | | | | A |

| | Accurate | Inaccurate | Row rate |
|---|---|---|---|
| Long-running | | | |
| Short-lived | | | |

1. Convention-dependent: which Estuary results changed across the four settings?

________________________________________________

2. Not convention-dependent: which results did not change?

________________________________________________

## Exit ticket

1. Define *convention-dependent*.
2. Card ED1 has E(1) = 4, fading rate 1. What is its run at θ = 3, and in which row at cut-off 4?
3. Finish the sentence using the sources: *The Core names a persistence threshold, but …*
