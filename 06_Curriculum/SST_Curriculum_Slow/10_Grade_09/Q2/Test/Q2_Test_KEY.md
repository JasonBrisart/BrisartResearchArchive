# Q2 Test Key — From Words to Symbols: Error and Update
**Grade 9** · The SST Proposal · **Quarter 2** · **50 minutes** · **46 points**

Teacher only.

**Administration.** Own period after Lesson 16 · 50 minutes · 46 points (about a minute a point). Counted by script: about 700 words to read on the paper (15.3 a point; budget 40) and about 220 words of writing in a compact full-mark answer, most of it numbers in tables (4.8 a point; budget 10).

## Alignment and source

| Item | Lesson(s) | Manuscript section(s) or convention | What it assesses |
|---|---|---|---|
| 1 | 9, 12, 13 | SST Appendix B.1, B.2; f(S) = S and α = 0.5 (classroom conventions) | Reading B.2's three steps in words for a stated step; separating manuscript rule from convention |
| 2 | 10 | SST Appendix B.1, B.2 (step 2); feedback scale (classroom convention) | Signed error in the manuscript's order, including negatives |
| 3 | 11 | SST Appendix B.1 | Deciding when subtraction is allowed (compatible scales, reversed coding, missing value) |
| 4 | 12 | SST Appendix B.2 (step 1) | Locating a disagreement in the unspecified predictive function; declaring f |
| 5 | 13 | SST Appendix B.2 (step 3); α = 0.5 (classroom convention) | One full update step, two cases |
| 6 | 14 | SST Appendix B.2; SST 3.1 | Iteration: carrying S_{t+1} into the next row |
| 7 | 15 | SST Appendix B.1, B.2; SST 3.2; α values (classroom conventions) | Comparing α values; identifying overshoot; tension 8 (fixed α versus intensity weighting) |
| 8 | 16 | SST Appendix B.2; SST 6.0 | Transfer of the rule to a non-social record; what fit shows and does not show |

## Marking rules

- Element-level marking as in each table; no half points.
- Error carried forward: in items 5, 6 and 7(a), a value that follows correctly from the student's own earlier wrong value earns its element. An error is penalised once, where it first occurs.
- Every convention the student uses must be the paper's (f(S) = S, α as stated, the −3..+3 scale). A student who uses a different declared convention and computes consistently with it loses only the elements that ask for the paper's values.
- No point is ever awarded for agreeing with SST, for saying a character "learned", or for a prediction coming true. In items 4, 7(c) and 8(b), a well-argued criticism of SST earns full marks if it meets the elements; so does a well-argued defence.
- Accept fractions or exact decimals.

## Item-by-item key

### Item 1 (4 points)

Answer. Step 1 (Simulation Prediction): the simulation going into tour 4, −0.5, is turned into a predicted feedback by f; under f(S) = S the prediction is F̂_4 = −0.5. Step 2 (Error Calculation): the coded feedback minus the prediction, 1 − (−0.5) = 1.5: the visitors' response was 1.5 points more approving than predicted. Step 3 (Simulation Update Rule): the simulation is changed by α times the error, 0.5 × 1.5 = 0.75, giving S_5 = −0.5 + 0.75 = 0.25. Conventions: f(S) = S and α = 0.5 (and the −3..+3 scale); the forms F̂ = f(S), ε = F − F̂ and S_{t+1} = S_t + α·ε are the manuscript's.

| Element | Points |
|---|---|
| Step 1 in words with −0.5 | 1 |
| Step 2 in words with 1.5 and its direction | 1 |
| Step 3 in words with 0.75 and 0.25 | 1 |
| Names f(S) = S or α = 0.5 (either suffices; scale alone does not) as convention | 1 |

Acceptable alternatives: step names may be omitted if the content is right. Common errors: saying "B.2 says the prediction equals the simulation"; describing step 3 as "adding the error".

### Item 2 (5 points)

Answer. ε = 1 − 0 = 1; 1 − 1 = 0; 0 − (−1) = 1; 0 − 2 = −2; −2 − 1 = −3.

| Element | Points |
|---|---|
| ε_1 = 1 | 1 |
| ε_2 = 0 | 1 |
| ε_3 = 1 | 1 |
| ε_4 = −2 | 1 |
| ε_5 = −3 | 1 |

Common errors: reversed order (−1, 0, −1, 2, 3); ε_3 = −1 from 0 − 1.

### Item 3 (4 points)

Answer. (a) Yes: same scale, same direction, same coder, both present. (b) No: stars and −3..+3 codes are different scales; no conversion is given. (c) No, not as it stands: the coding directions are reversed; recode the feedback (×(−1) gives −2) and state the recoding, then compute (ε = −2 − 1 = −3). (d) No: the feedback is a missing value; ε is "—", not computed with 0.

| Element | Points |
|---|---|
| (a) yes, with reason | 1 |
| (b) no, incompatible scales | 1 |
| (c) no as it stands, reversed direction (repair by recoding) | 1 |
| (d) no, missing value kept as "—" | 1 |

Acceptable alternatives: (c) "yes after recoding" earns the mark if the reversal is named. Common errors: (d) "yes, ε = 0 − 0 = 0".

### Item 4 (4 points)

Answer. SST Appendix B.2 step 1 says F̂_t = f(S_t), with f "a predictive function mapping the current simulation to expected emotional feedback", but gives no formula. Student R used f(S) = S, so F̂_10 = 1 and ε_10 = 0; Student T used a different rule, for example f(S) = S − 1, so F̂_10 = 0 and ε_10 = 1. Both are allowed by B.2. Before computing, each should have declared their f in a conventions box, labelled as a classroom convention, not a manuscript value.

| Element | Points |
|---|---|
| Difference located in the predictive function f (different F̂ from the same S) | 1 |
| B.2 names f but does not specify it | 1 |
| A rule consistent with T's answer (e.g. f(S) = S − 1, F̂ = 0) | 1 |
| Both should declare f, labelled as a convention, before computing | 1 |

Acceptable alternatives for the third element: any rule giving f(1) = 0. Common errors: "T subtracted the wrong way" (the item says no arithmetic slip; also F̂ − F would give 0 here, not 1).

### Item 5 (6 points)

Answer. (a) F̂ = −2.5; ε = 1 − (−2.5) = 3.5; ΔS = 1.75; S_{t+1} = −0.75. (b) F̂ = 2.5; ε = 0 − 2.5 = −2.5; ΔS = −1.25; S_{t+1} = 1.25.

| Element | Points |
|---|---|
| (a) ε = 3.5 | 1 |
| (a) ΔS = 1.75 | 1 |
| (a) S_{t+1} = −0.75 | 1 |
| (b) ε = −2.5 | 1 |
| (b) ΔS = −1.25 | 1 |
| (b) S_{t+1} = 1.25 | 1 |

Common errors: α = 1 used (S_{t+1} = 1 in (a) and 0 in (b)); adding ΔS to F instead of S (2.75 in (a)); ε = −2.5 − 1 = −3.5 in (a) (order reversed).

### Item 6 (8 points)

Answer.
- Row 1: S_1 = −2, F̂ = −2, F = 0, ε = 2, ΔS = 1, S_2 = −1.
- Row 2: S_2 = −1, F̂ = −1, F = 1, ε = 2, ΔS = 1, S_3 = 0.
- Row 3: S_3 = 0, F̂ = 0, F = 2, ε = 2, ΔS = 1, S_4 = 1.
- Row 4: S_4 = 1, F̂ = 1, F = 2, ε = 1, ΔS = 0.5, S_5 = 1.5.

| Element | Points |
|---|---|
| Row 1 ε and ΔS | 1 |
| Row 1 S_2 = −1 | 1 |
| Row 2 S_t copied as −1, ε = 2 | 1 |
| Row 2 ΔS and S_3 = 0 | 1 |
| Row 3 S_t copied, ε = 2 | 1 |
| Row 3 ΔS and S_4 = 1 | 1 |
| Row 4 S_t copied, ε = 1 | 1 |
| Row 4 ΔS and S_5 = 1.5 | 1 |

Error carried forward applies row to row. Common errors: restarting each row from S_1 = −2; ε_1 = −2 (order reversed).

### Item 7 (7 points)

Answer. (a) α = 0.25: ε_1 = −2, ΔS = −0.5, S_2 = −0.5; ε_2 = −1.5, ΔS = −0.375, S_3 = −0.875. α = 1.5: ε_1 = −2, ΔS = −3, S_2 = −3; ε_2 = 1, ΔS = 1.5, S_3 = −1.5. (b) The α = 1.5 run: S goes from 0 past the feedback −2 to −3, then back past −2 to −1.5; the errors alternate in sign (−2, then +1). (c) In B.2 the update is ΔS = α·ε with one α for every step, so the size of the update depends only on the size of the error; two feedback events with the same error give the same update however intense they were. The formula contains no term for the intensity of feedback, so SST 3.2's claim that intense feedback "carries greater weight" is not expressed by B.2 as written; B.1's gloss of α as "emotional weighting factor" names weighting but gives one fixed number.

| Element | Points |
|---|---|
| (a) α = 0.25: S_2 = −0.5 and S_3 = −0.875 | 1 |
| (a) α = 1.5: S_2 = −3 | 1 |
| (a) α = 1.5: S_3 = −1.5 | 1 |
| (b) identifies the α = 1.5 run | 1 |
| (b) evidence: S passes F / sign of ε alternates | 1 |
| (c) one fixed α: same-size error gives same update | 1 |
| (c) no intensity term, so 3.2's weighting is not expressed (both sections used) | 1 |

Acceptable alternatives: (c) a student who notes that larger (more "unexpected") errors do give larger updates, but that intensity is separate from error size and not represented, earns both (c) marks. Common errors: (b) "the α = 0.25 run, because it is slower"; (c) "α is the weight, so B.2 already does it" (no mark for the second (c) element).

### Item 8 (8 points)

Answer. (a) Week 1: ε = 60 − 20 = 40, forecast week 2 = 20 + 20 = 40. Week 2: ε = 20, forecast week 3 = 50. Week 3: ε = 10, forecast week 4 = 55. (b) The fit of Pell's table shows that, under the declared conventions (f(S) = S, α = 0.5, the coding scale), the B.2 rule's predictions moved toward the archivist's codes, with the error halving while the code stayed the same. It does not show that Pell has an identity simulation, that one synchronized, or that SST's mechanism produced the record. The reason: the same rule with the same α produces the same halving pattern for the weather station's rain forecast, where no identity or listeners are involved; the pattern comes from the rule plus steady observed values, so it cannot pick out SST's mechanism. (The word "synchronized" also goes beyond a few computed rows.)

| Element | Points |
|---|---|
| (a) forecast week 2 = 40 | 1 |
| (a) forecast week 3 = 50 | 1 |
| (a) forecast week 4 = 55 | 1 |
| (b) what the fit shows: rule's predictions track the codes under stated conventions | 1 |
| (b) names conventions the fit depends on (f, α or scale) | 1 |
| (b) does not show an identity simulation / SST's mechanism / synchronization | 1 |
| (b) reason: same rule fits the weather record where no identity is involved | 1 |
| (b) bounded: no claim that SST is confirmed or refuted | 1 |

Acceptable alternatives: the bounded element is earned by any response that avoids both "this proves SST" and "this disproves SST". Common errors: (a) 40, 60, 60 (α = 1 after the first step); (b) "the weather station also has an identity simulation, so the fit proves nothing about anything" (loses the "shows" element).

## Illustrative responses

*Illustrative, not real student work.*

**Item 8(b) (5 of the item's 8 points)**

- **Strong** (5/5): "Pell's table shows that with f(S) = S and α = 0.5, which are our conventions, the rule's predictions got closer to the archivist's codes. It doesn't show that Pell has an identity simulation or that anything synchronized. The weather station's rain forecast does exactly the same thing with the same rule, and nobody thinks a forecast has an identity, so the pattern comes from the rule, not from SST's mechanism. This doesn't prove SST wrong either; it just isn't evidence for it." All five (b) elements.
- **Partial** (3/5): "The fit only shows that the rule's predictions got closer to the codes. The weather station has the same pattern, so Pell's table doesn't show his identity synchronized." Shows (1), does not show (1), reason with the weather station (1). No convention is named (0), and the response never says the fit leaves SST neither confirmed nor refuted; its "only" reads as dismissal of the mechanism (0). Score 3.
- **Misconception** (1/5): "Yes, the errors halve each week, which proves Pell adjusted to his listeners and synchronized, just like the weather forecast adjusted to the weather." Only the "shows" idea is partly present (predictions moved toward codes: 1). Claims synchronization (0), no conventions (0), uses the weather station as support rather than as a reason for caution (0), overclaims (0). Score 1.
- **Revised after feedback** (5/5): after the teacher wrote "Would you say the weather forecast has an identity?", the student rewrote: "The fit shows that under our conventions (f(S) = S, α = 0.5) the rule's predictions moved toward the codes. It does not show an identity simulation or synchronization, because the same rule fits the rain forecast, where there is no identity. So the fit is not evidence either way about SST's mechanism."

**Item 7 (7 points)**

- **Strong** (7/7): correct values for both runs; "the α = 1.5 run overshoots: S jumps from 0 to −3, past the feedback −2, and the error flips from −2 to +1"; "B.2 has one α, so an error of −2 always moves S by the same amount whether the feedback was a loud complaint or a mild one; 3.2 says intense feedback should carry greater weight, and nothing in the formula measures intensity."
- **Partial** (4/7): α = 0.25 values correct (1); α = 1.5 S_2 = −3 (1) but S_3 computed as −3 + 0.5 × 1 = −2.5 using α = 0.5 by mistake (0); (b) correct run named (1) and "it changes faster" (0: a faster change is not overshoot, which needs S to pass F); (c) "α is fixed so it can't change with intensity" (1), no mention of what 3.2 says (0). Score 4.
- **Misconception** (1/7): α = 0.25 values correct (1); α = 1.5 written as "impossible, α can't be more than 1" with no values (0, 0); (b) "the α = 0.25 run, because it doesn't reach the feedback" (0, 0); (c) "α is the emotional weighting factor, so B.2 already gives intense feedback more weight" (0); the student also notes that B.2 uses one α but never draws the consequence that a same-size error gives the same update (0). Score 1.
- **Revised after feedback** (7/7): after being asked "Does B.2 forbid α = 1.5?", the student computed the run, identified the alternating signs as overshoot, and rewrote (c): "B.1 calls α a weighting factor, but B.2 uses the same α for every step, so two errors of the same size always give the same update; a weighting by intensity, which 3.2 describes, would need something B.2 doesn't have."

## Use of results

- Items 1 and 4 (conventions attributed to the manuscript): Lesson 12 non-example; Reteaching routine for M5 ("Find the source").
- Item 2 sign or order errors: Lesson 10 number line; Reteaching routine for M4 ("Flip the coding").
- Item 3 errors, especially (d) treated as 0: Reteaching routine for M3 ("Dash, not zero"); Lesson 11 pre-flight checklist.
- Items 5–6 (updates, restarting rows): Lesson 13 four-line layout and Lesson 14 copy-down arrow; Q2 Practice Set in Student_Activities.
- Item 7 overshoot or tension 8 misread: Lesson 15 Discussion 2; Q2 Extension in Student_Activities for students who scored full marks.
- Item 8 claims that fit proves or disproves SST: Reteaching routine for M6 ("Same numbers, different story"); Lesson 16 bakery relabelling. This pattern should be cleared before Quarter 3, which begins from it (Lesson 17).
