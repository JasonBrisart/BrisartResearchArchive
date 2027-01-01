# Lesson 11 — Counting Windows
**Grade 6** · Naming The System · **Quarter 2** · **45 minutes**

| | |
|---|---|
| **Question** | How many windows fit in a stretch of time, and what happens to the count if the convention changes? |
| **By the end** | Students convert a time into seconds, divide by a labelled window length to get a window count, say which window holds a given moment using the edge rule, and redo a count under a second convention, explaining what changed and what did not. |
| **Source** | Core 2.1 Core Variables (windows as "bounded cycles of updating", no length); the 200 ms and 250 ms window lengths are classroom conventions from Lesson 10 |
| **Before** | [Lesson 10 — Classroom Conventions](Lesson_10_Classroom_Conventions.md) |
| **After** | [Lesson 12 — Update Rate Is Not Duration](Lesson_12_Update_Rate_Is_Not_Duration.md) |
| **Student material** | [Printout](Printouts/Lesson_11_Printout.md) · [Homework](Homework/Lesson_11_Homework.md) |
| **Materials** | Printout (event table, timeline strip marked 0.0–2.0 s in 0.2 s steps, two-convention comparison table); calculators optional; for the optional demonstration only: a ramp (a board on two books), a ball and a stopwatch |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Once a window length has been chosen and labelled, a stretch of time can be turned into a number of windows.

Term taught today:
- **window count** — the number of windows in a stretch of time under a stated convention: time ÷ window length.

Three habits make the arithmetic safe:
1. **Same units first.** Write the window length in seconds: 200 ms = 0.2 s; 250 ms = 0.25 s. Write the stretch of time in seconds: 7 minutes = 420 s.
2. **Divide.** Window count = time ÷ window length.
3. **Say the convention with the answer.** ‘10 windows at 200 ms (classroom convention, not a manuscript value)’. A count without its convention means nothing, because the manuscripts give no length (Core 2.1).

Numbering windows. With 200 ms (classroom convention, not a manuscript value), window 1 covers 0.0–0.2 s, window 2 covers 0.2–0.4 s, and window *n* covers (*n* − 1) × 0.2 s to *n* × 0.2 s. Each window **includes its start time and stops just before its end time**, so a moment exactly on an edge belongs to the window that **starts** there. This **edge rule** is our classroom convention, not a manuscript value, and every lesson, key and project this year uses it:

- **Which window holds a moment?** Divide the time by 0.2, keep only the whole-number part, then add 1. 1.3 s: 1.3 ÷ 0.2 = 6.5 → 6 → **window 7** (1.2–1.4 s). Edge case, 1.6 s: 1.6 ÷ 0.2 = 8 → 8 → **window 9** (1.6–1.8 s): 1.6 s is the start of window 9, not the end of window 8.
- **Which is the last window of a stretch?** If the stretch runs *until* an edge time, it ends in the window that finishes there: divide the end time by 0.2 and do **not** add 1. If the end time is not on an edge, use the first rule. Example: a Sim(t) active from 1.6 s until 3.6 s starts in window 9 and ends in window 3.6 ÷ 0.2 = **18** (3.4–3.6 s); 18 − 9 + 1 = 10 windows, which agrees with 2.0 s ÷ 0.2 = 10.

The point of the second convention. Redoing every count at 250 ms (classroom convention, not a manuscript value) shows that the count is a fact about our choice as much as about the event. The event's length in seconds stays the same; the account of what happened stays the same; only the number of windows moves. That is the misunderstanding this lesson exists to prevent: treating ‘10 windows’ as something measured in the character, when it is the result of dividing by a number we picked.

All values used today (checked):

| Event | Time in seconds | At 200 ms | At 250 ms |
|---|---|---|---|
| Striker's run-up as Bram watches | 2 s | 10 | 8 |
| Wren's amber light | 3 s | 15 | 12 |
| Mara's wait at Pier Road (7 minutes) | 420 s | 2,100 | 1,680 |
| One 45-minute school lesson | 2,700 s | 13,500 | 10,800 |

## Opening Problem (6 minutes)

Board: *Bram watches the striker's run-up. It lasts 2 seconds. How many windows is that?*

Give students one minute to write an answer. Then take answers.

Likely answers and responses:
- *‘10.’* — Ask: ‘Where did the 10 come from?’ Usually: ‘200 ms each’. Good — then the answer is ‘10 windows **at our 200 ms convention**’. Without that, the answer is not complete.
- *‘You can't say.’* — Exactly right as a first answer: Lesson 9 showed the manuscripts give no length. Follow with: ‘What would you need?’ A chosen window length.
- *‘2,000 windows’* or *‘0.01’* — a units slip (2 ÷ 200 or 2000 ÷ 1). Keep it on the board: it becomes the non-example.

## Mini-Lesson (10 minutes)

Script:

> We can't count windows without a window length, and the manuscripts don't give one. So we use our labelled convention. Today you'll learn one rule — window count equals time divided by window length — and one habit: always say which convention you used.

Write the definition of **window count** and the three habits.

### Worked example

Bram watches the striker's run-up: 2 s.

1. Same units: the window length is 200 ms (classroom convention, not a manuscript value) = 0.2 s. The time is already in seconds: 2 s.
2. Divide: 2 ÷ 0.2 = 10.
3. Answer with the convention: **10 windows at 200 ms (classroom convention, not a manuscript value).**

Then show it on the timeline strip: windows 1 to 10 cover 0.0–2.0 s; window 10 is 1.8–2.0 s. Ask: ‘Which window holds the moment 1.3 s?’ 1.3 ÷ 0.2 = 6.5 → whole part 6 → add 1 → window 7 (1.2–1.4 s). Then the edge case: ‘Which window holds 1.6 s?’ 1.6 ÷ 0.2 = 8 → whole part 8 → add 1 → window 9 (1.6–1.8 s). Point to the strip: 1.6 s is where window 9 starts, and a moment on an edge belongs to the window that starts there. Write the edge rule on the board; the Q2 project uses it.

### Non-example

*2 seconds ÷ 200 = 0.01 windows.*

The numbers are right but the units are mixed: 2 is in seconds, 200 is in milliseconds. A run-up cannot contain one-hundredth of a window and also last 2 seconds. Fix: write both in seconds (2 ÷ 0.2) or both in milliseconds (2000 ÷ 200). Either gives 10.

## Workshop (18 minutes)

### Guided practice

Partly completed: **Wren's amber light lasts 3 s** (the Mill Road light; about 3 s, as in Quarter 1).

Printout frame:
- Same units: window length = ___ s; time = ___ s.
- Divide: ___ ÷ ___ = ___.
- Answer with the convention: ___ windows at ___ ms (classroom convention, not a manuscript value).

Expected: 0.2 s; 3 s; 3 ÷ 0.2 = 15; **15 windows at 200 ms (classroom convention, not a manuscript value).**

Then switch conventions together. ‘Another class uses 250 ms. Redo the run-up and the amber light.’ Run-up: 2 ÷ 0.25 = 8. Amber: 3 ÷ 0.25 = 12. Fill the first two rows of the comparison table and ask: ‘Which numbers moved? Which did not?’ The counts changed; the run-up still took 2 s and the light was still amber for 3 s.

**Optional class demonstration (unscored, needs teacher approval).** Roll a ball down a ramp made from a board on two books; one student times it with a stopwatch; the class converts the shared time to windows at both conventions. This is a non-personal classroom event. Use the measured time only for practice: nothing is recorded about any student, and the result is not scored.

### Independent application

1. **Mara's wait.** Mara waits 7 minutes at the Pier Road stop for the number 12 bus. Find the window count at 200 ms and at 250 ms.
2. **A 45-minute lesson.** Find the window count at 200 ms and at 250 ms.
3. **Which window?** At 200 ms, which window holds the moment 2.5 s after Bram's run-up began?
4. **What moved?** In one sentence: when the convention changed from 200 ms to 250 ms, what changed and what did not?

Expected answers:
1. 7 × 60 = 420 s. 420 ÷ 0.2 = **2,100 windows**; 420 ÷ 0.25 = **1,680 windows**. Common error: 7 ÷ 0.2 = 35 (forgot to convert minutes).
2. 45 × 60 = 2,700 s. 2,700 ÷ 0.2 = **13,500**; 2,700 ÷ 0.25 = **10,800**.
3. 2.5 ÷ 0.2 = 12.5 → whole part 12 → add 1 → **window 13** (2.4–2.6 s). (The run-up has ended by then; the window still exists on the timeline.)
4. The number of windows changed because we divided by a different chosen length; the time in seconds and the events in the account did not change.

## Discussion (7 minutes)

1. **‘Mara waited 2,100 windows or 1,680 windows. Which is true?’**
   *Expected reasoning:* Neither is a fact about Mara; each is true only under its stated convention. The fact in the account is 7 minutes.
   *Common wrong answer:* ‘2,100, because 200 ms is our number.’
   *Response:* ‘Our number is our choice. If the other class's choice is no worse, can ours be more true?’

2. **‘Does a bigger window count mean more was going on?’**
   *Expected reasoning:* No. A bigger count can come from a longer event or from a shorter chosen window. The same 3-second amber light gives 15 or 12.
   *Common wrong answer:* ‘15 windows means Wren thought more.’
   *Response:* Show the same event giving two counts.

3. **‘Why convert minutes to seconds before dividing?’**
   *Expected reasoning:* The window length is in seconds, and dividing quantities in different units gives a meaningless number (the 7 ÷ 0.2 = 35 slip). Strong answers name the slip.
   *Common wrong answer:* ‘It doesn't matter, you get the same answer anyway.’
   *Response:* Work both on the board — 7 ÷ 0.2 = 35 and 420 ÷ 0.2 = 2,100 — and ask: ‘Which one is the number of 0.2-second windows in 7 minutes? Count how many seconds 35 windows would cover.’ (7 s, not 7 minutes.)

## Exit and Close (4 minutes)

**Exit ticket**
1. A 5-second event. How many windows at 200 ms (classroom convention, not a manuscript value)?
2. The same event at 250 ms (classroom convention, not a manuscript value)?
3. Which window holds the moment 0.9 s at 200 ms?

**Answers**
1. 5 ÷ 0.2 = 25 windows.
2. 5 ÷ 0.25 = 20 windows.
3. 0.9 ÷ 0.2 = 4.5 → whole part 4 → add 1 → window 5 (0.8–1.0 s).

Closing sentence: ‘A window count is time divided by a chosen window length, so it always travels with its convention.’ Next lesson asks a different question about the same timelines: not how many windows there are, but how long one expectation lasts.

## Support and extension

- **Support.** Give students a units strip to cut out: ‘1 minute = 60 s · 200 ms = 0.2 s · 250 ms = 0.25 s’. For division by 0.2, show the shortcut ‘÷ 0.2 is the same as × 5’ and for ÷ 0.25 "× 4" — then check one example by long division so the shortcut is not magic. Students who lose track of window numbers use the printed timeline strip and count boxes; for the edge rule, they put a finger on the edge time and read the window to its *right*.
- **Extension.** Another class chose 300 ms (classroom convention, not a manuscript value). Mara's 420-second wait gives 420 ÷ 0.3 = 1,400 windows. Students then try 7 seconds at 300 ms: 7 ÷ 0.3 = 23.33… Ask: what does a part-window mean? Expected reasoning: the event ends partway through window 24; a count of ‘about 23⅓’ tells us the event does not line up with window edges. Our edge rule (Lesson 11, a classroom convention) says the end falls in window 24, but the count is still only 23⅓ windows' worth; neither the rule nor the count comes from the manuscripts.

## Homework notes

New invented cases: Kofi sprints from the umpire's chair to the net in 3 s; Tam waits 9 s in the dark for the ‘lights up’ cue.

- **Task 1 (2 points).** At 200 ms: Kofi 3 ÷ 0.2 = **15 windows** (1 point); Tam 9 ÷ 0.2 = **45 windows** (1 point).
- **Task 2 (2 points).** At 250 ms: Kofi 3 ÷ 0.25 = **12** (1 point); Tam 9 ÷ 0.25 = **36** (1 point). Carry forward a consistent units error once: if Task 1 used 3 ÷ 200, mark Task 2 for method only.
- **Task 3 (1 point).** At 200 ms, 3.7 ÷ 0.2 = 18.5, so the moment 3.7 s into Tam's wait is in **window 19** (3.6–3.8 s). Accept ‘window 19’ with or without the interval; ‘window 18’ (rounding down the division) earns 0.
