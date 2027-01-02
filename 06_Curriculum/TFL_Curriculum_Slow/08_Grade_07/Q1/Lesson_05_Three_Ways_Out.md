# Lesson 5 — Three Ways Out
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **45 minutes**

| | |
|---|---|
| **Question** | When a simulation stops being active, how did it end? |
| **By the end** | Students label the end of a run *decayed*, *replaced* or *released* with one ordered rule, point to the record detail that decides the label, compute the run, and say that the three labels are a classroom reading of Core 2.3's words, not a test the Core supplies. |
| **Source** | Core 2.3 Affective Salience as Gain Control ("Its role is restricted to determining whether simulated content remains active across temporal windows or is released, replaced, or allowed to decay."); Core 2.5 Core Integration and Persistence Structure |
| **Before** | [Lesson 4 — Fading Without Reinforcement](Lesson_04_Fading_Without_Reinforcement.md) |
| **After** | [Lesson 6 — A Fair Comparison](Lesson_06_A_Fair_Comparison.md) |
| **Student material** | [Printout](Printouts/Lesson_05_Printout.md) · [Homework](Homework/Lesson_05_Homework.md) |
| **Materials** | Printout (Core 2.3 sentence; conventions box C2–C5; the ending decision steps; Priya's three records; Nell's three records; Otto's four records; a labelling table); three label cards per pair (DECAYED · REPLACED · RELEASED) |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Core 2.3 ends with three words for how active content stops: E(t)'s role "is restricted to determining whether simulated content remains active across temporal windows or is released, replaced, or allowed to decay." The Core does not say how to tell these apart in a record. The class needs one rule, used identically in every lesson, key and rubric this year.

**Definitions taught today** (from C5):
- **decayed**: ended because E(t), falling by the fading rate, dropped below the threshold.
- **replaced**: ended because a different Sim(t) was active in the next window.
- **released**: ended because E(t) dropped below the threshold in one recorded fall larger than the fading rate.

**Convention introduced today.**
- **C5 Endings.** "Decayed: E(t), falling by the fading rate, dropped below θ. Released: E(t) dropped below θ in one recorded fall larger than the fading rate. Replaced: a different Sim(t) was active in the next window. These labels are our reading of Core 2.3's words 'released, replaced, or allowed to decay'; the Core does not say how to tell them apart." (classroom convention, not a manuscript value)

**The ending decision steps** (the one rule; printed on the printout and applied in every key):
1. Find the **last active window**. Look at its E(t).
2. If that E(t) is **at or above θ**, the simulation was not stopped by E(t). If a different `Sim(t)` is active in the next window → **replaced**. (If the record simply stops, the run has not ended in this record: "at least *n* windows".)
3. If that E(t) is **below θ**, look at how it got there:
   - it fell by exactly the fading rate (C4 applied) → **decayed**;
   - the record states a value whose fall is larger than the fading rate → **released**.
4. Two edge cases, decided once here: a simulation that forms with E(1) already below θ (no fall at all) is labelled **decayed** — nothing recorded removed it and nothing replaced it; a recorded value whose fall is not larger than the fading rate is labelled **decayed**.

Under C4 a value the record states is always used instead of the fading rate, so a recorded fall is handled like any stated value; when that fall is larger than the fading rate and takes E(t) below θ, the ending is *released*.

**Teacher note.** These labels describe the record, nothing more. "Released" does not mean anything was resolved or settled; "replaced" does not mean the first simulation was wrong. The record says a different `Sim(t)` became active; it does not say why. (Grade 8 studies what happens when incoming input goes against an active simulation; this year we only label endings.)

**The misunderstanding this lesson prevents.** Reading "dropped below θ" as enough for *released*. Every decayed run also drops below θ; what marks *released* is a recorded fall larger than the fading rate.

## Opening Problem (6 minutes)

Board, three mini-records (θ = 5, fading rate 2; classroom conventions, not manuscript values) with no labels:

- A: E(t) 6, 4. Record ends there.
- B: E(t) 9, then window 2 states E = 0.
- C: E(t) 8, 6; in window 3 a different `Sim(t)` is active.

Ask: "All three simulations stop being active. Do they stop in the same way? Sort them into groups and name the difference."

Likely answers: students usually see C as different ("a new thought took over") and may lump A and B ("both went low"). Ask: how did E(t) get low in A, and in B? In A it fell by the fading rate; in B it fell by 9 in one recorded step. Hold the names until the mini-lesson.

## Mini-Lesson (10 minutes)

Script (teacher's words):

> Core 2.3 gives three words: released, replaced, or allowed to decay. It does not tell us how to see the difference in a record. So we make one rule and use it every time. Start at the last active window. Is E(t) there still at or above θ? Then E(t) did not stop it — if a different Sim(t) is active next, it was replaced. Is E(t) below θ? Then ask how it got there. A normal fading step: decayed. A recorded drop bigger than the fading rate: released. That's our reading. The Core gives the words, not the test.

### Worked example

Priya Desai at the Saturday market. θ = 5, fading rate 2 (classroom conventions, not manuscript values).

| Simulation | E(t) while active | Last active window: E(t) vs θ | How E(t) got there / what came next | Run | Ending |
|---|---|---|---|---|---|
| "the 9:00 van will bring two crates" | 7, 5, 3 | window 3: 3, below | 5 − 2 = 3, a fading step | 3 | decayed |
| "the van will park at the side door" | 8, then window 2 states 1 | window 2: 1, below | recorded fall 8 → 1 = 7, larger than 2 | 2 | released |
| "the first customer will ask for brie" | 9, 7; in window 3 "the first customer will ask for cheddar" is active | window 2: 7, at or above | a different `Sim(t)` active in window 3 | 2 | replaced |

### Non-example

A worksheet labels Priya's "two crates" ending *released, because E(t) dropped below θ*.

Why it is wrong: the fall from 5 to 3 is exactly the fading rate (2). Every decayed run drops below θ; the drop alone does not make it released. Released needs a recorded fall larger than the fading rate. Correct label: decayed.

## Workshop (18 minutes)

### Guided practice

Nell Ashby at Fernmouth Lock. θ = 5, fading rate 1 (classroom conventions, not manuscript values). Support: the decision steps printed beside a table with the columns *Last active window · its E(t) · at or above θ? · how it got there / what came next · run · ending*.

| Simulation | Record |
|---|---|
| (a) "the cruiser Avocet will ask to go through first" | E(1) = 9, no other values recorded |
| (b) "the upstream paddle will stick halfway" | E(t) 9, 8; in window 3 "the paddle will open fully" is active |
| (c) "the lock will need topping up from the weir" | E(t) 7, 6; window 3 states E = 1 |

Do (a) together: 9, 8, 7, 6, 5, 4 → last active window 6, E = 4 below θ, got there by a fading step of 1 → **run 6, decayed**. Pairs do (b) and (c).

Answers: (b) last active window 2, E = 8, at or above θ; different `Sim(t)` in window 3 → **run 2, replaced**. (c) E(2) = 6 carries it into window 3; window 3 states 1, below θ; fall 6 → 1 = 5, larger than 1 → **run 3, released**.

### Independent application

Otto Lind on the Gull Island ferry. θ = 5, fading rate 4 (classroom conventions, not manuscript values). For each: the run, the ending, and the record detail that decides it.

| Simulation | Record |
|---|---|
| (a) "the gangway will be raised before the horn" | E(1) = 9, no other values recorded |
| (b) "the wind will push the bow off the berth" | E(t) 10, 6; in window 3 "the bow will hold against the berth" is active |
| (c) "the deck hose will burst" | E(1) = 7; window 2 states E = 0 |
| (d) "a gull will land on the ticket booth" | E(1) = 3 |

Expected answers:
- (a) 9, 5, 1 → window 3 (E = 1) below θ after a fading step of 4 → **run 3, decayed**.
- (b) window 2, E = 6, at or above θ; a different `Sim(t)` in window 3 → **run 2, replaced**.
- (c) E(1) = 7 carries it into window 2; window 2 states 0, below θ; fall 7, larger than 4 → **run 2, released**.
- (d) E(1) = 3 below θ; forms, not carried; no fall → **run 1, decayed** (edge rule in step 4).

Accept for (d) a student who writes "decayed by our edge rule — none of the three words fits well" — that is an accurate comment on the convention. Do not accept *released* (no recorded fall) or *replaced* (nothing else is active).

## Discussion (7 minutes)

1. "Otto's hose simulation was *released*. Does that mean the hose was checked and found fine?"
   *Expected reasoning:* No. *Released* labels how the record shows the run ending: a recorded fall in E(t) larger than the fading rate. The record says nothing about the hose. Whether the hose burst is a different question from how the simulation stopped being active.
   *Common wrong answer:* "Yes, released means he found out it was OK and let it go."
   *Response:* Ask which column of the record holds information about the hose. None does. Write: *ending label = about the run; outcome = about the world.*
2. "Nell's paddle simulation was *replaced* by 'the paddle will open fully'. So the first one was wrong, wasn't it?"
   *Expected reasoning:* The record does not say. It shows only that a different `Sim(t)` was active in window 3. It does not say what happened to the paddle, or why the new simulation formed.
   *Common wrong answer:* "Yes — you only replace a prediction when it's wrong."
   *Response:* Point out that we have no outcome for the paddle in this record. "Replaced" is about which simulation is active, not about which one turned out right. (Grade 8 studies what happens when input goes against an active simulation.)
3. "Does the Core tell us that a fall of 5 in one window is a release?"
   *Expected reasoning:* No. Core 2.3 gives three words, "released, replaced, or allowed to decay", and no way to tell them apart. Our decision steps are a classroom reading; another class could draw the line differently.
   *Common wrong answer:* "Yes, Core 2.3 defines released."
   *Response:* Read Core 2.3 aloud. Ask the class to find a definition, a number or a test in it. There is none; the three words appear once, in a list.

## Exit and Close (4 minutes)

**Exit ticket** (θ = 5, fading rate 3)
1. E(t) 8, 5, 2. Run and ending?
2. E(t) 9; window 2 states E = 1. Run and ending?
3. E(t) 7; in window 2 a different `Sim(t)` is active. Run and ending?

**Answers**
1. Window 3, E = 2, below θ after a fading step of 3 → run 3, decayed.
2. Fall 9 → 1 = 8, larger than 3 → run 2, released.
3. E(1) = 7 is at or above θ, a different `Sim(t)` is active in window 2 → run 1, replaced.

Close: "We can now compute a run and say how it ended. Next lesson: when two runs differ, can we say what made the difference?"

## Support and extension

- **Support.** Give a flow card with two boxes for step 1: *Last active E(t) at or above θ?* YES → "Different Sim(t) next? → replaced". NO → "Fall = fading rate → decayed; recorded fall bigger → released". Students trace each record with a finger before writing the label.
- **Extension.** Our rule makes *released* depend on the fading rate. Take Otto's hose record (7, then 0) and find the largest fading rate for which the ending would still be *released* (a fall of 7 must be larger than the rate: rates up to 6). Then write two sentences on why an ending label that changes with a convention needs its convention stated beside it.

## Homework notes

New case: Lulu Okafor, beekeeper. θ = 5, fading rate 2.

- **Task 1 (3 points).** (a) "the queen will be on the middle frame": 6, 4 → **run 2, decayed** (fall 2 = rate, window 2 below θ). (b) "the smoker will go out before the lid is off": 10, 8, window 3 states 2 → **run 3, released** (fall 6, larger than 2). (c) "the bees will cluster on the left of the hive": E(1) = 6 at or above θ; "the bees will cluster on the right of the hive" active in window 2 → **run 1, replaced**. 1 point each for run and label together with the deciding detail; a correct label with no detail earns 0 for that record.
- **Task 2 (2 points).** (c) is not decayed because E(1) = 6 is at or above θ, so E(t) did not stop it; a different `Sim(t)` was active in the next window (1 point). The Core gives the three words in Core 2.3 but no test for telling them apart; our steps are a classroom reading (1 point).
