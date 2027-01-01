# Lesson 3 Printout — Which Way The Threshold Goes
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

Tick each score that passes under each pass mark.

| Test score | Pass mark 40 | Pass mark 60 | Pass mark 80 |
|---|---|---|---|
| 85 | | | |
| 72 | | | |
| 64 | | | |
| 51 | | | |
| 38 | | | |
| **Number passing** | | | |

As the pass mark goes up, does the number passing go up or down? Could it ever go up? ______________________

## Key idea

θ is a pass mark for E(t). A simulation is carried into the next window when E(t) is at or above θ (classroom convention, not a manuscript value). The window that fails is still active; nothing is carried out of it.

> **Direction rule.** With the same record, raising θ never makes a run longer: the run gets shorter or stays the same. Lowering θ never makes it shorter.

Every θ on this page is a classroom convention, not a manuscript value. Core 2.5 names "A persistence threshold" but gives no value.

## Worked example — Nell

Nell Ashby, lock-keeper at Fernmouth Lock. `Sim(t)`: "the barge Kittiwake will be first through the lock". E(1) = 9; E(t) falls by 1 each window.

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| E(t) | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 |
| θ = 3: carried out? | yes | yes | yes | yes | yes | yes | yes | no |
| θ = 5: carried out? | yes | yes | yes | yes | yes | no | — | — |
| θ = 7: carried out? | yes | yes | yes | no | — | — | — | — |

Runs: **θ = 3 → 8 · θ = 5 → 6 · θ = 7 → 4.** Higher threshold, shorter run.

**Jonah's note:** *To make Nell's simulation persist longer, raise the threshold to 7.*
Wrong way round: at θ = 7 the run is 4, shorter than 6. To lengthen the run in this record, lower θ.

## Practice — Felix

Felix Moreau at the chess club. `Sim(t)`: "my opponent will take my rook". E(1) = 8; E(t) falls by 2 each window.

| Window | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| E(t) | 8 | 6 | 4 | 2 | 0 |
| θ = 2: carried out? | | | | | |
| θ = 4: carried out? | | | | | |
| θ = 6: carried out? | | | | | |
| θ = 8: carried out? | | | | | |

*At θ = __ the first window that fails is window __ (E = __), so the run is __.*

| θ | First failing window (E) | Run |
|---|---|---|
| 2 | | |
| 4 | | |
| 6 | | |
| 8 | | |

## On your own — Otto

Otto Lind on the Gull Island ferry. `Sim(t)`: "the passenger with the bicycle will get off first". E(1) = 9; E(t) falls by 3 each window (never below 0).

| θ | E(t) while active | Run |
|---|---|---|
| 2 | | |
| 4 | | |
| 6 | | |
| 8 | | |

Did raising θ ever leave the run the same? Explain why from the E(t) values.

______________________________________________________________________

______________________________________________________________________

## Exit ticket

1. E(1) = 6, falling 1 each window. Find the run at θ = 2 and at θ = 5.

   ______________________________________________________________________

2. Complete: "Raising θ never makes the run ______; it makes it ______ or leaves it ______."

3. Correct this: *A threshold of 8 keeps simulations going longer than a threshold of 4.*

   ______________________________________________________________________
