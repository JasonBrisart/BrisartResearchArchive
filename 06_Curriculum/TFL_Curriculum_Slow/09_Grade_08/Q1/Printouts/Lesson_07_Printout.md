# Lesson 7 Printout — Reading a Sampled Log
**Grade 8** · Contradiction and Limits · **Quarter 1** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

Quinn Abara is the station assistant at Larkfield Halt. Sim A ‘the 07:52 will arrive on time’. Her record has 40 windows; this log samples every 5 windows from window 5.

| Sampled window | 5 | 10 | 15 | 20 | 25 | 30 | 35 | 40 |
|---|---|---|---|---|---|---|---|---|
| Sim(t) | A | A | — | A | A | A | — | A |

For how many windows was Quinn's simulation not active around window 15? How many times did it come back?

______________________________________________________________________

______________________________________________________________________

## Key idea

**Missed gap**: a gap that lies wholly between two sampled windows, so the sampled log cannot show it.

**Reading a log** (classroom conventions, not manuscript values; the interval is k):
1. **Where a seen gap lies** — rule (iv): a gap seen at one sample between two A samples at windows p and q lies within windows p + 1 to q − 1. It is at least 1 window and at most q − p − 1 windows long. If several samples in a row lack A, the log cannot say whether they belong to one gap or more.
2. **Fewest recurrences**: each time the log shows A, then samples without A, then A again, the record has at least one recurrence. The record has *at least* that many.
3. **What could be hidden**: between neighbouring samples lie k − 1 windows nobody looked at, so a missed gap of up to k − 1 windows could hide there. So could anything before the first sample.

A **bounded statement** from a log says which windows were sampled, gives ranges and "at least" instead of single numbers, and names what could be hidden.

## Worked example — Quinn's log

Window ruler (sampled windows in brackets; the others were not looked at):

1 2 3 4 **[5]** 6 7 8 9 **[10]** 11 12 13 14 **[15]** 16 17 18 19 **[20]** 21 22 23 24 **[25]** 26 27 28 29 **[30]** 31 32 33 34 **[35]** 36 37 38 39 **[40]**

1. Gap seen at window 15: between A at 10 and A at 20 → within windows **11–19**, **1 to 9** windows long. Gap seen at window 35: within windows **31–39**, **1 to 9** windows long.
2. A, no A, A twice → **at least 2** recurrences.
3. 4 unseen windows between neighbouring samples → a missed gap of **up to 4** windows could hide in each; windows 1–4 were never looked at.
4. Bounded statement: ‘In Quinn's log (every 5 windows from window 5), A was not active at windows 15 and 35. The gap at window 15 lies within windows 11–19 and is 1 to 9 windows long; the gap at window 35 lies within windows 31–39 and is 1 to 9 windows long. A came back at least twice. Gaps of up to 4 windows could lie between any two neighbouring samples, so the log cannot tell us how many gaps or recurrences there really were.’

**Not like this:** ‘The log shows A at windows 20, 25 and 30, so A was active without a break from window 20 to window 30.’ Windows 21–24 and 26–29 were never looked at.

## Practice (with your partner) — Bram's log, partly completed

Bram Ostler runs the bike-hire hut at Larkfield Country Park. Sim A ‘the card reader will fail before closing time’. Log: every 4 windows from window 4.

| Sampled window | 4 | 8 | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|
| Sim(t) | A | A | — | A | — | A |

| Seen gap at | A samples either side | Gap lies within windows | Length |
|---|---|---|---|
| 12 | 8 and 16 | 9–15 | 1 to 7 windows |
| 20 | | | |

Fewest recurrences: ______  Longest missed gap that could hide between two neighbouring samples: ______ windows

*In Bram's log (every __ windows from window __), A was not active at windows __. The gaps lie within windows __ and __. A came back at least __ times. Gaps of up to __ windows could lie between neighbouring samples, so the log cannot show ______________.*

______________________________________________________________________

______________________________________________________________________

## On your own — Ines's log

Ines Calloway is the watch officer at Larkfield Fire Station. Sim A ‘the yard floodlight will flicker off during the evening drill’. The record has 48 windows; the log samples every 6 windows from window 6.

| Sampled window | 6 | 12 | 18 | 24 | 30 | 36 | 42 | 48 |
|---|---|---|---|---|---|---|---|---|
| Sim(t) | A | — | — | A | A | — | A | — |

(a) For each sample without A, give the range of windows in which its gap lies.

______________________________________________________________________

(b) Can the log tell whether windows 12 and 18 belong to one gap or to two? Explain.

______________________________________________________________________

(c) What is the fewest number of recurrences the record must contain? ______

(d) How long could a missed gap between two neighbouring samples be? ______

(e) Window 48 is the last window of the record. What can be said about A at the end?

______________________________________________________________________

(f) Write a bounded statement of three or four sentences.

______________________________________________________________________

______________________________________________________________________

______________________________________________________________________

## Exit ticket

A log taken every 4 windows from window 4 to window 20: A, —, A, A, A.

1. Within which windows does the gap seen at window 8 lie, and how long could it be? ______________

2. What is the fewest number of recurrences the record must contain? ______

3. How long could a missed gap between windows 12 and 16 be? ______
