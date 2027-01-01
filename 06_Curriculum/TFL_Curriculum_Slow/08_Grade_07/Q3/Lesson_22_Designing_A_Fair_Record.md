# Lesson 22 — Designing A Fair Record
**Grade 7** · Persistence Is Not Accuracy · **Quarter 3** · **45 minutes**

| | |
|---|---|
| **Question** | What must a record contain before anyone can judge persistence and accuracy from it? |
| **By the end** | Students replace a three-column draft with a ten-column record design, write the filling rule for each column, name the mistake each rule prevents, and fill one sample row from an invented episode so that a second reader could check every entry. |
| **Source** | Core 3.4 Variable Closure and Boundary Conditions (Simulation coding row); Core 4.4 Minimal Empirical Outline (as background); Core 5.2 Limits of Introspective Report |
| **Before** | [Lesson 21 — Where Mismatch Matters](Lesson_21_Where_Mismatch_Matters.md) |
| **After** | [Lesson 23 — Claims The Distinction Cannot Carry](Lesson_23_Claims_The_Distinction_Cannot_Carry.md) |
| **Student material** | [Printout](Printouts/Lesson_22_Printout.md) · [Homework](Homework/Lesson_22_Homework.md) |
| **Materials** | Printout (Clara's draft sheet, the ten-column design table with rule and "prevents" columns, the non-example sheet, Felix's Thursday episode account, a blank sample row); one A3 copy of the design table per group of four |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Every deck this year arrived ready-made: someone had already written the Sim(t), the times, the runs and the outcomes. Today students design the sheet that such a deck would have to be written on. The design is the place where most of the year's mistakes are either prevented or built in.

**Definition taught today.** A **record design** is the list of columns a record must have and the rule for filling in each one.

The case is a paper design for an invented study. Clara, a fictional Grade 7 student, drafts a sheet for recording invented simulation episodes at Fernmouth Junior Chess Club:

| Name | What they felt | Did it come true? |
|---|---|---|

Nobody collects any data, from anyone. The sheet is designed for invented records like the ones the class has used all year.

The redesigned sheet has ten columns, each with a filling rule and a reason:

| Column | Filling rule | Prevents |
|---|---|---|
| Card id | A code for one episode (for example CC1), with the invented character's name. One row per episode. | Mixing episodes together; treating the record as being about a person rather than an episode. |
| Sim(t) | The expected outcome, written so it passes the identifiability rule. | Entries that can never be judged. |
| Written at | The clock time the Sim(t) entry was written. | Back-filling going unnoticed (M7). |
| E(t) by window | E(t) on the 0–10 coding scale, window by window, coding intensity only. | Confusing intensity with sureness (M3). |
| θ | The threshold value used for this sheet, labelled as a convention. | Runs nobody can check; treating the number as a manuscript value (M8). |
| Run | Counted from the E(t) column with the run-counting rule — never from the outcome. | Letting the outcome decide the run, or the run decide accuracy (M1). |
| Outcome record | What actually happened, written separately from the Sim(t) entry. | Judging accuracy from memory or from the run. |
| Outcome known at | The clock time the outcome became known. | (With "written at") deciding prospective or back-filled by guesswork (M7). |
| Accuracy label | Accurate / inaccurate / cannot be judged, from the Sim(t) and the outcome record only, by the accuracy rule. | Filling accuracy from the run (M1). |
| Selection notes | Which episodes were put on the sheet, and why. | Hidden selection (Lesson 19). |

**Why the sources matter.** Core 3.4's Simulation coding row says "The active simulation must remain identifiable so later cycles can be compared against it." — the Sim(t) column and the identifiability rule are the classroom's way of honouring that. Clara's 'What they felt' column is a kind of report; Core 5.2 says introspective report "cannot bear the full interpretive weight of the model on its own", and in Clara's sheet it carries everything. As background only: Core 4.4 says any later empirical translation of TFL "would need some way of making visible" certain tendencies, and Core 4.6 adds that the account "does not fix a single observational scheme". Our sheet is a classroom record for invented episodes, not an empirical translation of TFL, and the Core does not prescribe it.

Conventions used (each a classroom convention, not a manuscript value):
- **C1 Coding scale.** E(t) is coded from 0 (no intensity described) to 10 (the highest intensity in the case).
- **C2 Threshold.** The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ.
- **C3 Run-counting rule.** A simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it. The persistence run is the number of windows in which it is active.
- **C7 Identifiability rule** (a classroom test for Core 3.4's "Simulation coding" requirement). A Sim(t) entry passes only if a second reader, given the record and what happened next, could decide whether it came true.
- **C8 Accuracy rule.** Accurate: the outcome record shows that everything the Sim(t) said would happen did happen. Inaccurate: the outcome record shows that at least one part did not happen. Cannot be judged: the entry fails the identifiability rule, or there is no outcome record.
- **C9 Prospective rule.** An entry is prospective only if its written-at time is earlier than its outcome-known time; an entry written at the same time or later is back-filled. Back-filled entries are listed separately and left out of every table and rate; they are never deleted.

**The misunderstanding this lesson prevents.** M7 in its design form: "a tidy sheet is a trustworthy sheet". A sheet without times, a separate outcome record and an intensity column that means only intensity cannot support any judgement, however neat it looks.

## Opening Problem (6 minutes)

Show Clara's sheet with one filled row:

| Name | What they felt | Did it come true? |
|---|---|---|
| Felix | really strongly that he'd win | yes |

Ask: *Using only this row, can you tell (1) what exactly Felix expected, (2) whether it was written before the game ended, (3) how long the simulation persisted?*

Likely answers:
- (1) "He expected to win." Ask: *win which game? by when?* The entry is close to identifiable but the sheet has no Sim(t) column, so the expectation is buried inside a feeling.
- (2) "Can't tell." Right — no times at all.
- (3) "A long time, because he felt it strongly." This is M3 and M1 together: strength of feeling has been used as a stand-in for E(t) and for the run. Note it on the board for later.

## Mini-Lesson (10 minutes)

Script: "A record design is the list of columns a record must have and the rule for filling in each one. Every column earns its place by preventing a mistake. We'll go column by column, and for each we ask: what goes in, by what rule, and what goes wrong without it?"

### Worked example

Three columns worked fully on the board:

1. **Sim(t).** Rule: the expected outcome, written so a second reader could decide whether it came true (identifiability rule). Clara's "really strongly that he'd win" becomes, for example, 'I will win tonight's first-round game'. Prevents: entries that can never be judged (accuracy "cannot be judged").
2. **Written at.** Rule: the clock time the entry was written, for example 19:05. Prevents: back-filling hidden inside a tidy sheet (M7).
3. **Outcome known at.** Rule: the clock time the outcome became known, for example 19:48. Prevents: guessing whether an entry was prospective. With column 2 it lets anyone apply the prospective rule: 19:05 is earlier than 19:48, so the entry is prospective; a same-minute entry would be back-filled.

### Non-example

A second draft, from another group:

| Card id | Sim(t) | Feeling score 0–10 (how confident the player felt) | Run | Right? |
|---|---|---|---|---|

It looks better: it has a card id and a Sim(t). But the "Feeling score" column mixes intensity with confidence (M3), so a run counted from it would rest on sureness, not E(t). It has no times, so prospective and back-filled entries cannot be told apart. And with no outcome record, "Right?" would be filled from someone's memory — or from the run.

## Workshop (18 minutes)

### Guided practice

Groups of four take the A3 design table. Partly completed with the teacher: the **E(t) by window**, **θ** and **Run** rows.

| Column | Filling rule | Prevents |
|---|---|---|
| E(t) by window | E(t) on the 0–10 coding scale for each window, coding ______ only, never ______. | ______ |
| θ | The value used, written on the sheet and labelled ______. | ______ |
| Run | Counted from the ______ column with the ______ rule, never from the ______. | ______ |

Answers: intensity, never sureness/confidence — prevents M3. θ labelled as a classroom convention — prevents runs that cannot be checked and M8. Run counted from the E(t) column with the run-counting rule, never from the outcome — prevents M1.

### Independent application

1. Complete the rule and "prevents" entries for **Outcome record**, **Accuracy label**, **Selection notes** and **Card id**.
2. Fill one sample row of the full ten-column sheet from this invented episode:

> *At the Thursday club evening, Felix writes a card at 19:05, during the opening moves of his first-round game: 'my opponent will resign before move 40'. The record keeper codes E(t) for the five windows in which the simulation is recorded as 8, 7, 6, 5, 4. The sheet uses θ = 5. The outcome record, written by the club's scorer: his opponent resigned on move 33, at 19:48. The sheet holds every first-round game from that evening for which a card was written before move 10.*

Expected answers:
1. Outcome record — what actually happened, written separately from the Sim(t), ideally by someone else or at a different time; prevents judging accuracy from memory or from the run. Accuracy label — accurate / inaccurate / cannot be judged by the accuracy rule, using only the Sim(t) and the outcome record; prevents filling accuracy from the run (M1). Selection notes — which episodes are on the sheet and why; prevents hidden selection (Lesson 19). Card id — one code per episode; prevents mixing episodes and keeps the record about episodes of invented characters, not about people.
2. Card id CC1 (Felix) · Sim(t) 'my opponent will resign before move 40' · written at 19:05 · E(t) 8, 7, 6, 5, 4 · θ = 5 (classroom convention) · run 5 (active in 1; E(1) to E(4) are 8, 7, 6, 5, all at or above 5, so active in 2–5; E(5) = 4 is below 5, so not carried into 6) · outcome record: resigned on move 33 · outcome known at 19:48 · accurate · selection: every first-round game that evening with a card written before move 10. Prospective (19:05 earlier than 19:48). Accept any card id code.

## Discussion (7 minutes)

**Prompt 1.** Why does the sheet need two clock times, instead of one tick box marked "written before the outcome"?

*Expected reasoning:* The prospective rule compares two times, and a same-minute entry counts as back-filled. A tick box is the writer's own say-so; a second reader cannot check it. Two clock times let anyone apply the rule.
*Common wrong answer:* "A tick is enough — people know whether they wrote it first."
*Response:* Show two invented rows: one ticked, one with 19:48 and 19:48. Ask which a second reader can classify (only the second — back-filled). Then link to Core 5.2's caution about report: "cannot bear the full interpretive weight of the model on its own".

**Prompt 2.** Clara suggests: "Put run and accuracy in one column — Long & right, Long & wrong, Short & right, Short & wrong. It saves space." Is that a good design?

*Expected reasoning:* No. The run must be counted from the E(t) column and the accuracy label from the outcome record. One combined column invites filling one from the other — exactly M1 — and a reader cannot check either part separately. The four-box table is built *from* the two columns later.
*Common wrong answer:* "It's the same information, so it doesn't matter."
*Response:* Ask which source each half of "Long & right" comes from. If two sources feed one box, one of them can quietly be skipped. Keep one column per source.

**Prompt 3.** If the class filled hundreds of rows of this sheet with invented episodes, could the sheet show that long runs make simulations accurate?

*Expected reasoning:* No. The sheet lets each card's persistence and accuracy be judged fairly and then counted. Any table from it is a pattern in those invented cards, open to alternative explanations and shaped by selection. It cannot show a cause, and it says nothing about real minds.
*Common wrong answer:* "Yes, with enough rows it would prove it either way."
*Response:* Ask what Lesson 19's event-type breakdown would look like on a huge sheet. More rows make the counts steadier; they do not turn a pattern into a cause. Then remind: the sheet is a paper design for invented records.

## Exit and Close (4 minutes)

**Exit ticket**. Each column rule below has a fault. Name the mistake it lets in and fix the rule.
1. *E(t): write how sure the player says they were, 0–10.*
2. *Written at: fill in at the end of the evening when the sheet is tidied.*

**Answers**.
1. Lets in M3 (confidence recorded as intensity). Fix: code intensity only on the 0–10 coding scale, window by window.
2. Lets in M7 (the time recorded is the tidying time, not when the entry was written; every entry would look back-filled or be guessed). Fix: the clock time the Sim(t) entry was written, recorded at that moment.

Close: "A fair record is designed before anything is written on it. Next lesson we look at claims from outside the classroom that try to carry this year's idea further than it can go."

## Support and extension

**Support.** Give each group the ten column names on cards and the ten "prevents" phrases on separate cards to match first; then write the rules. Supply the frame *Fill in ______ by ______, so that ______.*

**Extension.** Add one column that would let a reader check the Lesson 21 idea — whether input fitted the active simulation in each window — and write its filling rule. Then explain why adding it does not let the sheet show what mismatch *does* to a simulation. (Strong answers: a "fits / mismatch / no bearing" mark per window; the sheet would record mismatch but our run-counting rule does not model its effect, and one sheet of invented records cannot show a "more likely".)

## Homework notes

Homework 22 uses Iris Cole's draft sheet for an invented record of allotment cards: *Date · Feeling about the harvest · Right?* (5 points).

- **Task 1 (3 points, 1 per problem with its fix and reason).** Accept any three of: no Sim(t) column — add one, written to pass the identifiability rule, so accuracy can be judged; "Feeling about the harvest" mixes intensity with how sure or how pleased — replace with E(t) by window on the 0–10 coding scale, intensity only (M3); only a date, no clock times — add "written at" and "outcome known at" (M7); "Right?" has no outcome record behind it — add an outcome record written separately, then an accuracy label by the accuracy rule; no run or θ — add θ (labelled convention) and a run counted from the E(t) column; no selection notes.
- **Task 2 (2 points).** Written at: the clock time the Sim(t) entry was written, recorded at that moment (1 point for the rule). Outcome known at: the clock time the outcome became known; together they decide prospective or back-filled, preventing M7 (1 point for the rule and what it prevents).
