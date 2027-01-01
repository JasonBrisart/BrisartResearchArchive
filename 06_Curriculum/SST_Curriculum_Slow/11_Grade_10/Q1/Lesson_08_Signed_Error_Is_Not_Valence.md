# Lesson 8 — Signed Error Is Not Valence
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | Does a negative error mean unfavorable feedback? |
| **By the end** | Students classify feedback events on two separate dimensions (valence of the feedback, sign of the error), place each on a valence × sign grid, identify which events are disconfirmatory in the sense of SST 2.2, and explain with a case why a negative error can come from favorable feedback. |
| **Source** | SST 2.2 Real-Time Feedback Sampling; SST Appendix B.2 Loop Dynamics; SST Abstract (the role it gives valence) |
| **Before** | [Lesson 7 — Missing Feedback Is Not Zero](Lesson_07_Missing_Feedback_Is_Not_Zero.md) |
| **After** | [Lesson 9 — What Section 3.2 Claims](../Q2/Lesson_09_What_Section_3_2_Claims.md) |
| **Student material** | [Printout](Printouts/Lesson_08_Printout.md) · [Homework](Homework/Lesson_08_Homework.md) |
| **Materials** | Printout (four warm/cold × above/below cards, empty 3 × 3 grid, Saffi and Tavi event tables, exit ticket); four index cards per pair with the opening-problem events; the 3 × 3 grid drawn large on the board |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Two different questions can be asked of any feedback event:
1. **Was the feedback itself favorable or unfavorable?** That depends on the feedback value alone.
2. **Did it come in above or below the prediction?** That is the sign of ε_t = F_t − F̂_t, and depends on the prediction as well.

They come apart whenever the feedback falls between the neutral point 5 and the prediction. If Saffi predicts warmth 9 and the team gives warmth 7, the feedback is clearly favorable and the error is −2. If she predicts 1 and gets 3, the feedback is unfavorable and the error is +2.

Definitions:
- **valence**: whether feedback is favorable or unfavorable: on the warmth scale, above 5 favorable, below 5 unfavorable, 5 neutral (classroom convention C1, not a manuscript value).
- **disconfirmatory feedback**: feedback that does not match the prediction, in either direction (non-zero error); the term is from SST 2.2.

SST 2.2 says feedback cues "are decoded and assessed for congruence with the predicted outcome" and "The system is especially sensitive to disconfirmatory feedback, which may suggest that the internal model of self-presentation or social role is inaccurate". Disconfirming is about congruence with the prediction: feedback warmer than predicted also shows the internal model was inaccurate. So, reading 2.2 closely, disconfirmatory does not mean critical; it means mismatched. (This is our reading of the passage; 2.2 does not give a formal definition.)

Two further points for the teacher:
- B.2's update uses only ε. Whether F is above or below 5 plays no separate part, and an error of +2 moves the state exactly as far as an error of −2. The Abstract, by contrast, gives valence a job: "feedback valence modulates whether projected roles are confirmed, revised, or rejected." The update rule has no term for that; Lesson 23 returns to it.
- B.2 also treats both signs alike, so nothing in the rule makes the system "especially sensitive" to any kind of feedback. That gap between the text and the rule is where Quarter 2 begins.

The misunderstanding this lesson prevents (M1): **a negative error means unkind or unfavorable feedback.**

## Opening Problem (7 minutes)

Each pair gets four index cards (also on the printout):

- Card A: *Predicted 9, observed 7.*
- Card B: *Predicted 1, observed 3.*
- Card C: *Predicted 2, observed 0.*
- Card D: *Predicted 6, observed 8.*

Task (4 minutes): compute ε for each card and sort the cards into "good news" and "bad news". Pairs then say which cards could reasonably go in either pile, and why.

Likely responses:
- *A is bad news because ε is negative.* Ask: was 7 a warm or cold response? (Warm.) Then what was "bad" about it? (It was less warm than predicted.)
- *B is good news because ε is positive.* Ask: was 3 a warm or cold response? (Cold.)
- *A and B could go in either pile.* Exactly; they are the cases where the two questions disagree.

## Mini-Lesson (11 minutes)

Script:

"There were two questions hiding in 'good news or bad news'. One: is the feedback warm or cold? Two: is it warmer or colder than predicted? The first is valence; the second is the sign of the error." Introduce C1's valence bands. Draw the 3 × 3 grid: rows favorable, neutral, unfavorable (valence of F); columns ε > 0, ε = 0, ε < 0.

"Now read SST 2.2 with me." Read the two sentences, then: *So disconfirming is about congruence with the prediction. Which of our four cards disconfirm?* (All four: every ε is non-zero.)

### Worked example

Saffi, an invented member of a school model-railway club (C1, classroom convention):

| Event | F̂ | F | ε | Valence of F | Grid cell |
|---|---|---|---|---|---|
| Saffi expects strong praise for her wiring; the team is pleased but not delighted | 9 | 7 | −2 | favorable (7 > 5) | favorable, ε < 0 |
| Saffi expects the team to dismiss her idea; the team is cool but asks one question about it | 1 | 3 | +2 | unfavorable (3 < 5) | unfavorable, ε > 0 |

Stated answer: the first is favorable feedback with a negative error; the second is unfavorable feedback with a positive error. Both are disconfirmatory. Under B.2 with α = 0.5 (C4, classroom convention), the first moves Saffi's state down by 1 and the second up by 1, though one response was warm and the other cold.

### Non-example

*Saffi's error was −2 after her wiring demo, so the team disapproved of her wiring.*

Why it is wrong: F = 7 is favorable feedback on C1. The negative sign says only that the response was less warm than Saffi's prediction of 9. "Disapproved" describes valence, which the error does not report.

## Workshop (20 minutes)

### Guided practice

Together, 7 minutes. Two more Saffi events, placed on the board grid:

| Event | F̂ | F | ε | Valence | Disconfirmatory? |
|---|---|---|---|---|---|
| Saffi expects a neutral nod for a routine update; gets a neutral nod | 5 | 5 | 0 | neutral | No |
| Saffi expects lukewarm interest in her budget; the team is openly bored | 4 | 2 | −2 | unfavorable | Yes |

Starter: "This event is ___ (valence) because F = ___; its error is ___ because F is ___ the prediction." Ask: which of Saffi's four events share a grid cell? (None; four different cells.)

### Independent application

Alone, 10 minutes. Four Tavi rehearsals. For each: ε, valence, grid cell, disconfirmatory or not. Then one sentence: which event would most mislead someone who reads only the sign of ε?

| Event | F̂ | F |
|---|---|---|
| Tavi expects a cold reception for a new bowing plan; the section is neutral | 3 | 5 |
| Tavi expects very warm thanks for extra rehearsal notes; the section is mildly warm | 8 | 6 |
| Tavi expects a cold response to a seating change; the section ignores Tavi entirely | 2 | 0 |
| Tavi expects mild coolness about a tempo choice; the section is warm | 4 | 7 |

**Expected:**

| Event | ε | Valence | Grid cell | Disconfirmatory? |
|---|---|---|---|---|
| 1 | +2 | neutral | neutral, ε > 0 | Yes |
| 2 | −2 | favorable | favorable, ε < 0 | Yes |
| 3 | −2 | unfavorable | unfavorable, ε < 0 | Yes |
| 4 | +3 | favorable | favorable, ε > 0 | Yes |

Most misleading: event 2, where favorable feedback (6, mildly warm) produces a negative error because Tavi predicted 8; a reader of the sign alone would call a warm response bad news. Events 2 and 3 have the same error, −2, from feedback of opposite valence: the error alone cannot tell them apart. Accept event 1 with the reason that a positive error there comes from neutral, not favorable, feedback, provided the sentence names what the sign hides.

## Discussion (8 minutes)

1. *SST 2.2 says the system is 'especially sensitive to disconfirmatory feedback'. Does B.2's rule show any special sensitivity?*

   *Expected reasoning:* No; B.2 multiplies every error by the same α, so a confirming round (ε = 0) gives no update and every mismatch gives an update proportional to its size; nothing extra happens because feedback disconfirms or because it is negative. Any "especially" would need something B.2 lacks.

   *Common wrong answer:* "Yes, because bigger errors give bigger updates."

   *Response:* That is the same α at work; Quarter 2 shows how to tell bigger change from bigger weight.

2. *The Abstract says 'feedback valence modulates whether projected roles are confirmed, revised, or rejected.' Where is valence in B.2?*

   *Expected reasoning:* Nowhere on its own; B.2 uses only ε, which mixes feedback and prediction. The Abstract's claim needs something the update rule does not contain.

   *Common wrong answer:* "ε is the valence."

   *Response:* Events 2 and 3 above have the same ε, −2, and opposite valence.

3. *Reading 'disconfirmatory' as 'critical' is common. What does that reading get wrong about Card D (predicted 6, observed 8)?*

   *Expected reasoning:* Card D is warmer than predicted, so it disconfirms the prediction, and 2.2 links disconfirmation to the internal model being inaccurate, which Card D also shows.

   *Common wrong answer:* "Card D confirms, because it is good."

   *Response:* Confirm what? The prediction was 6.

## Exit and Close (4 minutes)

**Exit ticket**
1. F̂ = 7, F = 5: give ε, the valence, and whether it is disconfirmatory.
2. F̂ = 2, F = 3: give ε and the valence.

**Answers**
1. ε = −2; neutral (F = 5); disconfirmatory (ε ≠ 0).
2. ε = +1; unfavorable (F = 3 < 5).

Closing sentence: "This quarter we built the update by hand and found what B.2 leaves to us: the scale, f, α, blanks, and what the sign means. Next quarter we read SST 3.2, which says some feedback 'carries greater weight', and ask whether B.2's single α can say that at all." Remind students the Q1 Project is due before the Q1 Test.

## Support and extension

**Support.** Give students who conflate the two questions a two-step card: "Step 1: cover F̂; is F above, at or below 5? Step 2: uncover F̂; is F above, at or below F̂?" Students who misread disconfirmatory: rewrite 2.2's sentence with "congruence with the predicted outcome" underlined, then ask which cards are congruent.

**Extension.** Using C1's bands, build one event for each of the nine cells of the 3 × 3 grid. Then state the constraint each row places on the prediction. Expected: favorable with ε < 0 needs F̂ > F > 5 (for example 9 and 7); unfavorable with ε > 0 needs F̂ < F < 5 (for example 1 and 3); the neutral row needs F = 5 exactly, with F̂ below 5, equal to 5 or above 5. No cell is impossible on a 0–10 scale in general, but with F̂ fixed the grid collapses: at F̂ = 10 only favorable with ε = 0 and the three ε < 0 cells remain (five of the nine cells are impossible); at F̂ = 0 only unfavorable with ε = 0 and the three ε > 0 cells remain; at F̂ = 5 only the diagonal remains (favorable with ε > 0, neutral with ε = 0, unfavorable with ε < 0). Across events with different predictions every cell can be filled. Ask: if a log only ever records ε, which of the nine cells can a reader recover? (Only the column, never the row.)

## Homework notes

[Homework 8](Homework/Lesson_08_Homework.md) uses Oskar on the invented stage crew. 5 points.

- **Task 1 (3 points).** Four events (F̂, F): (10, 7) ε −3, favorable; (0, 2) ε +2, unfavorable; (6, 5) ε −1, neutral; (4, 4) ε 0, unfavorable. 0.75 per event for both ε and valence correct; 0.5 if one is correct. Total rounded to the nearest half point.
- **Task 2 (1 point).** The event that confirms the prediction yet is unfavorable: (4, 4) (0.5), with reason: ε = 0 because the response matched the prediction, while F = 4 is below 5 (0.5).
- **Task 3 (1 point).** The crew report's claim *Oskar received two disconfirmatory responses, the two with negative errors.* Correction: three events are disconfirmatory, (10, 7), (0, 2) and (6, 5), because disconfirmatory means a mismatch in either direction (SST 2.2 ties it to congruence with the predicted outcome) (1). Award 0.5 for identifying (0, 2) as disconfirmatory without the reason.
