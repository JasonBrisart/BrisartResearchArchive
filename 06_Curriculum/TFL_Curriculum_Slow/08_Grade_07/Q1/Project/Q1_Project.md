# Quarter 1 Project — The Swing Bridge Record
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **25 points**

Name: ______________________  Date: ______________

**Set:** Lesson 1. **Due:** after Lesson 8, before the Quarter 1 test.

## The task

Mags Thorne operates the swing bridge at Heron Quay, across the estuary from Fernmouth. The bridge swings open to let tall boats through and closes for road traffic. Below is an invented record of three of her simulations on one morning, with a note she wrote and a line from the harbour newsletter.

You will work out how long each simulation stayed active, see what changes when the threshold changes, name how each run ended, judge whether Mags's own comparison is fair, and separate the technical word *persistence* from its everyday use. Every number the Core does not give must be labelled.

## The supplied material (invented)

**Rules for this project** (each a classroom convention, not a manuscript value)

- **Threshold.** θ = 5 unless a step says otherwise. A simulation is carried into the next window when E(t) is at or above θ.
- **Run.** A simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it. The persistence run is the number of windows in which it is active.
- **Fading.** With no reinforcement, E(t) in the next window = E(t) in this window − the fading rate (never below 0). In a reinforced window the record states E(t) and the fading rate is not applied in that window.
- **Endings.** Decayed: E(t), falling by the fading rate, dropped below θ. Released: E(t) dropped below θ in one recorded fall larger than the fading rate. Replaced: a different Sim(t) was active in the next window.

**Mags's three records**

| Record | `Sim(t)` | E(1) | Fading rate | Anything else the record states |
|---|---|---|---|---|
| S1 | "the 11:00 yacht will ask for the bridge to open" | 9 | 2 | nothing |
| S2 | "the delivery lorry will reach the bridge before the yacht" | 9 | 1 | in window 4, a different `Sim(t)`, "the yacht will reach the bridge first", is active |
| S3 | "the warning lights will fail on the first try" | 8 | 2 | window 2 states E = 2 |

**Mags's note (written in the bridge log):**
> *S1 lasted longer than S3 because S1 mattered more to me.*

**Harbour newsletter, "People of the Quay" column:**
> *Mags is a persistent operator who never lets a problem go.*

## Steps

Work on each step after the lesson named beside it.

1. **Runs at θ = 5** (after Lesson 4). For S1, S2 and S3, list E(t) for each window in which the simulation is active, and give the persistence run.
2. **Raise the threshold** (after Lesson 4). Recalculate all three runs at θ = 7. Say which way the change moved the runs, and why. Explain why one or more runs did not change.
3. **Name the endings** (after Lesson 5). Label each run's ending at θ = 5 (decayed, replaced or released), with the detail in the record that decides it. Say what Core 2.3 gives and does not give for these labels.
4. **Judge Mags's comparison** (after Lesson 6). Is "S1 versus S3" a fair comparison? List every difference besides E(1). Say what you would need to change to make a fair comparison of E(1).
5. **The newsletter line** (after Lesson 7). Is *persistent* used in the technical or the everyday sense? Rewrite the line without the word. Explain why the course's technical term is never used this way.
6. **Check and label** (after Lesson 8). Audit your own Steps 1–2 with the audit routine. Make sure every convention you used is labelled, and cite the Core section behind each idea you used (for example, the persistence rule, the threshold, the three ending words, "while ambiguity is held constant").

## What to hand in

- A run table for Steps 1 and 2 (records S1–S3; θ = 5 and θ = 7; E(t) column and run).
- Short written answers for Steps 2–5 (a few sentences each).
- A list of the conventions you used, each labelled "classroom convention, not a manuscript value", and the Core sections you cited.

## What is never scored

- Whether any of Mags's simulations came true. (The record does not say, and the project does not need it.)
- Agreeing with TFL. A well-argued disagreement that uses the record and the sections correctly can earn full marks.
- Neatness, length, or drawing.
- Anything about you: the project uses only Mags's invented record.
