# Lesson 6 — A Fair Comparison
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **45 minutes**

| | |
|---|---|
| **Question** | When two runs differ, can we say E(t) made the difference? |
| **By the end** | Students check a two-record comparison against a list of things that must be held constant, name every second difference that breaks it, redesign the comparison so that only E(1) differs, compute the runs, and say what the redesigned comparison does and does not show. |
| **Source** | Core 2.3 Affective Salience as Gain Control; Core 4.1 Affective Salience and Persistent Thought (Persistence bullet: "while ambiguity is held constant"); Exploratory 2.3 Affective Salience as Gain Control on Persistence ("carrying the same informational payload"), taught as the Exploratory Edition's wording |
| **Before** | [Lesson 5 — Three Ways Out](Lesson_05_Three_Ways_Out.md) |
| **After** | [Lesson 7 — The Technical Word](Lesson_07_The_Technical_Word.md) |
| **Student material** | [Printout](Printouts/Lesson_06_Printout.md) · [Homework](Homework/Lesson_06_Homework.md) |
| **Materials** | Printout (Felix's two game records with board notes; the hold-constant checklist; Priya's two records; the redesign frame; Marisol's two-day records); a chessboard set up in two positions for the opening (or the two board diagrams described on the printout) |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Lessons 2–5 changed one setting at a time on purpose. Real records are not so tidy: two records may differ in several things at once. Then a difference in runs cannot be pinned on any one of them.

**Definitions taught today.**
- **fair comparison**: a comparison of two cases that differ in only one thing, so that thing is the only possible explanation of a difference.
- **held constant**: kept the same in both cases of a comparison, so it cannot explain a difference.

The Core itself states its persistence prediction as a fair comparison. Core 4.1, Persistence bullet: "When affective support attached to an active simulation increases while ambiguity is held constant, the model is expected to maintain that simulation across more successive windows and for longer durations." The phrase "while ambiguity is held constant" matters: ambiguity (input that fits more than one reading, Grade 6) is something the Core links to other effects (the belief prior acts "under ambiguity", Core 2.4), so a comparison where ambiguity also changes is not the comparison the Core describes.

The Exploratory Edition says something similar about content: "High-salience content is more likely to survive from one cycle into the next, more readily reactivated after a quiet interval, and more resistant to extinction than low-salience content carrying the same informational payload" (Exploratory 2.3). Teach it as *the Exploratory Edition says*; the Core's own wording is the Core 4.1 bullet.

**What to hold constant in our records** (the checklist):
1. the same `Sim(t)` content;
2. the same ambiguity (how clear the input is);
3. the same θ;
4. the same fading rate;
5. the same reinforced or recorded windows (none, or the same ones).
Only E(1) may differ.

In our records, the arithmetic of a run uses only E(t), θ and the fading rate. But a record describes a situation, and when we use two records to illustrate what the Core says about E(t), anyone could point to an uncontrolled difference — "the position was unclear, that kept it going" — and the record gives us no way to rule it out.

**What a fair comparison of invented records shows.** It shows what our rule implies when only E(1) changes. It is not evidence about how real minds work: the records are invented and the numbers are classroom conventions.

**The misunderstanding this lesson prevents.** Seeing one difference (E(1)) and stopping there. Students must look for the *second* difference before crediting the first.

## Opening Problem (6 minutes)

Board (and printout):

> *Felix Moreau plays two Thursday games at Fernmouth Junior Chess Club. Both times his `Sim(t)` is "my opponent will castle on her next move". θ = 5, fading rate 2 (classroom conventions, not manuscript values).*
> *Game A: E(1) = 9 → E(t) 9, 7, 5, 3 → run 4. Game B: E(1) = 5 → E(t) 5, 3 → run 2.*

Ask: "Game A's run is twice as long. Did E(1) make the difference? What else would you want to know?"

Likely answers:
- "Yes — 9 is bigger than 5." Accept the arithmetic; then ask whether anything *else* about the two games could differ.
- "Maybe the games were different." Push for which difference. Then reveal the board notes: *Game A: the position was unclear — castling and a rook move both looked possible. Game B: the board made castling obvious — nothing else made sense.*

## Mini-Lesson (10 minutes)

Script (teacher's words):

> A comparison is fair when the two cases differ in only one thing. Then that thing is the only possible explanation of a difference. The Core states its persistence prediction this way: more affective support 'while ambiguity is held constant'. So before we say E(t) made the difference, we check that everything else was held constant. Here is our checklist.

Read the five items; write them on the board.

### Worked example

Felix's Games A and B against the checklist.

| Checklist item | Game A | Game B | Held constant? |
|---|---|---|---|
| `Sim(t)` content | "my opponent will castle on her next move" | same | yes |
| ambiguity | unclear: castling or a rook move both possible | clear: castling obvious | **no** |
| θ | 5 | 5 | yes |
| fading rate | 2 | 2 | yes |
| reinforced / recorded windows | none | none | yes |
| E(1) | 9 | 5 | differs (the one allowed) |

Verdict: **not a fair comparison.** Two things differ: E(1) and ambiguity. The Core 4.1 prediction is stated "while ambiguity is held constant", and this pair does not hold it constant. We cannot say from this pair that E(1) alone made the difference.

### Non-example

Priya compares two of her own simulations from one market morning: "the delivery van will be late" (E(1) = 9, run 4) and "the till roll will run out before noon" (E(1) = 5, run 2). Same θ = 5, same fading rate 2, both described as clear. *That's fair — everything is the same except E(1).*

Why it is not fair: the **content** differs. They are two different simulations. The checklist's first item fails. (The Exploratory Edition puts the same point as comparing content "carrying the same informational payload", Exploratory 2.3.) It looks fair because all the *numbers* match except E(1); content is not a number, so it is easy to miss.

## Workshop (18 minutes)

### Guided practice

Redesign Felix's comparison so it is fair. Support: a redesign frame on the printout —

*Keep the same: ______ (content), ______ (ambiguity), θ = ___, fading rate ___, recorded windows: ______. Change only: E(1) from ___ to ___.*

Model answer (built together): Game C and Game D, both with the unclear position (castling or a rook move both possible), both "my opponent will castle on her next move", θ = 5, fading rate 2, no recorded windows. Game C: E(1) = 9 → 9, 7, 5, 3 → **run 4**. Game D: E(1) = 5 → 5, 3 → **run 2**.

Ask: "In C and D, what is the only thing that could explain the difference in runs?" (E(1).) "What does this comparison show?" (That under our rule, with everything else held constant, a higher E(1) gives a longer run — the pattern Core 4.1's Persistence bullet describes.) "What does it not show?" (Anything about real chess players: the records are invented and the numbers are conventions.)

### Independent application

Marisol Reyes at Beacon Hill weather station, two Tuesdays. Same `Sim(t)` both days: "the anemometer will read above 20 km/h at 15:00". Both days the sky to the west was clear and the forecast board said "breezy". θ = 5 (classroom convention, not a manuscript value).

- Day 1: E(1) = 10, fading rate 1.
- Day 2: E(1) = 6, fading rate 2.

Tasks: (a) compute both runs; (b) use the checklist to find every difference besides E(1); (c) redesign so only E(1) differs, and compute the redesigned Day 2 run; (d) one sentence on what the redesigned comparison shows and does not show.

Expected answers:
- (a) Day 1: 10, 9, 8, 7, 6, 5, 4 → **run 7**. Day 2: 6, 4 → **run 2**.
- (b) The fading rate differs (1 versus 2). Content, ambiguity, θ and recorded windows are the same.
- (c) Hold the rate at 1 on both days: redesigned Day 2: 6, 5, 4 → **run 3**. Now 7 versus 3, with only E(1) differing. (Holding both at rate 2 is equally acceptable: Day 1 at rate 2: 10, 8, 6, 4 → run 4; Day 2: run 2.)
- (d) Under our rule, with the rest held constant, the higher E(1) gave the longer run; it shows nothing about real weather volunteers and does not show which simulation came true.

## Discussion (7 minutes)

1. "Games C and D are fair. Do they show that, in real chess players, intense expectations last longer?"
   *Expected reasoning:* No. The records are invented and the numbers (θ, fading rate, the 0–10 scale) are classroom conventions. The pair shows what our rule implies when only E(1) changes — which matches the pattern the Core 4.1 Persistence bullet states as an expectation of the model.
   *Common wrong answer:* "Yes, it proves the Core is right."
   *Response:* Ask where the numbers 9, 5 and 2 came from. We chose them. A comparison of our own invented numbers can show what a rule does; it cannot test whether the rule describes anyone.
2. "Which edition says 'carrying the same informational payload', and why does it matter which?"
   *Expected reasoning:* The Exploratory Edition (Exploratory 2.3). The Core is the authority this year; its own condition is "while ambiguity is held constant" (Core 4.1). We may use the Exploratory wording only as *the Exploratory Edition says*, never as a Core claim.
   *Common wrong answer:* "It doesn't matter, they're both TFL."
   *Response:* The two editions say different things in places. Attaching a sentence to the wrong edition is like quoting the wrong author. Label it every time.
3. "Felix's opponent in Game A was a different person from Game B. Does that break the redesigned comparison too?"
   *Expected reasoning:* It is another difference, so by the strict definition it should be named. Whether it could explain a different run is the question; if we cannot rule it out, the fair design holds it constant (same opponent) or at least reports it.
   *Common wrong answer:* "No, the opponent doesn't matter for Felix's E(t)."
   *Response:* Maybe — but "doesn't matter" is a claim, and the record gives no evidence for it. The honest move is to hold it constant or name it as a limit.

## Exit and Close (4 minutes)

**Exit ticket**
1. Two records: same content, same θ, same fading rate, E(1) 8 versus 4, but one record has a reinforced window and the other does not. Fair? Why or why not?
2. Complete: "A fair comparison differs in only ______, so that it is the only possible ______ of a difference."
3. What does Core 4.1 say must be held constant in its persistence prediction?

**Answers**
1. Not fair: the reinforced window is a second difference; it changes the E(t) column independently of E(1).
2. one thing; explanation.
3. Ambiguity ("while ambiguity is held constant", Core 4.1).

Close: "We have been using the word *persistence* in a strict way for six lessons. Next lesson: where the everyday word and the course's word part company."

## Support and extension

- **Support.** Give the checklist as five tick-boxes on a card, with two columns (Record 1 / Record 2). Students tick only when the two entries are identical. Any unticked box except E(1) means *not fair*. For content, students read both `Sim(t)` entries aloud and ask: would the same outcome make both come true?
- **Extension.** Write a comparison of two Otto records that is fair on all five checklist items but still could mislead a reader — for example because the two records come from different crossings with different fog. Explain what extra item you would add to the checklist, and why the Core's wording "while ambiguity is held constant" might already cover it.

## Homework notes

New case: Dov Brenner, library van, two trips. `Sim(t)` both times "the bridge on Fern Road will be closed for repairs". θ = 5. Trip 1: E(1) = 9, fading rate 3; the "Road works" sign was hidden behind a parked lorry. Trip 2: E(1) = 6, fading rate 3; the sign was clearly visible.

- **Task 1 (1 point).** Trip 1: 9, 6, 3 → run 3. Trip 2: 6, 3 → run 2. Both for the point.
- **Task 2 (2 points).** Not fair (1): ambiguity differs as well as E(1) — the hidden sign makes the input unclear on Trip 1 and clear on Trip 2 (1). Content, θ, rate and recorded windows are the same.
- **Task 3 (2 points).** Redesign: both trips with the same sign visibility (both hidden or both visible), same content, θ = 5, rate 3, no recorded windows; only E(1) differs (1). Phrase from Core 4.1: "while ambiguity is held constant" (1).
