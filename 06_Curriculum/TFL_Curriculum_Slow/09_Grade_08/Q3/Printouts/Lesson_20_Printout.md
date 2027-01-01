# Lesson 20 Printout — The Assumption Inside a Method
**Grade 8** · Contradiction and Limits · **Quarter 3** · **45 minutes**

Name: ______  Date: ______

## Opening problem

**Part A.** For each record, what does the *way it was made* assume?

(1) The keeper of Ashby bridge reads the river gauge once a day, at noon, and writes the level in a book. In April the book says: ‘The river never rose above the red mark this month.’

______________________________________________

(2) A litter-pick team at Larkfield marks each full bag ‘heavy’ or ‘light’ by lifting it. Their sheet says: ‘Most bags this year were heavy.’

______________________________________________

## Key idea

- **method assumption** — An assumption built into how a record was made — what was sampled, how it was coded, which cut-off was used.

| Our choice (each a classroom convention, not a manuscript value) | What it assumes |
|---|---|
| Sampling every k windows | that the gaps that matter are at least k windows long |
| Content codes A, A′, B | that two careful coders would agree when two windows hold the same content (Core 3.4, "Simulation coding") |
| E(t) coded 0–10 | that a number means the same in every window and for every coder |
| Escalation cut-off: a rise of 2 | that a 2-point rise is enough change to call a record escalation |
| ‘Too short’ minimum: 4 windows after the first contradiction | that four windows are enough to judge what follows |

Core 3.1 names the regimes and what defines them but gives **no numbers**:
- "These regimes are defined by changes across windows in simulation recurrence, affective intensity, and the degree of alignment or mismatch between simulation and incoming input." (Core 3.1)

The Core also says: "The present account does not fix a single observational scheme, exclusion logic, or comparison procedure." (Core 4.6). So every conclusion must say which convention it used.

**Regime rule card** (classroom convention, not a manuscript value)
- R0. No window marked "contradicts" → ‘no contradiction: the card does not apply’.
- R1. Find the first window marked "contradicts". If fewer than 4 windows follow it → too short to classify.
- R2. After-count = the number of windows after the first contradiction in which A (not A′) is active.
- R3. After-count 0 or 1 → rapid resolution.
- R4. After-count exactly 2 → unclassified.
- R5. After-count 3 or more → **escalation** if (a) E(t) in the last window minus E(t) in the first contradiction window is at least the cut-off (2 on this card) **and** (b) at least one later window is marked "contradicts"; otherwise **sustained recurrence**.

Windows are numbered 1, 2, 3 … with no length; E(t) is coded from 0 (no affective intensity) to 10 (very high); the manuscripts give no scale. A = the original simulation; A′ = a changed version that answers the same question differently; — = no simulation recorded. (Classroom conventions, not manuscript values.)

**Sampling rules** (classroom convention, not a manuscript value): (i) a gap of k or more windows is always caught; (ii) a gap shorter than k windows may be missed; (iii) a recurrence is visible in a log only if it shows A, then a sample without A, then A again.

## Worked example

**Part B — fully worked.** Elif Sander, Copse Lane Orchard, the first night of April. Sim A: ‘frost will form on the low rows before dawn’.

| Window | Input(t) | Sim(t) | Match | E(t) (persistence only) |
|---|---|---|---|---|
| 1 | the radio forecast: ‘cloud spreading from the west after midnight’ | A | contradicts | 5 |
| 2 | a few stars still show over the low rows | A | unclear | 5 |
| 3 | the thermometer on the low rows holds at 5 °C | A | contradicts | 6 |
| 4 | mist starts to gather in the hollow | A | unclear | 6 |
| 5 | the shed roof glints in the torchlight: frost, or just wet? | A | unclear | 7 |

| Card step | Cut-off 2 | Cut-off 3 |
|---|---|---|
| First contradiction; windows after it | window 1 (E(t) 5); 4 | same |
| After-count | 4 | same |
| Rise | 7 − 5 = 2 | same |
| (a) rise at least the cut-off? | yes (2 ≥ 2) | **no** (2 < 3) |
| (b) later contradiction? | yes (window 3) | yes |
| Label | **escalation** | **sustained recurrence** |

Method assumption the first label rests on: that a 2-point rise is enough to call a record escalation — and that E(t) 5 in window 1 and E(t) 7 in window 5 were coded on one scale. Which label is right? The Core cannot say: Core 3.1 gives no numbers. So write: ‘Under the regime rule card with a cut-off of 2 (a classroom convention), Elif's April record is escalation; with a cut-off of 3 it would be sustained recurrence.’

Not: ‘With the cut-off at 3, Elif's frost simulation calmed down.’ The record did not change; only the rule used to read it.

**Part C — partly completed.** Tobi Fenwick's practice run at the Larkfield Robotics Club. Sim A: ‘the robot will turn left at the blue marker’.

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sim(t) | A | A | A | — | A | A | A | A | A | — | — | — | A | A | A | A |

Log E: every 2 windows from window 2. Log F: every 4 windows from window 4.

| | Windows looked at | What the log shows | Recurrences visible | Method assumption |
|---|---|---|---|---|
| Full record | all 16 | gaps at 4 (1 window) and 10–12 (3 windows) | 2 (at 5 and 13) | none about sampling |
| Log E | 2, 4, 6, 8, 10, 12, 14, 16 | | | the gaps that matter are at least ___ windows long |
| Log F | | | | |

1. Log E caught the 1-window gap at window 4. Does an interval of 2 always catch a 1-window gap? ______
2. Why does Log F show a dash at window 4 but no recurrence there? ______

## Practice

Frames:

> Log ___ looks at windows ___. It shows ___ gaps and ___ recurrences. Its interval assumes that the gaps that matter are at least ___ windows long.
> Under a cut-off of ___ the label is ___; under ___ it is ___. The label rests on the assumption that ___.

## On your own

**Part D.** Quinn Abara, Larkfield Halt, a Wednesday. Sim A: ‘the 07:52 will arrive on time’; A′: ‘the 07:52 will arrive a few minutes late’.

| Window | Input(t) | Sim(t) | Match | E(t) (persistence only) |
|---|---|---|---|---|
| 1 | the departure board shows ‘07:52 Ashby — on time’ | A | agrees | 3 |
| 2 | the board changes to ‘07:52 — expected 07:54’ | A | contradicts | 4 |
| 3 | a train horn far down the line | A | unclear | 5 |
| 4 | the station speaker crackles; the words are lost in the wind | A′ | unclear | 6 |
| 5 | the board changes again: ‘07:52 — expected 07:57’ | A | contradicts | 7 |
| 6 | a light appears far down the line | A | unclear | 8 |
| 7 | the 07:52 pulls in; the station clock reads 07:57 | — | — | 8 |

(a) The label under a cut-off of 2, and under a cut-off of 3 (show after-count, rise, later contradiction). ______

(b) Does the label depend on the cut-off? Which cut-off would change it? ______

(c) Which method assumption does this label rest on instead? ______

(d) Write one conclusion sentence that names the conventions used. ______

## Exit ticket

1. A record has after-count 5, a rise of 2 and a later contradiction. Under a cut-off of 2 it is escalation. What is it under a cut-off of 3? What method assumption did the first label rest on?

______________________________________________

2. Method note: ‘E(t) for windows 1–4 was coded by one volunteer, and for windows 5–8 by another.’ Name the method assumption.

______________________________________________
