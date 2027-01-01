# Practice Sets
**Grade 6** · Naming The System · **All four quarters** · **Student practice with teacher answers**

Name: ______________________  Date: ______________

One set per quarter, each on a new invented Harbourtown case. Use a set after the quarter's lessons as review, before the quarter test, or with a small group the teacher sends here from a key. The sets are not scored. Teacher answers are in the last section.

In these sets, 200 ms and 250 ms windows and the low / medium / high scale for E(t) are classroom conventions, not manuscript values. Label them in your answers.

---

## Quarter 1 set — The Harbourtown Library

> At 4:50, ten minutes before closing, Fen, the Harbourtown librarian, hears a heavy thud from the back of the stacks, near the tall shelf of atlases in aisle 9. She remembers that the bottom bracket on that shelf came loose last month. She expects to find atlases on the floor in aisle 9. She feels a sharp jolt of alarm. Thud, loose bracket, atlases on the floor: she puts down her date stamp and walks quickly toward aisle 9.

**1. Sort.** Write the name (Input(t), Minfo(t), Sim(t), E(t) or F(t)) beside each phrase from the account.

| Phrase | Name |
|---|---|
| (a) atlases will be on the floor in aisle 9 | |
| (b) a heavy thud from the back of the stacks | |
| (c) a sharp jolt of alarm | |
| (d) thud, loose bracket, atlases on the floor: walk quickly toward aisle 9 | |
| (e) the bottom bracket on that shelf came loose last month | |

**2. Now or before?** Label each sentence Input(t) or Minfo(t) and underline the time clue.
(a) "The returns trolley squeaks as Fen pushes it past the desk."
(b) "The returns trolley squeaked all last week before its front wheel came off."

**3. Map.** Make a map of the thud moment: one entry for each of the five declared variables. Use the low / medium / high scale for E(t), and label it.

| Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) |
|---|---|---|---|---|
| | | | | |

**4. Only what the account gives.** A second account: "Fen stamps a pile of returned books at the front desk. The library is quiet. She is calm." Rory's map of this moment is below. Strike every entry the account does not give and write "not given" in its place. Give one reason.

| Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) |
|---|---|---|---|---|
| a pile of returned books; a quiet library | she remembered last Friday's late rush | she expected the library to stay quiet until closing | books to stamp, quiet library: keep stamping | low |

**5. Two maps, one moment.** Rory and Anya mapped the thud moment. Rory wrote Input(t): "a thud; the bracket came loose last month". Anya wrote Input(t): "a heavy thud from the back of the stacks" and Minfo(t): "the bracket on the atlas shelf came loose last month". Name the variable where they disagree and quote the words of the account that settle it.

---

## Quarter 2 set — Signal Box

> Rafe works the signal box at the Harbourtown level crossing on Station Road. When a train is due, he lowers the barriers, which take 12 seconds to come fully down.

**1. Count windows.** How many windows does the 12-second barrier descent take (a) at 200 ms per window, (b) at 250 ms per window? Label both. (c) There are 3 minutes between two trains. How many windows is that at 200 ms?

**2. Rate and duration.** Rafe's Sim(t) "the 17:42 freight will reach the crossing before the barriers are fully down" is active from window 6 to window 20 inclusive, with 200 ms windows. (a) How many windows? (b) How many seconds? (c) What is the update rate? (d) A classmate says "the expectation lasted 200 ms, because that is a window". What is wrong?

**3. Inside one window.** Put these cards in the order Core 2.2 gives for the steps within one cycle, and circle the card that is registered but not integrated.

| Card | |
|---|---|
| V | Rafe's tension is registered: medium. |
| W | His memory that the 17:42 freight often runs two minutes early is brought forward. |
| X | These are combined: train coming soon, start lowering the barriers. |
| Y | The bell rings and the panel light shows a train at the distant signal. |
| Z | Rafe expects the train to reach the crossing within 90 seconds. |

**4. Carry forward.** A three-window trace of Rafe:

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) |
|---|---|---|---|---|
| 1 | a cyclist is riding toward the crossing as the bell rings | cyclists often race the barriers here | the cyclist will try to cross before the barriers come down | cyclist riding at the crossing as the bell rings, cyclists race the barriers here, will try to cross first: sound the horn |
| 2 | the horn sounds; the cyclist slows | not given | the cyclist will stop at the line | horn heard, cyclist slowing, will stop: keep lowering the barriers |
| 3 | the cyclist stops at the line | not given | the barriers will come down with the cyclist behind them | cyclist stopped at the line, barriers coming down with the cyclist behind them: lower the barriers fully |

What from F(1) shapes window 2, and which entry in window 2 shows it?

**5. Source check.** A poster in the station waiting room says: "The Core Edition says each TFL window lasts 50 milliseconds." Name two Core sections you would check, say what they do and do not say, and write a corrected sentence.

---

## Quarter 3 set — The Allotment

> Mo keeps plot 14 at the Harbourtown allotments. Her notebook for Monday: "6 pm: clear sky, wind dropping, shed thermometer 3 °C and falling. Last year frost came the night the shed thermometer read 3 °C at 6 pm. Bean seedlings still in the open bed. Radio: frost on the allotments by midnight. Water butt lid off — my call: a skin of ice on the water butt by morning."

**1. Identifiability.** Pass or fail each entry from a fictional classmate's record of Mo, using the identifiability rule (a classroom test for Core 3.4's "Simulation coding" requirement). Give the reason for each fail.
(a) "Frost will form on the open bed of plot 14 by dawn on Tuesday."
(b) "The weather will do something tonight."
(c) "There is a 60% chance of frost on the allotments tonight."
(d) "It'll be a tough week."
(e) "The water butt by the shed will have ice on top by 7 am on Tuesday."
(f) "The beans will be sort of… you know."

**2. Sharpen.** Use the sharpening rule from Lesson 18: sharpen only to an outcome the account gives as Mo's own expectation, on the same topic as the entry (the thing, place or event it is about; an entry about only a stretch of time needs the account to say what she expects of that stretch), using only her notebook; otherwise write "not given". A changed entry that still fails the identifiability rule has not been sharpened.
(a) Sharpen "the water butt will be a problem".
(b) Rory sharpened "the night will be bad for the beans" to "Frost will form on the open bed of plot 14 by dawn on Tuesday", working it out from the thermometer and last year's frost. Anya sharpened it to "Frost will form on the allotments by midnight", from the radio line. Is either a fair sharpening? What should the record say?

**3. Feeling or simulation?** Mark each sentence E(t) only, Sim(t) only, or both; for "both", underline the Sim(t) part.
(a) "I had a sinking feeling all evening."
(b) "The bean seedlings will be blackened by frost by Tuesday morning."
(c) "I was worried the water butt would freeze over by morning."
(d) "My stomach was in knots."

**4. Report and behaviour.** On Tuesday Mo told her neighbour: "I was sure there would be no frost." The account of Monday evening says that at 7 pm she covered the bean seedlings with fleece and carried her pots into the shed. Write what can be concluded and what cannot.

**5. Where the model stops.** For each passage, say whether a Core 3.4 condition falls away and, if so, which one.
(a) In a story, a hailstorm hits the allotments: thunder, a car alarm, the greenhouse lights flashing and hail drumming on every roof at once; Mo is described as unable to take in any one thing.
(b) An account says only: "Mo weeded the onion bed." It says nothing about what she expected.

---

## Quarter 4 set — The Night Ferry

> Hal is cooking on the late crossing of the ferry Marigold. As the ferry swings into the harbour mouth, a stack of clean plates sits on the galley counter.

**1. Build a trace.** Build a three-window five-column trace from this narration. Write the belief prior above the table and "not given" where the narration is silent.

> Hal has long held that the Marigold always rolls hardest just inside the harbour mouth. **Window 1.** The deck tilts to the left and the plates rattle. Hal remembers that the plates fell on the last late crossing. He expects the stack of plates to tip toward the sink. He feels a little uneasy. He reaches toward the stack. **Window 2.** The tilt deepens and the top plate slides an inch. He still expects the stack to tip toward the sink. His unease grows to a moderate level. He puts his hand flat on the top plate. **Window 3.** The deck levels and the plates stop rattling. He expects the stack to stay where it is. His unease fades. He takes his hand away.

**2. Runs.** An eight-window trace of a different moment on the same crossing (Sim(t) column and E(t) column only):

| Window | Sim(t) | E(t) (persistence only) |
|---|---|---|
| 1 | not given | low |
| 2 | the galley radio will lose its signal as we round the headland | medium |
| 3 | the galley radio will lose its signal as we round the headland | medium |
| 4 | the radio's going to cut out at the headland | high |
| 5 | the galley radio will lose its signal as we round the headland | high |
| 6 | the galley radio will lose its signal as we round the headland | high |
| 7 | the galley radio will keep its signal past the headland | high |
| 8 | the galley radio will keep its signal past the headland | medium |

Give each persistence run: first and last window, number of windows, and seconds at 200 ms.

**3. Same content, different E(t).** Two traces of Hal's plates are identical in Input(t), Minfo(t) and Sim(t) ("the stack will tip toward the sink"). In trace A, E(t) is low and the Sim(t) is active for 2 windows; in trace B, E(t) is high and the Sim(t) is active for 5 windows. (a) What differs between the traces, and what does not? (b) A third trace has high E(t) and the Sim(t) "the whole cupboard will burst open". Why is that not a fair comparison with A?

**4. Notation audit.** Find and fix the four faults in Rory's trace.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) | Belief |
|---|---|---|---|---|---|---|
| 1 | deck tilts; plates rattle | the plates fell last time | scared | what he saw + remembered + expected + fear | low | the ferry rolls here |
| 2 | hold the plates (from F(1)) | not given | the stack will tip toward the sink | tilt deepening, top plate sliding, will tip toward the sink: hand on the plates | medium | it is rolling now |

**5. Overclaim.** Rewrite as a bounded conclusion this claim about the radio trace in task 2: "Hal's trace proves his simulation lasted exactly 1.0 second and that TFL explains how cooks think."

---

## Teacher answers

Teacher only. Mark for reasoning; a student's own view of TFL is never marked.

### Quarter 1 — The Harbourtown Library

1. (a) Sim(t); (b) Input(t); (c) E(t); (d) F(t); (e) Minfo(t).
2. (a) Input(t): "as Fen pushes it" (now). (b) Minfo(t): "all last week" (before).
3. Input(t): a heavy thud from the back of the stacks, near the atlas shelf. Minfo(t): the bottom bracket on that shelf came loose last month. Sim(t): atlases will be on the floor in aisle 9. F(t): thud, loose bracket, atlases down: put down the stamp and walk quickly to aisle 9. E(t): high (classroom convention, not a manuscript value). F(t) must not include the alarm.
4. Minfo(t) and Sim(t) become "not given": the account states no memory and no expectation. Input(t), F(t) and E(t) = low stand. Reason: every entry must be one we can point to in the words of the account (Lesson 7).
5. They disagree on where the bracket belongs. The account says "She remembers that the bottom bracket on that shelf came loose last month": "remembers" makes it Minfo(t), so Anya's map is better supported.

### Quarter 2 — Signal Box

1. (a) 12 ÷ 0.2 = 60 windows; (b) 12 ÷ 0.25 = 48 windows (both classroom conventions, not manuscript values). (c) 3 minutes = 180 s; 180 ÷ 0.2 = 900 windows.
2. (a) 20 − 6 + 1 = 15 windows. (b) 15 × 0.2 = 3.0 s under the 200 ms convention. (c) 5 windows per second. (d) 200 ms is the length of one window, the update rate's unit; the expectation stayed active across 15 windows, so its content duration is 3.0 s.
3. Y, W, V, Z, X. V is registered but not integrated (Core 2.5: "Affective state is deliberately absent from this relation.").
4. F(1) "cyclist riding at the crossing as the bell rings, cyclists race the barriers here, will try to cross first: sound the horn" leads to the horn sounding in window 2; Input(2) "the horn sounds; the cyclist slows" shows the horn, and Sim(2) "the cyclist will stop at the line" is formed from that input and the carried-forward state.
5. Core 2.1 (windows "may be understood as bounded cycles of updating") and Core 3.4 ("Processing unfolds in repeatable bounded cycles."); neither gives a length, nor does any other section of either edition. Corrected: "The Core says TFL runs in bounded cycles but gives no length; 50 milliseconds could only be a classroom convention, not a manuscript value."

### Quarter 3 — The Allotment

1. (a) pass; (b) fail: nothing would count as the weather "doing something"; (c) pass: frost or no frost on the allotments tonight can be checked, and a run of such forecasts can be compared with what happened (Lesson 21); (d) fail: no outcome is named; (e) pass; (f) fail: no outcome at all.
2. (a) "There will be a skin of ice on the water butt by Tuesday morning" (from "my call: a skin of ice on the water butt by morning"; the notebook is dated Monday). Do not accept a clock time or "frozen solid": the call gives neither. A rewrite that is still vague ("the water butt will be in a bad way by morning") fails the identifiability rule, so it is not a sharpening at all; a checkable rewrite that adds or drops a detail of her call is only partly right (the same ruling as every key this year). (b) Neither is fair; the record says "not given". Rory's entry is his own reasoning from Mo's readings and memory: the notebook never says Mo expects frost on the bed, and "by dawn on Tuesday" is added. Anya's entry is the radio's forecast: Mo heard it (Input(t), or Minfo(t) once remembered), but it is someone else's expectation and nothing in the notebook says Mo takes it up. The evidence may make frost likely; the record still reports Mo's expectation, not ours or the radio's. Her own call about ice on the water butt cannot be used either: the draft's topic is the beans, and the water butt is a different thing (Lesson 18, "on the same topic").
3. (a) E(t) only; (b) Sim(t) only; (c) both: underline "the water butt would freeze over by morning"; (d) E(t) only.
4. The report suggests a Sim(t) of "no frost"; her actions suggest she expected frost. We cannot settle which was her Sim(t): her report "cannot bear the full interpretive weight of the model on its own" (Core 5.2), and her actions could have other reasons (habit, a neighbour's advice). We can say the report and the actions point different ways. Her Monday call about ice on the water butt is about the water butt, not frost on the bed, so it does not settle the question either. We must not say she lied.
5. (a) Chaotic input: predictive content is not distinguishable when nothing can be taken in. (b) No condition falls away: the account is silent, so Sim(t) is "not given". A silent account is not a boundary case (Lesson 22).

### Quarter 4 — The Night Ferry

1. Belief prior: the Marigold always rolls hardest just inside the harbour mouth.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 (0.0–0.2 s) | deck tilts left; plates rattle | the plates fell on the last late crossing | the stack will tip toward the sink | deck tilting left, plates rattling, fell on the last late crossing, will tip toward the sink: reach toward the stack | low |
| 2 (0.2–0.4 s) | tilt deepens; top plate slides an inch | not given | the stack will tip toward the sink | tilt deepening, top plate sliding, will tip toward the sink: hand flat on the top plate | medium |
| 3 (0.4–0.6 s) | deck levels; plates stop rattling | not given | the stack will stay where it is | deck level, rattling stopped, stack staying where it is: take the hand away | low |

(200 ms windows and the E(t) scale are classroom conventions, not manuscript values.)

2. Run 1: windows 2–6 (window 4 is the same content: the same outcome, the radio losing its signal at the headland, makes both true), 5 windows = 1.0 s at 200 ms. Run 2: windows 7–8, 2 windows = 0.4 s (at least: the trace ends at window 8). Window 7 is a new run even though E(t) stays high: "keep its signal past the headland" is made true by a different outcome, and runs are read from the Sim(t) column.
3. (a) What differs: how many windows the Sim(t) stays active (2 against 5), as Core 4.1's Persistence bullet expects when affective support rises with ambiguity held constant. What does not differ: what Sim(t) says (Core 2.3), and nothing of E(t) goes into F(t) (Core 2.5). F(t) does differ in windows 3–5, but only because trace B still has the tipping Sim(t) active there and trace A does not: F(t) is built from whichever Sim(t) is active, never from E(t). (b) The third trace changes the content as well as E(t), so it no longer varies only one thing; and high E(t) cannot be the reason for the new content (Core 2.3).
4. (1) "scared" in Sim(1) is a feeling: replace with "the stack will tip toward the sink" and keep the feeling as E(1). (2) F(1) lists fear as an ingredient: F(t) combines Input(t), Minfo(t) and Sim(t) only (Core 2.5): "deck tilting, plates rattling, fell last time, will tip toward the sink: reach for the stack". (3) Input(2) holds F(1): the carried-forward state shapes window 2 but is not sensory input; Input(2) = "tilt deepens; top plate slides". (4) The "Belief" column with a new entry each window: delete it and write the belief prior once above the table (Core 2.1 table: "Cross-cycle constraint, not a momentary variable"). Not faults: E(1) low and E(2) medium match the narration ("a little uneasy", "a moderate level"); Minfo(2) "not given" is correct; F(2) already passes the F test (it holds the window's real input and the expectation).
5. Example: In this invented trace, Hal's Sim(t) *the galley radio will lose its signal as we round the headland* is active for 5 windows; 1.0 s follows only from the 200 ms classroom convention. The trace does not show how long anything lasts in a real person, and a trace written with TFL's names cannot prove TFL explains how anyone thinks: Core 4.6 says any rendering is "one illustrative expression of the framework rather than as the framework itself".
