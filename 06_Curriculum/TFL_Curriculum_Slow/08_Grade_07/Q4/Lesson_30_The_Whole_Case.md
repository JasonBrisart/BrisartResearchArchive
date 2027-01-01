# Lesson 30 — The Whole Case
**Grade 7** · Persistence Is Not Accuracy · **Quarter 4** · **45 minutes**

| | |
|---|---|
| **Question** | Can we carry the whole method through a new deck with little support? |
| **By the end** | Students write a counter-result before seeing a new deck, check every card is prospective, compute twelve runs from E(1), fading rates, reinforced windows, a recorded fall and a replacement, build the four-box table, compute row rates, decide whether the counter-result was met, and write an honest bounded conclusion when the result goes against the claim they tested. |
| **Source** | Core 2.3 Affective Salience as Gain Control; Core 2.5 Core Integration and Persistence Structure |
| **Before** | [Lesson 29 — Explaining The Distinction](Lesson_29_Explaining_The_Distinction.md) |
| **After** | [Lesson 31 — Practice Final](Lesson_31_Practice_Final.md) (the Quarter 4 test comes first, in its own period) |
| **Student material** | [Printout](Printouts/Lesson_30_Printout.md) · [Homework](Homework/Lesson_30_Homework.md) |
| **Materials** | Printout in two parts: page 1 (Clara's claim and the counter-result box) handed out first; pages 2–3 (the Lockside Deck, the conventions box, the run grid, the blank four-box table, the conclusion frame) handed out only after every counter-result has been written; one envelope per pair for the counter-results |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Every step of the year's method has been practised on its own. Today the steps run in order on a deck nobody has seen, with as little support as the class can manage:

1. Write the counter-result **before** the deck is seen (Lesson 17).
2. Check every card is prospective: written-at earlier than outcome-known (Lesson 10).
3. Compute every run with the run-counting rule, including reinforced windows, a recorded fall and a replacement (Lessons 2–5).
4. Sort into the four-box table at the cut-off (Lesson 12) and compute row rates (Lesson 13).
5. Open the envelope: was the counter-result met? (Lessons 17, 19).
6. Write a bounded conclusion that reports what happened, including a result that goes against the claim being tested (Lessons 19–20, 25).

**The Lockside Deck** (12 invented cards from Nell Ashby's week at Fernmouth Lock; all prospective; θ = 5):

| Card | Sim(t) | E(1) | Rate | Record notes | E(t) while active | Run | Outcome | Accuracy |
|---|---|---|---|---|---|---|---|---|
| LS1 | the narrowboat Curlew will reach the top gate before 9:00 | 8 | 1 | — | 8, 7, 6, 5, 4 | 5 | arrived 8:52 | accurate |
| LS2 | the bottom paddle will stick on the first turn | 6 | 2 | — | 6, 4 | 2 | stuck on the first turn | accurate |
| LS3 | the hire boat will bump the lock wall on the way in | 9 | 2 | window 3 reinforced to 9 | 9, 7, 9, 7, 5, 3 | 6 | came in without touching | inaccurate |
| LS4 | the lock will fill to the top mark within 6 minutes | 7 | 1 | window 2: E(t) recorded as 1 | 7, 1 | 2 | filled in 5 minutes | accurate |
| LS5 | the coal barge Teal will need both bottom gates opened | 5 | 2 | — | 5, 3 | 2 | one gate was enough | inaccurate |
| LS6 | the cyclist on the towpath will stop to watch the lock | 4 | 1 | — | 4 | 1 | rode on | inaccurate |
| LS7 | the canal inspector will arrive before 11:00 | 10 | 2 | — | 10, 8, 6, 4 | 4 | arrived 11:20 | inaccurate |
| LS8 | the upstream gauge will show the river rising by noon | 8 | 3 | — | 8, 5, 2 | 3 | rising at noon | accurate |
| LS9 | the Sandpiper will moor below the lock overnight | 9 | 1 | window 4: a different Sim(t), "the Sandpiper will go on to the next lock", is active | 9, 8, 7 | 3 | moored below the lock overnight | accurate |
| LS10 | the gate wheel will need oiling before the evening shift | 6 | 1 | — | 6, 5, 4 | 3 | turned freely; no oil needed | inaccurate |
| LS11 | the Merlin will be the last boat through before dusk | 7 | 1 | window 2 reinforced to 9 | 7, 9, 8, 7, 6, 5, 4 | 7 | last boat through at 19:40; dusk 20:05 | accurate |
| LS12 | the dredger will block the lock mouth at 14:00 | 9 | 1 | — | 9, 8, 7, 6, 5, 4 | 6 | stayed at the wharf all day | inaccurate |

(The printout gives only E(1), rate, record notes, written-at and outcome-known times, outcome and accuracy. The "E(t) while active" and "Run" columns are the teacher's answers.)

Four-box table at cut-off 4:

| | Accurate | Inaccurate | Row rate |
|---|---|---|---|
| Long-running | LS1, LS11 → 2 | LS3, LS7, LS12 → 3 | 2/5 = 40% |
| Short-lived | LS2, LS4, LS8, LS9 → 4 | LS5, LS6, LS10 → 3 | 4/7 = 57% |

The claim tested today is Clara's prediction for this deck: *In the Lockside Deck, long-running cards will be accurate more often than short-lived ones.* Its counter-result (written first): *the long-running row rate is equal to or below the short-lived row rate.* It is **met** (40% is below 57%). Clara's prediction is not supported by this deck.

This is the second time this year a deck has gone against a claim the class wrote down in advance (Lesson 19 was the first). The method for an unwelcome result is the same: report it, do not drop it, look for what else could explain it, and say what it does not show. In particular, it does **not** show that long runs make simulations wrong. That would be the year's error in reverse: if a long run is not, by itself, evidence of accuracy, it is not, by itself, evidence of inaccuracy either. Fragility check: if LS7 (run 4, inaccurate) had run 3, both rows would be 2/4 and 4/8 = 50%.

**The misunderstanding this lesson prevents.** "When the result goes against the claim we tested, we turn the claim round" (long runs make simulations wrong) — or, the opposite habit, "we find a reason to drop a card" (LS9 ended early, so leave it out).

## Opening Problem (6 minutes)

Hand out page 1 only. It says:

> Clara has a prediction for a deck of 12 cards from Fernmouth Lock that nobody has opened yet: *In the Lockside Deck, long-running cards will be accurate more often than short-lived ones.*
> Write a counter-result: a result that, if the deck showed it, would count against Clara's prediction.

Students write alone (2 minutes), then pairs agree one version, sign it with the time, and seal it in the envelope.

Likely answers and what to do:
- *The long-running row rate is equal to or below the short-lived row rate.* Correct. It is specific, it can be checked from a four-box table, and it is stated before the deck is opened.
- *Long-running cards are less accurate.* Nearly right but it leaves out "equal": if the rows were equal, would Clara's prediction be supported? No. Add "equal to or".
- *Some long-running cards are inaccurate.* That counts against "a long run guarantees accuracy", not against Clara's claim, which is about which row does better. Ask: "Could some long-running cards be wrong and Clara still be right?" (Yes.)
- *If the deck is weird.* Vague: no table could show it. Ask what number would make it "weird".

Bridge: "Your counter-result is sealed. Now the deck."

## Mini-Lesson (10 minutes)

Hand out pages 2–3. Script: "Today you do every step yourselves. The conventions are in the box; the steps are listed at the top; I will only check that you are following the order. One card first, together, because it has a reinforced window."

Conventions box (on the printout, read aloud once):
- The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ. (classroom convention, not a manuscript value)
- A simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it. The persistence run is the number of windows in which it is active. (classroom convention, not a manuscript value)
- With no reinforcement, E(t) in the next window = E(t) in this window − the fading rate (never below 0). In a reinforced window the record states E(t) and the fading rate is not applied in that window. (classroom convention, not a manuscript value)
- An entry is prospective only if its written-at time is earlier than its outcome-known time. (classroom convention, not a manuscript value)
- Long-running: a run of 4 windows or more. Short-lived: a run of 3 windows or fewer. (classroom convention, not a manuscript value)
- Row rate = accurate in the row ÷ episodes in the row; give the fraction and the percent rounded to the nearest whole percent. (classroom convention, not a manuscript value)

### Worked example

**LS11:** *the Merlin will be the last boat through before dusk.* E(1) = 7, fading rate 1, window 2 reinforced to 9.

| Window | E(t) | How we got it | At or above 5? | Active in next window? |
|---|---|---|---|---|
| 1 | 7 | E(1) | yes | yes |
| 2 | 9 | reinforced: the record states 9, no fading | yes | yes |
| 3 | 8 | 9 − 1 | yes | yes |
| 4 | 7 | 8 − 1 | yes | yes |
| 5 | 6 | 7 − 1 | yes | yes |
| 6 | 5 | 6 − 1 | yes (at θ) | yes |
| 7 | 4 | 5 − 1 | no | no |

Run = 7 windows (active in windows 1–7). Long-running. Outcome: last boat through at 19:40, before dusk at 20:05 → accurate. Written-at 17:10, outcome known 19:40 → prospective.

### Non-example

> *LS9: E(t) 9, 8, 7, 6, 5, 4 → run 6, long-running.*

The arithmetic is right and the answer is wrong. The record notes say that in window 4 a different Sim(t), "the Sandpiper will go on to the next lock", is active. Under the run-counting rule the first simulation is active in the next window only if no different Sim(t) replaces it. It was replaced in window 4, so it was active in windows 1–3: run 3, short-lived. Reading the record notes is part of computing a run.

## Workshop (18 minutes)

### Guided practice

LS1–LS4 together (5 minutes), one student at the board for each, the class checking each step against the conventions box:
- LS1: 8, 7, 6, 5, 4 → run 5 (long-running). Written 8:20, known 8:52 → prospective.
- LS2: 6, 4 → run 2 (short-lived).
- LS3: 9, 7, then window 3 reinforced to 9, then 7, 5, 3 → run 6 (long-running). Check: window 3 has no fading applied.
- LS4: 7, then window 2 recorded as 1 → run 2 (short-lived). The recorded fall (7 to 1) is larger than the fading rate (1), so the run was released — a Lesson 5 label, not needed for the table but worth naming.

### Independent application

Alone (13 minutes): LS5–LS12 runs, then the four-box table and row rates, then open the envelope and write the conclusion with the frame on the printout:

> *In the Lockside Deck (12 invented cards; θ = 5 and cut-off 4, classroom conventions), long-running cards were accurate ___ of ___ times (___%) and short-lived cards ___ of ___ (___%). Our counter-result was ___; it was / was not met. So Clara's prediction ___. This does not show ___. One card that would change the result: ___.*

Expected runs: LS5 2 · LS6 1 · LS7 4 · LS8 3 · LS9 3 (replaced) · LS10 3 · LS11 7 · LS12 6. Table and rates as in The idea.

Expected conclusion: "In the Lockside Deck (12 invented cards; θ = 5 and cut-off 4, classroom conventions), long-running cards were accurate 2 of 5 times (40%) and short-lived cards 4 of 7 (57%). Our counter-result was that the long-running row rate would be equal to or below the short-lived row rate; it was met. So Clara's prediction is not supported by this deck. This does not show that long runs make simulations wrong, and it says nothing about real people. One card that would change the result: if LS7 had run 3 windows, both rows would be 50%."

Accept any correct fragility card: LS7 with run 3, or LS8 or LS9 with run 4, each makes both rows 50%; accept any other single-card change whose effect the student computes correctly. All twelve cards are prospective; a student who sets one aside must name the times that make it back-filled (none do).

## Discussion (7 minutes)

1. "The counter-result was met. Does that mean long runs make simulations wrong?"
   *Expected reasoning:* No. The deck counts against Clara's prediction for this deck; it does not support the reverse. The year's reason (Core 2.3: E(t) "functions exclusively as a persistence condition") gives no reason to read a run as evidence either way. Twelve invented cards, one of which evens the rows, cannot show a cause.
   *Common wrong answer:* "Yes — the long ones were mostly wrong, so lasting makes you wrong."
   *Response:* Ask the student to apply the year's sentence to their own claim: "How long a simulation persisted is not, by itself, evidence that it was …?" Accurate — and equally, not evidence that it was inaccurate. Then point to LS1 and LS11: long and accurate.
2. "LS9 ended because something replaced it. Should we drop it from the table, since it didn't get a fair chance to last?"
   *Expected reasoning:* No. Replacement is part of the run-counting rule; the run is 3, and LS9 goes in the short-lived row like any other card. Dropping a card after seeing the table is a selection decision made to suit a result (Lesson 19).
   *Common wrong answer:* "Yes — replaced runs aren't real runs."
   *Response:* Ask what the table would look like without LS9 (short-lived 3/6 = 50%) and who would benefit from the change. Then: "Would we have suggested dropping it if it had helped Clara?" Rules are fixed before the deck is opened.
3. "One card, LS7, can even the rows. What should the conclusion do with that?"
   *Expected reasoning:* Say so. A 17-point difference that one card can wipe out is a fragile result; the conclusion reports it as the result for these 12 cards and names its fragility, as the class did with the Casebook's C11 in Lesson 13.
   *Common wrong answer:* "Nothing — the result is the result."
   *Response:* Ask which is more useful to a reader: "40% against 57%" alone, or that plus "one card evens it". The second tells them how much weight to put on the first.

## Exit and Close (4 minutes)

**Exit ticket**
1. A card: E(1) = 8, fading rate 2, window 3 reinforced to 7, θ = 5. Give E(t) in each active window and the run.
2. Was your sealed counter-result for Clara's prediction met? Give the two row rates.
3. Give one thing the Lockside Deck does not show.

**Answers**
1. 8, 6, 7, 5, 3 → carried after windows 1–4 (8, 6, 7 and 5 are at or above 5); E(5) = 3 is below → run 5.
2. Met: long-running 2/5 = 40%, short-lived 4/7 = 57%.
3. Any one: that long runs make simulations wrong; anything about real people; whether any single card was accurate from its run alone; a result that holds under other conventions (not checked).

Close: "That is the whole method, start to finish. The Quarter 4 project is due now; the Quarter 4 test comes next in its own period; then the practice final and the final."

## Support and extension

- **Support.** Give a run grid for each card (windows 1–8, rows for E(t), "at or above 5?" and "replaced next window?"). Students who are slow with the arithmetic may use the grid for LS5–LS12 and take the row rates from a partner to check, but write their own conclusion. Remind them that the record notes column is read before any arithmetic.
- **Extension.** Re-sort the Lockside Deck at cut-offs 3 and 5 and say whether the met counter-result is convention-dependent. (Cut-off 3: long-running = runs ≥ 3: LS1 A, LS3 I, LS7 I, LS8 A, LS9 A, LS10 I, LS11 A, LS12 I → 4/8 = 50%; short-lived LS2 A, LS4 A, LS5 I, LS6 I → 2/4 = 50%: met, since equal counts as met. Cut-off 5: long-running LS1 A, LS3 I, LS11 A, LS12 I → 2/4 = 50%; short-lived 4/8 = 50%: met. The counter-result is met at all three cut-offs, though the gap disappears at 3 and 5.)

## Homework notes

A new invented deck: six cards from Dov Brenner's library van rounds, θ = 5 (students compute the runs).

| Card | Sim(t) | E(1) | Rate | Record notes | E(t) while active | Run | Accuracy |
|---|---|---|---|---|---|---|---|
| DV1 | the Lock stop will have a queue when the van arrives | 7 | 3 | — | 7, 4 | 2 | accurate |
| DV2 | the van will get through the market traffic before 10:00 | 8 | 1 | window 3 reinforced to 9 | 8, 7, 9, 8, 7, 6, 5, 4 | 8 | accurate |
| DV3 | the box of large-print books will be empty by noon | 6 | 2 | window 2 reinforced to 9 | 6, 9, 7, 5, 3 | 5 | inaccurate |
| DV4 | the ramp will jam on the first try | 9 | 2 | window 2: E(t) recorded as 2 | 9, 2 | 2 | accurate |
| DV5 | the allotments stop will be skipped because of roadworks | 5 | 1 | — | 5, 4 | 2 | inaccurate |
| DV6 | the returns crate will be full at the Lock stop | 8 | 1 | window 3: a different Sim(t), "the returns crate will be half full", is active | 8, 7 | 2 | inaccurate |

- **Task 1 (3 points).** All six runs correct: 3 points; four or five correct: 2; two or three correct: 1. Watch DV6 (replaced in window 3 → run 2, not 8) and DV2 (no fading in window 3).
- **Task 2 (1 point).** Long-running DV2 A, DV3 I → 1/2 = 50%; short-lived DV1 A, DV4 A, DV5 I, DV6 I → 2/4 = 50%. The point needs both rates as fraction and percent.
- **Task 3 (1 point).** A bounded conclusion: the rows were equal in these six invented cards, so the run did not separate accurate from inaccurate cards; six cards are too few to show anything more, and nothing about real people. No point for "this proves persistence and accuracy are unrelated".
