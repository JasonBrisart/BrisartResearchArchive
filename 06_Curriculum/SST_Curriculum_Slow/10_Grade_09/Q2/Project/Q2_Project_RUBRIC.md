# Q2 Project Rubric — A Worked Loop Notebook
**Grade 9** · The SST Proposal · **Quarter 2** · **25 points**

Teacher only.

## Task summary

Students run SST Appendix B.2 by hand on the invented Larch Hill Choir record (Dov, the six summer-term rehearsals of his first year; F = −1, −1, 0, 0, 1, 0; S_1 = 1) at α = 0.5 and α = 1, declare every convention, write a B.1 symbol glossary, and write a bounded paragraph on what the tables show and do not show. Set in Lesson 9, due after Lesson 16. Calculation errors are carried forward: a row that follows correctly from the student's own previous S_{t+1} earns the row.

## Criteria

| Criterion | Points | Full | Partial | Substantive error | Missing |
|---|---|---|---|---|---|
| A. Conventions declared and labelled | 4 | Feedback scale (−3..+3, + = approving), f(S) = S, α = 0.5 and α = 1 each listed with "classroom convention, not a manuscript value" (or equivalent); S_1 = 1 explained as taken from the stated expectation (4) | Three of the four declared and labelled, or all listed but one label missing (2–3) | Conventions listed but presented as SST's values ("SST uses α = 0.5"), or f(S) = S attributed to B.2 (1) | No conventions box (0) |
| B. α = 0.5 table correct | 8 | All six rows correct (S, F̂, ε, ΔS, S_{t+1}), with the four lines written out for rehearsals 1 and 5 (8) | One or two rows wrong without carrying forward, or the four lines shown for only one rehearsal (5–7); three rows wrong (3–4) | Error computed as F̂ − F throughout, or S_{t+1} not copied to the next row so every row restarts from 1 (1–2) | No table (0) |
| C. α = 1 table and comparison | 5 | Table correct (2); comparison names that with α = 1 each S_{t+1} equals that step's F_t (1), gives both totals 5.3125 and 5 (1), and says neither run overshoots (1) | Table correct with one of the three comparison points missing (3–4), or one row wrong with a full comparison (3) | Comparison concludes that α = 1 is "SST's α" or "the right α" because its total is smaller (1) | No α = 1 run (0) |
| D. Symbol–word glossary | 3 | All six symbols given their B.1 meaning (e.g. F_t "External emotional feedback sampled at time t") and their meaning in Dov's record (librarian's code) (3) | Four or five correct, or B.1 meanings right but record meanings missing (2) | F given the Abstract's meaning ("Feedback valence") without comment, or S_t described as Dov's feeling (1) | No glossary (0) |
| E. What the numbers show and do not show | 5 | States that the rule's predictions moved toward the librarian's codes under the declared conventions; that a smaller total error does not make α = 1 the manuscript's or the "true" α; that fit alone does not show an identity simulation or SST's mechanism (same rule fits non-social records); and names at least one result that would change under a different convention (5) | Three of the four points, accurately (3–4); two points (2) | Claims the tables show Dov synchronized, learned, or that SST is confirmed or refuted (1) | No paragraph (0) |

## Reference values

Conventions: feedback scale −3..+3; f(S) = S; α as stated (classroom conventions, not manuscript values).

**α = 0.5**

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | −1 | −2 | −1 | 0 |
| 2 | 0 | 0 | −1 | −1 | −0.5 | −0.5 |
| 3 | −0.5 | −0.5 | 0 | 0.5 | 0.25 | −0.25 |
| 4 | −0.25 | −0.25 | 0 | 0.25 | 0.125 | −0.125 |
| 5 | −0.125 | −0.125 | 1 | 1.125 | 0.5625 | 0.4375 |
| 6 | 0.4375 | 0.4375 | 0 | −0.4375 | −0.21875 | 0.21875 |

Four lines, rehearsal 5: F̂_5 = −0.125; ε_5 = 1 − (−0.125) = 1.125; ΔS_5 = 0.5 × 1.125 = 0.5625; S_6 = −0.125 + 0.5625 = 0.4375.

Total of error sizes: 2 + 1 + 0.5 + 0.25 + 1.125 + 0.4375 = 5.3125.

**α = 1**

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | −1 | −2 | −2 | −1 |
| 2 | −1 | −1 | −1 | 0 | 0 | −1 |
| 3 | −1 | −1 | 0 | 1 | 1 | 0 |
| 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 5 | 0 | 0 | 1 | 1 | 1 | 1 |
| 6 | 1 | 1 | 0 | −1 | −1 | 0 |

Total of error sizes: 2 + 0 + 1 + 0 + 1 + 1 = 5. With α = 1, S_{t+1} = F_t at every step: the prediction for each rehearsal is the previous rehearsal's code, so the error is zero exactly when the code repeats (rehearsals 2 and 4).

Overshoot: neither run overshoots. At α = 0.5 each update lands halfway between S_t and F_t; at α = 1 it lands exactly on F_t. (Sign changes in the ε column here, for example rehearsal 5 to 6, come from the codes changing, not from overshoot; accept a student who notices this.)

Examples of results that change with a convention (Part E): every ε and S value changes with α; with f(S) = S − 1, F̂_1 would be 0 and ε_1 = −1 instead of −2, and every later value would change, because S then evolves differently; recoding the scale with + = disapproving flips every sign.

## Use of results

- Criterion A weak (conventions attributed to SST): reteach with the Reteaching routine for M5 ("Find the source") and Lesson 12's non-example.
- Criterion B weak with restarts or reversed subtraction: Lesson 14 guided practice (the copy-down arrow) and Lesson 10's number line; Practice Set Q2 in Student_Activities.
- Criterion C conclusions that one α is "right": Lesson 15 Discussion 1 and the Q2 extension in Student_Activities.
- Criterion D confusing F's two meanings: Lesson 9 Discussion 1 and the Reteaching routine for M7 ("Letter hunt").
- Criterion E claims of synchronization or confirmation: Reteaching routine for M6 ("Same numbers, different story") and Lesson 16's bakery relabelling.
