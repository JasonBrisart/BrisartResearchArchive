# Lesson 16 — Windows In Other Systems
**Grade 6** · Naming The System · **Quarter 2** · **45 minutes**

| | |
|---|---|
| **Question** | How is TFL's window different from cycles in systems whose length is stated? |
| **By the end** | For three invented systems, students find the cycle length, who states it, the update rate and the number of cycles in one event; then fill the same row for TFL and explain why its cycle length is ‘not given — convention only’. |
| **Source** | Core 2.1 Core Variables; Core 3.4 Variable Closure and Boundary Conditions (Temporal cycle row) |
| **Before** | [Lesson 15 — Evaluating A Window Claim](Lesson_15_Evaluating_A_Window_Claim.md) |
| **After** | [Lesson 17 — The Identifiability Rule](../Q3/Lesson_17_The_Identifiability_Rule.md) |
| **Student material** | [Printout](Printouts/Lesson_16_Printout.md) · [Homework](Homework/Lesson_16_Homework.md) |
| **Materials** | Printout (three ‘system cards’ with the invented facts below; the five-column comparison table with a TFL row; the borrowing non-example) |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Many systems update in cycles. In most of them someone has set the cycle length and written it down: a weather station is set to log every 10 minutes; a video game is built to draw 30 frames per second; a traffic light is timed to a 90-second cycle. In those systems the cycle length is **stated** — it is a fact about the system, and you can look it up.

TFL also runs in cycles (Core 2.1: "bounded cycles of updating"; Core 3.4: "Processing unfolds in repeatable bounded cycles."). But nobody has stated its length: neither edition gives one. Our 200 ms is a classroom convention. So TFL's cycle length has a different **status** from the others: not a stated fact, but our labelled choice.

Everything else students learned this quarter transfers:
- update rate and the duration of one event are different quantities in every system (Lesson 12);
- an event can last many cycles (a 5-second jump in a game = 150 frames) — or, in some systems, less than one cycle (the 3-second amber light is a part of one 90-second light cycle);
- counting cycles in an event is time ÷ cycle length (Lesson 11).

The misunderstanding this lesson exists to prevent: **borrowing** — taking a stated cycle length from another system and treating it as TFL's (‘games run at 30 frames per second, so a TFL window is 1/30 of a second’). A comparison can show what a cycle *is*; it cannot supply a number the manuscripts do not give.

A teacher note on the amber light: in our TFL records, the shortest content duration we can record is one window (Lesson 12). The traffic light shows a system where something lasts less than a cycle. Whether anything like that happens in TFL is a question the manuscripts do not answer and our records cannot show. Do not let the class settle it.

Values used today (checked):

| System | Cycle length | Update rate | One event | Cycles in that event |
|---|---|---|---|---|
| Harbourtown weather station | 10 minutes (stated) | 6 logs per hour | 2-hour storm | 12 logs |
| Tide Runner video game | 1/30 s (30 frames per second, stated) | 30 frames per second | 5-second jump | 150 frames |
| Mill Road traffic light | 90 s full cycle (stated) | 40 cycles per hour | amber phase, about 3 s | less than one cycle (part of one) |
| TFL | not given in either edition; 200 ms is our classroom convention | 5 windows per second under the convention | Bram's Sim(t), windows 4–10 | 7 windows (1.4 s under the convention) |

## Opening Problem (6 minutes)

Three system cards (printout):

- **Weather station.** *The Harbourtown weather station on the harbour wall records wind, rain and pressure once every 10 minutes (station settings sheet).*
- **Video game.** *The Tide Runner video game draws 30 frames every second (game settings menu).*
- **Traffic light.** *The Mill Road crossing light runs a full green–amber–red cycle every 90 seconds (Harbourtown traffic office timing plan).*

Question: ‘For each system, how do we know how long one cycle is?’

Likely answers and responses:
- *‘It says so on the card.’* — Yes, and *who* says so: the station's settings, the game's makers, the traffic office. Write ‘stated by …’ on the board.
- *‘You could time it.’* — True for these three: you could check the station's log times or count a light's cycle with a stopwatch. Ask: ‘Could you time a TFL window?’ Nobody in the class can, and the manuscripts give no length.
- *‘Same as TFL — 200 ms.’* — Ask who stated the 200 ms. (We did.)

## Mini-Lesson (10 minutes)

Script:

> Today we compare TFL with systems that also run in cycles. For each one we ask the same five questions: how long is a cycle, who says so, how often does it update, how long is one event, and how many cycles does that event take. The most important column is the second one: who says so.

Put up the empty comparison table (five columns: cycle length · stated by · update rate · one event · cycles in that event).

### Worked example

Weather station.
1. Cycle length: 10 minutes.
2. Stated by: the station's settings sheet. Status: **stated**.
3. Update rate: 60 ÷ 10 = **6 logs per hour**.
4. One event: a storm lasting 2 hours.
5. Cycles in that event: 2 hours = 120 minutes; 120 ÷ 10 = **12 logs**.

Stated answer: the station's cycle is a stated 10 minutes; it logs 6 times an hour; a 2-hour storm spans 12 logs. The update rate (6 per hour) and the storm's duration (12 logs) are different quantities, as in Lesson 12.

### Non-example

*The Tide Runner video game runs at 30 frames per second, so TFL windows must be 1/30 of a second.*

It looks like reasoning (a real number, a sensible-sounding comparison). It is borrowing: the game's rate is stated by its makers for the game; nothing connects it to TFL. Neither TFL edition gives a window length, so no other system's number can fill the gap. Any number used for TFL must be labelled as our classroom convention.

## Workshop (18 minutes)

### Guided practice

Video game, together. Support (printout): the five-question row with prompts in each cell.

Expected row:
- Cycle length: 1 frame = 1/30 s.
- Stated by: the game's makers (settings menu). Status: stated.
- Update rate: 30 frames per second.
- One event: a jump lasting 5 s.
- Cycles in that event: 5 × 30 = **150 frames**.

Ask: ‘A player says the jump lasted one frame because each frame is 1/30 s. Which Lesson 12 error is that?’ (Update rate confused with content duration.)

### Independent application

1. **Traffic light.** Fill the row for the Mill Road light. The amber phase lasts about 3 s. How many full cycles happen in one hour? How many cycles does the amber phase take?
2. **TFL.** Fill the TFL row using Bram's Sim(t) ‘the ball will go to my left’, active windows 4–10.
3. **Status sentence.** Complete: ‘The weather station, game and traffic light all have cycle lengths that are ___ by ___. TFL's cycle length is ___, so ___.’

Expected answers:
1. Cycle length 90 s; stated by the traffic office timing plan; update rate 3,600 ÷ 90 = **40 cycles per hour**; one event: amber, about 3 s; cycles in that event: **less than one** — amber is a part of a single cycle (3 ÷ 90 = 1/30 of a cycle). Common error: ‘30 cycles’ (dividing 90 by 3).
2. Cycle length: **not given in either edition**; 200 ms (classroom convention, not a manuscript value). Stated by: nobody — our class chose it. Update rate: 5 per second under the convention. One event: Bram's Sim(t). Cycles in that event: 10 − 4 + 1 = **7 windows** (1.4 s under the convention).
3. *… stated by the people who set up each system (station settings, game makers, traffic office). TFL's cycle length is not given in either edition, so any number we use is a classroom convention and must be labelled.*

## Discussion (7 minutes)

1. **‘Why does it matter who states a cycle length?’**
   *Expected reasoning:* A stated length is a fact you can look up and check; a convention is a choice you could change (Lessons 10–11). If we forget which kind TFL's is, we end up telling people the manuscripts say something they do not.
   *Common wrong answer:* ‘It doesn't matter, a number is a number.’
   *Response:* ‘Then could the station's 10 minutes be changed to 15 by a class vote?’

2. **‘The amber light lasts less than one cycle, but the game jump lasts 150 frames. Can a TFL simulation last less than a window?’**
   *Expected reasoning:* Our records cannot show it: the smallest content duration we can record is one window, and the manuscripts give no length to compare with. Strong answers say ‘we can't tell from the manuscripts or our records’.
   *Common wrong answer:* a confident yes or no.
   *Response:* ‘Which sentence would you cite?’

3. **‘What did comparing with other systems teach us that reading the Core alone did not?’**
   *Expected reasoning:* That cycles, update rates and event durations work the same way in any cycling system, so the arithmetic transfers — and that TFL is unusual in having no stated length. Accept answers that name either half.
   *Common wrong answer:* ‘TFL is like the others, just faster.’
   *Response:* ‘Faster than what? Which edition gives a number we could compare?’ Neither does; TFL's difference is that no length is stated, not that its length is short.

## Exit and Close (4 minutes)

**Exit ticket**
1. A harbour buoy light flashes once every 5 seconds (stated by the harbour office). How many flashes in one minute?
2. Is that cycle length stated or a convention? Is TFL's?
3. What is wrong with: ‘The buoy flashes every 5 s, so TFL windows are probably about that long’?

**Answers**
1. 60 ÷ 5 = 12 flashes.
2. The buoy's is stated (by the harbour office); TFL's is not given in either edition, so ours is a convention.
3. It borrows a stated number from another system; nothing in the manuscripts connects the two.

Closing sentence: ‘Other systems state their cycle length; TFL's manuscripts do not, so ours stays a labelled convention.’ Quarter 3 moves from *when* windows happen to *what* is recorded in them: could someone else check whether a Sim(t) came true?

**Test and project.** The Q2 test (45 minutes, 46 points) follows this lesson in its own period: [Q2 Test](Test/Q2_Test.md). The [Cliff Lift Window Report](Project/Q2_Project.md) is due at the test.

## Support and extension

- **Support.** Give students the five questions as a checklist strip to move down each system card. For unit conversions (hours to minutes, minutes to seconds), give the strip ‘1 hour = 60 minutes = 3,600 seconds’. Students who are unsure what ‘stated by’ means circle the words in brackets on each card.
- **Extension.** The traffic office changes the Mill Road light to a 120-second cycle. Students recompute cycles per hour (30) and explain why the amber phase's own length need not change. Then: a classmate suggests changing our TFL convention to 120 seconds ‘to match’. Students write two sentences on why that would be allowed as a convention (Core 4.6 permits "parameter values") but would make almost every expectation in our traces last less than one window — a practical reason to prefer a shorter convention, not a manuscript reason.

## Homework notes

New invented system: the Harbourtown harbour office's tide gauge, set (in its settings sheet) to record the water level every 6 minutes. A high-tide period lasts 1.5 hours.

- **Task 1 (2 points).** Readings per hour: 60 ÷ 6 = **10** (1 point). Readings during the 1.5-hour high tide: 90 ÷ 6 = **15** (1 point). Carry forward a units error once.
- **Task 2 (2 points).** The gauge's 6 minutes is stated by the harbour office settings sheet (1 point); TFL's window length is not given in either edition, so any number we use is a labelled classroom convention (1 point).
- **Task 3 (1 point).** The claim *the tide gauge records every 6 minutes, so TFL updates every 6 minutes* borrows a stated length from an unrelated system; neither edition gives TFL a length. The point needs the idea of borrowing or ‘no connection’, not just ‘wrong number’.
