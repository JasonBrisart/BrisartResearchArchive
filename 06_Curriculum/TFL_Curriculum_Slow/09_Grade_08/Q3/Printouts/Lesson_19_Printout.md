# Lesson 19 Printout — Hidden Assumptions
**Grade 8** · Contradiction and Limits · **Quarter 3** · **45 minutes**

Name: ______  Date: ______

## Opening problem

**Part A.** The *Larkfield Reader*: ‘More boats used Larkfield Lock this summer than last summer, because the new marina at Ashby opened in May.’ The figures: 1,240 boats this summer, 1,050 last summer, both counted from the lock keeper's logbook.

List everything this sentence needs that it does not say.

______________________________________________

______________________________________________

## Key idea

- **hidden assumption** — An assumption the claim needs but does not state.

**Three audit questions**
1. Where did the evidence come from — a full record or a sample? What could the method have missed?
2. How was it coded — is the A in one window the same content as the A in another? Was E(t) coded the same way throughout?
3. Which words reach further than the record — ‘exactly’, ‘every’, ‘short’, ‘complete’, ‘always’, ‘because’?

Then put every candidate through the **falsity test**: imagine it is false; if the claim would then fail or need narrowing, it is an assumption of the claim. Worries the claim would survive are thrown out.

**Sampling rules** (classroom convention, not a manuscript value). A sampling schedule is ‘every k windows from window s’. (i) A gap of k or more windows is always caught. (ii) A gap shorter than k windows may be missed. (iii) A recurrence is visible in a log only if the log shows A, then a sample without A, then A again. (iv) A gap seen at one sample between two A samples at windows p and q lies within windows p + 1 to q − 1.

Windows are numbered 1, 2, 3 …; neither edition gives a window length, and this course uses none (classroom convention, not a manuscript value).

## Worked example

**Part B — fully worked.** Quinn Abara's sampled log from Lesson 7, Larkfield Halt. Sim A: ‘the 07:52 will arrive on time’. Sampled every 5 windows from window 5.

| Window | 5 | 10 | 15 | 20 | 25 | 30 | 35 | 40 |
|---|---|---|---|---|---|---|---|---|
| Sim(t) | A | A | — | A | A | A | — | A |

Pim Castell's report: ‘Quinn's sampled log shows that her simulation came back exactly twice, each time after a short break. Both times it came back because the departure board lit up with the 07:52 again. The log gives a complete picture of her morning.’

| Words in the report | Hidden assumption | If it were false … |
|---|---|---|
| ‘came back exactly twice’; ‘a complete picture’ | The log caught every gap. Every 5 can miss a gap of 4 windows or fewer (rule ii). | a gap could hide between two A samples, giving a third return: ‘exactly twice’ and ‘complete picture’ fail. |
| ‘after a short break’ | The breaks were short. The gap seen at 15 lies in windows 11–19, the one at 35 in 31–39 (rule iv): each 1 to 9 windows long. | a 9-window break is not short: that part fails. |
| ‘because the departure board lit up’ | The board caused each return. The log holds Sim(t) codes only: no Input(t), no cues, no causes. | the ‘because’ sentence fails; the count could still stand. |
| ‘her simulation came back’ | The A at every sampled window is the same content (Core 3.4, "Simulation coding"). | if the A at window 20 were a changed version, it was not a return of A. |

Why the ‘because’ is hidden: the Core says what reentry depends on, and the log records neither of the two things:
- "Within TFL, reentry is expected to depend on the affective intensity attached to the earlier simulation together with the degree of cue overlap at reactivation." (Core 3.2)

Not hidden assumptions: ‘Pim assumes Quinn's simulation came back’ (that is the report itself) · ‘Pim assumes the 07:52 was not cancelled’ (if it were, no sentence of the report fails).

**Part C — partly completed.** The *Larkfield Reader*'s ‘Orchard Notes’ column on Elif Sander's frost watch on a night in late March. Sim A: ‘frost will form on the low rows before dawn’. Sampled every 4 windows from window 4; the record ran to window 20.

| Window | 4 | 8 | 12 | 16 | 20 |
|---|---|---|---|---|---|
| Sim(t) | A | A | A | A | A |

‘Elif Sander expected frost from the moment she reached the orchard until dawn — every check in her log shows it — and it was the cold that kept the expectation going all night.’

| Words in the column | Hidden assumption | If it were false … |
|---|---|---|
| ‘until dawn’; ‘all night’ | No gap hid between checks: an interval of 4 can miss a gap of up to ___ windows. | |
| ‘from the moment she reached the orchard’ | | the expectation might have started later than window 1, so that part fails. |
| ‘it was the cold that kept the expectation going’ | | |

## Practice

Frame:

> The claim says ‘______’. That needs ______, which it never states. If that were false, ______, so the claim would (fail / need narrowing).

## On your own

**Part D.** Bastian Kroll, relief station assistant at Larkfield Halt. Sim A: ‘the ticket machine on platform 1 will jam before the 08:10 train’. E(t) is coded from 0 (no affective intensity) to 10 (very high); the manuscripts give no scale (classroom convention, not a manuscript value).

| Window | Input(t) | Sim(t) | Match | E(t) (persistence only) |
|---|---|---|---|---|
| 1 | a queue forms at the ticket machine | A | unclear | 4 |
| 2 | the machine prints three tickets smoothly | A | contradicts | 5 |
| 3 | a passenger feeds in a crumpled note | A | unclear | 5 |
| 4 | the screen flickers | A | agrees | 5 |
| 5 | Bastian helps a passenger lift a pushchair onto the 07:52 | — | — | 3 |
| 6 | the queue grows again | A | unclear | 5 |
| 7 | an engineer passing through says the machine was serviced yesterday | A | contradicts | 6 |
| 8 | the machine beeps twice | A | unclear | 6 |
| 9 | a card payment takes a long time | A | unclear | 6 |
| 10 | the 08:10 is announced | A | unclear | 6 |

**Regime rule card** (classroom convention, not a manuscript value; Core 3.1 names the regimes but gives no numbers): R0 no window marked "contradicts" → the card does not apply · R1 first window marked "contradicts"; fewer than 4 windows after it → too short to classify · R2 after-count = windows after it in which A (not A′) is active · R3 after-count 0 or 1 → rapid resolution · R4 exactly 2 → unclassified · R5 3 or more → escalation if (a) E(t) in the last window minus E(t) in the first contradiction window is 2 or more **and** (b) a later window is marked "contradicts"; otherwise sustained recurrence.

The Larkfield Halt users' group newsletter: ‘Bastian Kroll's record shows sustained recurrence: his ticket-machine simulation kept going because the queue kept growing, and the label is certain.’

Find **three** hidden assumptions. For each: the words it sits under, the assumption, and the falsity test.

| Words | Hidden assumption | If it were false … |
|---|---|---|
| | | |
| | | |
| | | |

## Exit ticket

1. ‘Hester's log, sampled every 6 windows, shows her chime simulation came back exactly once on Thursday.’ Write one hidden assumption and its falsity test.

______________________________________________

2. Under the same claim, label each hidden assumption or restatement:
(a) ‘Hester's chime simulation returned one time on Thursday.’ ______
(b) ‘The A after the gap is the same chime expectation as before it.’ ______
