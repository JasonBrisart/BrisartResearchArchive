# Lesson 5 Printout — Three Ways Out
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

θ = 5, fading rate 2 (classroom conventions, not manuscript values). All three simulations stop being active.

- **A:** E(t) 6, 4.
- **B:** E(t) 9, then window 2 states E = 0.
- **C:** E(t) 8, 6; in window 3 a different `Sim(t)` is active.

Sort them into groups. What is the difference?

______________________________________________________________________

## Key idea

Core 2.3: E(t)'s role "is restricted to determining whether simulated content remains active across temporal windows or is released, replaced, or allowed to decay." The Core gives the words, **not** a test for telling them apart.

| Ending | Definition |
|---|---|
| **decayed** | ended because E(t), falling by the fading rate, dropped below the threshold |
| **replaced** | ended because a different Sim(t) was active in the next window |
| **released** | ended because E(t) dropped below the threshold in one recorded fall larger than the fading rate |

C5: These labels are our reading of Core 2.3's words 'released, replaced, or allowed to decay'; the Core does not say how to tell them apart. (classroom convention, not a manuscript value)

**Ending decision steps**
1. Find the **last active window** and its E(t).
2. **At or above θ?** E(t) did not stop it. Different `Sim(t)` active next → **replaced**. (Record just stops → "at least *n* windows".)
3. **Below θ?** Fell by exactly the fading rate → **decayed**. Recorded fall **larger** than the fading rate → **released**.
4. Edge cases: formed with E(1) below θ → **decayed**. Recorded fall not larger than the fading rate → **decayed**.

An ending label is about the **run**. It says nothing about whether the simulation came true.

## Worked example — Priya

θ = 5, fading rate 2.

| Simulation | E(t) while active | Last active window: E(t) vs θ | How it got there / what came next | Run | Ending |
|---|---|---|---|---|---|
| "the 9:00 van will bring two crates" | 7, 5, 3 | window 3: 3, below | 5 − 2 = 3, a fading step | 3 | decayed |
| "the van will park at the side door" | 8, then window 2 states 1 | window 2: 1, below | recorded fall 7, larger than 2 | 2 | released |
| "the first customer will ask for brie" | 9, 7; window 3: "the first customer will ask for cheddar" | window 2: 7, at or above | different `Sim(t)` in window 3 | 2 | replaced |

Not this: *"Two crates: released, because E(t) dropped below θ."* The fall 5 → 3 equals the fading rate, so it is **decayed**.

## Worked example — partly completed: Nell's (a), done together

θ = 5, fading rate 1.

| Simulation | Record |
|---|---|
| (a) "the cruiser Avocet will ask to go through first" | E(1) = 9, no other values recorded |
| (b) "the upstream paddle will stick halfway" | E(t) 9, 8; in window 3 "the paddle will open fully" is active |
| (c) "the lock will need topping up from the weir" | E(t) 7, 6; window 3 states E = 1 |

| | Last active window | Its E(t) | At or above θ? | How it got there / what came next | Run | Ending |
|---|---|---|---|---|---|---|
| (a) | window 6 (9, 8, 7, 6, 5, 4) | 4 | no | 5 − 1 = 4: a step of ______ | ______ | ______ |

## Practice — Nell's (b) and (c)

| | Last active window | Its E(t) | At or above θ? | How it got there / what came next | Run | Ending |
|---|---|---|---|---|---|---|
| (b) | | | | | | |
| (c) | | | | | | |

## On your own — Otto

θ = 5, fading rate 4.

| Simulation | Record |
|---|---|
| (a) "the gangway will be raised before the horn" | E(1) = 9, no other values recorded |
| (b) "the wind will push the bow off the berth" | E(t) 10, 6; in window 3 "the bow will hold against the berth" is active |
| (c) "the deck hose will burst" | E(1) = 7; window 2 states E = 0 |
| (d) "a gull will land on the ticket booth" | E(1) = 3 |

| | E(t) while active | Run | Ending | Deciding detail |
|---|---|---|---|---|
| (a) | | | | |
| (b) | | | | |
| (c) | | | | |
| (d) | | | | |

## Exit ticket

θ = 5, fading rate 3.

1. E(t) 8, 5, 2. Run ______ Ending ______________
2. E(t) 9; window 2 states E = 1. Run ______ Ending ______________
3. E(t) 7; in window 2 a different `Sim(t)` is active. Run ______ Ending ______________
