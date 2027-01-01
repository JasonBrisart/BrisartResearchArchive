# Q1 Quiz Key — The Update Rule by Hand
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **15 minutes** · **20 points**

Teacher only.

## Alignment and source

| Item | Lesson(s) | Manuscript section(s) or convention | What it assesses |
|---|---|---|---|
| 1 | 1 | SST Appendix B.1; SST Abstract; SST 2.2 | Reading B.1's symbols; an absent Abstract partner is not an absent idea (tension 6) |
| 2 | 2 | SST Appendix B.1 (ε = F − F̂); classroom conventions C1, C2 | Compatible scales before subtraction |
| 3 | 3 | SST Appendix B.2; classroom convention C3 | One full update step with a stated α |
| 4 | 4 | SST Appendix B.2 | Iteration; α applied every round |
| 5 | 4 | SST Appendix B.3 | B.3 sets no margin; what a finite record can show about synchronization (tension 10) |

## Marking rules

- Element tables below give the points. Award listed half points where shown; total the item and round up to the nearest half point.
- Error carried forward: in items 2–4, a later step computed correctly from an earlier wrong value earns its points.
- Exact values: accept answers within 0.01 if a student rounds.
- Agreement with SST earns nothing. In items 1(b) and 5, a well-argued answer that criticises the manuscript's notation or its stability definition can earn full marks if it uses the text accurately.
- Quotations: a near-verbatim quotation with its meaning intact earns the element; a misquotation that changes meaning does not.

## Item-by-item key

### Item 1 (4 points)

Answer: (a) S_t → D; F_t → E; F̂_t → A; α → B. (b) Predicted feedback is in the manuscript: B.1 lists F̂_t, "Predicted emotional feedback at time t", and B.2 computes it with f; outside Appendix B, SST 2.2 says sampled cues are "assessed for congruence with the predicted outcome". The Abstract's list is one of several lists the manuscript gives, and the manuscript never states how the lists correspond, so a symbol missing from the Abstract's list shows only that the lists differ, not that the idea is missing from SST.

| Element | Points |
|---|---|
| (a) four matches, 0.5 each | 2 |
| (b) points to where predicted feedback does appear (B.1's F̂_t, B.2's f, or a prediction in SST 2.1–2.2) | 1 |
| (b) states that the manuscript gives no mapping between its lists, so the Abstract's list is not a complete inventory | 1 |

Acceptable alternatives for (b): *the Abstract also has no symbol for the error ε_t or the update ΔS_t, and those are clearly part of B.2* earns the second element; *Appendix B is part of the manuscript, so it cannot add something outside SST* earns the second element if it also says the lists are not matched up.
Common errors: matching F̂_t to F ("error" and "prediction" confused); agreeing with the student because "the Abstract is the summary of the theory" (0 for both (b) elements).

### Item 2 (4 points)

Answer: (a) Not compatible: stars (1–5) and warmth points (0–10) differ in units and range. (b) (3.5 − 1) × 2.5 = 6.25; ε = 8 − 6.25 = +1.75. (c) Multiplying by 2.5 without first subtracting 1 sends 1 star to 2.5 and 5 stars to 12.5, past the top of the warmth scale: neither end of the star scale lands on the matching end of the warmth scale, and every prediction comes out 2.5 points too warm. Here that reverses the conclusion: under C2 (on the paper) the prediction is 6.25 and ε = +1.75, so the members were warmer than Rafe predicted, not cooler.

| Element | Points |
|---|---|
| (a) not compatible, with units or range named | 1 |
| (b) conversion to 6.25 | 1 |
| (b) ε = +1.75 | 1 |
| (c) explains that × 2.5 does not align the ends of the two scales (1 star → 2.5, not 0; or 5 stars → 12.5, beyond 10) and that the paper's C2 gives ε = +1.75, the opposite sign | 1 |

Acceptable alternatives: a percentage conversion in (b) (70% versus 80%, ε = +10 points on a 0–100 scale) earns (a) and one of the two (b) points if declared; C2 is the paper's convention. For (c), "× 2.5 is not C2, and C2 gives +1.75" earns half the point without the reason about the scale ends.
Common errors: ε = −1.75 (order reversed); converting 8 instead of 3.5; rounding 3.5 stars up to 4 before converting (7.5 and ε = +0.5: 0 for the conversion, ε earns by error carried forward); "× 2.5 is fine because each star is worth 2.5 warmth points" (0 for (c): the step size is right, but the scale starts at 1 star, so 1 must be subtracted first).

### Item 3 (4 points)

Answer: F̂ = 3; ε = 8 − 3 = 5; ΔS = 0.4 × 5 = 2; new state 5.

| Element | Points |
|---|---|
| F̂ = 3 | 1 |
| ε = 5 | 1 |
| ΔS = 2 | 1 |
| New state 5 | 1 |

Common errors: new state 8 (α ignored); new state 2 + 3 = 5 reached by a wrong route (check the working; award only the elements shown correctly).

### Item 4 (4 points)

Answer: (a) Row 2: ΔS should be α·ε = 0.5 × 2 = 1, not 2; the student added the whole error (α was dropped). (b) S_3 = 4 + 1 = 5; round 3: ε = 1, ΔS = 0.5, S_4 = 5.5. The state does not reach 6.

| Element | Points |
|---|---|
| (a) names row 2 | 1 |
| (a) names the error: α not applied (whole error added) | 1 |
| (b) S_3 = 5 | 1 |
| (b) S_4 = 5.5 | 1 |

Acceptable alternatives: "ΔS_2 should be 1" counts as naming the error.
Common errors: locating the flaw in row 3 (where it shows, not where it starts); S_4 = 6.

### Item 5 (4 points)

Answer (one version): *Over four rounds the error fell from 4 to 0.5, halving each round. SST Appendix B.3 sets no margin: it defines synchronization by the error approaching zero "over successive iterations", a limit, so any margin would be a cut-off the club added. Four rows cannot establish a limit. The record shows a shrinking error, not synchronization.*

| Element | Points |
|---|---|
| Corrects the source: B.3 states no margin or threshold (a margin would be an added convention) | 1 |
| Describes what the record shows (shrinking, halving) | 1 |
| Uses B.3's wording (approaches zero over successive iterations) | 1 |
| States that a finite record cannot show the limit | 1 |

Acceptable alternatives: noting that the shrinking may depend on constant feedback and the chosen α can replace the second element; mentioning SST 5.5's "has not yet been formally tested" status can replace the fourth if the student links it to what the record can show.
Common errors: "0.5 is not inside the margin" (accepts that B.3 has a margin; 0 for the first element); "almost synchronized" (keeps the overclaim); rewriting with a declared cut-off ("below 1 counts as synchronized") without labelling it as the club's own convention (earns at most 3).

## Illustrative responses

*Illustrative, not real student work.*

**Item 5 (4 points)**

- **Strong (4/4):** *The errors went 4, 2, 1, 0.5, each half of the last, so the error is shrinking. B.3 gives no margin at all; it says the simulation is synchronized "when the prediction error approaches zero over successive iterations", which is about where the errors go in the long run. Four rows can't show that. Report: error halved every round; B.3 sets no margin, and synchronization is not shown.* All four elements.
- **Partial (2/4):** *The error halved every round and got down to 0.5, which is close to the margin, but four rounds are too few to show where the errors end up, so the simulation is only nearly synchronized.* Describes the shrinking (1); still treats B.3 as having a margin (0); no B.3 wording (0); says four rounds cannot show where the errors end up, which earns the finite-record element (1).
- **Misconception (1/4):** *Yes it is synchronized, because the error went down every round and 0.5 is small.* Describes shrinking only (1). Treats any small, falling error as synchronization (M8) and accepts the margin.
- **Revised after feedback (4/4):** after the teacher wrote "Find the margin in B.3.": *There isn't one. B.3 calls it synchronized when the error approaches zero over successive iterations, which means the whole sequence. The error halved each round to 0.5, but four rows cannot show where the sequence ends up, so the record shows a shrinking error, not synchronization.* All four elements.

**Item 4 (4 points)**

- **Strong (4/4):** *Row 2 is wrong: ΔS should be 0.5 × 2 = 1, the student forgot α. So S_3 = 5, then ε = 1, ΔS = 0.5, S_4 = 5.5.*
- **Partial (2/4):** *Row 2 is wrong because the change should be smaller. S_3 = 5 and S_4 = 6.* Names row 2 (1); does not say what was wrong with the change (0); S_3 = 5 (1); S_4 = 6 is wrong: round 3 adds only half of the remaining error of 1 (0).
- **Misconception (0/4):** *The table is right: with α = 0.5 you close half the starting gap each round, so 2 + 2 = 4, then 4 + 2 = 6. S_3 = 6, S_4 = 6.* Applies α once to the starting gap of 4 instead of to each round's error. No row located (0), no error named (0), S_3 and S_4 wrong (0). Worth discussing because the reasoning is consistent; it is the wrong rule.
- **Revised after feedback (4/4):** after the teacher wrote "Half of what?": *Half of the error. Row 2's error is 2 so ΔS = 1, S_3 = 5; then ε = 1, ΔS = 0.5, S_4 = 5.5. The flaw is in row 2.*

## Use of results

- Item 1 errors: reteach with the Lesson 1 symbol map and crosswalk (the row of B.1 symbols with no Abstract partner); students re-label one round from the Q1 Project record.
- Item 2 errors (mixed scales or reversed order): Lesson 2 check table; Reteaching routine M1 if the sign is reversed.
- Item 3 or 4 errors where α is ignored or applied to the feedback: Lesson 3 number-line slider; Reteaching routine M3 for students who also say SST fixes α.
- Item 5 overclaims: Reteaching routine M8 (extend the halving table two rows; reread B.3) before Lesson 5.
- After the quiz, assign the Q1 practice set in Student_Activities (Practice_Sets.md, Quarter 1).
