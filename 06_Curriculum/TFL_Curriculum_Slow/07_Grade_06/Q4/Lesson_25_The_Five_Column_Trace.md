# Lesson 25 — The Five Column Trace
**Grade 6** · Naming The System · **Quarter 4** · **45 minutes**

| | |
|---|---|
| **Question** | How do we record several windows so that E(t)'s separate role is visible? |
| **By the end** | Students build a four-window five-column trace from a narration, with the belief prior written once above the table (or marked "not given"), "not given" in silent cells, and E(t) in the last column with nothing in Sim(t) or F(t) citing it. |
| **Source** | Core 2.1 Core Variables; Core 2.2 Loop Structure; Core 2.3 Affective Salience as Gain Control; Core 2.5 Core Integration and Persistence Structure |
| **Before** | [Lesson 24 — Why Identifiability Matters](../Q3/Lesson_24_Why_Identifiability_Matters.md) |
| **After** | [Lesson 26 — Finding Persistence In A Trace](Lesson_26_Finding_Persistence_In_A_Trace.md) |
| **Student material** | [Printout](Printouts/Lesson_25_Printout.md) · [Homework](Homework/Lesson_25_Homework.md) |
| **Materials** | Printout (Kerra narration and worked trace; Esme narration and part-filled trace; Juno narration and blank trace); one copy of the project sheet [Q4 Project](Project/Q4_Project.md) per student; a large blank five-column grid on the board; two colours of pen |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

A map (Lesson 6) records one window. A trace (Lesson 14) records consecutive windows, one row per window. Today the class fixes a single layout for traces that it will use for the rest of the year:

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|

with one line written **above** the table: `Belief prior: …` (or `Belief prior: not given`).

**Definition taught today.** A **five-column trace** is a trace with the columns Window, Input(t), Minfo(t), Sim(t), F(t) and E(t), with E(t) set apart as persistence only. (The Window column is a label column; the five columns that matter are the five declared variables.)

Why this layout? Every choice in it carries something the Core says:

- Input(t), Minfo(t) and Sim(t) sit side by side, and F(t) comes straight after them, because F(t) is made from those three: `F(t) = Integration[Input(t), Minfo(t), Sim(t)]` (Core 2.5).
- E(t) is last and labelled "persistence only" because "Affective state is deliberately absent from this relation" (Core 2.5) and "Affective intensity functions exclusively as a persistence condition." (Core 2.3). Putting E(t) between Sim(t) and F(t) would make it look like a fourth ingredient.
- The belief prior is not a column because the Core 2.1 table calls it a "Cross-cycle constraint, not a momentary variable". A column would invite a new entry every window.
- Rows follow time. Core 2.2 says the resulting state "is then propagated forward as a prior that conditions subsequent simulation and updating", so reading down a trace is reading that carry-forward.

**Classroom conventions in this lesson** (say them aloud and write them on the board): one window = 200 ms (classroom convention, not a manuscript value), so window n covers (n−1)×0.2 s to n×0.2 s; E(t) is written low / medium / high (classroom convention, not a manuscript value); and window 1 is the first window a trace records, not the first moment of the character's day. The layout itself is also our recording convention; Core 4.6 permits adapting "coding labels", and nothing in the Core requires columns.

**The misunderstanding this lesson prevents.** Students who learned the five names separately often rebuild them in reading order and drop E(t) into the middle, or write "because she was nervous" into a Sim(t) or F(t) cell. Once the trace format is fixed with E(t) set apart, that move becomes visible as a mistake. A second, smaller trap: the Kerra account contains a specific memory ("in the heats this starter held everyone in 'set' for a long time before firing"). Students will want to call it a belief prior. It is Minfo(t): one memory brought forward for this window, not a steady constraint built across many cycles. The Kerra account gives no belief prior, so the line reads `Belief prior: not given`.

## Opening Problem (6 minutes)

Put this on the board:

> Rory and Anya each recorded the first two windows of Esme coxing a rowing four.
> Rory's layout: Window | Input(t) | Minfo(t) | E(t) | Sim(t) | F(t) | Belief
> Anya's layout: Belief prior written above the table; then Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only)
> Which layout would make it easier to spot a mistake about E(t)? Give one reason about E(t) and one about the belief prior.

Students write a two-line answer, then share with a partner.

Likely answers and what to do:
- "Anya's, because E(t) is at the end." Push: why does the end matter? Strong answer: in Rory's layout E(t) sits among the things that make F(t), so it looks like an ingredient; Core 2.5 leaves it out of integration.
- "Rory's, because Belief gets its own column so you can't forget it." Treat as a serious answer. Ask: what would Rory write in that column in window 2 that he did not write in window 1? If the answer is "the same thing again", the column adds nothing; if it is "something new", he has made the belief prior momentary, which the Core 2.1 table rules out.
- "It doesn't matter as long as the entries are right." Partly fair. Reply that a layout is a tool for catching errors; we pick the one that makes the two commonest errors visible.

## Mini-Lesson (10 minutes)

Script (short): "Today you will record several windows at once. Each row is one window. The first five columns after Window are the five declared variables. F(t) is made from the three to its left. E(t) goes last, labelled persistence only, because it decides whether Sim(t) carries on, not what anything says. The belief prior goes on one line above the table. If the account does not give a cell, write 'not given'. Read the narration one window at a time and fill a whole row before you move down."

### Worked example

Kerra, in the blocks for the 100 m final at the Harbourtown school sports day. Windows of 200 ms (classroom convention, not a manuscript value); window 1 starts as the starter calls "Set". The full narration is on the printout:

> **Window 1 (0.0–0.2 s).** The starter calls "Set" and raises the pistol. Kerra remembers that in the heats this starter held everyone in "set" for a long time before firing. She expects the gun not to fire until at least two seconds after "set". She feels the pressure as enormous. She lifts her hips and keeps her weight back.
> **Window 2 (0.2–0.4 s).** The starter's arm is still and the crowd goes quiet. She still remembers the long hold in the heats. She still expects the gun not to fire until at least two seconds after "set". The pressure still feels enormous. She holds still, weight back.
> **Window 3 (0.4–0.6 s).** A gull cries over the track. She still expects the gun not to fire until at least two seconds after "set". The pressure still feels enormous. She keeps her eyes down and stays still.
> **Window 4 (0.6–0.8 s).** The runner in the next lane twitches. She still expects the gun not to fire until at least two seconds after "set". The pressure still feels enormous. She stays in her blocks.

Steps, said aloud:
1. Belief prior: does the account give a steady view built up over many races? No. The memory of the heats is a specific memory brought forward now, so it is Minfo(t). Write `Belief prior: not given`.
2. Row 1, left to right. Input: what is available from the surroundings now (the call of "Set", the raised pistol). Minfo: the long hold in the heats. Sim: the expectation. F: one combined state made from those three. E: "She feels the pressure as enormous" → high. The narration gives the feeling as Kerra's own; that is what E(t) records.
3. Rows 2–4 the same way. In window 3 the narration does not mention the memory: write "not given". Do not copy window 2 down.
4. Check every Sim(t) and F(t) cell: none may say "because she felt pressure".

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 (0.0–0.2 s) | starter calls "Set" and raises the pistol | in the heats this starter held "set" for a long time before firing | the gun will not fire until at least two seconds after "set" | "set" called, pistol up, long hold in the heats, no gun for two seconds: hips up, weight back | high |
| 2 (0.2–0.4 s) | starter's arm still; crowd quiet | in the heats this starter held "set" for a long time before firing | the gun will not fire until at least two seconds after "set" | arm still, crowd quiet, long hold in the heats, no gun for two seconds: hold still, weight back | high |
| 3 (0.4–0.6 s) | a gull cries over the track | not given | the gun will not fire until at least two seconds after "set" | gull crying, no gun for two seconds: eyes down, stay still | high |
| 4 (0.6–0.8 s) | runner in the next lane twitches | not given | the gun will not fire until at least two seconds after "set" | next runner twitching, no gun for two seconds: stay in the blocks | high |

Belief prior: not given.

Say: "Notice the E(t) column is high in every window and Sim(t) says the same thing in every window. Next lesson asks whether those two facts are connected, and how to count how long a Sim(t) stays."

### Non-example

Rory's row for window 3:

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 3 | a gull cries | in the heats this starter held "set" for a long time | the gun will not fire for two seconds, because the pressure is so high | gull crying, long hold in the heats, no gun for two seconds: stay still | high |

Two faults, and why each matters:
- Minfo(3) is copied down from window 2, but the narration does not mention the memory in window 3. The rule from Lesson 7 applies: what the account does not give is "not given".
- Sim(3) gives E(t) as the reason for its content. Core 2.3: affective intensity "does not contribute representational content to the integrated state". Pressure can help a simulation stay active; it cannot be why the simulation says "not for two seconds".

## Workshop (18 minutes)

### Guided practice

Esme coxes the Harbourtown Rowing Club four in the harbour sprint (narration on the printout). Windows 8–11 (1.4–2.2 s). Row 8 and the Input(t) and Minfo(t) cells of row 9 are already filled. Work through row 9 together, then pairs finish rows 10 and 11.

Supports written on the printout:
- Sentence starters: "Input(t) is what is available now: …" · "Minfo(t) is what the narration says she remembers: … (or not given)" · "Sim(t) is what she expects next: …" · "F(t) combines Input, Minfo and Sim: …" · "E(t): the narration's word is … → low / medium / high".
- Check box under the table: ☐ Belief prior on one line above the table ☐ E(t) last ☐ no Sim(t) or F(t) cell mentions a feeling.

Answer trace for the teacher:

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 8 (1.4–1.6 s) | finish buoy about 20 m ahead; rival half a length behind | not given | my crew will cross the line first | buoy 20 m ahead, rival half a length behind, crossing first: steady stroke | low |
| 9 (1.6–1.8 s) | rival lifts its rate and draws level; buoy about 19 m ahead | this crew sprinted past us in the last 20 m of the spring race | the rival boat will cross the line first | rival level and sprinting, they passed us late in the spring race, rival first over the line: call "Push!" | medium |
| 10 (1.8–2.0 s) | rival bow edges ahead; buoy about 18 m ahead | this crew sprinted past us in the last 20 m of the spring race | the rival boat will cross the line first | rival bow ahead, 18 m to go, they passed us late in the spring race, rival first over the line: call "Push!" again | medium |
| 11 (2.0–2.2 s) | rival bow a quarter-length ahead; buoy about 16 m ahead | not given | the rival boat will cross the line first | rival a quarter-length ahead, 16 m to go, rival first over the line: keep calling the sprint | medium |

Belief prior: not given.

Points to draw out: Sim(t) changes at window 9 because the Input changed (the rival crew sprinted and drew level) and a memory was brought forward, not because E(t) rose. Minfo(10) is filled because the narration says "She still remembers"; Minfo(11) is "not given" because it does not. The narration words "calm" and "her alarm jumps to a moderate level … stays at the same moderate level" map to low and medium under our classroom scale. Ask students to underline the word they used for each E(t) cell.

### Independent application

Juno at the Harbourtown frisbee final (narration on the printout). Four windows from the moment the disc leaves the thrower's hand. This account **does** give a belief prior.

Expected answer:

Belief prior: a cross-wind always carries a disc toward the side it is blowing to.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 (0.0–0.2 s) | disc leaves the thrower's hand about 25 m away, spinning flat; wind blowing from her right to her left | in the warm-up a disc in this wind drifted left before dropping | the disc will drift to my left | disc spinning flat, wind right to left, drifted left in the warm-up, drift left coming: step left | low |
| 2 (0.2–0.4 s) | disc level, curving slightly; hard to tell if it is drifting or holding straight | not given | the disc will drift to my left | flight unclear, drifting or holding straight, read as drift left: second step left | medium |
| 3 (0.4–0.6 s) | disc tilts and slides to her left | not given | the disc will come down at my left shoulder | disc tilting and sliding left, coming down at left shoulder: hands up at left shoulder | high |
| 4 (0.6–0.8 s) | disc about 3 m away at her left-shoulder height | not given | the disc will land in my hands at my left shoulder | disc 3 m away at left-shoulder height, landing in my hands: closing hands | high |

E(t) words: "steady" → low, "rises" → medium, "at its peak" → high. Marking points (for feedback, not scored): belief prior above the table, not in a column (window 2 is where it matters: the input is unclear and Juno's reading follows her long-held view, Core 2.4 "under ambiguity"); "not given" in Minfo(2)–Minfo(4); E(t) last; no cell says "because she was excited". Accept F(t) wording that combines all three of Input, Minfo (when given) and Sim into one state; an F(t) cell that drops a given Minfo(t), as F(9) or F(10) would if it left out the spring race, fails the F test (Lesson 7).

## Discussion (7 minutes)

1. "Kerra's E(t) was high in all four windows and her Sim(t) never changed. Does that show the high E(t) made her expect a late gun?"
   *Expected reasoning:* No. E(t) can affect whether the "not for two seconds" simulation stays active; what the simulation says came from input, memory and the prior state (Core 2.1 Sim row: arising "from current input, retrieved memory, and the system's prior condition").
   *Common wrong answer:* "Yes, the pressure made her think the gun would be late."
   *Response:* Point at the column order: E(t) is outside the integration, so it is outside what makes the content. Ask which cells in Kerra's row say "two seconds" or "long hold" and where each came from.
2. "Why did Juno's account get a belief prior line and Kerra's did not, when both remembered earlier events?"
   *Expected reasoning:* Juno's view is a steady rule held across many throws and it decides her reading when the disc's flight is unclear (window 2). Kerra's memory is one specific memory, the heats earlier that day, brought forward in this window.
   *Common wrong answer:* "Kerra's memory is a belief because it's about the past."
   *Response:* Minfo(t) is also about the past; the belief prior is the one that constrains across cycles and shows itself under ambiguity.
3. "Esme's Sim(t) is the same in windows 9, 10 and 11. Should we write 'same as above' to save time?"
   *Expected reasoning:* No: each row must stand alone so a reader can compare rows, and next lesson's run-finding needs the actual words in each window.
   *Common wrong answer:* "Yes, it's quicker and it means the same."
   *Response:* Agree that it is quicker, then ask how a reader would tell a reworded entry from a copied one if every repeat says "same as above".

## Exit and Close (4 minutes)

**Exit ticket**
1. A trace has the column order Window | Input(t) | E(t) | Minfo(t) | Sim(t) | F(t). Name the problem.
2. A narration says "Olu has lived in Harbourtown for one week." Should a trace of Olu at the foggy bus stop have a belief-prior line? What should it say?
3. Where in a five-column trace does "not given" go, and when?

**Answers**
1. E(t) sits among the integration inputs; it should be the last column, labelled persistence only, because Core 2.5 leaves it out of `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`.
2. Yes, the line is always written; it should read `Belief prior: not given` (one week gives no steady view built across many cycles, and the narration states none).
3. In any cell whose content the narration does not supply, including the belief-prior line.

Close: "You now have the record. Next lesson we read it: in which windows did the same simulation stay active?" Hand out the Q4 project sheet; the project trace uses this layout exactly.

## Support and extension

- **Support.** Give students who freeze a narration cut into window strips, one strip per row, and five coloured highlighters (one per variable, grey for E(t)). They highlight first and copy second. For the independent task, pre-write "not given" in Minfo(2) and let them confirm or reject it.
- **Extension.** Core 2.2 lists, within one cycle, that "affective intensity is registered" before "a predictive simulation is formed". Ask: if we ordered the columns by Core 2.2's sequence, where would E(t) go? Write two sentences on why the class layout puts E(t) last anyway (order of happening is not the same as what feeds integration; Core 2.3).

## Homework notes

The homework gives Kit, a deckhand on the Harbourtown ferry, throwing a mooring line across three windows, with a long-held view stated.

1. *(1 point)* Belief prior line above the table: "a line thrown into the wind always falls short". 1 for the line written above, not as a column.
2. *(3 points)* The three rows. 1 point per row with Input, Minfo and Sim correctly placed and an F(t) that passes the F test (it holds something from every filled integration input in that row); Minfo(2) and Minfo(3) "not given" (the narration mentions the memory only in window 1). Model rows:
   - 1 (0.0–0.2 s): Input "bollard 4 m away; gusty wind from the bow" · Minfo "on Tuesday's crossing the line fell into the water at this pier" · Sim "the line will fall short of the bollard" · F "bollard 4 m away, gusty wind from the bow, fell short here on Tuesday, line will fall short: coil an extra loop" · E low
   - 2 (0.2–0.4 s): Input "wind drops for a moment; bollard 3.5 m away" · Minfo not given · Sim "the line will fall short of the bollard" · F "wind dropping, bollard 3.5 m away, line will fall short: throw harder" · E medium
   - 3 (0.4–0.6 s): Input "line in the air, curving toward the bollard" · Minfo not given · Sim "the line will land over the bollard" · F "line in the air curving toward the bollard, will land over it: ready to pull tight" · E medium
3. *(1 point)* E(t) in the last column with low / medium / medium, and no Sim(t) or F(t) cell giving a feeling as a reason.
