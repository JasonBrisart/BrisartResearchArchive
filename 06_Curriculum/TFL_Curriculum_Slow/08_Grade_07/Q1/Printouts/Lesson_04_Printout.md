# Lesson 4 Printout — Fading Without Reinforcement
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

> *Marisol Reyes volunteers at Beacon Hill weather station. Looking west at 12:40 she expects "the cloud bank will reach the station before 15:00". Window 1: E(1) = 9. The record gives nothing else about E(t).* θ = 5 (classroom convention, not a manuscript value).

How long is the persistence run? What would you need to know to answer?

______________________________________________________________________

## Key idea

Core 2.5: "Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced". Core 3.3 calls it "the pace at which unsupported continuity diminishes across windows". Neither gives a rate.

- **fading rate**: the amount E(t) falls in each window when the simulation is not reinforced (a classroom convention for Core 2.5's "conditions of fading").
- **reinforced window**: a window in which the record gives E(t) a stated new value instead of applying the fading rate.

**Conventions box**

| | Wording |
|---|---|
| C2 | The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ. (classroom convention, not a manuscript value) |
| C3 | A simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it. The persistence run is the number of windows in which it is active. (classroom convention, not a manuscript value) |
| C4 | With no reinforcement, E(t) in the next window = E(t) in this window − the fading rate (never below 0). In a reinforced window the record states E(t) and the fading rate is not applied in that window. (classroom convention, not a manuscript value) |

- E(1) is never faded. Fading starts with window 2.
- A larger fading rate never gives a longer run.
- "Reinforced" means only that the record states a value. It does **not** mean the simulation was confirmed.

## Worked example — Marisol, three rates

`Sim(t)`: "the cloud bank will reach the station before 15:00". E(1) = 9, θ = 5.

| Fading rate | E(t) while active | Carried out of windows | First window below θ | Run |
|---|---|---|---|---|
| 1 | 9, 8, 7, 6, 5, 4 | 1–5 | 6 (E = 4) | 6 |
| 2 | 9, 7, 5, 3 | 1–3 | 4 (E = 3) | 4 |
| 3 | 9, 6, 3 | 1–2 | 3 (E = 3) | 3 |

Not this: *"Rate 2: E(t) = 7, 5, 3, so the run is 2."* Window 1 was faded (it should be 9), and carries were counted instead of active windows.

## Practice — Marisol with a reinforced window (partly completed)

Rate 2, θ = 5. The record states **E(3) = 8**.

| Window | Rule used | E(t) | Carried out? |
|---|---|---|---|
| 1 | given | 9 | yes |
| 2 | 9 − 2 | 7 | yes |
| 3 | **reinforced: stated** | 8 | |
| 4 | | | |
| 5 | | | |

Run = ______ (without the reinforcement it was 4).

## On your own — Otto

Otto Lind on the Gull Island ferry. `Sim(t)`: "the ramp chain will jam on the first pull". E(1) = 8, θ = 5.

| Part | Setting | E(t) while active | Run |
|---|---|---|---|
| (a) | fading rate 3 | | |
| (b) | fading rate 3; the record states E(2) = 9 | | |
| (c) | fading rate 7 | | |

(d) Is there any fading rate that makes this run 1 window? Explain.

______________________________________________________________________

______________________________________________________________________

## Exit ticket

1. E(1) = 7, fading rate 2, θ = 5. Write the E(t) column and the run.

   ______________________________________________________________________

2. Same record, but the record states E(2) = 10. Write the column and the run.

   ______________________________________________________________________

3. True or false: *in a reinforced window we subtract the fading rate from the stated value.* ________
