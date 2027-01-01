# Lesson 4 Printout — Persistence or Recurrence
**Grade 8** · Contradiction and Limits · **Quarter 1** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

Elif Sander keeps Copse Lane Orchard. A = ‘frost will form on the low rows before dawn’. B = ‘the cider press needs oiling’.

| Window | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Strip X | A | A | A | A | A | A |
| Strip Y | A | A | B | B | A | A |

In which strip did the frost expectation stay all along, and in which did it go and come back?

______________________________________________________________________

If someone told you only what Elif expected in windows 1 and 6, could you tell the strips apart?

______________________________________________________________________

## Key idea

- **Persistence**: a simulation staying active from one window into the next.
- **Persistence run**: the number of consecutive windows in which the same identifiable Sim(t) stays active.
- **Gap**: one or more consecutive windows in which a simulation that was active before is not active.
- **Recurrence**: the same identifiable simulation becoming active again after a gap (our working definition; the manuscripts do not define the word exactly).

The Core uses the word: "Cognitive continuity corresponds to the persistence, recurrence, and resolution of content-identifiable simulations within this closed-loop structure." (Core Abstract). It does not say exactly what counts as a recurrence, so the course fixes the definition above.

The Exploratory Edition uses the word more loosely. It says a loop is stable when "its content recurs across cycles without meaningful change" (Exploratory 3.4) — with no gap mentioned. (For the discussion.)

**Counting conventions** (classroom conventions, not manuscript values)
- Count windows inclusively: windows 4–6 are 3 windows.
- A recurrence needs A, then a gap of at least one window, then A.
- A gap at the end of a record is not a recurrence.
- A window with A′, B or — is a window in which A is **not** active.
- A window before A is first active is not a gap.

## Worked example — Elif's frost night

Windows are numbered 1, 2, 3 …; neither edition gives a window length, and this course uses none. E(t) is coded from 0 (no affective intensity) to 10 (very high); the manuscripts give no scale. (Classroom conventions, not manuscript values.)

| Window | Input(t) | Sim(t) | Match | E(t) (persistence only) |
|---|---|---|---|---|
| 1 | the thermometer by the low rows reads 3 °C and is falling | A | agrees | 6 |
| 2 | the sky is clear and the air is still | A | agrees | 6 |
| 3 | a light breeze moves through the blossom | A | unclear | 6 |
| 4 | the press handle squeaks as Elif passes the shed | B | agrees | 4 |
| 5 | a dry, rusty patch shows on the press screw | B | agrees | 3 |
| 6 | the oil can on the shed shelf is empty | B | unclear | 3 |
| 7 | back at the low rows, the thermometer reads 1 °C | A | agrees | 6 |
| 8 | thick cloud covers the sky; the thermometer climbs to 4 °C | A | contradicts | 7 |
| 9 | a fox crosses the bottom of the orchard | — | — | 5 |
| 10 | the cloud breaks; stars show over the low rows | A | agrees | 6 |
| 11 | the thermometer reads 0 °C | A | agrees | 7 |
| 12 | white crystals form on the grass between the low rows | A | agrees | 5 |

The ruler:

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sim(t) | A | A | A | B | B | B | A | A | — | A | A | A |
| Ruler | run | run | run | gap | gap | gap | run | run | gap | run | run | run |

- Persistence runs of A: windows 1–3 (**3**), 7–8 (**2**), 10–12 (**3**).
- Gaps: windows 4–6 (**3** windows), window 9 (**1** window).
- Recurrences: window 7 and window 10 — **2**.
- The contradiction in window 8 is followed by "—" in window 9: the outcome is *let go*. A's return in window 10 is a recurrence; it does not change that outcome.

**Not like this:** ‘A was active in windows 1 and 2, so it recurred in window 2.’ There is no gap between windows 1 and 2. A stayed active: that is persistence, part of one run of 3.

## Practice (with your partner) — Agnes's strip, partly completed

Agnes Thorley runs the fruit stall at Larkfield Saturday Market. Sim A ‘the cherries will sell out before noon’; Sim B ‘the plum crates will need restacking’.

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Sim(t) | A | A | — | — | A | B | A | A | A | — |
| Ruler | run | run | gap | gap | | | | | | |

*Run of A in windows __ to __ (length __).*

*Gap in windows __ to __ (length __).*

*Recurrence at window __, after a gap of __.*

Runs of A: ______________________________________________

Gaps: __________________________________________________

Recurrences: ____________________________________________

Is window 10 a recurrence? Why or why not? ________________________________

## On your own — Levi's strip

Levi Brannock is a kennel hand at Larkfield Dog Rescue. Sim A ‘the vet's van will come before the dogs' afternoon walk’; A′ ‘the vet's van will come after the afternoon walk’; B ‘the new spaniel will need a bath’.

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sim(t) | — | A | A | B | A | A | A | — | — | A | A′ | A | A | — |
| Ruler | | | | | | | | | | | | | | |

(a) Fill in the ruler.

(b) Give every persistence run of A, with its windows and length.

______________________________________________________________________

(c) How many recurrences are there? At which windows?

______________________________________________________________________

(d) Why is window 1 not a gap? Why is window 11 a gap, even though Levi was still expecting something about the van?

______________________________________________________________________

______________________________________________________________________

## Exit ticket

1. Strip: A — A A B A. Give each persistence run of A and the number of recurrences.

______________________________________________________________________

2. A record ends … A A — —. Is there a recurrence at the end? Why or why not?

______________________________________________________________________

3. Write the course's definition of a gap.

______________________________________________________________________
