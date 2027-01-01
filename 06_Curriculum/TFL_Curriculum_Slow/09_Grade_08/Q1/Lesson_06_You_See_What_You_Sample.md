# Lesson 6 — You See What You Sample
**Grade 8** · Contradiction and Limits · **Quarter 1** · **45 minutes**

| | |
|---|---|
| **Question** | What does a record lose when only some windows are looked at? |
| **By the end** | Students build a sampled log from a full record, compare the gaps and recurrences each log shows with the true ones, name the gaps a log missed, and use two sampling rules: a gap of k or more windows is always caught; a shorter gap may be missed. |
| **Source** | Core 3.3 Conditions of Discernibility (second paragraph); Core 4.4 Minimal Empirical Outline (second sentence) |
| **Before** | [Lesson 5 — Delayed Reentry](Lesson_05_Delayed_Reentry.md) |
| **After** | [Lesson 7 — Reading a Sampled Log](Lesson_07_Reading_A_Sampled_Log.md) |
| **Student material** | [Printout](Printouts/Lesson_06_Printout.md) · [Homework](Homework/Lesson_06_Homework.md) |
| **Materials** | Printout (the library-cat camera, the sampling terms and rules, Marek's 20-window strip with logs P and Q, Cormac's partly completed log, Sunniva's record and two logs, exit ticket); two sampling masks per pair — strips of card as long as Marek's 20-cell strip on the printout, one with a hole over cells 4, 8, 12, 16, 20 and one with a hole over cells 2, 6, 10, 14, 18; Marek's strip drawn large on the board |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

**The plain idea.** If you only look now and then, you only know what was there when you looked. A gate checked once an hour may have stood open for most of the hour in between.

**Why it matters here.** Lessons 4 and 5 counted gaps and returns in full records, with every window shown. A real record has to be made by someone deciding when to look, and the Core does not say how. It says what must be possible: "For the loop to remain meaningfully interpretable, some way of tracing active simulation, ambiguity-sensitive response, and affective intensity must remain available in principle." (Core 3.3). And: "any observational rendering would need some way of keeping recurrence of content, ambiguity-sensitive response, and shifts in affective intensity conceptually in view." (Core 4.4). A log that looks at some windows is one way of tracing active simulation. This lesson shows what such a log keeps in view and what it can lose — above all, recurrences, which Core 4.4 names.

**The terms.**
- *Sampled log*: a record that shows only some windows, taken at a fixed spacing.
- *Sampling interval*: the number of windows from one sampled window to the next.

**Sampling rules** (classroom conventions, not manuscript values). A schedule is written *every k windows from window s*, with s no later than window k.
- (i) A gap of k or more windows is always caught: any k windows in a row contain one sampled window.
- (ii) A gap shorter than k windows may be missed: it can fall wholly between two sampled windows.
- (iii) A recurrence is visible in a log only if the log shows A, then a sample without A, then A again.

Rule (ii) says *may*, not *will*: whether a short gap is caught depends on where the samples happen to fall. That is why two logs with the same interval can tell different stories about the same record.

**The misunderstanding this lesson prevents (M3).** "The sampled log shows no gap, so there was none." A tidy log looks complete; the full record beside it shows that it is not.

## Opening Problem (6 minutes)

Read the account at the top of the printout:

> The Larkfield Library has a webcam pointed at the library cat's basket. It takes one picture every 10 minutes. Every picture from 2:00 to 3:00 shows the cat asleep in the basket.

Ask, in pairs, for two minutes: **‘Was the cat in the basket the whole hour? What is the longest it could have been out without the camera showing it?’**

Likely answers and what to do:
- *‘Yes — every picture shows it there.’* Ask what the camera saw at 2:05. (Nothing: no picture was taken.) The pictures show where the cat was at seven moments, not across the hour.
- *‘We can't tell.’* Right, as far as it goes. Push for more: what *can* we tell? (Where it was at each picture.)
- *‘Up to 10 minutes.’* Nearly. If the cat jumped out just after 2:00 and was back just before 2:10, it was out for a little under 10 minutes and both pictures show it in the basket. Anything shorter than the gap between pictures can hide.
- *‘The camera should take more pictures.’* Keep that for Lesson 8, where the cost of looking more often is part of the problem.

Bridge: ‘A record of windows works the same way. Today we put a full record and its sampled logs side by side.’

## Mini-Lesson (10 minutes)

Script: ‘A *sampled log* is a record that shows only some windows, taken at a fixed spacing. The spacing is the *sampling interval*: the number of windows from one sampled window to the next. We write a schedule as *every k windows from window s*.’ Lay the first mask over Marek's strip on the board. ‘Every 4 windows from window 4: we see windows 4, 8, 12, 16 and 20, and nothing else.’

Read the three rules from the printout. For rule (i), show it with the mask: slide any 4-cell block along the strip; every block contains exactly one hole. ‘So a gap 4 windows long, or longer, must contain a hole: it is always caught. A gap of 3 can sit between two holes.’

### Worked example

Marek's record of another morning waiting for the *Heron* at Larkfield Lock (Sim(t) column only; 20 windows). Sim A ‘the *Heron* will come round the bend next’. Windows are numbered 1, 2, 3 …; neither edition gives a window length, and this course uses none (classroom convention, not a manuscript value).

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sim(t) | A | A | A | A | A | A | — | — | — | A | A | A | A | A | A | A | A | — | A | A |

The full record: gaps in windows 7–9 (3 windows) and window 18 (1 window); recurrences at windows 10 and 19: **2**.

| Log | Schedule | Sampled windows | Log reads | Gaps the log shows | Recurrences visible | True gaps it missed |
|---|---|---|---|---|---|---|
| P | every 4 from window 4 | 4, 8, 12, 16, 20 | A, —, A, A, A | 1 (at window 8) | 1 (by window 12) | window 18 |
| Q | every 4 from window 2 | 2, 6, 10, 14, 18 | A, A, A, A, — | 1 (at window 18, its last sample) | 0 | windows 7–9 |

Think aloud:
1. Both true gaps are shorter than 4, so by rule (ii) either could be missed — and each log misses one.
2. Log P catches the 3-window gap (its sample at window 8 falls inside it) and misses the 1-window gap (window 18 lies between samples 16 and 20).
3. Log Q misses the 3-window gap (windows 7–9 lie between samples 6 and 10) and catches window 18 — but window 18 is its last sample, so no A comes after it in the log, and by rule (iii) no recurrence is visible.
4. Neither log is wrong. Each is a true record of the windows it looked at, and each tells a different story about the same morning.

### Non-example

‘Log Q shows A in windows 2, 6, 10 and 14, so A was active without a break from window 2 to window 14.’

It sounds like a plain reading of the log. It is wrong for one exact reason: windows 7, 8 and 9 were never looked at, and the full record has a 3-window gap there. A log shows what was active at its sampled windows; it says nothing about the windows between them.

## Workshop (18 minutes)

### Guided practice

Cormac's log (printout), in pairs, 8 minutes. The first three samples are filled in.

> *Cormac Dunne runs the hand car wash behind the Larkfield petrol station. Sim A ‘the jet pump will lose pressure before the queue clears’.*

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sim(t) | A | A | A | A | — | A | A | A | A | — | — | A | A | A | A |

Log, every 3 windows from window 1:

| Sampled window | 1 | 4 | 7 | 10 | 13 |
|---|---|---|---|---|---|
| Sim(t) | A (given) | A (given) | A (given) | | |

Frame on the printout:
- *The full record has __ gaps (windows __) and __ recurrences (windows __).*
- *The log shows __ gap(s) and __ recurrence(s).*
- *The log missed the gap at window(s) __, which is __ window(s) long, shorter than the interval of __.*
- *The gap at windows 10–11 is also shorter than 3, but it was caught because __.*

Expected: log reads A, A, A, —, A. Full record: 2 gaps (window 5; windows 10–11) and 2 recurrences (windows 6 and 12). The log shows 1 gap (at window 10) and 1 recurrence (by window 13). It missed the gap at window 5 (1 window, shorter than 3). The 2-window gap was caught because window 10 is a sampled window: rule (ii) says *may* be missed, not *will*.

### Independent application

Sunniva's record (printout), alone, 10 minutes.

> *Sunniva Holt rings the treble bell at St Bede's Church. Sim A ‘the treble bell's rope will slip off its wheel during the practice’.*

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sim(t) | A | A | A | — | — | — | — | A | A | — | A | A | A | A | A | — | A | A |

Two logs: R1 every 3 windows from window 3; R2 every 6 windows from window 6.

Tasks: (a) write both logs; (b) give the full record's gaps and recurrences; (c) for each log, give the gaps it shows, the recurrences visible, and the true gaps it missed; (d) R2's first sample falls inside the 4-window gap — why does R2 still show no recurrence? (e) Which of the two intervals could the ringing master rely on to catch any gap of 4 windows, and why?

Expected answers:
- (a) R1 (windows 3, 6, 9, 12, 15, 18): A, —, A, A, A, A. R2 (windows 6, 12, 18): —, A, A.
- (b) Gaps: windows 4–7 (4 windows), window 10 (1), window 16 (1). Recurrences at windows 8, 11 and 17: **3**.
- (c) R1 shows 1 gap (at window 6) and 1 recurrence (by window 9); it missed the gaps at windows 10 and 16. R2 shows no gap *of A* (nothing before window 6 is sampled, so the "—" there follows no A in the log) and 0 recurrences; it missed the gaps at windows 10 and 16.
- (d) Rule (iii): a recurrence is visible only if the log shows A, then a sample without A, then A. R2 never samples A before window 6.
- (e) Interval 3: by rule (i), sampling every 3 windows (from window 3 or earlier) always catches a gap of 3 or more, so every gap of 4. Interval 6 may miss a 4-window gap; here a sample happened to fall inside it, and even then the log could not show it as a gap.

## Discussion (7 minutes)

1. ‘Logs P and Q both sample every 4 windows. Why do they tell different stories about the same morning?’
   *Expected reasoning:* They look at different windows (starting at window 4 and at window 2). Both gaps are shorter than 4, so whether each is caught depends on where the samples fall. Neither log is wrong; each shows only its own windows.
   *Common wrong answer:* ‘One of them must have been copied wrong.’
   *Response:* Lay both masks on the strip in turn and have the student read the windows through the holes. Ask which windows log P never looked at, and which log Q never looked at.
2. ‘Log Q shows no recurrence. Can we write "Marek's simulation never came back that morning"?’
   *Expected reasoning:* No. All log Q can support is "log Q shows no recurrence". Gaps shorter than 4 windows can lie between its samples, and its only gap comes at its last sample, so by rule (iii) no recurrence can be visible. The full record has two.
   *Common wrong answer:* ‘Yes — the log is the evidence.’
   *Response:* Ask what log Q says about windows 7, 8 and 9. (Nothing; they were not sampled.) ‘A log is evidence about the windows it looked at.’
3. ‘Core 3.3 says some way of tracing active simulation "must remain available in principle". Does a sampled log meet that condition?’
   *Expected reasoning:* It does trace active simulation, at the sampled windows. Whether it is enough depends on the question asked of it: it can show that A was active, but it can miss returns shorter than its interval, and Core 4.4 asks that "recurrence of content" be kept "conceptually in view". The Core does not say how often to look; that choice is Lesson 8's problem.
   *Common wrong answer:* ‘No — only a full record counts.’ Or: ‘Yes — any log will do.’
   *Response:* Ask which question the log has to answer. ‘Was A active that morning?’ — log Q is enough. ‘How many times did A come back?’ — it is not.

## Exit and Close (4 minutes)

**Exit ticket**
1. Record: A A — A A A A A — A A A. Write the log for every 4 windows from window 4.
2. How many recurrences does the log show? How many does the full record have?
3. Complete the rule: sampling every 4 windows always catches a gap of __ or more windows.

**Answers**
1. Window 4: A; window 8: A; window 12: A.
2. The log shows 0; the full record has 2 (windows 4 and 10).
3. 4.

Close: ‘Today we had the full record to check against. Usually there is only the log. Next lesson: what can honestly be said from a log alone.’

## Support and extension

- **Support.** Use the sampling masks for every log, and give a two-row table under each log ("sampled window" / "Sim(t)"). Students circle the sampled windows on the full strip *before* writing the log, then count true gaps on the full strip and visible gaps on the log, in two different colours.
- **Extension.** For Marek's record, try every starting window for an interval of 4 (windows 1, 2, 3 and 4). Which gaps does each log catch, and how many recurrences does it show? (From 1: windows 1, 5, 9, 13, 17 → A, A, —, A, A: catches windows 7–9, misses 18, 1 visible. From 2: log Q, 0 visible. From 3: windows 3, 7, 11, 15, 19 → A, —, A, A, A: catches 7–9, misses 18, 1 visible. From 4: log P, 1 visible.) Then explain why no log at this interval can show both recurrences. (The 1-window gap at window 18 is caught only by starting at window 2, and that log's sample at window 18 is its last, so no A follows it.)

## Homework notes

New case: Pippa Lowe, who runs the tea urn at the Larkfield Village Show. Sim A ‘the urn will run dry before the prize-giving’. Record (16 windows): A A — — — A A A A A A — A A A A. Log every 3 windows from window 2 (windows 2, 5, 8, 11, 14).

- **Task 1 (1 point).** The log: A, —, A, A, A.
- **Task 2 (2 points).** Full record: gaps at windows 3–5 (3 windows) and window 12 (1 window) — 1 point; recurrences at windows 6 and 13 (2) — 1 point.
- **Task 3 (1 point).** The log shows 1 gap (at window 5) and 1 recurrence (by window 8); it missed the gap at window 12, which lies between samples 11 and 14. The point needs both the count and the missed gap.
- **Task 4 (1 point).** Correcting ‘every 3 windows catches every gap’: only gaps of 3 or more windows are always caught; a shorter gap may be missed, as the 1-window gap at window 12 was. No point for "you need more samples" without the rule.
