# Lesson 9 — Bounded Cycles
**Grade 6** · Naming The System · **Quarter 2** · **45 minutes**

| | |
|---|---|
| **Question** | What do the manuscripts say about TFL's windows, and what do they leave out? |
| **By the end** | Students fill a ‘says / does not say’ table for a short manuscript passage, define a temporal window, and state that neither edition gives a window a length. |
| **Source** | Core 2.1 Core Variables (opening paragraph); Core 2.2 Loop Structure; Core 3.4 Variable Closure and Boundary Conditions (Temporal cycle row) |
| **Before** | [Lesson 8 — Two Maps, One Moment](../Q1/Lesson_08_Two_Maps_One_Moment.md) |
| **After** | [Lesson 10 — Classroom Conventions](Lesson_10_Classroom_Conventions.md) |
| **Student material** | [Printout](Printouts/Lesson_09_Printout.md) · [Homework](Homework/Lesson_09_Homework.md) |
| **Materials** | Printout (Harbour Race rule box, three manuscript passages, three ‘says / does not say’ tables); one die and one counter for the opening demonstration; the [Q2 project sheet](Project/Q2_Project.md), one per student |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

In Quarter 1 students recorded one window at a time. This quarter asks what a window *is*. The Core's answer is short: "TFL operates across discrete temporal windows that may be understood as bounded cycles of updating" (Core 2.1). A window is bounded because it has a beginning and an end and a fixed set of things happen inside it (Core 2.2 lists them). It is a cycle because the same steps come round again: "Processing unfolds in repeatable bounded cycles" (Core 3.4).

What the manuscripts do **not** say matters just as much. Neither the Core nor the Exploratory Edition gives a window a length in seconds or milliseconds, and neither says how many windows happen in a second. Core 2.5 lists the model's adjustable parts (integration weights, a persistence threshold, conditions of fading and of revision, a belief-based constraint; a later grade studies these) without a single number, and says its compact formula "is offered only as a notational summary". So ‘how long is a window?’ has one honest answer at this level: *the manuscripts do not say*.

Term taught today (use this wording everywhere):
- **temporal window** — one bounded cycle of updating; neither edition gives it a length.

The misunderstanding this lesson exists to prevent: reading "discrete", "bounded" or "repeatable" as if they were a measurement. Bounded means the cycle has edges, not that we know where the edges fall on a clock. Lessons 10 and 11 will introduce a practice number; today students must first be able to say, from the text, that no number is there.

A teacher-only note: Core 5.4 describes TFL as "short-timescale recursive integration", and Core 4.6 mentions "fixed temporal windows" among the things an adaptation may not remove. Neither passage gives a length either. If a student finds them, praise the reading and add them to the ‘does not say’ column.

## Opening Problem (6 minutes)

Show the Harbour Race rule box (printout). Harbour Race is an invented board game:

> **One turn.** Roll the die. Move your boat that many squares. Draw one Tide card and do what it says. When the card is done, play passes to the left.

Roll the die and move a counter once to show a turn. Ask: **‘How long does one turn of Harbour Race last?’** Students write an answer in one line, then share.

Likely answers and responses:
- *‘About 30 seconds.’* — Ask: ‘Which line of the rule box says 30 seconds?’ None does. The number came from experience of games, not from the rules.
- *‘It depends who is playing.’* — Good: the rules leave the time open. Ask what the rules *do* fix (the three steps, and where the turn ends).
- *‘One roll, one move, one card.’* — This is the key answer. A turn is bounded by its steps, not by a clock.

Close the opening: ‘The rules tell us what a turn contains and when it ends. They never tell us how many seconds it takes. Today we read TFL's own rule box.’

## Mini-Lesson (10 minutes)

Script (teacher voice):

> TFL describes what goes on in a mind as a loop that goes round and round. Each time round is called a window, or a cycle. Here is the Core's first sentence about it.

Read Core 2.1 aloud: "TFL operates across discrete temporal windows that may be understood as bounded cycles of updating."

> *Discrete* means separate — one window, then the next, not a smear. *Bounded* means each one has a start and an end. *Cycle* means it repeats. *Updating* means something gets changed each time round. Now: is there a number anywhere in that sentence? … No. So our definition will say that.

Write the definition of **temporal window** on the board.

> When we read a source closely we keep two columns: what it **says** and what it **does not say**. The second column is not a complaint about the source; it stops us putting words in its mouth.

### Worked example

Passage: Core 2.1, opening sentence (above).

| Says | Does not say |
|---|---|
| TFL works in windows that are separate from one another ("discrete") | how long one window lasts |
| a window can be understood as a cycle with edges ("bounded") | how many windows happen in one second |
| something is updated in each cycle | whether all windows are the same length |

Stated answer: the sentence establishes that TFL runs in separate, bounded cycles of updating; it gives no length and no rate.

### Non-example

Anya, a fictional classmate, writes: *Core 3.4 says the cycles are repeatable, so it tells us each window lasts 200 ms.*

Why it is wrong: "repeatable" says the cycle happens again and again. It says nothing about how long each repeat takes, and 200 ms appears in neither edition. Anya has moved a number from somewhere else into the source. (The class will use 200 ms from Lesson 10 onward, but only with a label saying it is our choice.)

## Workshop (18 minutes)

### Guided practice

Passage (Core 2.2), printed in full on the printout: "The loop may be summarized as follows: encode, retrieve, simulate, integrate, propagate, update, and reloop. At each cycle, sensory evidence is sampled, relevant memory is brought forward, affective intensity is registered, a predictive simulation is formed, and these elements are integrated into the current state. The resulting state is then propagated forward as a prior that conditions subsequent simulation and updating."

Do it together. Support written on the printout: the table with headings and two sentence starters — ‘This passage tells us that …’ / ‘This passage does not tell us …’.

Teacher's completed table:

| Says | Does not say |
|---|---|
| the loop can be summed up in seven words, ending with "reloop" (it repeats) | how long one cycle takes |
| what happens at each cycle: evidence sampled, memory brought forward, affective intensity registered, simulation formed, all integrated | how many cycles happen per second |
| the result is carried forward as a prior for later cycles | how long a simulation stays active |

Point out that Core 2.2 gives an **order** of steps (Lesson 13 studies it) and a **carry-forward** (Lesson 14), and still no time.

### Independent application

Passage (Core 3.4, Temporal cycle row): Element "Temporal cycle"; requirement "Processing unfolds in repeatable bounded cycles."; description "Each cycle moves through intake, interpretation, simulation, and updating."

Students fill a third table alone and write one sentence beginning ‘Core 3.4 requires …’.

Expected answer:

| Says | Does not say |
|---|---|
| processing happens in cycles that repeat and are bounded | the length of a cycle |
| each cycle moves through intake, interpretation, simulation and updating | how many cycles per second |
| this is a requirement — one of the things TFL needs in order to apply | what happens if a cycle is longer or shorter |

Sentence: *Core 3.4 requires that processing happen in repeatable bounded cycles, but it does not say how long a cycle lasts.*

Accept ‘it does not give a number’ for any ‘does not say’ entry about time. Do not accept ‘the cycles are fast’ in the ‘Says’ column: none of the three passages says so.

## Discussion (7 minutes)

1. **‘If the manuscripts give no length, is TFL unfinished?’**
   *Expected reasoning:* The Core describes the structure of the loop on purpose and leaves measurement open: Core 2.5 lists its parameters without numbers and Core 4.6 says the account "does not fix a single observational scheme". Missing a number is a fact about the source we must report, not a reason to supply one.
   *Common wrong answer:* ‘the authors forgot, so we can fill it in’
   *Response:* ‘We can choose a practice number — next lesson — but then it is ours, not theirs.’

2. **‘How can something be bounded if we don't know how long it is?’**
   *Expected reasoning:* A Harbour Race turn is bounded by its steps; a TFL window is bounded by its steps (Core 2.2) and by being one cycle among separate cycles (Core 2.1).
   *Common wrong answer:* ‘bounded means short’
   *Response:* ‘A school term is bounded too. Is it short?’

3. **‘Where does the Harbour Race comparison break down?’**
   *Expected reasoning:* A game turn is something people can watch and time; a TFL window is a way of describing processing that nobody in this class can watch. The comparison helps with ‘bounded without a clock’; it does not tell us anything about how TFL works. Accept any answer that names one real difference.
   *Common wrong answer:* ‘A game turn and a window are the same kind of thing, so we could time a window the way we timed the turn.’
   *Response:* ‘We timed the turn because we could watch it. Which of today's three passages gives us anything in a TFL window that we could time?’ — none of them; that is where the comparison stops.

## Exit and Close (4 minutes)

**Exit ticket**
1. True or false: Core 2.1 gives the length of one temporal window.
2. Name one thing Core 2.2 *does* tell us about each cycle.
3. Complete: ‘A temporal window is …’

**Answers**
1. False. Core 2.1 calls windows "bounded cycles of updating" and gives no length.
2. Any one: the order of steps (evidence sampled, memory brought forward, affective intensity registered, simulation formed, integrated); that the result is carried forward as a prior; that the loop repeats ("reloop").
3. … one bounded cycle of updating; neither edition gives it a length.

Closing sentence: ‘TFL runs in bounded cycles, and the manuscripts leave their length open.’ Next lesson starts from this gap: if we want to do arithmetic with windows, we will need a number, and we will learn to use one honestly.

**Project set today.** Hand out [The Cliff Lift Window Report](Project/Q2_Project.md). Read the task aloud; students do nothing on it yet. Due at the Q2 test.

## Support and extension

- **Support.** Students who cannot separate the columns get three highlighters: one for words that describe *what a cycle is*, one for *what happens in it*, one for *anything about time or speed*. The third colour finds nothing in all three passages — that empty colour *is* the ‘does not say’ answer. Read Core 2.2 in two halves if the long sentence overwhelms.
- **Extension.** Give the Exploratory Edition's line "The loop operates over discrete temporal windows" (Exploratory 3.1, introducing its variable table). Ask: does the second edition add a length? (No.) Then: Core 3.4 describes each cycle as "intake, interpretation, simulation, and updating", and Core 2.2 lists five things at each cycle. Which step in Core 2.2 has no matching word in Core 3.4? (Affective intensity being registered.) Students note the difference without deciding which is "right"; Lesson 13 returns to it.

## Homework notes

The homework uses a new invented passage from the Harbourtown Rowing Club handbook: ‘Each stroke has four parts: the catch, the drive, the finish and the recovery. A new stroke begins as soon as the recovery ends. Crews keep the parts in this order on every stroke.’

- **Task 1 (2 points).** Says / does not say table. *Says* (1 point for at least two correct entries): a stroke has four parts in a fixed order; strokes follow one another without a gap; the order is the same every stroke. *Does not say* (1 point for at least one correct entry): how long a stroke takes; how many strokes per minute.
- **Task 2 (2 points).** (a) *Core 2.1 tells us how many windows happen in one second.* False, Core 2.1 (1 point for false with section). (b) *Core 2.2 says the result of one cycle is carried forward.* True, Core 2.2 — "propagated forward as a prior" (1 point). Accept Core 2.1 for (b) as well, since its F(t) table row says "serving as the prior for what follows".
- **Task 3 (1 point).** Why "bounded" does not mean "short": bounded means it has a start and an end; something long can be bounded too (for example a school term, or a rowing race). Any correct example or explanation earns the point.
