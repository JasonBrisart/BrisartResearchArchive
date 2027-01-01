# Lesson 18 — The Weakest Assumption
**Grade 8** · Contradiction and Limits · **Quarter 3** · **45 minutes**

| | |
|---|---|
| **Question** | Which assumption, if it failed, would do the most damage, and which is most in doubt? |
| **By the end** | Students fill a two-column ranking for the assumptions under a claim about a record — how much of the claim needs each one, and the reason to doubt it, taken from the record or its method notes — and name the weakest assumption by the rule, including the tie-break. |
| **Source** | Core 3.1 Stability, Recurrence, and Escalation; Core 3.3 Conditions of Discernibility (second paragraph); Core 3.4 Variable Closure and Boundary Conditions ("Simulation coding" row) |
| **Before** | [Lesson 17 — What a Claim Rests On](Lesson_17_What_A_Claim_Rests_On.md) |
| **After** | [Lesson 19 — Hidden Assumptions](Lesson_19_Hidden_Assumptions.md) |
| **Student material** | [Printout](Printouts/Lesson_18_Printout.md) · [Homework](Homework/Lesson_18_Homework.md) |
| **Materials** | Printout (the coach-trip notice, the two-column ranking card, the regime rule card, Hester's Friday record with its method notes, Marek's Thursday record with its notes and a partly completed table, Ffion's Sunday record with its notes, exit ticket); a large copy of the two-column table on the board |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

**The plain idea.** Lesson 17 found the sentences a claim needs. They are not all equally worrying. Two different questions decide which one to check first: if this assumption failed, how much of the claim would fall with it? And is there any real reason, in the record or in how it was made, to think it might fail? An assumption the whole claim needs *and* that we have good reason to doubt is the one to check first. We call it the **weakest assumption**: the assumption the claim needs most that we have the most reason to doubt (decided with the two-column ranking).

**The two-column ranking** (classroom convention, not a manuscript value). Column 1, ‘How much of the claim needs it’: *all* (if it fails, nothing of the claim is left), *part* (the claim needs only some of what the sentence says, or it supports only one part of the claim), *little* (the claim would survive almost any failure of it). Column 2, ‘Reason to doubt it’: *high*, *some* or *low*, **with the reason written**. Weakest = needed by all of the claim, with the highest doubt; if two tie, the one whose failure would make the claim collapse (fail outright) rather than narrow (survive in a smaller form). The rule is applied in that order: need first, then doubt, then the tie-break.

Two points to hold firmly:

- A reason to doubt must come from the record or its method notes — who coded what, when, from which words; what was blank and filled in later. ‘People make mistakes’ is not a reason; it applies to every row equally. *Low* is a proper answer when the notes give no reason.
- A classroom convention is not doubtful in the way a coding is. The regime rule card's numbers are choices: Core 3.1 says the regimes "are defined by changes across windows in simulation recurrence, affective intensity, and the degree of alignment or mismatch between simulation and incoming input", but it gives no numbers (source tension 2). So the honest question about a convention is how much the claim *needs* that particular number — would the label change under another reasonable choice? That belongs in column 1.

**Where TFL comes in.** The Core states that "for the loop to remain meaningfully interpretable, some way of tracing active simulation, ambiguity-sensitive response, and affective intensity must remain available in principle" (Core 3.3). A regime claim leans on two of those traces at once — the Sim(t) codes and the E(t) codes — and on the Match column. Each column brings its own assumptions; ranking says which one to check first. The Sim(t) codes carry the requirement the Core lists under "Simulation coding": "The active simulation must remain identifiable so later cycles can be compared against it." (Core 3.4).

**The misunderstanding this lesson exists to prevent.** ‘The weakest assumption is the one I can most easily imagine failing’ (doubt alone), or ‘the most important one’ (need alone). Both columns are needed, and in order.

Conventions used today (classroom conventions, not manuscript values): windows are numbered 1, 2, 3 …, and neither edition gives a window length, so this course uses none; E(t) is coded from 0 (no affective intensity) to 10 (very high), and the manuscripts give no scale; A = the original simulation, A′ = a changed version that answers the same question differently, — = no simulation recorded; the regime rule card (printed on the printout).

## Opening Problem (6 minutes)

Printout, Part A:

> A notice at Larkfield Community Centre: ‘The coach trip to Ashby Market leaves at 9:00 on Saturday and is back by 4 pm.’
> Three things the notice needs:
> (1) The coach firm has a driver free on Saturday. *(The firm confirmed by letter on Monday.)*
> (2) The Ashby road is open. *(On Wednesday the radio said a fallen tree had closed it; the council 'hopes' to clear it by Friday.)*
> (3) The coach is not held up in market-day traffic on the way home. *(Market days are busy.)*
> If you could check only one before Saturday, which would you check, and why?

Pairs, 2 minutes; then take answers.

- **‘The road.’** The expected answer. Draw out both reasons: without the road there is no trip at all, *and* there is a real reason to doubt it. Write ‘all’ and ‘high’ beside it.
- **‘The driver.’** Agree the whole trip needs a driver. Ask: ‘What does the note in brackets tell you?’ It is confirmed in writing: needed by all, but low doubt.
- **‘The traffic, because market days are always busy.’** Ask: ‘If the coach is held up, does the trip still leave at 9?’ Yes; only the ‘back by 4 pm’ part fails. Needed by part.

Say: ‘You used two questions without being told. Today they become two columns.’

## Mini-Lesson (10 minutes)

*Script.* ‘Every assumption gets two marks. Column 1: how much of the claim needs it — all, part or little. Ask: if it failed, what would be left of the claim? Column 2: the reason to doubt it — high, some or low — and you must write the reason, from the record or the notes about how the record was made. Then the rule: the weakest assumption is the one needed by all of the claim with the highest doubt. Need first, then doubt. If two still tie, take the one whose failure would make the claim collapse rather than merely narrow.’

Put up the regime rule card (printout) and remind students that its numbers are classroom conventions, because Core 3.1 names the regimes and what defines them but gives no numbers.

### Worked example

Printout, Part B. Hester Vale's Friday record at Larkfield Clock Tower, in the quarter hour before three. Sim A: ‘the 3 o'clock chime will stick on the second stroke’.

| Window | Input(t) | Sim(t) | Match | E(t) (persistence only) |
|---|---|---|---|---|
| 1 | the hammer arm rests on its stop; dust on the pivot | A | unclear | 3 |
| 2 | a note on the bell-chamber door: ‘Hammer pivot oiled Thursday’ | A | contradicts | 4 |
| 3 | a dry squeak from somewhere in the frame | A | unclear | 4 |
| 4 | the hammer arm moves stiffly as the wheels engage | A | agrees | 5 |
| 5 | the caretaker calls up the stairs: ‘I gave it another drop at noon’ | A | contradicts | 5 |
| 6 | the wheels slow, then pick up | A | unclear | 6 |
| 7 | the hammer arm swings freely when Hester lifts it by hand | A | contradicts | 7 |
| 8 | the minute hand touches the twelve | A | unclear | 7 |

Method notes (printed with the record): Hester filled in the Input(t), Sim(t) and Match columns on the day and numbered the windows 1–8 on one sheet. She wrote how she felt in words in her notebook (‘calm’, ‘a little uneasy’, ‘uneasy’, ‘more uneasy’, ‘very uneasy’). Two tower volunteers turned the words into E(t) numbers: one coded windows 1–4 that evening; the other coded windows 5–8 a week later. They did not compare.

**Claim:** ‘Hester's Friday record shows escalation (under the regime rule card).’

First check the claim itself, aloud: first contradiction at window 2 (E(t) 4); six windows follow, so the record can be classified; after-count 6 (A in windows 3–8); rise 7 − 4 = 3; later contradictions at windows 5 and 7. Escalation, under the card.

Then the ranking:

| Assumption | How much of the claim needs it | Reason to doubt it |
|---|---|---|
| (1) E(t) was coded the same way in every window. | **all** — the rise is the only thing that separates escalation from sustained recurrence here | **high** — two volunteers coded different halves, a week apart, from words, and never compared; the rise compares window 2 (first volunteer) with window 8 (second volunteer) |
| (2) Windows 5 and 7 really contradict A. | **part** — the card needs only one later contradiction; either would do | **low** — window 7 is Hester testing the hammer with her own hands; window 5 is a plain report |
| (3) The sheet shows every window; none was left out. | **all** — every step of the card is read from the run of windows | **low** — Hester numbered windows 1–8 on one sheet on the day |
| (4) A rise of 2 is the right cut-off. | **little** — the rise is 3, so any cut-off up to 3 gives the same label; only 4 or more would change it | **some** — the cut-off is a classroom convention; Core 3.1 gives no numbers |

**Weakest: (1).** Two assumptions are needed by all, (1) and (3); of those, (1) has the higher doubt.

### Non-example

A student writes: ‘The weakest is (4), because the cut-off is only a classroom convention and the Core never says 2.’ It sounds careful, but it reads column 2 alone and misreads it. The claim needs the number 2 only a little: with a cut-off of 3 Hester's record is still escalation. That the cut-off is a convention is a reason to *name* it in any conclusion, not proof that the claim leans on it. The rule asks for need first.

## Workshop (18 minutes)

### Guided practice

Pairs, printout Part C. Marek Doyle's Thursday record at Larkfield Lock. Sim A: ‘the *Heron* will come round the bend next’.

| Window | Input(t) | Sim(t) | Match | E(t) (persistence only) |
|---|---|---|---|---|
| 1 | an engine note from the north | A | agrees | 5 |
| 2 | a wash of ripples comes round the bend | A | unclear | 5 |
| 3 | the engine note grows louder | A | agrees | 6 |
| 4 | the cottage phone rings: the coal merchant, about Saturday's delivery | — | — | 3 |
| 5 | the order book open on the kitchen table | — | — | 3 |
| 6 | the engine note again, nearer | A | unclear | 6 |
| 7 | a horn sounds beyond the willows | A | agrees | 5 |
| 8 | the radio from Ashby Lock crackles; Marek answers it | — | — | 4 |
| 9 | the engine note, close now | A | unclear | 6 |
| 10 | a green bow at the bend | A | agrees | 5 |

Notes: a lock volunteer kept the sheet. Windows 4–5: Marek said ‘no boat yet — I'll do the coal order’ and went inside. Window 8: Marek was on the radio; the volunteer left the Sim(t) box blank at the time and wrote ‘—’ in it afterwards. Window 9: Sim(t) was coded from Marek's words at the gate, ‘that'll be her now’; the volunteer took ‘her’ to mean the *Heron*.

**Claim:** ‘Marek's *Heron* simulation came back twice on Thursday (at windows 6 and 9).’

The partly completed table (printout) has row (c) done, column 1 done for row (a) and column 2 done for row (b). Frame for the empty cells: ‘If this failed, the claim would ______, so it is needed by ______.’ / ‘The notes give ______ reason to doubt it: ______.’

| Assumption | How much of the claim needs it | Reason to doubt it |
|---|---|---|
| (a) In window 8 no version of the simulation was active. | all — without a gap at window 8, windows 6–10 are one run, so there is only one return *(given)* | **high** — the box was blank at the time and filled in afterwards |
| (b) The A in window 9 is the same simulation as the A in windows 1–3. | **all** — if ‘her’ meant another boat, the second return is not a return of A and ‘twice’ fails | some — ‘her’ most likely means the boat he was waiting for, but Marek did not say the name *(given)* |
| (c) In windows 4–5 no version of the simulation was active. | all — without that gap, windows 1–7 are one run *(given)* | low — Marek said so and went inside *(given)* |

**Weakest: (a)** — all three are needed by all; (a) has the highest doubt. Check that pairs wrote reasons from the notes, not ‘the volunteer might be wrong’.

### Independent application

Alone, printout Part D. Ffion Reece, relief keeper at Larkfield Lock, Sunday afternoon. Sim A: ‘the hire boat *Swift* will bump the bottom gate as it comes in’; A′: ‘the *Swift* will bump the side wall, not the gate’.

| Window | Input(t) | Sim(t) | Match | E(t) (persistence only) |
|---|---|---|---|---|
| 1 | the *Swift* rounds the bend faster than the sign allows | A | agrees | 5 |
| 2 | the steerer throws the engine into reverse; the boat slows hard | A | contradicts | 6 |
| 3 | the bow drifts toward the side wall | A′ | unclear | 5 |
| 4 | the bow swings closer to the wall | A′ | agrees | 4 |
| 5 | the bow touches the fender on the side wall and stops | — | — | 3 |
| 6 | the crew step off with ropes | — | — | 2 |
| 7 | the bottom gate closes behind the boat | — | — | 2 |

Notes: Ffion filled in the Input(t) and Match columns on the day and numbered windows 1–7 on one sheet. The Sim(t) codes for windows 3–4 were added later by a volunteer from a pencil note that reads only ‘still expects a bump’. One volunteer coded all the E(t) values in one sitting.

**Claim:** ‘Ffion's Sunday record shows rapid resolution.’ Students check the claim with the card (first contradiction window 2; five windows follow; after-count 0, because the card counts only A, never A′: rapid resolution), fill the full table for (a)–(d), name the weakest, and answer (e).

Expected answers:

| Assumption | How much of the claim needs it | Reason to doubt it |
|---|---|---|
| (a) The entries in windows 3–4 are A′ (the side wall), not A (the gate). | all — if they were A, the after-count would be 2: unclassified | high — ‘still expects a bump’ fits the gate as well as the wall |
| (b) Window 2's input really contradicts A. | all — with no window marked "contradicts", the card does not apply at all | low — everyone on the bank heard the engine go into reverse |
| (c) The sheet shows every window; none was left out. | all — the card is read from the run of windows | low — numbered 1–7 on one sheet on the day |
| (d) An after-count of 0 or 1 counts as rapid resolution. | little — the after-count is 0, so the label holds under any card that calls 0 rapid resolution | some — a classroom convention; Core 3.1 gives no numbers |

**Weakest: (a).** Accept ‘some’ for (b) only if the reason given comes from the record (for example, ‘reverse thrust might be a manoeuvre, not a sign the boat will stop short’) — the weakest is still (a).
**(e)** ‘E(t) was coded the same way in every window’ — is it an assumption of this claim? **No: not needed.** The card reaches rapid resolution from the after-count alone; E(t) is used only when the after-count is 3 or more. By Lesson 17's falsity test, the claim is untouched if E(t) is coded badly.

## Discussion (7 minutes)

**Prompt 1.** ‘In Hester's record, (3) is needed by all of the claim, just like (1). Why is (3) not the weakest?’
*Expected reasoning:* Column 1 says how much damage a failure would do; column 2 says how much reason there is to expect a failure. (3) has low doubt — Hester numbered the windows herself on the day — while (1) has a concrete reason to doubt it. Among the ‘all’ rows, the higher doubt wins.
*Common wrong answer:* ‘Because it is needed by all, it is just as weak.’
*Response:* ‘Read me the reason to doubt (3) from the notes. Now read me the reason to doubt (1). Which would you check first if you had one phone call to the tower?’

**Prompt 2.** ‘The cut-off is a classroom convention. Should a convention always be ranked the weakest?’
*Expected reasoning:* No. A convention is a choice, not a fact that can turn out false; the useful question is how much the claim depends on the particular number. Hester's rise is 3, so a cut-off of 3 gives the same label: the claim needs the 2 only a little. Because Core 3.1 gives no numbers, a conclusion must still name the convention — naming it is honesty, not weakness.
*Common wrong answer:* ‘Yes — anything the Core does not say is weak.’
*Response:* ‘Re-run the card with a cut-off of 3. Did the label change? Then how much of the claim needed the number 2?’ Then ask: ‘What would Hester's record have to look like for the cut-off to be needed by all?’ (A rise of exactly 2.)

**Prompt 3.** ‘Suppose Marek's volunteer adds: “My sheet was torn after window 10; there may have been more windows that day.” Now (a) and a new assumption (f), “the record ends at window 10”, are both needed by all and both high doubt. Which is the weakest?’
*Expected reasoning:* The tie-break decides. If (a) fails, the record shows one return, not two: the claim is false and collapses. If (f) fails, more windows might hold more returns, so ‘twice on Thursday’ can be kept only as ‘twice in windows 1–10’: it narrows. A failure that leaves nothing is worse than one that leaves a smaller claim, so (a) is the weakest.
*Common wrong answer:* ‘They are tied, so either answer is fine.’
*Response:* ‘The tie-break is part of the rule, and we apply it the same way every time. For each one, tell me what you could still say about Marek's Thursday if it failed.’

## Exit and Close (4 minutes)

**Exit ticket**

1. Claim: ‘Quinn's record shows sustained recurrence.’ In the record, no window after the first contradiction is marked "contradicts". Is ‘E(t) was coded the same way in every window’ needed by all, part or little of the claim — or not needed at all? One sentence.
2. Three assumptions under a claim: P — needed by all, doubt high; Q — needed by all, doubt low; R — needed by part, doubt high. Which is the weakest, and why not R?

**Answers**

1. Not needed: without a later contradiction the card cannot give escalation whatever E(t) is, so the claim is untouched if E(t) is coded badly (Lesson 17's falsity test). Accept ‘little’ only with this reason; award nothing for ‘all’.
2. P. It is needed by all and has the highest doubt among the ‘all’ rows; R is just as doubtful, but the claim needs only part of it — need comes first.

Close: ‘The weakest assumption tells you where to look first. Next lesson the assumptions are not written down for you: you will dig them out of someone else's report.’

## Support and extension

- **Support.** Give a strip with the two questions: ‘If this failed, what would be left of the claim? (nothing → all; some → part; almost all → little)’ and ‘What in the record or its notes gives a reason to doubt it? (nothing → low)’. Students who rank by doubt alone should fill column 1 for every row before they are allowed to look at column 2.
- **Extension.** Change one number in Hester's Friday record so that assumption (4), the cut-off, becomes needed by all of the claim. Then re-rank all four rows and name the weakest. (Making E(t) in window 8 equal to 6 gives a rise of exactly 2; a cut-off of 3 would then give sustained recurrence, so (4) is needed by all with some doubt. (1) is still all/high and still the weakest.)

## Homework notes

Homework 18: Selina Arkwright, keeper at the invented Brockwell Butterfly House; claim ‘Selina's record shows escalation’ (first contradiction window 2, E(t) 4; after-count 4; rise 6 − 4 = 2; one later contradiction, window 5).

- **Task 1 (3 points)** — 1 point per row, for both columns right with a reason taken from the record or the notes.
  - (a) The 2-point cut-off: **all** (the rise is exactly 2; with a cut-off of 3 the label would be sustained recurrence) / **some** (a classroom convention; Core 3.1 gives no numbers).
  - (b) Window 5 really contradicts A: **all** (it is the only later contradiction; without it the card gives sustained recurrence) / **high** (at 4:30 the case could still open before 5; the input fits both readings).
  - (c) E(t) coded the same way in every window: **all** (a rise of exactly 2 decides between the two labels) / **low** (one volunteer, one sitting, one word list).
  - Accept ‘some’ for (b) if the reason given is that the input fits both readings; accept ‘part’ for (a) only with a reason showing the student checked the cut-off of 3 (then mark the column, not the row, wrong).
- **Task 2 (2 points)** — (b) is the weakest (1): all three are needed by all, and (b) has the highest doubt (1). Error carried forward: a student whose own table makes another row ‘all’ with the highest doubt, and who names that row with the rule, earns the second point.
