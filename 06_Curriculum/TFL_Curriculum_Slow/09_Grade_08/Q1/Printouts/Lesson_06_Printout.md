# Lesson 6 Printout — You See What You Sample
**Grade 8** · Contradiction and Limits · **Quarter 1** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

> The Larkfield Library has a webcam pointed at the library cat's basket. It takes one picture every 10 minutes. Every picture from 2:00 to 3:00 shows the cat asleep in the basket.

Was the cat in the basket the whole hour? What is the longest it could have been out without the camera showing it?

______________________________________________________________________

______________________________________________________________________

## Key idea

- **Sampled log**: a record that shows only some windows, taken at a fixed spacing.
- **Sampling interval**: the number of windows from one sampled window to the next.

**Sampling rules** (classroom conventions, not manuscript values). A schedule is written *every k windows from window s*, with s no later than window k.
- (i) A gap of k or more windows is always caught: any k windows in a row contain one sampled window.
- (ii) A gap shorter than k windows **may** be missed: it can fall wholly between two sampled windows.
- (iii) A recurrence is visible in a log only if the log shows A, then a sample without A, then A again.

What the Core asks for: "For the loop to remain meaningfully interpretable, some way of tracing active simulation, ambiguity-sensitive response, and affective intensity must remain available in principle." (Core 3.3). Any record "would need some way of keeping recurrence of content, ambiguity-sensitive response, and shifts in affective intensity conceptually in view" (Core 4.4). The Core does not say how often to look.

## Worked example — Marek's morning and two logs

Sim A ‘the *Heron* will come round the bend next’. Windows are numbered 1, 2, 3 …; neither edition gives a window length, and this course uses none (classroom convention, not a manuscript value).

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sim(t) | A | A | A | A | A | A | — | — | — | A | A | A | A | A | A | A | A | — | A | A |

Full record: gaps in windows 7–9 (3 windows) and window 18 (1 window). Recurrences at windows 10 and 19: **2**.

| Log | Schedule | Sampled windows | Log reads | Gaps the log shows | Recurrences visible | True gaps it missed |
|---|---|---|---|---|---|---|
| P | every 4 from window 4 | 4, 8, 12, 16, 20 | A, —, A, A, A | 1 (at window 8) | 1 | window 18 |
| Q | every 4 from window 2 | 2, 6, 10, 14, 18 | A, A, A, A, — | 1 (at window 18, the last sample) | 0 | windows 7–9 |

Both true gaps are shorter than 4, so either could be missed — and each log misses one. Neither log is wrong: each shows only the windows it looked at.

**Not like this:** ‘Log Q shows A in windows 2, 6, 10 and 14, so A was active without a break from window 2 to window 14.’ Windows 7–9 were never looked at, and the full record has a gap there.

## Practice (with your partner) — Cormac's log, partly completed

Cormac Dunne runs the hand car wash behind the Larkfield petrol station. Sim A ‘the jet pump will lose pressure before the queue clears’.

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sim(t) | A | A | A | A | — | A | A | A | A | — | — | A | A | A | A |

Log, every 3 windows from window 1:

| Sampled window | 1 | 4 | 7 | 10 | 13 |
|---|---|---|---|---|---|
| Sim(t) | A | A | A | | |

*The full record has __ gaps (windows __) and __ recurrences (windows __).*

*The log shows __ gap(s) and __ recurrence(s).*

*The log missed the gap at window(s) __, which is __ window(s) long, shorter than the interval of __.*

*The gap at windows 10–11 is also shorter than 3, but it was caught because __________________.*

## On your own — Sunniva's record

Sunniva Holt rings the treble bell at St Bede's Church. Sim A ‘the treble bell's rope will slip off its wheel during the practice’.

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sim(t) | A | A | A | — | — | — | — | A | A | — | A | A | A | A | A | — | A | A |

Log R1: every 3 windows from window 3. Log R2: every 6 windows from window 6.

(a) Write both logs.

| Log | Sampled windows | Log reads |
|---|---|---|
| R1 | | |
| R2 | | |

(b) Give the full record's gaps and recurrences.

______________________________________________________________________

(c) For each log: the gaps it shows, the recurrences visible, and the true gaps it missed.

______________________________________________________________________

______________________________________________________________________

(d) R2's first sample falls inside the 4-window gap. Why does R2 still show no recurrence?

______________________________________________________________________

(e) Which interval could the ringing master rely on to catch any gap of 4 windows? Why?

______________________________________________________________________

## Exit ticket

1. Record: A A — A A A A A — A A A. Write the log for every 4 windows from window 4.

______________________________________________________________________

2. How many recurrences does the log show? How many does the full record have? __________

3. Sampling every 4 windows always catches a gap of ____ or more windows.
