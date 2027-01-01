# Lesson 22 Printout — When an Assumption Fails
**Grade 8** · Contradiction and Limits · **Quarter 3** · **45 minutes**

Name: ______  Date: ______

## Opening problem

**Part A.** A notice on the Larkfield Halt display: **‘Every train today stopped at Larkfield Halt.’** Take each piece of news on its own. What happens to the notice?

(1) The 13:10 to Ashby ran straight through without stopping. ______________________

(2) The afternoon page of the stopping list is missing. The morning page shows every train stopping. ______________________

(3) The station café closed early. ______________________

## Key idea

- **collapses** — Said of a claim that cannot be kept at all once an assumption fails.
- **narrows** — Said of a claim that can be kept only in a smaller form once an assumption fails.
- A claim still true exactly as worded **survives**.

**The consequence check** (classroom convention, not a manuscript value; use it the same way every time)
1. With everything now known, is the claim still true exactly as worded? → **survives**.
2. If not: do the new facts mark out a part where it still holds — the windows still seen or still trusted, or the cases where a condition it never stated is met? → **narrows**. Keep the claim's own words and write that limit in.
3. Otherwise → **collapses**: the new facts show it false, or all of it lay in what was lost.

Guard rails: a limit chosen only to rescue the claim does not count. Changing the claim's words (‘exactly twice’ → ‘at least twice’) makes a new claim, not a narrowed one.

**Sampling rule (ii)** (classroom convention, not a manuscript value): a gap shorter than the sampling interval may be missed.

**Why lost or untrusted windows matter in TFL:**
- "For the loop to remain meaningfully interpretable, some way of tracing active simulation, ambiguity-sensitive response, and affective intensity must remain available in principle." (Core 3.3)
- "The active simulation must remain identifiable so later cycles can be compared against it." (Core 3.4, "Simulation coding" row)

## Worked example

**Part B — fully worked.** Quinn Abara's **full record**, Larkfield Halt (Sim A: ‘the 07:52 will arrive on time’). Her log sampled every 5 windows from window 5; those windows are in bold.

| Windows | Sim(t), window by window |
|---|---|
| 1–10 | A A A A **A** A A A A **A** |
| 11–20 | A A — — **—** — A A A **A** |
| 21–30 | A A — — **A** A A A A **A** |
| 31–40 | A A — — **—** — — A A **A** |

A in 29 windows; gaps in 13–16 (4 windows), 23–24 (2) and 33–37 (5); returns at 17, 25 and 38. The gap in 23–24 lies between the samples at 20 and 25: the log missed it. **The assumption ‘the log caught every gap’ has failed.**

| Pim's claim | Check against the full record | Outcome |
|---|---|---|
| (1) ‘Quinn's simulation came back exactly twice.’ | three returns (17, 25, 38); nothing lost | **collapses** |
| (2) ‘It came back at least twice.’ | three returns | **survives** |
| (3) ‘Every break was under 5 windows.’ | the break in 33–37 is 5 windows; the whole record is seen | **collapses** |
| (4) ‘It came back exactly twice in the sampled windows.’ | A at 10, dash at 15, A at 20; A at 30, dash at 35, A at 40 | **survives** |
| (5) ‘A was active in most of the morning.’ | 29 of 40 windows | **survives** |

Not a narrowing: ‘(1) narrows to “at least twice”’. That changes the claim's words, so it is a new claim.

**Part C — partly completed.** Marek Doyle, Larkfield Lock, Saturday. Sim A: ‘the *Heron* will come round the bend next’. E(t) is coded from 0 (no affective intensity) to 10 (very high); the manuscripts give no scale (classroom convention, not a manuscript value).

| Window | Input(t) | Sim(t) | Match | E(t) (persistence only) |
|---|---|---|---|---|
| 1 | an engine note from the north | A | agrees | 5 |
| 2 | mist on the water at the bend | A | unclear | 5 |
| 3 | the Ashby keeper radios: the *Heron* has stopped at the water point | A | contradicts | 6 |
| 4 | Marek winds the gate paddles shut | — | — | 3 |
| 5 | an engine note again from the north | A | unclear | 5 |
| 6 | a horn beyond the willows | A | agrees | 6 |
| 7 | ripples reach the lock gate | A | unclear | 6 |
| 8 | a dog barks on the towpath | A | unclear | 6 |
| 9 | a canoe club's trailer pulls into the car park | A | unclear | 5 |
| 10 | a hire boat, not the *Heron*, rounds the bend | A | contradicts | 6 |
| 11 | the hire boat's crew wave | A | unclear | 6 |
| 12 | an engine note from the north | A | agrees | 6 |

*The news.* One volunteer coded Sim(t) for windows 1–8. A second volunteer coded windows 9–12, and afterwards said she had written A for anything Marek said about boats, the *Heron* or not. Nothing else on the sheet is in doubt.

| Claim (from the lock's notice board) | Still true as worded? What part do the new facts mark out? | Outcome (and narrowed claim) |
|---|---|---|
| (a) ‘Marek's simulation was active in every window from 5 to 12.’ | windows 5–8 trusted, all A; 9–12 untrusted | narrows: ‘Marek's simulation was active in every window from ___ to ___.’ |
| (b) ‘It was let go after the contradiction in window 3 and came back at window 5.’ | | |
| (c) ‘It was kept after the contradiction in window 10.’ | | |
| (d) ‘It came back once on Saturday.’ | | |

## Practice

Frame:

> Still true as worded? ______. Do the new facts mark out a part where it holds? ______. So it ______. Narrowed claim: ‘______’.

## On your own

**Part D.** The Clock Tower Friends' newsletter wrote four claims about Hester Vale's Wednesday chime simulation (Sim A: ‘the 3 o'clock chime will stick on the second stroke’) from her log, sampled every 3 windows from window 3:

| Window | 3 | 6 | 9 | 12 | 15 |
|---|---|---|---|---|---|
| Sim(t) | A | — | A | A | A |

Then Hester's full sheet was found. Windows 1 and 2 are smudged and cannot be read:

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sim(t) | ? | ? | A | A | A | — | A | A | A | — | — | A | A | A | A |

| Newsletter claim | Window evidence | Outcome (and narrowed claim) |
|---|---|---|
| (a) ‘Hester's simulation came back exactly once.’ | | |
| (b) ‘It was active in every window from 12 to 15.’ | | |
| (c) ‘It was active in every window from 7 to 12.’ | | |
| (d) ‘It was active in every window from 1 to 5.’ | | |

Which assumption of the newsletter failed? ______________________________

## Exit ticket

1. Claim: ‘Elif's frost simulation was active in every window from 1 to 10.’ News: the page with windows 6–10 is lost; windows 1–5 all show A. Survives, narrows or collapses? Write what is left.

______________________________________________

2. Then the lost page is found: window 8 shows —. What happens to the original claim now?

______________________________________________
