# Lesson 24 — Auditing A Study Report
**Grade 7** · Persistence Is Not Accuracy · **Quarter 3** · **45 minutes**

| | |
|---|---|
| **Question** | What is wrong with this report, and what should it have said? |
| **By the end** | Students audit a short report on a 12-card deck, find four faults of four different kinds (back-filled cards included, a wrong denominator, a causal conclusion, a counter-result written after the table), fix each with the rule that applies, recompute the table, and rewrite the conclusion as a bounded conclusion. |
| **Source** | Core 2.3 Affective Salience as Gain Control; classroom conventions C8–C11 (accuracy, prospective rule, cut-off, row rates) and the counter-result practice from Lesson 17 |
| **Before** | [Lesson 23 — Claims The Distinction Cannot Carry](Lesson_23_Claims_The_Distinction_Cannot_Carry.md) |
| **After** | [Lesson 25 — Building The Argument](../Q4/Lesson_25_Building_The_Argument.md) |
| **Student material** | [Printout](Printouts/Lesson_24_Printout.md) · [Homework](Homework/Lesson_24_Homework.md) |
| **Materials** | Printout (the 12 Tram Depot cards with times, Jonah's report, the fault log table, the corrected four-box frame, the rewrite frame); highlighters in two colours |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

This lesson brings the quarter's tools together on one document. Jonah, a fictional Grade 7 student, has written a report on an invented deck. Every fault in it is one the class has met — but here they sit together, in a tidy, confident report, which is how they usually appear. An audit names each fault, says which rule it breaks, fixes it, and then says what the report should have concluded.

**The Tram Depot Deck** (12 invented cards; all Arlo's, from one week at the Line 2 depot; runs counted with θ = 5). This is a different deck from Lesson 18's Set C.

| Card | Sim(t) | Written at | Outcome known at | Run | Accuracy |
|---|---|---|---|---|---|
| T1 | the 6:40 will leave the depot with all doors working | 06:10 | 06:40 | 5 | accurate |
| T2 | the relief driver will arrive before 07:00 | 06:20 | 06:58 | 2 | accurate |
| T3 | the rails at Mill Junction will be clear of leaves | 07:05 | 07:30 | 4 | inaccurate |
| T4 | the depot ticket machine will be refilled at 09:00 | 09:20 | 09:00 | 6 | accurate |
| T5 | the sander on tram 7 will work on the hill | 09:40 | 10:05 | 1 | inaccurate |
| T6 | the inspector will board at Beacon Stop | 10:10 | 10:25 | 3 | accurate |
| T7 | the points heater will be switched on at 11:00 | 10:30 | 11:00 | 4 | accurate |
| T8 | tram 4 will come back from the workshop before noon | 10:45 | 11:50 | 2 | inaccurate |
| T9 | the depot clock will be reset to the right time | 12:30 | 12:15 | 5 | accurate |
| T10 | the 13:10 will leave with fewer than 20 passengers | 12:50 | 13:10 | 3 | inaccurate |
| T11 | the lunchtime relief will swap drivers at Beacon Stop at 13:30 | 13:00 | 13:30 | 6 | inaccurate |
| T12 | it will start raining before the 15:00 run | 14:10 | 15:00 | 2 | inaccurate |

**Jonah's report**

> *Claim: Long-running cards in the Tram Depot Deck are accurate more often than short-lived ones.*
> *Table (made Friday 15:20): Long-running: 4 of 6 accurate = 67%. Short-lived: 2 of 12 accurate = 17%.*
> *Counter-result (written Friday 15:40): if long-running cards are accurate less often than short-lived ones, my claim is wrong.*
> *Conclusion: The Tram Depot Deck shows that persistence makes simulations accurate.*

**The four faults and their fixes (teacher reference).**

| # | Fault | Rule broken | Fix |
|---|---|---|---|
| F1 | T4 and T9 are back-filled (written 09:20 after an outcome known at 09:00; written 12:30 after 12:15), yet they are in the long row. | Prospective rule (C9) | List T4 and T9 separately; leave them out of the table. Long row: T1, T3, T7, T11 → 2 of 4 = 50%. |
| F2 | Short row divided by 12, the whole deck. | Row rate (C11): accurate in the row ÷ episodes in the row | Short row: T2, T5, T6, T8, T10, T12 → 2 of 6 = 33%. |
| F3 | "Persistence makes simulations accurate" — a cause, from a table of counts. | Lesson 20 (a table cannot support "makes"); the year's argument from Core 2.3 | A bounded conclusion that reports the counts for this deck and says what it does not show. |
| F4 | The counter-result was written at 15:40, after the table was made at 15:20. | Counter-result: stated before the records are examined (Lesson 17) | Say so in the report: this deck cannot be used as a test of the claim; the counter-result can be used on a new deck. |

Corrected table (10 prospective cards):

| | Accurate | Inaccurate | Row total | Row rate |
|---|---|---|---|---|
| Long-running | 2 (T1, T7) | 2 (T3, T11) | 4 | 2/4 = 50% |
| Short-lived | 2 (T2, T6) | 4 (T5, T8, T10, T12) | 6 | 2/6 = 33% |

Set aside (back-filled): T4, T9.

Model corrected conclusion: *In the 10 prospective cards of the invented Tram Depot Deck, 2 of 4 long-running cards (50%) and 2 of 6 short-lived cards (33%) were accurate. Two back-filled cards (T4, T9) were listed and set aside. The counter-result was written after the table, so this deck does not test the claim. The rows are small — one card would change either rate by 17 to 25 points — and the table shows nothing about what makes a simulation accurate: in the Core, E(t), which decides persistence, adds no content (Core 2.3). It says nothing about real people.*

Conventions used (each a classroom convention, not a manuscript value):
- **C2 Threshold.** The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ.
- **C8 Accuracy rule.** Accurate: the outcome record shows that everything the Sim(t) said would happen did happen. Inaccurate: the outcome record shows that at least one part did not happen. Cannot be judged: the entry fails the identifiability rule, or there is no outcome record.
- **C9 Prospective rule.** An entry is prospective only if its written-at time is earlier than its outcome-known time; an entry written at the same time or later is back-filled. Back-filled entries are listed separately and left out of every table and rate; they are never deleted.
- **C10 Cut-off.** Long-running: a run of 4 windows or more. Short-lived: a run of 3 windows or fewer. Only prospective, judged episodes (accurate or inaccurate) enter the four-box table.
- **C11 Row rates.** Row rate = accurate in the row ÷ episodes in the row; give the fraction and the percent rounded to the nearest whole percent.

**The misunderstanding this lesson prevents.** "A report with a table in it is evidence." Students learn to check where each number came from before believing the sentence built on it (M7 and M1 inside one document).

## Opening Problem (6 minutes)

Hand out the printout. Students read Jonah's report only (not the cards yet) and answer: *Without looking at the cards, which sentence would you check first, and why?*

Likely answers:
- "The conclusion — 'makes' is too strong." Good instinct; keep it for F3.
- "The short row — 2 of 12 looks odd when there are only 12 cards in the deck and 6 are long." Excellent; that is F2.
- "The times — the counter-result is later than the table." Excellent; F4.
- "Nothing, it has numbers." Ask where the 6 and the 12 came from. We cannot know until we look at the cards.

## Mini-Lesson (10 minutes)

Script: "An audit has three columns: the fault, the rule it breaks, and the fix. We don't just say 'wrong'; we say which rule and what the right version is. And we check the arithmetic again after every fix, because fixing one fault changes numbers elsewhere."

### Worked example

**F1 — back-filled cards in the table.**
1. Apply the prospective rule to every card: compare *written at* with *outcome known at*.
2. T4: written 09:20, outcome known 09:00 → written after → back-filled. T9: written 12:30, outcome known 12:15 → back-filled. Every other card was written before its outcome → prospective.
3. Both T4 and T9 are long-running and accurate. Jonah's long row (6 cards, 4 accurate) includes them.
4. Fix: list T4 and T9 separately — never deleted — and leave them out. Long row becomes T1, T3, T7, T11: 2 accurate of 4 = 50%.
5. Effect: the long rate drops from 67% to 50%. The two back-filled cards made the long row look better.

### Non-example

A pupil's audit line: *"F1: Jonah should delete T4 and T9 because they are wrong."*

Two mistakes. T4 and T9 are not "wrong" — both are labelled accurate. They are back-filled: written after their outcomes were known, so they cannot count as tests of anything. And the rule says back-filled entries are listed separately and left out of every table and rate; they are never deleted. A reader needs to see what was set aside and why.

## Workshop (18 minutes)

### Guided practice

**F2 — the short row.** Pairs, with the frame: *Jonah divided by ______, which is ______. The rule says divide by ______. The short row is cards ______, so the rate is ______ of ______ = ______.*

Answer: Jonah divided by 12, the whole deck. The rule says divide by the episodes in the row. The short row is T2, T5, T6, T8, T10, T12, so the rate is 2 of 6 = 33%. Check: 4 long + 6 short + 2 set aside = 12 cards. ✓

### Independent application

Alone:
1. Name fault F3 and F4: what each is, and which rule or lesson it breaks.
2. Fill in the corrected four-box table.
3. Rewrite Jonah's conclusion as a bounded conclusion (it must give both corrected row rates, mention the set-aside cards, say what the counter-result's timing means, and say what the table does not show).

Expected answers:
1. F3: "persistence makes simulations accurate" claims a cause from counts; a table of counts cannot support "makes" (Lesson 20), and the year's argument from Core 2.3 gives no reason why persistence would make content right. F4: the counter-result (15:40) was written after the table (15:20); a counter-result must be stated before the records are examined (Lesson 17), so the deck does not test the claim.
2. Long 2 accurate, 2 inaccurate, 4, 50%; short 2 accurate, 4 inaccurate, 6, 33%; T4 and T9 set aside.
3. See the model corrected conclusion above. Accept any version that includes: both corrected rates with fractions; T4 and T9 listed and set aside; the counter-result not counted as a test; no causal claim; a limit (small rows, invented deck, nothing about real people).

## Discussion (7 minutes)

**Prompt 1.** After the fixes, long-running cards were accurate 50% of the time and short-lived 33%. So Jonah's claim passed its test after all?

*Expected reasoning:* No. The counter-result was written after the table, so there was no test to pass. The corrected table does point the way Jonah claimed, and the report should say so — but with 4 and 6 cards, one card changes everything: if T1 had been inaccurate, the long row would be 1 of 4 = 25%.
*Common wrong answer:* "Yes — 50% is higher than 33%, so the claim survived."
*Response:* Ask what a test needs (a counter-result stated before looking). Then recompute with T1 flipped on the board, to show how fragile a 4-card row is.

**Prompt 2.** Why not simply delete T4 and T9 from the deck?

*Expected reasoning:* The prospective rule says back-filled entries are listed separately and never deleted. A reader needs to see that two cards were set aside, which ones and why — otherwise they cannot check the audit, and the set-aside cards (both long and accurate) are exactly the kind that change the result.
*Common wrong answer:* "They're not allowed in the table, so they're useless — delete them."
*Response:* Ask: *if you were checking someone else's report and two cards were missing without a word, what would you suspect?* Listing them is what makes leaving them out believable.

**Prompt 3.** Which of the four faults could no recalculation fix?

*Expected reasoning:* F3 and F4. F1 and F2 are fixed by applying a rule and recomputing. F3 is a claim the table could never support, whatever the numbers; F4 cannot be repaired after the fact — a counter-result written late can only be reported honestly and used on a new deck.
*Common wrong answer:* "All of them — once the numbers are right, the report is right."
*Response:* Ask the class to imagine the numbers had come out 90% against 10%. Would "persistence makes simulations accurate" then be supported? (No — Lesson 20.) Would the counter-result then have been written in time? (No.)

## Exit and Close (4 minutes)

**Exit ticket**. A report line about an invented deck: *"Out of 7 short-lived cards, 3 were accurate and 4 inaccurate, so the short row rate is 3 ÷ 4 = 75%."*
1. Name the fault.
2. Give the correct rate.

**Answers**.
1. Wrong denominator: divided by the inaccurate cards instead of all the episodes in the row.
2. 3 ÷ 7 = 43%.

Close: "This quarter we tested claims honestly: counter-results first, pools with their parts, surprising decks reported in full, rates kept apart from verdicts, mismatch kept apart from accuracy, records designed fairly, outside claims held to scope, and reports audited. Next quarter we build all of it into one argument and see which challenges land. The Quarter 3 project is due now; the test is next period."

## Support and extension

**Support.** Give the fault log with the "rule broken" column filled in (prospective rule; row-rate rule; pattern-versus-cause; counter-result timing) so students match faults to rules. Mark the written-at and outcome-known-at columns in two colours so back-filled cards stand out.

**Extension.** Jonah's counter-result was written late. Write the counter-result he *should* have written before 15:20, and a second, stricter claim about the deck that the corrected table would count against. Then explain why the stricter claim is still not a fair test of anything if you write it now. (Example: "In the Tram Depot Deck, every long-running prospective card is accurate" — the corrected table meets its counter-result through T3 and T11 — but written after seeing the table it tests nothing.)

## Homework notes

Homework 24 uses Dov Brenner's Bridge Road deck (11 invented cards from the library van's Bridge Road stop; 5 points). Prospective cards: long-running 4 (3 accurate), short-lived 6 (2 accurate). Card BR6 is short-lived and inaccurate, written at 11:05 with its outcome known at 11:00. Dov's report: *"Long: 3 of 4 = 75%. Short: 2 of 7 = 29%. Counter-result (written after the table): if long-running cards are not accurate more often, I'm wrong. Conclusion: so the next long-running card on the Bridge Road round will be right."*

- **Task 1 (3 points, 1 per fault named with its fix).** (a) BR6 is back-filled (11:05 is after 11:00) and was included in the short row; list it separately — short row 2 of 6 = 33%. (b) The conclusion is a case claim about a future card drawn from a pattern; a rate cannot settle one card (Lesson 20). (c) The counter-result was written after the table, so the deck does not test the claim.
- **Task 2 (2 points).** Bounded rewrite: gives 3 of 4 (75%) and 2 of 6 (33%) and notes BR6 set aside (1); claims nothing about the next card or about cause, and notes the deck is small and invented (1). Example: *"In the 10 prospective Bridge Road cards, 3 of 4 long-running and 2 of 6 short-lived cards were accurate (BR6 set aside as back-filled). This invented deck does not tell us whether any future card will be accurate."*
