# Lesson 13 — Too Short to Tell
**Grade 8** · Contradiction and Limits · **Quarter 2** · **45 minutes**

| | |
|---|---|
| **Question** | When can a record not be classified, and what would settle it? |
| **By the end** | Students decide whether a record can be classified (R1: at least four windows after the first contradiction), work out the fewest extra windows that would let it be classified, use the after-count so far to rule regimes out before the record is complete, label a long-enough record with an after-count of exactly 2 as unclassified, and classify given continuations. |
| **Source** | Core 3.1 Stability, Recurrence, and Escalation; Core 3.3 Conditions of Discernibility (second paragraph) |
| **Before** | [Lesson 12 — Three Regimes](Lesson_12_Three_Regimes.md) |
| **After** | [Lesson 14 — What Changed Between Two Records](Lesson_14_What_Changed_Between_Two_Records.md) |
| **Student material** | [Printout](Printouts/Lesson_13_Printout.md) · [Homework](Homework/Lesson_13_Homework.md) |
| **Materials** | Printout (the football score, the rule card, the ‘ruled out’ table, Quinn's records Q0 with continuations X and Y, Quinn's record U, Ewart's record with continuations P and Q, exit ticket); the wall copy of the rule card from Lesson 12 |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

**The plain idea.** Some things cannot be called early. A few readings after a storm warning cannot tell you whether the storm is passing or building. But even an early record can rule some endings out: a team three goals up after ten minutes cannot finish with fewer than three goals. And some complete records sit right on the line between two labels, where the honest answer is that our rule does not decide.

**Two labels that are not regimes.** The rule card (Lesson 12) has two ways of *not* giving a regime:
- **too short to classify**: the label for a record with fewer than four windows after the first contradiction (R1).
- **unclassified**: the regime label for a record long enough to judge whose after-count is exactly 2 (R4).

Both are about the record and the card, not about how a system behaved. Core 3.1 says the regimes "are defined by changes across windows". A change across windows cannot be judged from too few windows, and our card says how many is enough: four. The Core gives no such number. ‘Four windows after’ and ‘exactly 2 is unclassified’ are classroom conventions, not manuscript values (the same ‘no numbers’ gap as Lesson 12).

**What a short record can still tell us.**
1. *How many more windows, at least:* 4 minus the windows already after the first contradiction.
2. *What is already ruled out.* Adding windows never removes an A that has already been counted, so the after-count can only stay the same or grow. If the after-count so far is 2, rapid resolution (0 or 1) is ruled out. If it is 3 or more, unclassified (exactly 2) is ruled out too, and only sustained recurrence or escalation remain.
3. *What it cannot tell us:* which of the remaining labels it will get. The rise in E(t) can still go up or down, and a later contradiction may or may not come.

**Where Core 3.3 fits.** Core 3.3 says: "For the loop to remain meaningfully interpretable, some way of tracing active simulation, ambiguity-sensitive response, and affective intensity must remain available in principle." A short record does not break this condition: the tracing was there; the record simply stopped too soon for our card. ‘Too short’ is a fact about this record, not a fault in the account, and not a fourth regime.

**The misunderstanding this lesson prevents.** Forcing a label on a record that cannot carry one: running R2 to R5 on a too-short record and announcing a regime, or predicting the missing windows from a trend.

The card, the conventions box and the next-window outcome rule are as in Lesson 12 and are printed again on today's printout.

## Opening Problem (6 minutes)

Read aloud (printout):

> Larkfield Rovers lead Ashby Town 3–0 after ten minutes of a ninety-minute match. One radio commentator says: ‘That's it. Rovers have won.’ The other says: ‘We can't say who will win yet. But some final scores are already impossible.’

Ask: **Who is right? Name one final score that is already impossible, and say why.** Pairs, two minutes.

Likely answers and what to do:
- *‘The first: 3–0 is a big lead.’* Ask whether Ashby could still score four. (Yes.) Then the result is not settled.
- *‘Nothing is impossible in football.’* Ask whether Rovers could finish with two goals. (No: goals are never taken away.) ‘So something is already ruled out.’
- *‘Any score where Rovers have fewer than 3, like 2–1 or 0–0.’* Exactly. Write on the board: **a count that can only go up has a floor.** ‘Our after-count is a count like that.’

## Mini-Lesson (10 minutes)

*Say:* Look at R1 on the card. Before any counting, we ask: are there at least four windows after the first contradiction? If not, the record is **too short to classify**, and we stop. Now look at R4. A record can be long enough and still sit in the gap between rapid resolution and the other two: an after-count of exactly 2. Then the label is **unclassified**. Neither of these is a fourth regime. Both say: on this card, this record does not decide.

Write the ‘ruled out’ table on the board:

| After-count so far (record still too short) | Already ruled out | Still possible |
|---|---|---|
| 0 or 1 | nothing | every label |
| 2 | rapid resolution | unclassified, sustained recurrence, escalation |
| 3 or more | rapid resolution and unclassified | sustained recurrence, escalation |

### Worked example

Quinn Abara, Larkfield Halt. Sim A ‘the 07:52 will arrive on time’.

**Q0**

| Window | Input(t) | Sim(t) | Match | E(t) (persistence only) |
|---|---|---|---|---|
| 1 | the board flips to ‘07:52 — delayed’ | A | contradicts | 5 |
| 2 | the board goes blank | A | unclear | 6 |
| 3 | a rumble down the line | A | unclear | 6 |
| 4 | the signal at the platform end clicks | A | unclear | 7 |

1. R0: contradicts appears. R1: first contradiction window 1; windows after it: 2, 3, 4 = **3**, fewer than 4 → **too short to classify**. Stop.
2. More windows needed: at least 4 − 3 = **1**.
3. After-count so far: A in windows 2, 3, 4 = 3. So rapid resolution and unclassified are already ruled out; sustained recurrence and escalation remain.

Now two invented continuations, each adding windows 5 and 6:

| Window | Continuation X: Input(t) | Sim(t) | Match | E(t) | Continuation Y: Input(t) | Sim(t) | Match | E(t) |
|---|---|---|---|---|---|---|---|---|
| 5 | the board: ‘07:52 — delayed 4 min’ | A | contradicts | 7 | a passenger asks for the waiting-room key | — | — | 4 |
| 6 | lights in the mist down the line | A | unclear | 8 | the ticket machine beeps | — | — | 3 |

- **Q0 + X:** windows after window 1: 5, enough. After-count 5. Rise 8 − 5 = 3. Later contradiction: window 5. → **escalation**.
- **Q0 + Y:** windows after: 5, enough. After-count 3 (windows 2 to 4). Rise 3 − 5 = −2, not 2 or more → **sustained recurrence**.

The same opening ends two ways, and both endings are among the labels that were still possible. Neither could have been called from Q0 alone.

### Non-example

‘Q0 is sustained recurrence: the after-count is 3, the rise is 7 − 5 = 2, and there is no later contradiction.’

Every number in it is correct, which is why it is tempting. It is wrong for one exact reason: R1 comes before R2. Only three windows follow the first contradiction, so the card does not reach R5 at all. Continuation X shows how much the missing windows matter: with them, the same opening is escalation.

## Workshop (18 minutes)

### Guided practice

Quinn's record U (printout), pairs, 7 minutes. R0 and R1 are filled in.

**U** (another morning)

| Window | Input(t) | Sim(t) | Match | E(t) (persistence only) |
|---|---|---|---|---|
| 1 | the board: ‘07:52 — delayed’ | A | contradicts | 5 |
| 2 | a horn far down the line | A | unclear | 5 |
| 3 | the platform speaker crackles | A | unclear | 4 |
| 4 | a pigeon lands on the bench | — | — | 3 |
| 5 | the café shutter goes up | — | — | 3 |
| 6 | a bus pulls into the station yard | — | — | 2 |

Questions on the printout: (a) R2 and the label. (b) Why is U not too short? (c) A classmate wants to call U rapid resolution ‘because A was gone after window 3’. Which number on the card stops this, and where does that number come from?

Expected:
- R0: contradicts appears; R1: first contradiction window 1, windows after: 2 to 6 = 5, enough *(given)*.
- (a) R2: A in windows 2 and 3 = **2** → R4 → **unclassified**.
- (b) Five windows follow the first contradiction; the card needs four.
- (c) R3 allows rapid resolution only for an after-count of 0 or 1, and U's is 2. That cut-off is a classroom convention: Core 3.1 gives no numbers. Under a different card U might be rapid resolution; under this one it is unclassified.

### Independent application

Ewart's record (printout), alone, 11 minutes.

> Ewart Pryde keeps the scorebook at Larkfield Cricket Club. Sim A: ‘rain will stop play before tea’.

| Window | Input(t) | Sim(t) | Match | E(t) (persistence only) |
|---|---|---|---|---|
| 1 | grey cloud building over Ashby Hill | A | unclear | 4 |
| 2 | the radio forecast: ‘dry until evening’ | A | contradicts | 5 |
| 3 | a run-out appeal; the crowd roars | — | — | 3 |
| 4 | a few drops on the scoreboard window | A | unclear | 4 |

Tasks: (1) Can the record be classified? Which step decides? (2) How many more windows are needed, at least? (3) Which labels are already ruled out, and which are still possible? (4) Classify the record with each continuation.

| Window | Continuation P: Input(t) | Sim(t) | Match | E(t) | Continuation Q: Input(t) | Sim(t) | Match | E(t) |
|---|---|---|---|---|---|---|---|---|
| 5 | the umpires call for drinks | — | — | 3 | a second forecast: ‘dry all afternoon’ | A | contradicts | 6 |
| 6 | the sun comes out over the pavilion | — | — | 2 | thunder far off over Ashby Hill | A | unclear | 7 |

Expected answers:
1. No. R1: the first contradiction is in window 2, and only windows 3 and 4 follow it (2 windows): **too short to classify**.
2. At least 4 − 2 = **2** more windows.
3. After-count so far: 1 (window 4). Nothing is ruled out: every label is still possible.
4. **P:** 4 windows after window 2; after-count 1 (window 4 only) → **rapid resolution**. **Q:** 4 windows after; after-count 3 (windows 4, 5, 6); rise 7 − 5 = 2; later contradiction in window 5 → **escalation**.

Notice for the class afterwards: Ewart's record is the opposite of Q0. Q0 had ruled two labels out early; Ewart's ruled out nothing, and its continuations went to opposite ends of the card.

## Discussion (7 minutes)

1. **Is ‘too short to classify’ a fourth regime?**
   *Expected reasoning:* No. Core 3.1 names three regimes. ‘Too short’ says this record has too few windows after the first contradiction for the card to judge: a fact about the record, not a way the system behaved. Q0 could still have become escalation or sustained recurrence. The same goes for ‘unclassified’: a long-enough record in the card's gap.
   *Common wrong answer:* ‘Yes: it's the regime where not much happens.’
   *Response:* Ask what Q0 became with continuation X, and with Y. ‘Something that can turn into two different regimes once we add windows is not itself a regime.’
2. **Why does the card leave an after-count of exactly 2 unclassified, instead of calling it rapid resolution or sustained recurrence?**
   *Expected reasoning:* The Core gives no cut-off, so any boundary is ours. Two windows of A after the contradiction is close to both sides; a card that forced a label there would be claiming more than our numbers support. The gap is itself a classroom convention, and another card could place it elsewhere.
   *Common wrong answer:* ‘Because the Core says 2 is in between.’
   *Response:* Ask for the Core sentence. (There is none.) ‘The gap is our choice, made so that the card does not overclaim. We report it as ours.’
3. **A classmate says: ‘Q0 would obviously have become escalation, because E(t) was already rising.’ What can and cannot be said?**
   *Expected reasoning:* Can be said: the after-count so far is 3, so rapid resolution and unclassified are ruled out. Cannot be said: which of sustained recurrence and escalation it would become. Escalation also needs a later contradiction, and E(t) can fall: continuation Y ends at 3.
   *Common wrong answer:* ‘E(t) is going up, so it's escalation.’
   *Response:* Show continuation Y beside Q0. ‘A trend in the windows we have is not a window we do not have.’

## Exit and Close (4 minutes)

**Exit ticket**
1. Write the course's definition of unclassified.
2. Sim(t): A A A. Match: unclear, contradicts, unclear. E(t): 4, 5, 5. Can it be classified? If not, how many more windows are needed, at least?
3. For the same record, which labels are already ruled out?

**Answers**
1. The regime label for a record long enough to judge whose after-count is exactly 2.
2. No: only one window follows the first contradiction (window 2); at least 3 more are needed.
3. None. The after-count so far is 1, so every label is still possible.

Close: ‘We can now classify, or say honestly why we cannot. Next lesson: when two records get different labels, which of Core 3.1's three conditions made the difference?’

## Support and extension

- **Support.** A ‘four after’ ruler: students lay a strip under the record, put its 0 on the first contradiction and check whether window 4 of the strip reaches a real window. Keep the ‘ruled out’ table beside the record; students write the after-count so far in the margin before answering any question about possible labels.
- **Extension.** For Q0, write the shortest continuation that the card would classify as escalation and the shortest that it would classify as sustained recurrence. (Each needs only one more window: window 5 with A, contradicts and E(t) 7 or more gives escalation; window 5 with no simulation gives sustained recurrence.) Then explain why no continuation of Q0, however long, can ever be rapid resolution.

## Homework notes

New case: Morwenna Tull runs the ice-cream kiosk on Larkfield Green. Sim A ‘the delivery will arrive before noon’.

- **Task 1 (1 point).** Not classifiable: the first contradiction is in window 2 and only windows 3, 4 and 5 follow it (3 windows): R1, **too short to classify**.
- **Task 2 (1 point).** At least **1** more window.
- **Task 3 (2 points).** After-count so far 3 (windows 3, 4, 5) (1). Rapid resolution and unclassified are already ruled out, because the after-count can only stay the same or grow; sustained recurrence and escalation remain (1).
- **Task 4 (1 point).** With window 6 (A, unclear, E(t) 7): 4 windows after; after-count 4; rise 7 − 5 = 2; but no later window is marked contradicts, so condition (b) fails → **sustained recurrence**. The point needs the label and the failed condition (b). A rise of exactly 2 meets condition (a), so ‘the rise is too small’ earns nothing.
