# Lesson 8 — Checking A Run Calculation
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **45 minutes**

| | |
|---|---|
| **Question** | Where exactly does this run calculation go wrong, and what is the right answer? |
| **By the end** | Students audit a fictional worksheet line by line: recompute independently, locate each faulty line, name the convention it breaks and the type of error (rule application, counting, or source label), fix it, follow its effect to the final answer, and write the corrected result with its labels. |
| **Source** | Core 2.5 Core Integration and Persistence Structure; classroom conventions C2–C6 (Lessons 2–5) |
| **Before** | [Lesson 7 — The Technical Word](Lesson_07_The_Technical_Word.md) |
| **After** | [Lesson 9 — Did It Come True?](../Q2/Lesson_09_Did_It_Come_True.md) |
| **Student material** | [Printout](Printouts/Lesson_08_Printout.md) · [Homework](Homework/Lesson_08_Homework.md) |
| **Materials** | Printout (all conventions C1–C6 on one card; Jonah's Arlo worksheet with numbered lines; the audit table; Jonah's Felix worksheet); two pen colours per student (one for recomputing, one for marking faults); the Q1 project, due before the test |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Every convention this quarter is a place where a calculation can go wrong. An audit is the skill of finding *where* and *why*, not just noticing that a final number is off. Recall the Grade 6 term **audit**: "checking a record entry by entry against stated rules and writing a specific fix for each fault".

Three types of fault show up in run calculations:
- **rule application** — a convention used wrongly (fading through a reinforced window, the wrong θ, fading window 1);
- **counting** — the run counted as carries instead of active windows, or a seconds conversion slipped;
- **source label** — a classroom convention presented as a manuscript value (e.g. "θ = 5 (Core 2.5)"). This changes no number, but it misstates what the Core says (source tension 2: Core 2.5 names the threshold and gives no value).

**The audit routine** (printed on the printout):
1. **Recompute first**, from the task alone, without looking at the worksheet's working.
2. **Compare line by line.** Mark the first line that differs from yours.
3. **Name** the convention broken (C-number) and the fault type.
4. **Fix** the line and follow its effect: which later lines change because of it (error carried forward)?
5. **Write** the corrected final answer, with every convention labelled.

**The misunderstanding this lesson prevents.** Treating "the final answer is wrong" as an audit. Two faults can push in different directions, or a right final answer can sit on wrong working; only a line-by-line check shows what happened. And a label error counts even when every number is right.

## Opening Problem (6 minutes)

Board: *Jonah's final answer: "Arlo's run = 3 windows = 0.6 s." The correct answer is 7 windows = 1.4 s.*

Ask: "Jonah is out by 4 windows. Is that one mistake or several? What would you check first?"

Likely answers:
- "He just miscounted." Possible — but ask: could a single miscount lose 4 windows? Students should want to see the working.
- "Check his E(t) column." Good — that is step 2. But first: what should the column be? That is step 1. Hand out the worksheet.

## Mini-Lesson (10 minutes)

Script (teacher's words):

> An audit starts with *your own* answer, made from the task, not from Jonah's working — otherwise his slips steer you. Then you go line by line. For each fault you name the rule and the type, fix it, and follow it forward. Last, you label every convention in the corrected answer.

The task Jonah was given (also on the printout): *Arlo Penn, tram Line 2. `Sim(t)`: "the Beacon Stop shelter light will be off". E(1) = 7, fading rate 1, the record states E(3) = 8. θ = 5. Find the persistence run in windows and in seconds at 200 ms.*

Jonah's worksheet:

| Line | Jonah wrote |
|---|---|
| 1 | θ = 5 (Core 2.5) |
| 2 | E(t): 7, 6, 5, 4 |
| 3 | Carried out of windows 1, 2, 3. Window 4 is below θ. |
| 4 | Run = 3 windows = 0.6 s |

### Worked example

**Step 1 — recompute.** Window 1: 7 (given). Window 2: 7 − 1 = 6. Window 3: reinforced, stated 8. Window 4: 8 − 1 = 7. Window 5: 6. Window 6: 5. Window 7: 4.

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| E(t) | 7 | 6 | 8 (stated) | 7 | 6 | 5 | 4 |
| Carried out? | yes | yes | yes | yes | yes | yes | no |

Run = 7 windows (window 7 is active, carried in from window 6 where E = 5 is at θ). 7 × 0.2 = 1.4 s (C6, classroom convention, not a manuscript value).

**Steps 2–4 for the first fault.** Line 2 is the first line that differs from ours: Jonah wrote E(3) = 5. He applied the fading rate in window 3, but the record states E(3) = 8. Rule broken: C4 ("In a reinforced window the record states E(t) and the fading rate is not applied in that window"). Type: rule application. Fix: E(t) = 7, 6, 8, 7, 6, 5, 4. Effect forward: line 3 must now say carried out of windows 1–6, and line 4's run changes.

### Non-example

Another student's "audit" of the same worksheet: *Wrong. Should be 7 windows, 1.4 s.*

Why it is not an audit: it names no line, no rule and no fault type, and it does not say whether there was one mistake or three. Jonah could not learn from it, and a reader cannot check it. It also misses line 1 entirely, because line 1's fault changes no number.

## Workshop (18 minutes)

### Guided practice

Finish the audit of the Arlo worksheet together, using the audit table on the printout (*Line · What Jonah wrote · Fault · Rule broken · Type · Fix · Effect forward*).

| Line | Fault | Rule broken | Type | Fix | Effect forward |
|---|---|---|---|---|---|
| 1 | presents θ = 5 as a Core 2.5 value | C2; Core 2.5 names a threshold but gives no value | source label | θ = 5 (classroom convention, not a manuscript value) | no number changes |
| 2 | faded window 3 | C4 | rule application | 7, 6, 8, 7, 6, 5, 4 | lines 3 and 4 change |
| 4 | counted carries (3) instead of active windows — even on his own column, window 4 is active, so his run should have been 4 | C3 | counting | count active windows | run and seconds change |

Corrected answer: **run 7 windows; 7 × 0.2 = 1.4 s (200 ms per window: classroom convention, not a manuscript value); θ = 5 (classroom convention, not a manuscript value).**

Ask: "Fix only line 2 and keep Jonah's counting habit. What would he have written?" (6 carries → 6 windows.) "Fix only the counting and keep his column?" (4 windows.) The two faults each cost windows independently; together they cost 4.

### Independent application

Jonah's second worksheet. The task: *Felix Moreau, chess club. `Sim(t)`: "my opponent will resign before move 20". E(1) = 8, fading rate 2, no recorded windows. **θ = 7** for this task. Find the run in windows and in seconds at 200 ms, and name how it ended.*

| Line | Jonah wrote |
|---|---|
| 1 | E(t): 8, 6, 4 |
| 2 | Carried out of windows 1 and 2; window 3 below θ. |
| 3 | Run = 3 windows = 0.6 ms |
| 4 | Ending: released, because E(t) went below θ. |

Students recompute, complete the audit table and write the corrected answer.

Expected answer:
- Recompute: 8, 6 → E(1) = 8 is at or above 7, carried; E(2) = 6 is below 7, active but not carried. **Run 2 windows; 2 × 0.2 = 0.4 s** (classroom convention, not a manuscript value). **Ending: decayed** (fall 8 → 6 equals the fading rate 2, and 6 is below θ = 7).
- Line 1–2 fault: used θ = 5 (the default) instead of the stated θ = 7 — C2 ("unless the task states another value"); rule application. With θ = 7 the column stops at 6.
- Line 3 fault: "ms" for seconds, and no convention label — C6; counting/conversion (accept "label" as the type if the student focuses on the missing label). The run itself follows from line 2's fault; with the right θ it is 2.
- Line 4 fault: *released* needs a recorded fall larger than the fading rate; this fall equals the rate — C5; rule application. Fix: decayed.

## Discussion (7 minutes)

1. "Line 1 of the Arlo worksheet changes no number. Why is it still a fault?"
   *Expected reasoning:* It says the Core gives θ = 5. Core 2.5 names "A persistence threshold" with no value. A reader would take a classroom choice for a manuscript claim. Mislabelling a source is an error about what the Core says, even when every calculation is right.
   *Common wrong answer:* "It doesn't matter — the answer's the same."
   *Response:* Ask: if a Grade 8 student read Jonah's sheet and quoted "the Core's threshold of 5" in a report, whose error would that be? Labels are how we stop conventions turning into claims.
2. "Suppose a worksheet gets 7 windows by faulting twice in opposite directions. Is the worksheet correct?"
   *Expected reasoning:* No. The final number happens to match, but the working breaks two rules; on another record the faults would not cancel. An audit checks every line, not just the bottom one.
   *Common wrong answer:* "Yes — right answer is right answer."
   *Response:* Give a quick example: fading window 3 (−3 windows) and counting one extra window per run can land on a correct-looking number by chance. A method that is right only by luck is not right.
3. "In Felix's worksheet, Jonah used θ = 5 although the task said 7. Which rule protects against that, and why does the course keep that rule?"
   *Expected reasoning:* C2: "θ is 5 unless the task states another value". The default exists only because the Core gives no value; when a task states one, the task's value is the convention in force. Results depend on which θ is used (Lesson 3), so using the wrong one changes the answer.
   *Common wrong answer:* "5 is the real threshold, so 7 must be a mistake in the task."
   *Response:* There is no real threshold in the Core. Every θ is chosen; the task chose 7.

## Exit and Close (4 minutes)

**Exit ticket**
1. A worksheet: *E(1) = 9, rate 3, the record states E(2) = 9, θ = 5. E(t): 9, 6, 3. Run = 3.* Find the first faulty line, the rule, and the correct run.
2. Name the three fault types we used today.

**Answers**
1. The E(t) column: window 2 is reinforced (stated 9), so it is not faded (C4). Correct column 9, 9, 6, 3 → carried out of windows 1–3; window 4 (E = 3) → run 4.
2. Rule application; counting (including conversion); source label.

Close: "This quarter we learned to say how long a simulation lasted, under conventions we label, and how it ended. Not once did we ask whether it was right. Next quarter begins there: what does it take to judge whether a Sim(t) came true?" Remind students that the project is due before the test.

## Support and extension

- **Support.** Pre-fill step 1 (the correct column) on a separate strip for students who struggle with the arithmetic, so the lesson's skill — locating and naming faults — is still practised. Give a fault-type card with one example of each type.
- **Extension.** Write your own three-line worksheet for a new invented Otto record that contains exactly one fault of each type, with a key. Swap with a partner; each audits the other's sheet. Then check: did your partner's audit find the source-label fault, the one that changes no number?

## Homework notes

New case: Iris Cole, "the water butt will overflow before the shower ends". E(1) = 8, fading rate 2, the record states E(2) = 9, θ = 5. The worksheet (found in the allotment hut) reads: *E(t): 8, 6, 4. Run = 3 windows = 0.6 ms.*

- **Task 1 (2 points).** Correct column 8, 9, 7, 5, 3 → carried out of windows 1–4; window 5 (E = 3) → **run 5**; 5 × 0.2 = **1.0 s**. 1 point for the column and run; 1 point for the seconds.
- **Task 2 (2 points).** Fault 1: faded the reinforced window 2 (C4; rule application) → fix: use the stated 9. Fault 2: "ms" instead of seconds and no label (C6; conversion / label) → fix: 1.0 s at 200 ms per window, a classroom convention. 1 point per fault named with its fix.
- **Task 3 (1 point).** Conventions labelled: θ = 5, the fading rate rule, 200 ms per window (each "classroom convention, not a manuscript value"); all three for the point.
