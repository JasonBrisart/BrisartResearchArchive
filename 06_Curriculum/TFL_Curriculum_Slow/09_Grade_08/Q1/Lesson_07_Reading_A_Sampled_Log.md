# Lesson 7 — Reading a Sampled Log
**Grade 8** · Contradiction and Limits · **Quarter 1** · **45 minutes**

| | |
|---|---|
| **Question** | What can honestly be said from a sampled log alone? |
| **By the end** | Students read a sampled log with no full record beside it: they give the range of windows in which each seen gap lies and how long it could be, the fewest recurrences the record must contain, and how long a missed gap could be; and they write a bounded statement that says what the log shows and what it cannot. |
| **Source** | Core 3.3 Conditions of Discernibility (second paragraph); Core 4.4 Minimal Empirical Outline (second sentence) |
| **Before** | [Lesson 6 — You See What You Sample](Lesson_06_You_See_What_You_Sample.md) |
| **After** | [Lesson 8 — Designing a Sampling Schedule](Lesson_08_Designing_A_Sampling_Schedule.md) |
| **Student material** | [Printout](Printouts/Lesson_07_Printout.md) · [Homework](Homework/Lesson_07_Homework.md) |
| **Materials** | Printout (Quinn's log, the reading rules, a window ruler under each log, Bram's partly completed log, Ines's log, the bounded-statement frame, exit ticket); Quinn's log drawn on the board above a 40-cell window ruler with cells 5, 10, 15 … 40 boxed |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

**The plain idea.** In Lesson 6 the full record sat beside each log, so every log could be checked. Usually there is no full record: the log is all anyone has. Then the honest answer to "how long was the gap?" is often a range, and the honest answer to "how many times did it come back?" begins "at least".

**Three readings from a log** (sampling interval k). The first is a fourth sampling rule; all are classroom conventions, not manuscript values.
1. *Where a seen gap lies* — rule (iv): a gap seen at one sample between two A samples at windows p and q lies within windows p + 1 to q − 1. So it is at least 1 window long (the sampled window itself) and at most q − p − 1 windows long. If several samples in a row lack A, the log cannot say whether they belong to one gap or to more than one.
2. *The fewest recurrences*: every time the log shows A, then one or more samples without A, then A again, the record contains at least one recurrence (rule iii). Count them: the record has at least that many.
3. *What could be hidden*: between two neighbouring samples lie k − 1 windows nobody looked at, so a gap of up to k − 1 windows, and the recurrence after it, could hide there. So could anything before the first sample.

**The term.** *Missed gap*: a gap that lies wholly between two sampled windows, so the sampled log cannot show it.

**What the Core asks.** That tracing active simulation "must remain available in principle" (Core 3.3) and that any observational rendering keep "recurrence of content" "conceptually in view" (Core 4.4). It gives no rule for reading a log. A *bounded* statement from a log (Grade 6's bounded conclusion, applied to a log) reports which windows were sampled, gives ranges and "at least" counts instead of single numbers, and names what could be hidden.

**Quinn's log.** The worked example is a log of Quinn Abara's expectation at Larkfield Halt: Sim A ‘the 07:52 will arrive on time’, 40 windows, sampled every 5 windows from window 5. Students never see a full record of these 40 windows in this lesson. (Teacher only: the full record exists and is revealed in Lesson 22, where it shows a gap the log missed. Do not show it or hint at its shape now; answers today must come from the log.)

**The misunderstanding this lesson prevents (M3, second form).** Turning a log into a record: "the gap was 5 windows long", "it came back exactly twice".

## Opening Problem (6 minutes)

Put Quinn's log on the board (also on the printout):

| Sampled window | 5 | 10 | 15 | 20 | 25 | 30 | 35 | 40 |
|---|---|---|---|---|---|---|---|---|
| Sim(t) | A | A | — | A | A | A | — | A |

Ask, alone for one minute and then in pairs: **‘For how many windows was Quinn's simulation not active around window 15? How many times did it come back?’**

Likely answers and what to do:
- *‘5 windows — the samples are 5 apart.’* Ask the student to shade, on the ruler, a gap that fits the log and is only 1 window long (window 15 alone). Then one that is 9 windows long (windows 11–19). Both fit.
- *‘1 window — only window 15 is blank.’* That is the shortest possible. Ask whether the log rules out window 14 being blank too. (No: window 14 was not sampled.)
- *‘Twice.’* Ask: ‘Twice, or at least twice?’ Leave the question on the board for Discussion 2.
- *‘We can't know anything.’* Too far the other way. Ask what the log *does* show for certain (A was not active at windows 15 and 35, and was active again at 20 and 40).

## Mini-Lesson (10 minutes)

Script: ‘When we have only the log, we answer with what the log can support. Three readings.’ Take the three readings in order on the printout, each with the window ruler: box the sampled windows, shade the unseen ones. ‘A gap seen at window 15 sits between the A samples at 10 and 20, so it lies somewhere in windows 11 to 19: at least 1 window, at most 9. Every A, no-A, A pattern in the log means at least one recurrence. And between any two neighbouring samples, 4 windows went unseen: a missed gap of up to 4 windows could hide in each.’ Then define *missed gap*.

### Worked example

Quinn's log, every 5 windows from window 5 (above). Windows are numbered 1, 2, 3 …; neither edition gives a window length, and this course uses none (classroom convention, not a manuscript value).

1. *Seen gaps.* Window 15: between A at 10 and A at 20, so within windows 11–19; 1 to 9 windows long. Window 35: between A at 30 and A at 40, so within windows 31–39; 1 to 9 windows long. (Within windows 11–19 there could even be two short gaps with A between them; the log cannot tell.)
2. *Fewest recurrences.* A (10), no A (15), A (20): at least one. A (30), no A (35), A (40): at least one more. **At least 2.**
3. *What could be hidden.* Between neighbouring samples, 4 unseen windows each (for example windows 6–9): a missed gap of up to 4 windows could lie in any of them, with a recurrence after it. Windows 1–4 were never looked at either.
4. *Bounded statement.* ‘In Quinn's log (every 5 windows from window 5), A was not active at windows 15 and 35. The gap at window 15 lies within windows 11–19 and is 1 to 9 windows long; the gap at window 35 lies within windows 31–39 and is 1 to 9 windows long. A came back at least twice. Gaps of up to 4 windows could lie between any two neighbouring samples, so the log cannot tell us how many gaps or recurrences there really were.’

### Non-example

‘The log shows A at windows 20, 25 and 30, so A was active without a break from window 20 to window 30.’

It reads like a fair summary of three A samples in a row. It is wrong because windows 21–24 and 26–29 were never looked at: a missed gap of up to 4 windows could lie in each. The log supports only "A was active at windows 20, 25 and 30".

## Workshop (18 minutes)

### Guided practice

Bram's log (printout), in pairs, 8 minutes. The first row of the table is done.

> *Bram Ostler runs the bike-hire hut at Larkfield Country Park. Sim A ‘the card reader will fail before closing time’. Log: every 4 windows from window 4.*

| Sampled window | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|
| Sim(t) | A | A | — | A | — | A |

| Seen gap at | A samples either side | Gap lies within windows | Length |
|---|---|---|---|
| 12 | 8 and 16 | 9–15 | 1 to 7 windows (given) |
| 20 | | | |

Then: *Fewest recurrences: __. Longest missed gap that could hide between two neighbouring samples: __ windows.* And the frame: *In Bram's log (every __ windows from window __), A was not active at windows __. The gaps lie within windows __ and __. A came back at least __ times. Gaps of up to __ windows could lie between neighbouring samples, so the log cannot show __.*

Expected: window 20 — between 16 and 24, within windows 17–23, 1 to 7 windows. Fewest recurrences 2. Longest missed gap 3 windows. Statement: ‘In Bram's log (every 4 windows from window 4), A was not active at windows 12 and 20. The gaps lie within windows 9–15 and 17–23, each 1 to 7 windows long. A came back at least twice. Gaps of up to 3 windows could lie between neighbouring samples, so the log cannot show how many gaps or recurrences there really were.’

### Independent application

Ines's log (printout), alone, 10 minutes.

> *Ines Calloway is the watch officer at Larkfield Fire Station. Sim A ‘the yard floodlight will flicker off during the evening drill’. The record has 48 windows; the log samples every 6 windows from window 6.*

| Sampled window | 6 | 12 | 18 | 24 | 30 | 36 | 42 | 48 |
|---|---|---|---|---|---|---|---|---|
| Sim(t) | A | — | — | A | A | — | A | — |

Tasks: (a) for each sample without A, give the range of windows in which its gap lies; (b) can the log tell whether windows 12 and 18 belong to one gap or to two? Explain; (c) the fewest recurrences the record must contain; (d) the longest missed gap that could hide between two neighbouring samples; (e) window 48 is the last window of the record — what can be said about A at the end? (f) write a bounded statement of three or four sentences.

Expected answers:
- (a) Windows 12 and 18: within windows 7–23. Window 36: within windows 31–41 (1 to 11 windows). Window 48: the gap began somewhere in windows 43–48 and runs to the end of the record.
- (b) No. A could have been active somewhere in windows 13–17. If one gap covered both samples, it was at least 7 windows long (windows 12–18) and at most 17 (windows 7–23); otherwise there were two or more shorter gaps.
- (c) 2 (by window 24 and by window 42).
- (d) 5 windows.
- (e) A was not active in the last window. A gap at the end of a record is not a recurrence, so no recurrence can be counted after window 42 from this log; A might have come back and gone again in windows 43–47 without the log showing it.
- (f) For example: ‘In Ines's log (every 6 windows from window 6), A was not active at windows 12, 18, 36 and 48. A came back at least twice, by window 24 and by window 42. The absences at windows 12 and 18 may be one gap of 7 to 17 windows or more than one shorter gap, and the gap at window 36 lies within windows 31–41. Gaps of up to 5 windows could hide between samples, so the true numbers of gaps and recurrences are unknown.’ Credit any statement that keeps to ranges and "at least", and names what could be hidden.

## Discussion (7 minutes)

1. ‘A student writes: "The gap at window 15 was 5 windows long, because the samples are 5 apart." What can the log actually support?’
   *Expected reasoning:* Only a range: at least 1 window (window 15 itself) and at most 9 (windows 11–19). A 1-window gap and a 9-window gap both produce exactly this log, so the log cannot choose between them. The interval tells us how far apart the samples are, not how long a gap was.
   *Common wrong answer:* ‘5 windows — that's the interval.’
   *Response:* On the ruler, shade window 15 alone, then windows 11–19. Ask which of the two drawings the log rules out. (Neither.) ‘If the log can't rule a drawing out, our sentence can't either.’
2. ‘Quinn's log shows two recurrences. Is "Quinn's simulation came back twice" a fair summary?’
   *Expected reasoning:* No. The log shows two; the record contains *at least* two. Missed gaps of up to 4 windows could hide more returns between samples. "The log shows two recurrences" or "A came back at least twice" is fair; "it came back twice" turns the log into the record.
   *Common wrong answer:* ‘Yes — that's what the data says.’
   *Response:* Ask: ‘What does the log show, and what does the record contain?’ Have the student rewrite the sentence with "at least" and add the reason in a clause. (Do not show or describe the full record: Lesson 22 returns to this sentence.)
3. ‘Is a range like "1 to 9 windows" a weak answer?’
   *Expected reasoning:* It is the strongest answer the log can support. A single number would claim more than the evidence shows: an overclaim, in Grade 6's word. A range is also useful: it shows how much a better schedule would need to narrow, which is Lesson 8.
   *Common wrong answer:* ‘Yes — proper scientists give exact numbers.’
   *Response:* Ask which exact number the log supports, and how the student would defend it to someone who drew the 1-window version. ‘Exactness the evidence does not have is not a strength.’

## Exit and Close (4 minutes)

**Exit ticket** — a log taken every 4 windows from window 4 to window 20: A, —, A, A, A.
1. Within which windows does the gap seen at window 8 lie, and how long could it be?
2. What is the fewest number of recurrences the record must contain?
3. How long could a missed gap between windows 12 and 16 be?

**Answers**
1. Within windows 5–11; 1 to 7 windows.
2. 1.
3. Up to 3 windows (windows 13–15).

Close: ‘A log can be read honestly, but it is only as good as its schedule. Next lesson: how often must we look to catch the gaps we care about — and what does looking more often cost?’ Step 3 of the Quarter 1 project can now be done.

## Support and extension

- **Support.** Print a window ruler under every log with the sampled windows boxed and the unseen windows shaded. For each sample without A, students put a finger on the nearest A sample to the left and to the right and read the range off the ruler between them. A card with the three sentence openings: "lies within windows … to …", "at least …", "could hide …".
- **Extension.** Build two different full records of 40 windows that both give exactly Quinn's log — one with exactly 2 recurrences and one with 5 — and say what the pair shows about "came back twice". (For example: A in every window except 15 and 35 gives 2; adding 1-window gaps at three unsampled windows, such as 7, 27 and 38, gives 5.)

## Homework notes

New case: Corran Hale, night porter at the Larkfield Hotel. Sim A ‘the lift will stick between floors before midnight’. Log every 4 windows from window 4 to window 36: A, A, —, A, A, —, —, A, A.

- **Task 1 (2 points).** Window 12: within windows 9–15, 1 to 7 windows long (1 point). Windows 24 and 28: within windows 21–31 — one gap of 5 to 11 windows, or more than one shorter gap (1 point; accept "within 21–31" without the lengths, but not a single length).
- **Task 2 (1 point).** At least 2 recurrences (by window 16 and by window 32).
- **Task 3 (2 points).** Rewrite of ‘Corran's simulation went away exactly twice, for 4 windows each time’. Model: ‘In Corran's log (every 4 windows from window 4), A was not active at windows 12, 24 and 28. The gap at window 12 lies within windows 9–15, and the absences at 24 and 28 lie within windows 21–31. A came back at least twice. Gaps of up to 3 windows could hide between samples, so the true number of gaps is not known.’ 1 point for ranges and "at least" in place of exact counts and lengths; 1 point for naming what the log could have missed. No credit for any single gap length.
