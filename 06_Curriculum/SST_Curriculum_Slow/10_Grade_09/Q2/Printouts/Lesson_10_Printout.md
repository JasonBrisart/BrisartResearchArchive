# Lesson 10 Printout — Computing Prediction Error
**Grade 9** · The SST Proposal · **Quarter 2** · **50 minutes**

Name: ______  Date: ______

## Opening problem

> Before show 1, Pell expected the callers at +2. The archivist coded them at 0.
> Before show 4, Pell expected +1. The archivist coded them at +2.

In which show was Pell further off? In which direction was he off each time?

______________________________________________

## Key idea

**Feedback scale card** (classroom convention, not a manuscript value)

| −3 | −2 | −1 | 0 | +1 | +2 | +3 |
|---|---|---|---|---|---|---|
| strongly disapproving | | | neutral | | | strongly approving |

- **ε_t (prediction error)** — ε_t = F_t − F̂_t: observed feedback minus predicted feedback at step t; on our scale it is positive when the feedback was more approving than predicted.
- **feedback scale** — The classroom convention for coding feedback as a whole number from −3 (strongly disapproving) to +3 (strongly approving).

SST Appendix B.1 fixes the order: **came in − expected**. The scale and its direction are ours. The sign of ε says which way the feedback lay from the prediction **under our coding**. It does not say "good" or "bad", and it says nothing about anyone's feelings.

## Worked example

Radio Kestrel (invented), Pell's Saturday request show. F̂ = Pell's stated expectation; F = the station archivist's code.

| t (show) | F̂_t | F_t | ε_t = F_t − F̂_t | In words |
|---|---|---|---|---|
| 1 | 2 | 0 | 0 − 2 = −2 | 2 points less approving than predicted |
| 2 | 2 | 1 | 1 − 2 = −1 | 1 point less approving |
| 3 | 1 | 1 | 1 − 1 = 0 | matched |
| 4 | 1 | 2 | 2 − 1 = 1 | 1 point more approving |
| 5 | 0 | 0 | 0 − 0 = 0 | matched |
| 6 | 1 | −1 | −1 − 1 = −2 | 2 points less approving |

Each code is the archivist's judgement of the callers' response across the whole show, not of one moment in it.

**Not a fact about the shows:** the same six shows recoded with +3 = strongly disapproving.

| t (show) | F̂_t (reversed) | F_t (reversed) | ε_t |
|---|---|---|---|
| 1 | −2 | 0 | 2 |
| 2 | −2 | −1 | 1 |
| 3 | −1 | −1 | 0 |
| 4 | −1 | −2 | −1 |
| 5 | 0 | 0 | 0 |
| 6 | −1 | 1 | 2 |

Every nonzero sign flipped. Nothing about the shows changed.

## Practice

Harrow Point Rowing Club (invented), Ilse's May outings 1–4. F̂ = Ilse's stated expectation; F = the club coach's code. Write F_t first, then subtract F̂_t.

| t (outing) | F̂_t | F_t | ε_t = F_t − F̂_t | In words |
|---|---|---|---|---|
| 1 | 1 | 1 | | |
| 2 | 0 | −1 | | |
| 3 | 2 | 0 | | |
| 4 | 1 | 3 | | |

Frame: "At outing ___ the crew's coded response was ___ point(s) [more / less] approving than Ilse predicted."

## On your own

Saltgate Lighthouse Museum (invented), Nadia's June tours 1–5. F̂ = Nadia's stated expectation; F = the volunteer coordinator's code.

| t (tour) | F̂_t | F_t | ε_t |
|---|---|---|---|
| 1 | −1 | 1 | |
| 2 | 0 | 0 | |
| 3 | 1 | 0 | |
| 4 | 1 | 2 | |
| 5 | 2 | 2 | |

(b) At which tour was the visitors' response furthest from Nadia's prediction, and in which direction?

______________________________________________

(c) A volunteer writes: "Tour 1 had ε = 2, so tour 1 was Nadia's best tour." What does ε = 2 tell us, and what does it not tell us?

______________________________________________

## Exit ticket

1. F̂_t = −1, F_t = 2. ε_t = ______
2. F̂_t = 3, F_t = 1. ε_t = ______ It means: ______________________
3. True or false: if the scale were reversed, the error in item 2 would become +2. ______
