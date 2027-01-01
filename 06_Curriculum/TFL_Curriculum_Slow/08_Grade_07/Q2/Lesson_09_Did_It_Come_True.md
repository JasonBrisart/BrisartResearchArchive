# Lesson 9 — Did It Come True?
**Grade 7** · Persistence Is Not Accuracy · **Quarter 2** · **45 minutes**

| | |
|---|---|
| **Question** | How do we decide whether a `Sim(t)` entry was accurate? |
| **By the end** | Students give each of twelve entries one of three labels — accurate, inaccurate, cannot be judged — and name the part of the entry or the outcome record that decides the label. |
| **Source** | Core 2.1 Core Variables (the `Sim(t)` definition); Core 3.4 Variable Closure and Boundary Conditions (the "Simulation coding" row). "Accuracy" is a classroom term: the manuscripts do not use it. |
| **Before** | [Lesson 8 — Checking A Run Calculation](../Q1/Lesson_08_Checking_A_Run_Calculation.md) |
| **After** | [Lesson 10 — Written Before The Outcome](Lesson_10_Written_Before_The_Outcome.md) |
| **Student material** | [Printout](Printouts/Lesson_09_Printout.md) · [Homework](Homework/Lesson_09_Homework.md) |
| **Materials** | Printout (Fernmouth Casebook cards C1–C8, problem cards X1–X4, the accuracy rule, the identifiability rule, the labelling table); the Quarter 2 project sheet, [The Gull Island Deck](Project/Q2_Project.md), one per student, handed out in Exit and Close |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Quarter 1 measured how long a simulation stays active. This quarter asks a second, separate question about the same entries: did the simulation come true? Before anyone can compare the two, "came true" needs a rule that two readers would apply the same way.

The manuscripts never use the word *accuracy*. The Core defines a predictive simulation as "the internally generated expectation of what may happen next" (Core 2.1), and its "Simulation coding" requirement says "The active simulation must remain identifiable so later cycles can be compared against it." (Core 3.4). The course builds its accuracy label on that requirement, and says plainly that the label is ours:

- **Accuracy:** whether a `Sim(t)` entry matched what happened, judged from the outcome record.
- **Outcome record:** the written account of what actually happened, kept separately from the `Sim(t)` entry.
- **Cannot be judged:** the accuracy label for an entry that fails the identifiability rule or has no outcome record.

The accuracy rule (classroom convention, not a manuscript value): "Accurate: the outcome record shows that everything the Sim(t) said would happen did happen. Inaccurate: the outcome record shows that at least one part did not happen. Cannot be judged: the entry fails the identifiability rule, or there is no outcome record."

The identifiability rule is recalled from Grade 6 (classroom convention, not a manuscript value; a classroom test for Core 3.4's "Simulation coding" requirement): a `Sim(t)` entry passes only if a second reader, given the record and what happened next, could decide whether it came true.

Three things make the rule work. First, *all parts*: an entry that names a time and an event is wrong if either part fails, so "the van will arrive at 9:00 with two crates" is inaccurate when three crates arrive at 9:00. Second, *the record decides, not the reader's sympathy*: a near miss is still inaccurate, and "he didn't lose" is not "he won". Third, *cannot be judged is not a polite word for wrong*: a vague entry or a missing outcome page leaves the question open; it does not count against the entry.

The misunderstanding this lesson exists to prevent: treating "cannot be judged" as "inaccurate" (or as "probably right"), which would later put unjudgeable entries into the tables of Lessons 12–13. A second, quieter one: the run printed on each card plays no part in the label. Students should notice that a card's run sits right beside its outcome and is never consulted.

## Opening Problem (6 minutes)

Put Casebook card C1 on the board.

> **C1.** Nell Ashby, lock-keeper. `Sim(t)`: 'the barge Kittiwake will reach the lock before 10:00'. Run: 4 windows. Outcome record: Kittiwake entered the lock at 10:25.

Ask: *Was Nell's simulation accurate? What exactly did you look at to decide?* Pairs, two minutes; then take answers.

- "No — it came late." Good. Ask which *part* failed: the barge did arrive (that part happened); "before 10:00" did not. One failed part is enough.
- "Mostly yes — the barge came." Write it down; it is the all-parts question the Mini-Lesson settles. Ask: if Nell had written only 'Kittiwake will come today', would you have said yes? (Yes.) So the time is what she actually expected; the time failed.
- "It lasted four windows, so she was confident." Park this: a run is a different question, and Lesson 16 deals with "confident". Ask what the run could tell us about 10:25 (nothing).

Then add problem card X1: Priya Desai, 'things will go badly at the market', outcome record: the market had an ordinary Saturday. Ask: right or wrong? Let the disagreement show ("wrong — it went fine" / "can't tell what 'badly' means"). Say: today we fix a rule so that everyone gets the same answer.

## Mini-Lesson (10 minutes)

**Plain idea first.** "Two questions can be asked about any expectation: how long did it stay active, and did it come true? Last quarter was the first question. Today is the second. 'Did it come true' needs two things: an entry clear enough to check, and a separate written record of what happened."

**The words.** Write the three definitions (accuracy, outcome record, cannot be judged) on the board. Read the Core 3.4 "Simulation coding" row aloud: "The active simulation must remain identifiable so later cycles can be compared against it." Say: "The Core needs simulations to be identifiable so they can be compared. We add a classroom test for that — the identifiability rule from Grade 6 — and a classroom rule for 'came true'. Neither rule is in the manuscripts; we label them."

**The rule.** Write the accuracy rule with its label. Underline "everything" and "at least one part".

### Worked example

Card C3 and problem card X3, side by side.

| | C3 (Priya, one Saturday) | X3 (Priya, a different Saturday) |
|---|---|---|
| `Sim(t)` | 'the 9:00 delivery van will bring two crates, not three' | 'the van will arrive at 9:00 with two crates' |
| Step 1 — identifiable? | Yes: a second reader can check the crate count. | Yes: time and count can both be checked. |
| Step 2 — outcome record? | 'Van arrived 9:00; two crates unloaded.' | 'Van arrived 9:00; three crates unloaded.' |
| Step 3 — split into parts | two crates (happened); not three (happened) | arrived 9:00 (happened); two crates (did not happen) |
| Step 4 — label | **accurate** — every part happened | **inaccurate** — one part failed |

Say the order aloud every time: identifiable → outcome record → parts → label.

### Non-example

A label written on a practice sheet for X3: 'accurate — the van did come at 9:00.' It looks reasonable because the headline event happened on time. It is wrong because the entry also said *two crates*, and the outcome record says three. Under the accuracy rule a single failed part makes the entry inaccurate. (Anyone who thinks the rule is too strict is free to argue for a different rule — but then every card must be relabelled with it, and they must say so.)

## Workshop (18 minutes)

### Guided practice

Printout table, five entries, done together. The first two rows are partly filled; students complete the rest with the sentence starters: *"A second reader could / could not check this because …"*, *"The outcome record says …"*, *"The part that decides is …"*.

| Card | `Sim(t)` | Outcome record | Identifiable? | Label | Deciding part |
|---|---|---|---|---|---|
| C2 Arlo | 'the points at Mill Junction will be set to the left track' | Points set to the left track. | yes | accurate | the only part — left track — happened |
| C4 Otto | 'the ferry will dock on the east side of the pontoon' | Docked at the west berth. | yes | … | … |
| C5 Marisol | 'the rain gauge will read more than 4 mm at 12:00' | 12:00 reading: 6 mm. | … | … | … |
| X1 Priya | 'things will go badly at the market' | An ordinary Saturday. | … | … | … |
| X2 Otto | 'the cargo net will be lifted at 11:00' | (outcome page missing from the casebook) | … | … | … |

Expected: C4 identifiable, **inaccurate** (west, not east). C5 identifiable, **accurate** (6 mm is more than 4 mm). X1 **fails** the identifiability rule ("badly" is not something a second reader can check) → **cannot be judged**. X2 identifiable but no outcome record → **cannot be judged**. Stop on X1 and X2: the same label for two different reasons. Ask which of them could become judgeable later (X2 — if the page turns up; X1 never, as written).

### Independent application

Students label C6, C7, C8 and X4 alone, with the deciding part.

| Card | `Sim(t)` | Outcome record |
|---|---|---|
| C6 Felix | 'his opponent will move her bishop next' | She moved a knight. |
| C7 Nell | 'the upstream gate will need two turns of the wheel to free' | Freed after two turns. |
| C8 Arlo | 'passengers at Beacon Stop will be waiting under the shelter' | All four waiting passengers were under the shelter. |
| X4 Felix | 'I will win Thursday's game' | The game was drawn. |

Expected answers: C6 **inaccurate** (knight, not bishop). C7 **accurate** (two turns). C8 **accurate** (all waiting passengers were under the shelter). X4 **inaccurate**: the entry said *win*; a draw is not a win. Accept no "half" labels; if a student writes "partly accurate", ask which of the three labels the rule allows.

## Discussion (7 minutes)

**Prompt 1.** Felix did not lose on Thursday. Why is X4 not at least partly accurate?
*Expected reasoning:* The entry said 'I will win'; the outcome record says draw. The rule has three labels and no "partly"; a draw is a different outcome from a win, so a part of what the entry said did not happen.
*Common wrong answer:* "It's half right because he didn't lose."
*Response:* "What did the entry say would happen? Is 'not losing' the same event as 'winning'? Our rule compares the record with what the entry *said*, not with something nearby it might have said."

**Prompt 2.** C1 has a run of 4 windows and C2 a run of 1. Did either run help you label them?
*Expected reasoning:* No. The labels came from the entry and the outcome record only. C1 lasted longer and was inaccurate; C2 was short and accurate. The run answers a different question.
*Common wrong answer:* "C1's long run shows Nell was sure, so she was nearly right."
*Response:* "Point to the column you used to decide 'inaccurate'. Was it the run column? Keep that thought — Lessons 11 to 13 test whether a run can ever tell us about accuracy."

**Prompt 3.** X1 and X2 both get "cannot be judged". Why not just call them inaccurate to be safe?
*Expected reasoning:* Calling them inaccurate would claim the outcome record shows a part failed, and it does not: X1 cannot be checked at all and X2's record is missing. A wrong label is not "safe"; it would later add false inaccurate cards to a table.
*Common wrong answer:* "If you can't prove it's right, it's wrong."
*Response:* "Turn it round: if you can't prove it's wrong, is it right? Neither follows. 'Cannot be judged' is the honest third answer, and we will keep those cards out of every table."

## Exit and Close (4 minutes)

**Exit ticket** (on the printout):
1. Marisol: 'the 18:00 reading will show the temperature below 10 °C'. Outcome record: 18:00, 9.4 °C. Label it.
2. Arlo: 'something will go wrong on the 8:20'. Outcome record: the 8:20 left on time and arrived on time. Label it and say why.
3. Otto: 'both cargo crates will be unloaded at the west berth'. Outcome record: one crate unloaded at the west berth, one at the east berth. Label it and name the part that decides.

**Answers** 1. accurate (9.4 °C is below 10 °C). 2. cannot be judged — fails the identifiability rule: "something" and "wrong" cannot be checked, so the on-time record neither confirms nor refutes it. 3. inaccurate — "both … at the west berth" failed for one crate.

Hand out the Quarter 2 project sheet, [The Gull Island Deck](Project/Q2_Project.md): due after Lesson 16, before the test. Read Steps 1 and 2 together; students can do Step 1 (accuracy labels for all 24 cards) after tonight's homework.

Close: "An accuracy label needs a checkable entry and a separate outcome record. Next lesson adds the third condition: the entry must have been written before anyone knew the outcome."

## Support and extension

- **Support.** Give students who stall a strip with the four steps (identifiable → outcome record → parts → label) and have them draw a vertical line between the parts of each entry before labelling. For X-cards, ask "Could your neighbour check this with the outcome record in hand?" before any label.
- **Extension.** Rewrite X1 so that it passes the identifiability rule in two different ways (for example, 'fewer than 20 customers will buy cheese before 11:00'; 'the market will close early'). Then explain why the two rewrites are *different simulations*, so neither can be called "what Priya really meant" — the casebook can only judge what was written.

## Homework notes

[Homework 9](Homework/Lesson_09_Homework.md) uses Iris Cole's allotment notebook (four entries, new case).

- **Task 1 (2 points).** I1 'the first broad beans will be ready to pick by 1 June'; outcome record: first beans picked 28 May → **accurate** (1). I3 'the shed key will be on its hook and the hose will reach the far bed'; outcome record: key on its hook; hose 2 m short of the far bed → **inaccurate**, the hose part failed (1). No mark for a label without the deciding part.
- **Task 2 (1 point).** I4 'frost will kill the seedlings tonight'; the outcome page is torn out → **cannot be judged** because there is no outcome record; it is not "inaccurate", because nothing shows a part failed (1 for label and reason together).
- **Task 3 (2 points).** I2 'the plot will do well this year' fails the identifiability rule. One mark for a rewrite a second reader could check (e.g. 'the plot will produce more than 10 kg of potatoes this year'); one mark for naming the outcome record that would decide it (e.g. the season's weighed potato total). Accept any checkable rewrite with a matching record.
