# Lesson 4 — Fading Without Reinforcement
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **45 minutes**

| | |
|---|---|
| **Question** | How quickly does unsupported persistence end, and what changes it? |
| **By the end** | Students apply a stated fading rate to E(1) to build the E(t) column, find the persistence run under different fading rates, handle a reinforced window correctly (use the stated value; do not fade it), state which way a larger fading rate moves a run, and label the fading rule as a classroom convention for Core 2.5's "conditions of fading". |
| **Source** | Core 2.5 Core Integration and Persistence Structure ("Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced"); Core 3.3 Conditions of Discernibility (first sentence: "the pace at which unsupported continuity diminishes across windows") |
| **Before** | [Lesson 3 — Which Way The Threshold Goes](Lesson_03_Which_Way_The_Threshold_Goes.md) |
| **After** | [Lesson 5 — Three Ways Out](Lesson_05_Three_Ways_Out.md) |
| **Student material** | [Printout](Printouts/Lesson_04_Printout.md) · [Homework](Homework/Lesson_04_Homework.md) |
| **Materials** | Printout (Core 2.5 and 3.3 phrases; conventions box C2–C4; Marisol's three-rate table; Marisol's reinforced record, partly completed; Otto's ramp-chain record); a set of 10 counters per pair (to take away the fading rate each window); a red pen for reinforced windows |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Lesson 3's records said "E(t) falls by 1 each window" without explaining it. Core 2.5 names this part of the parameter structure: "Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced". Core 3.3 names the same dimension as "the pace at which unsupported continuity diminishes across windows". Neither section gives a rate, a unit, or a formula. Our rule is a classroom convention that makes "how quickly" countable (source tension 2 again: the Core names the condition, we supply the number).

**Definitions taught today.**
- **fading rate**: the amount E(t) falls in each window when the simulation is not reinforced (a classroom convention for Core 2.5's "conditions of fading").
- **reinforced window**: a window in which the record gives E(t) a stated new value instead of applying the fading rate.

**Convention introduced today.**
- **C4 Fading.** "With no reinforcement, E(t) in the next window = E(t) in this window − the fading rate (never below 0). In a reinforced window the record states E(t) and the fading rate is not applied in that window." (classroom convention, not a manuscript value)

Two consequences students should state:
1. **Direction.** With the same E(1) and θ, a larger fading rate never gives a longer run (shorter or the same), because E(t) reaches the bar sooner or at the same window.
2. **E(1) is never faded.** Fading starts from window 2. If E(1) is at or above θ, the simulation is carried into window 2 whatever the fading rate, so the run is at least 2.

A reinforced window says only that the record gives a new E(t) there. It does not say why, and it does not mean the simulation was confirmed or correct — the record is about intensity, not about what happened.

**The misunderstanding this lesson prevents.** Applying fading where it does not belong: fading window 1 before counting, or fading straight through a reinforced window as if the stated value were not there. Both shorten runs wrongly. (Lesson 8's audit returns to the second one.)

## Opening Problem (6 minutes)

Board:

> *Marisol Reyes volunteers at Beacon Hill weather station. Looking west at 12:40 she expects "the cloud bank will reach the station before 15:00". Window 1: E(1) = 9. The record gives nothing else about E(t).* θ = 5 (classroom convention, not a manuscript value).

Ask: "How long is the run?"

Likely answers:
- "Forever — E stays 9." Ask: does the Core say E(t) stays the same if nothing supports it? (No: Core 2.5 says affective support diminishes "when the loop is not reinforced".)
- "We can't tell." Correct. "We need a rule for *how fast* it diminishes. The Core names that, but does not give a number."
- A student gives a number (e.g. "4 windows"). Ask which rule they used — they have invented a fading rate without saying so. That is what we will now do *out loud*.

## Mini-Lesson (10 minutes)

Script (teacher's words):

> Core 2.5 says support diminishes when the loop is not reinforced. Our convention: each window, take away the fading rate. Never go below 0. Start taking away from window 2 — window 1's value is the one the record gives. And if the record states a value for a window, that window is reinforced: write the stated value and do not take anything away in that window. Then run the threshold rule from Lesson 2 exactly as before.

Act it out with counters for rate 2: start with 9 counters; each window remove 2; when fewer than 5 remain the simulation is active in that window but nothing is carried on.

### Worked example

Marisol, "the cloud bank will reach the station before 15:00". E(1) = 9, θ = 5 (classroom conventions, not manuscript values). Three fading rates:

| Fading rate | E(t) while active | Carried out of windows | First window below θ | Run |
|---|---|---|---|---|
| 1 | 9, 8, 7, 6, 5, 4 | 1–5 | 6 (E = 4) | 6 |
| 2 | 9, 7, 5, 3 | 1–3 | 4 (E = 3) | 4 |
| 3 | 9, 6, 3 | 1–2 | 3 (E = 3) | 3 |

Direction: rate 1 → 2 → 3 gives runs 6 → 4 → 3. Faster fading, shorter (or equal) run.

### Non-example

A student writes, for rate 2: *E(t) = 7, 5, 3, so the run is 2.*

Why it is wrong: they faded window 1. C4 applies the fading rate to get the *next* window's value; E(1) = 9 is the value the record gives for window 1. The correct column is 9, 7, 5, 3 and the run is 4. Their run is also counted as carries (2) rather than active windows — two slips stacked.

## Workshop (18 minutes)

### Guided practice (partly completed)

Marisol, same simulation, rate 2, θ = 5 — but now the record states E(3) = 8 (a reinforced window: the record gives a new value there). Support: the column is started and the reinforced window is outlined in red on the printout.

| Window | Rule used | E(t) | Carried out? |
|---|---|---|---|
| 1 | given | 9 | yes |
| 2 | 9 − 2 | 7 | yes |
| 3 | **reinforced: stated** | 8 | ___ |
| 4 | ___ | ___ | ___ |
| 5 | ___ | ___ | ___ |

Do window 3 aloud: "The record states 8. We write 8 and do not subtract." Pairs finish.

Answers: window 3: 8, yes. Window 4: 8 − 2 = 6, yes. Window 5: 6 − 2 = 4, no (active, not carried). **Run = 5** (compared with 4 without reinforcement).

### Independent application

Otto Lind on the Gull Island ferry. `Sim(t)`: "the ramp chain will jam on the first pull". E(1) = 8, θ = 5 (classroom conventions, not manuscript values).

(a) Fading rate 3. Find the run.
(b) Fading rate 3, and the record states E(2) = 9. Find the run.
(c) Fading rate 7. Find the run.
(d) Is there any fading rate that makes this run 1 window? Explain.

Expected answers:
- (a) 8, 5, 2 → carried out of windows 1–2; window 3 (E = 2) active, not carried → **run 3**.
- (b) 8, 9 (reinforced), 6, 3 → carried out of windows 1–3; window 4 (E = 3) → **run 4**.
- (c) 8, 1 → carried out of window 1; window 2 (E = 1) → **run 2**.
- (d) **No.** E(1) = 8 is at or above θ = 5, so the simulation is carried into window 2 whatever the rate; fading only starts with window 2. The shortest possible run here is 2.

## Discussion (7 minutes)

1. "Where in the Core is 'take away 2 each window'?"
   *Expected reasoning:* Nowhere. Core 2.5 names "Conditions of fading" and Core 3.3 names "the pace at which unsupported continuity diminishes across windows"; neither gives a rate or says fading is a fixed subtraction. Our rule is one classroom convention among many possible ones.
   *Common wrong answer:* "Core 2.5 says it diminishes, so subtracting is what the Core says."
   *Response:* Agree that the Core says it diminishes. Then ask: by how much, and in what pattern — the same amount each time, or half each time? The Core does not say. The direction (it goes down without reinforcement) is the Core's; the arithmetic is ours.
2. "In the reinforced window E(t) went up to 8. Does that mean the cloud bank was arriving — that Marisol's simulation was being confirmed?"
   *Expected reasoning:* No. A reinforced window means only that the record states a new E(t) value there. The record does not say why intensity rose, and intensity is not evidence about the cloud bank. Whether the cloud bank arrived before 15:00 is a separate question that this record does not answer.
   *Common wrong answer:* "Yes — something must have shown her she was right, that's why it went up."
   *Response:* Ask the class to find, in the record, anything about the cloud bank's actual position. There is nothing. Write on the board: *reinforced = a stated E(t) value; not = confirmed.* The rest of the year depends on keeping those apart.
3. "A higher threshold and a faster fading rate both shorten runs. Are they the same setting?"
   *Expected reasoning:* No. θ is the bar E(t) must reach to carry the simulation forward; the fading rate is how fast E(t) drops when nothing is recorded. Changing θ moves the bar; changing the rate changes the E(t) column. Both shorten (or leave unchanged) the run, for different reasons.
   *Common wrong answer:* "Yes — they both just make it shorter."
   *Response:* Show Marisol at rate 2, θ = 5 (run 4) and at rate 2, θ = 7: 9, 7, 5 → run 3. Then rate 3, θ = 5 → run 3. Same run, different causes: the column is unchanged in the first, the bar is unchanged in the second.

## Exit and Close (4 minutes)

**Exit ticket**
1. E(1) = 7, fading rate 2, θ = 5. Write the E(t) column and the run.
2. Same record, but the record states E(2) = 10. Write the column and the run.
3. True or false: *in a reinforced window we subtract the fading rate from the stated value.*

**Answers**
1. 7, 5, 3 → carried out of windows 1–2; window 3 (E = 3) → run 3.
2. 7, 10, 8, 6, 4 → carried out of windows 1–4; window 5 (E = 4) → run 5.
3. False: the stated value is used as it is; fading starts again in the next window.

Close: "A run can end because E(t) fades below the bar. Next lesson: that is one of three ways a simulation stops being active — and the Core has a word for each."

## Support and extension

- **Support.** Counters: start with E(1) counters; take away the fading rate each window; in a reinforced window, clear the pile and put down the stated number. A sticky note at θ = 5 on the desk marks the bar. Students say "carried" or "not carried" aloud each window before counting the run.
- **Extension.** Try a different classroom convention for fading: E(t) halves each window, rounded down. Compare with the fixed-rate rule for Marisol's E(1) = 9 at θ = 5 (halving: 9, 4 → run 2). Which convention better matches Core 2.5's words "how quickly affective support and simulation strength diminish"? Argue that both are allowed readings and neither is in the Core.

## Homework notes

New case: Bertram Shaw, librarian, expects "the returns trolley will be full before 11:00". E(1) = 6, θ = 5.

- **Task 1 (2 points).** Rate 1: 6, 5, 4 → **run 3**. Rate 3: 6, 3 → **run 2**. 1 point each.
- **Task 2 (2 points).** Rate 1 with E(3) stated as 9: 6, 5, 9, 8, 7, 6, 5, 4 → carried out of windows 1–7; window 8 (E = 4) → **run 8**. 1 point for the column with window 3 not faded; 1 point for the run. Error carried forward from a single arithmetic slip.
- **Task 3 (1 point).** The reinforced window means only that the record states a new E(t) value there; it says nothing about whether the trolley was full before 11:00. The point needs "stated value" (or equivalent) and the separation from correctness.
