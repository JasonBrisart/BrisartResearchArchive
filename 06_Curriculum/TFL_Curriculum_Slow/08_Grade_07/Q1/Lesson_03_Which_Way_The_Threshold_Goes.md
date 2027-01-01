# Lesson 3 — Which Way The Threshold Goes
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **45 minutes**

| | |
|---|---|
| **Question** | If the threshold rises, do simulations last longer or shorter? |
| **By the end** | Students compute the persistence run of one record under several stated thresholds, state the direction rule (raising θ never lengthens a run; it shortens it or leaves it the same), explain the direction from the "at or above" rule, and correct a statement that gets the direction backwards. |
| **Source** | Core 2.5 Core Integration and Persistence Structure ("A persistence threshold determines whether a simulation remains active into the next cycle.") |
| **Before** | [Lesson 2 — A Threshold With No Number](Lesson_02_A_Threshold_With_No_Number.md) |
| **After** | [Lesson 4 — Fading Without Reinforcement](Lesson_04_Fading_Without_Reinforcement.md) |
| **Student material** | [Printout](Printouts/Lesson_03_Printout.md) · [Homework](Homework/Lesson_03_Homework.md) |
| **Materials** | Printout (pass-mark table; Nell's direction table; Felix's and Otto's records with blank direction tables; Jonah's note; conventions box); three coloured pencils per student (one per threshold); a metre stick or long strip of paper for a "bar" on the board |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Lesson 2 fixed θ at 5 and labelled it. The Core gives no value, so any result we get depends on the value we chose. Before using runs as evidence of anything, students need to know which way a change of θ moves them.

The direction follows from the rule itself. Under C2 ("The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ." — classroom convention, not a manuscript value), a simulation is carried forward only from a window whose E(t) clears the bar. Raise the bar and every window that failed before still fails, and some that passed now fail. So:

> **Direction rule.** With the same record, raising θ never makes a run longer: the run gets shorter or stays the same. Lowering θ never makes it shorter.

It can stay the same when no window's E(t) lies between the old and the new θ — the first failing window fails under both. That is why the rule says "never longer", not "always shorter".

Today's records fall by a fixed amount each window ("falls by 1 each window"). That idea gets its proper name, the fading rate, in Lesson 4; here it is just a property of the record.

**The misunderstanding this lesson prevents (M2).** "Higher threshold" sounds like "more", so students say a higher threshold gives more persistence. Use the pass-mark analogy: a higher pass mark means fewer people pass. A higher persistence threshold means fewer windows pass the carry-forward test.

## Opening Problem (6 minutes)

Board table (also on the printout):

| Test score | Pass mark 40 | Pass mark 60 | Pass mark 80 |
|---|---|---|---|
| 85 | | | |
| 72 | | | |
| 64 | | | |
| 51 | | | |
| 38 | | | |

Ask: "Tick each score that passes under each pass mark. As the pass mark goes up, does the number of passes go up or down? Could it ever go up?"

Expected: 4, 3, 1 passes. It can never go up: any score that fails at 40 also fails at 60. Some students will say "it could stay the same" — welcome it (e.g. pass marks 65 and 70 give the same 2 passes here). Bridge: "θ is a pass mark for E(t). Let's see what that does to a run."

## Mini-Lesson (10 minutes)

Script (teacher's words):

> Same record, three thresholds. For each threshold, go down the windows: active here? E(t) at or above θ? Then it is carried into the next window. Stop at the first window that fails: it is still active, but nothing is carried out of it. Count the active windows. Then compare the three runs.

### Worked example

Nell Ashby, lock-keeper at Fernmouth Lock. `Sim(t)`: "the barge Kittiwake will be first through the lock". E(1) = 9 and E(t) falls by 1 each window (no other change is recorded). Thresholds stated for this task: θ = 3, 5, 7 (each a classroom convention, not a manuscript value).

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| E(t) | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 |
| θ = 3: carried out? | yes | yes | yes | yes | yes | yes | yes | no |
| θ = 5: carried out? | yes | yes | yes | yes | yes | no | — | — |
| θ = 7: carried out? | yes | yes | yes | no | — | — | — | — |

- θ = 3: carried out of windows 1–7; window 8 (E = 2) active, not carried. **Run 8.**
- θ = 5: carried out of windows 1–5; window 6 (E = 4) active, not carried. **Run 6.**
- θ = 7: carried out of windows 1–3; window 4 (E = 6) active, not carried. **Run 4.**

Direction: θ 3 → 5 → 7 gives runs 8 → 6 → 4. Higher threshold, shorter run. Draw three bars on the board of lengths 8, 6, 4 to make it visible. (Dashes mean the simulation is no longer active, so no E(t) would be recorded.)

### Non-example

Jonah, a Grade 7 student, wrote in his notes:

> *To make Nell's simulation persist longer, raise the threshold to 7.*

Why it is wrong: at θ = 7 the run is 4, shorter than 6 at θ = 5. Raising θ makes the carry-forward test harder in every window. Jonah has read "higher" as "more". The repair: *To make the run longer in this record, lower θ (at θ = 3 the run is 8). Either way θ is a classroom convention, not a manuscript value.*

## Workshop (18 minutes)

### Guided practice

Felix Moreau at the chess club. `Sim(t)`: "my opponent will take my rook". E(1) = 8 and E(t) falls by 2 each window. Thresholds: θ = 2, 4, 6, 8 (classroom conventions, not manuscript values).

Support: the printout gives the E(t) row (8, 6, 4, 2, 0) and a blank yes/no grid for each threshold, plus the starter *At θ = __ the first window that fails is window __ (E = __), so the run is __.*

Do θ = 2 together: 8, 6, 4, 2 are at or above 2, so carried out of windows 1–4; window 5 (E = 0) active, not carried. Run 5. Pairs complete the rest.

| θ | First failing window (E) | Run |
|---|---|---|
| 2 | 5 (0) | 5 |
| 4 | 4 (2) | 4 |
| 6 | 3 (4) | 3 |
| 8 | 2 (6) | 2 |

Ask: "Here every step of 2 in θ cost exactly one window. Will that always happen?" Leave it open for the independent task.

### Independent application

Otto Lind on the Gull Island ferry. `Sim(t)`: "the passenger with the bicycle will get off first". E(1) = 9 and E(t) falls by 3 each window. Thresholds: θ = 2, 4, 6, 8 (classroom conventions, not manuscript values). Students compute all four runs, then answer: *Did raising θ ever leave the run the same? Explain why from the E(t) values.*

Expected answer:

| θ | E(t) while active | Run |
|---|---|---|
| 2 | 9, 6, 3, 0 | 4 |
| 4 | 9, 6, 3 | 3 |
| 6 | 9, 6, 3 | 3 |
| 8 | 9, 6 | 2 |

Raising θ from 4 to 6 leaves the run at 3: no E(t) value lies between 4 and 6 except 6 itself, which passes both (6 is at or above 6). The first failing window is window 3 (E = 3) in both cases. The direction rule holds: never longer, sometimes the same.

## Discussion (7 minutes)

1. "Which is Nell's *real* run: 8, 6 or 4?"
   *Expected reasoning:* None of them is the Core's answer. The Core names a threshold but gives no value (Core 2.5); each run is correct *under its stated θ*. What does not depend on the choice is the direction: a higher θ never gives a longer run.
   *Common wrong answer:* "6, because θ = 5 is the normal one."
   *Response:* "Normal for this class, yes — because we chose it. Say the run with its convention attached: *run 6 at θ = 5 (classroom convention)*."
2. "Does a higher threshold mean a simulation is more important, or more intense?"
   *Expected reasoning:* No. θ is a setting of the rule, the same for every simulation in a task; E(t) is the value that varies. Changing θ changes how much E(t) is needed to carry a simulation forward; it changes nothing about the simulation's content or its E(t).
   *Common wrong answer:* "Yes — a higher threshold means it takes something really important to get over it."
   *Response:* Ask what changed between Nell's three rows. The E(t) row is identical in all three. Only the bar moved.
3. "In Otto's record, θ = 4 and θ = 6 gave the same run. Does that break the direction rule?"
   *Expected reasoning:* No. The rule says *never longer*; it does not say *always shorter*. The run stays the same when the first failing window fails under both thresholds.
   *Common wrong answer:* "Yes — a higher threshold should always lose a window."
   *Response:* Bring back the pass marks: pass marks 65 and 70 gave the same number of passes because no score lay between them. Same here.

## Exit and Close (4 minutes)

**Exit ticket**
1. E(1) = 6, falling 1 each window. Find the run at θ = 2 and at θ = 5.
2. Complete: "Raising θ never makes the run ______; it makes it ______ or leaves it ______."
3. Correct: *A threshold of 8 keeps simulations going longer than a threshold of 4.*

**Answers**
1. Values 6, 5, 4, 3, 2, 1, … At θ = 2: carried out of windows 1–5 (6 to 2); window 6 (E = 1) active, not carried → run 6. At θ = 5: carried out of windows 1–2; window 3 (E = 4) active, not carried → run 3.
2. longer; shorter; the same.
3. A threshold of 8 gives a run no longer than (usually shorter than) a threshold of 4, because each window needs a higher E(t) to carry the simulation forward. Both are classroom conventions.

Close: "In every record today E(t) fell by a fixed amount. Next lesson gives that amount a name — the fading rate — and asks what happens when something pushes E(t) back up."

## Support and extension

- **Support.** Give each student a strip of the E(t) row and a sliding paper "bar" at the chosen θ. Students slide the bar up and shade every window above it; the run is the shaded windows plus one (the first window below the bar). Pair this with the starter in the guided practice.
- **Extension.** Find a record of five windows (any E(t) values you like, from 0 to 10) in which moving θ from 3 to 7 does not change the run at all. Then explain, in two sentences, what that record must look like and why. (Any record whose first failing value is below 3, with every earlier value at 7 or above — e.g. 9, 8, 2 — works.)

## Homework notes

New case: Iris Cole, allotment holder, expects "the wind will knock over the bean poles". E(1) = 10, falling 1 each window.

- **Task 1 (3 points).** θ = 3: values 10 down to 2; carried out of windows 1–8; window 9 (E = 2) active, not carried → **run 9**. θ = 6: carried out of windows 1–5; window 6 (E = 5) → **run 6**. θ = 9: carried out of windows 1–2; window 3 (E = 8) → **run 3**. 1 point each.
- **Task 2 (1 point).** Direction: as θ rises the run gets shorter (9 → 6 → 3); a higher θ makes every window's carry-forward test harder.
- **Task 3 (1 point).** The note should be: *to keep Iris's simulation active for more windows in this record, lower θ; θ is a classroom convention.* The point needs both the corrected direction and the label.
