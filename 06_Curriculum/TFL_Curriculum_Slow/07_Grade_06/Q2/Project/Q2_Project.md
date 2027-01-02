# Quarter 2 Project — The Cliff Lift Window Report
**Grade 6** · Naming The System · **Quarter 2** · **25 points**

Name: ______________________  Date set: Lesson 9  Due: at the Q2 test (after Lesson 16)

## The task in plain words

The Harbourtown Cliff Lift is a little railway. It carries people up the cliff from the harbour to the Upper Town. Merryn runs for it just as the departure chime sounds.

You will:
- turn a 5-second timeline into windows;
- keep how often the record updates apart from how long Merryn's expectation lasts;
- put one window's steps in Core 2.2's order;
- explain how one window's outcome shapes the next;
- correct a classmate's claim about window length.

You will learn what you need lesson by lesson: Parts A and B after Lessons 11–12, Part C after Lesson 13, Part D after Lesson 14, Part E after Lesson 15. Work on each part after the lesson that teaches it.

## The material (invented)

**Timeline: Merryn at the Cliff Lift's lower station**

| Time | What happens |
|---|---|
| 0.0 s | Merryn is running along the lower-station platform. The open doors of the car are about 37 m ahead. |
| 1.4 s | The departure chime sounds; the doors are about 30 m ahead. Merryn's Sim(t) *the doors will close before I reach them* becomes active. |
| 2.6 s | Merryn slows from a run to a jog. |
| 4.4 s | Merryn's Sim(t) *the doors will close before I reach them* stops being active. It is replaced by *I will wait on the bench for the next car*. |
| 5.0 s | Merryn stops beside the platform bench. |

So the Sim(t) *the doors will close before I reach them* is active from 1.4 s until 4.4 s.

**Five cards for the window in which the chime sounds** (shuffled)

- **J.** Merryn's F(t): chime now, the doors shut about 4 s after the chime, still about 30 m to run, doors expected to shut before I get there — ready to give up the run.
- **K.** Merryn's Minfo(t): the doors shut about 4 seconds after the chime.
- **L.** Merryn's E(t): high (classroom convention, not a manuscript value).
- **M.** Merryn's Input(t): the departure chime sounds; the open doors are about 30 m ahead.
- **N.** Merryn's Sim(t): the doors will close before I reach them.

**The next window, briefly:**
- Input(t): *the chime is still sounding; the doors are still open, a little closer*.
- Minfo(t): *the next car leaves about ten minutes after this one*.
- Sim(t): *the doors will close before I reach them*.
- F(t): *chime still sounding, next car in about ten minutes, doors still shutting before I get there — ease off soon*.

**A classmate's claim**

> Merryn's expectation lasted 3 seconds, so TFL's window must be 3 seconds long: one expectation, one window.

**Passages you may use:** the passage sheet from Lesson 15 (Core 2.1, 2.2, 3.4, 4.6, 5.4; Exploratory 3.2), and Core 2.3: "Its role is restricted to determining whether simulated content remains active across temporal windows or is released, replaced, or allowed to decay."

## Steps

**Part A — Counting windows.**
1. How many windows are in the whole 5-second timeline at 200 ms (classroom convention, not a manuscript value)?
2. How many at 250 ms (classroom convention, not a manuscript value)?
3. At 200 ms, which window does the chime sound in? Which is the last window in which the Sim(t) is active? Show the division for each. Use Lesson 11's edge rule:
   - Window *n* runs from (*n* − 1) × 0.2 s up to *n* × 0.2 s. It does not include the time *n* × 0.2 s itself.
   - A moment exactly on an edge belongs to the window that starts there.
   - A stretch that runs until an edge time ends in the window that finishes there.

**Part B — Update rate and content duration.**
4. How long was the Sim(t) active, in seconds? In windows at 200 ms (show the inclusive count)? How many windows' worth of time is it at 250 ms (time ÷ window length)?
5. What is the update rate under each convention?
6. In two or three sentences, explain why the update rate and the content duration are different quantities, using Merryn's numbers.

**Part C — Inside one window.**
7. Put cards J–N in Core 2.2's order and label each with its step ("sensory evidence is sampled" and so on).
8. Mark the card that is registered but not integrated, and give the section that says so.

**Part D — F(t) becomes the prior.**
9. Write one paragraph (four to six sentences) on how F(t) in the chime window shapes the next window. Point to the exact entries, quote their words, and cite a Core section.

**Part E — Correct the claim.**
10. Carry out a source check of the classmate's claim (split it, judge each part, give evidence with sections).
11. Write a corrected version in two or three sentences.

## What to hand in

One report with five headed parts (A–E). Include the working for every calculation, the ordered card table, the paragraph and the correction. Every number the manuscripts do not give needs the label ‘(classroom convention, not a manuscript value)’ the first time you use it.

## What is never scored

Handwriting, drawing, decoration or length beyond what the steps ask; whether you think TFL is a good account; whether Merryn ‘really’ missed the car. Nothing in this project asks about you, and do not add any personal information.
