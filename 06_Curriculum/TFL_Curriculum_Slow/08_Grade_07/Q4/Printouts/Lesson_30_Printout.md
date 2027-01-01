# Lesson 30 Printout — The Whole Case
**Grade 7** · Persistence Is Not Accuracy · **Quarter 4** · **45 minutes**

Name: ______  Date: ______

## Page 1 — Opening problem (hand in your counter-result before you turn over)

Clara has a prediction for a deck of 12 cards from Fernmouth Lock that nobody has opened yet:

> *In the Lockside Deck, long-running cards will be accurate more often than short-lived ones.*

Write a counter-result: a result that, if the deck showed it, would count against Clara's prediction.

Our counter-result: ________________________________________________

Written at (time): ______  Signed: ______ and ______

---

## Page 2 — Key idea and conventions

The whole method, in order:
1. Counter-result first (done, sealed).
2. Check every card is prospective.
3. Compute every run (read the record notes first).
4. Four-box table at the cut-off; row rates.
5. Open the envelope: was the counter-result met?
6. Bounded conclusion: what the deck shows, and what it does not.

Conventions:
- The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ. (classroom convention, not a manuscript value)
- A simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it. The persistence run is the number of windows in which it is active. (classroom convention, not a manuscript value)
- With no reinforcement, E(t) in the next window = E(t) in this window − the fading rate (never below 0). In a reinforced window the record states E(t) and the fading rate is not applied in that window. (classroom convention, not a manuscript value)
- An entry is prospective only if its written-at time is earlier than its outcome-known time; an entry written at the same time or later is back-filled. Back-filled entries are listed separately and left out of every table and rate; they are never deleted. (classroom convention, not a manuscript value)
- Long-running: a run of 4 windows or more. Short-lived: a run of 3 windows or fewer. (classroom convention, not a manuscript value)
- Row rate = accurate in the row ÷ episodes in the row; give the fraction and the percent rounded to the nearest whole percent. (classroom convention, not a manuscript value)

## The Lockside Deck — 12 invented cards from Nell Ashby's week at Fernmouth Lock

| Card | Sim(t) | E(1) | Rate | Record notes | Written at | Outcome known at | Outcome | Accuracy |
|---|---|---|---|---|---|---|---|---|
| LS1 | the narrowboat Curlew will reach the top gate before 9:00 | 8 | 1 | — | Mon 8:20 | Mon 8:52 | arrived 8:52 | accurate |
| LS2 | the bottom paddle will stick on the first turn | 6 | 2 | — | Mon 7:40 | Mon 7:45 | stuck on the first turn | accurate |
| LS3 | the hire boat will bump the lock wall on the way in | 9 | 2 | window 3 reinforced to 9 | Tue 10:05 | Tue 10:12 | came in without touching | inaccurate |
| LS4 | the lock will fill to the top mark within 6 minutes | 7 | 1 | window 2: E(t) recorded as 1 | Tue 10:30 | Tue 10:35 | filled in 5 minutes | accurate |
| LS5 | the coal barge Teal will need both bottom gates opened | 5 | 2 | — | Wed 11:00 | Wed 11:15 | one gate was enough | inaccurate |
| LS6 | the cyclist on the towpath will stop to watch the lock | 4 | 1 | — | Wed 11:40 | Wed 11:42 | rode on | inaccurate |
| LS7 | the canal inspector will arrive before 11:00 | 10 | 2 | — | Thu 10:15 | Thu 11:20 | arrived 11:20 | inaccurate |
| LS8 | the upstream gauge will show the river rising by noon | 8 | 3 | — | Thu 9:30 | Thu 12:00 | rising at noon | accurate |
| LS9 | the Sandpiper will moor below the lock overnight | 9 | 1 | window 4: a different Sim(t), "the Sandpiper will go on to the next lock", is active | Fri 16:30 | Sat 7:00 | moored below the lock overnight | accurate |
| LS10 | the gate wheel will need oiling before the evening shift | 6 | 1 | — | Fri 13:00 | Fri 18:00 | turned freely; no oil needed | inaccurate |
| LS11 | the Merlin will be the last boat through before dusk | 7 | 1 | window 2 reinforced to 9 | Sat 17:10 | Sat 19:40 | last boat through at 19:40; dusk 20:05 | accurate |
| LS12 | the dredger will block the lock mouth at 14:00 | 9 | 1 | — | Sat 12:45 | Sat 14:00 | stayed at the wharf all day | inaccurate |

## Worked example — LS11

| Window | E(t) | How we got it | At or above 5? | Active in next window? |
|---|---|---|---|---|
| 1 | 7 | E(1) | yes | yes |
| 2 | 9 | reinforced: the record states 9, no fading | yes | yes |
| 3 | 8 | 9 − 1 | yes | yes |
| 4 | 7 | 8 − 1 | yes | yes |
| 5 | 6 | 7 − 1 | yes | yes |
| 6 | 5 | 6 − 1 | yes (at θ) | yes |
| 7 | 4 | 5 − 1 | no | no |

Run = 7 windows → long-running. Written 17:10, known 19:40 → prospective. Accurate.

**Not right:** *LS9: E(t) 9, 8, 7, 6, 5, 4 → run 6.* (The record notes say a different Sim(t) is active in window 4. LS9 is active in windows 1–3 only: run 3.)

## Worked example — partly completed: LS1–LS4 (together)

| Card | E(t) while active | Run | Long or short? | Prospective? |
|---|---|---|---|---|
| LS1 | 8, 7, 6, 5, 4 | 5 | long-running | yes (8:20 before 8:52) |
| LS2 | | | | |
| LS3 | 9, 7, 9, ___ | | | |
| LS4 | | | | |

## On your own — LS5 to LS12, then the table

| Card | E(t) while active | Run | Long or short? | Prospective? |
|---|---|---|---|---|
| LS5 | | | | |
| LS6 | | | | |
| LS7 | | | | |
| LS8 | | | | |
| LS9 | | | | |
| LS10 | | | | |
| LS11 | 7, 9, 8, 7, 6, 5, 4 | 7 | long-running | yes |
| LS12 | | | | |

| | Accurate | Inaccurate | Row rate |
|---|---|---|---|
| Long-running | | | |
| Short-lived | | | |

Now open your envelope.

*In the Lockside Deck (12 invented cards; θ = 5 and cut-off 4, classroom conventions), long-running cards were accurate ___ of ___ times (___%) and short-lived cards ___ of ___ (___%). Our counter-result was ___; it was / was not met. So Clara's prediction ___. This does not show ___. One card that would change the result: ___.*

## Exit ticket

1. A card: E(1) = 8, fading rate 2, window 3 reinforced to 7, θ = 5. Give E(t) in each active window and the run.
2. Was your sealed counter-result for Clara's prediction met? Give the two row rates.
3. Give one thing the Lockside Deck does not show.
