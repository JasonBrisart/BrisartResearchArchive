# Q1 Test Key — The Update Rule by Hand
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **50 minutes** · **46 points**

Teacher only.

## Alignment and source

| Item | Lesson(s) | Manuscript section(s) or convention | What it assesses |
|---|---|---|---|
| 1 | 1 | SST Abstract; SST 2.1–2.5 | Testing a pairing between the Abstract's symbols and the 2.1–2.5 components (tension 6) |
| 2 | 2 | SST Appendix B.1; classroom convention C1 | Reverse-coded scale; sign of the error |
| 3 | 3 | SST Appendix B.2; classroom conventions C3, C4 | One update step; overshoot non-example |
| 4 | 4 | SST Appendix B.2 | Iteration with constant feedback; the (1 − α) pattern |
| 5 | 5 | SST Appendix B.2; SST Appendix C.3 (hypothesis wording); classroom convention C12 | Comparing α paths; volatility; a built-in match is not evidence |
| 6 | 6 | SST Appendix B.2 (f unspecified) | Rival prediction functions; declaring f |
| 7 | 7 | SST Appendix B.2; classroom convention C5 | Missing round versus recorded 0 |
| 8 | 8 | SST 2.2; classroom convention C1 | Valence versus error sign; disconfirmatory feedback |
| 9 | 1–8 | SST 2.3; SST 5.1; SST Appendix B.2 | Bounded conclusion from a computed record |

## Marking rules

- Use the element tables. Half points may be given inside an element where the key says so; total each item and round up to the nearest half point.
- Error carried forward: in items 2–7 a later value computed correctly from an earlier wrong value earns its element.
- Accept final answers within 0.01.
- Agreement with SST earns nothing, and no element rewards saying the model is right. In items 1, 5(c), 6(c) and 9, a well-argued criticism of the manuscript that uses the text accurately can earn full marks.
- Quotations: near-verbatim with the meaning intact earns the element; an invented quotation attributed to SST earns 0 for that element.

## Item-by-item key

### Item 1 (4 points)

Answer: (a) Any two of: **2.3 = E(t)**: the Abstract's E(t) stands for "Environmental feedback", while 2.3 is the detection of the error, a mismatch; feedback and the error computed from it are different things. **2.2 = F(t)**: F(t) is "Feedback valence", a quality of feedback (favorable or unfavorable), while 2.2 describes sampling the cues themselves and assessing them "for congruence with the predicted outcome", which is about prediction, not valence. **2.5 = A(t)**: A(t) is "Affective weight", while 2.5 describes a state of high congruence and low prediction error; nothing in 2.5 is a weight. (b) No. The manuscript never states how the Abstract's list and the 2.1–2.5 list correspond, so even S(t) with 2.1 and R(t) with 2.4 are the reader's pairings; a shared word is a reason to suspect a match, not a statement of one. For any pairing to count as SST's, the manuscript would have to state the correspondence (for example, that R(t) is the quantity recalibrated in 2.4).

| Element | Points |
|---|---|
| (a) first doubted pairing, with the Abstract's word and what the section describes | 1 |
| (a) second doubted pairing, with the Abstract's word and what the section describes | 1 |
| (b) shared words do not make a pairing SST's: the manuscript states no correspondence | 1 |
| (b) what the manuscript would need to state | 1 |

Acceptable alternatives: in (a), a student may doubt 2.4 = R(t) by arguing that 2.4 recalibrates "the internal model of self-in-context", which includes more than role, if the reason is drawn from 2.4's wording; credit it as one pairing. A student who points out that Appendix B gives yet another list (S_t, F_t, F̂_t, ε_t, ΔS_t, α) with no crosswalk may use it in (b).
Common errors: "2.3 = E(t) is right because E stands for error" (0 for that pairing: the Abstract says "Environmental feedback"); "the order matches, so the pairing is intended" (0 for the first (b) element).

### Item 2 (4 points)

Answer: The flaw: 1 is a coldness score and 4 is a warmth score; the form's scale runs in the opposite direction to the warmth scale, so subtracting them directly is meaningless. Converted prediction (the form's mirror, so warmth = 10 − coldness): warmth = 10 − 1 = 9. ε = 4 − 9 = −5. The staff's response was 5 below the prediction, much colder than Freya predicted: the student's sign is reversed, and the size (3 instead of 5) is wrong too.

| Element | Points |
|---|---|
| Names the flaw: reverse-coded scale (opposite direction) | 1 |
| Converts the prediction to warmth 9 | 1 |
| ε = −5 | 1 |
| Interprets the sign: response colder than predicted; the naive sign was reversed | 1 |

Common errors: converting the observed 4 to coldness instead (10 − 4 = 6, then 6 − 1 = +5). That compares two coldness values, so +5 means 5 points colder than predicted; award the elements only where the student says so and also gives the warmth-scale error, −5. Converting with 10 − 1 = 9 but then subtracting in the wrong order (9 − 4 = +5) loses the ε element only.

### Item 3 (5 points)

Answer: (a) ε = 4 − 7 = −3; ΔS = 0.25 × (−3) = −0.75; new state 6.25. (b) With α = 1.8: ΔS = 1.8 × (−3) = −5.4; new state 1.6. The state has moved past the feedback value 4 to the other side: overshoot. Against the same feedback next time the error would be 4 − 1.6 = +2.4, a sign flip with unchanged feedback. Classroom convention C4 keeps α between 0 and 1 to prevent this; B.2 sets no limit.

| Element | Points |
|---|---|
| ε = −3 | 1 |
| ΔS = −0.75 | 1 |
| New state 6.25 | 1 |
| α = 1.8 gives 1.6 | 1 |
| Explains overshoot past the feedback (sign flip, or lands below 4) | 1 |

Common errors: new state 7.75 (sign of ε reversed; carry forward for later elements).

### Item 4 (6 points)

Answer:

| Rehearsal | S_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|
| 1 | 10 | −6 | −3 | 7 |
| 2 | 7 | −3 | −1.5 | 5.5 |
| 3 | 5.5 | −1.5 | −0.75 | 4.75 |

(b) Each error is half the previous one (in general (1 − α) times it). The state approaches 4 from above, getting closer every rehearsal, without reaching it in any finite number of rehearsals.

| Element | Points |
|---|---|
| All three errors correct (one wrong: 1) | 2 |
| All three new states correct (one wrong: 1) | 2 |
| Pattern: each error is half (or 1 − α times) the previous | 1 |
| State approaches 4 without reaching it in a finite table | 1 |

Common errors: positive errors (subtraction reversed); "the state will reach 4 at rehearsal 4" (0 for the last element).

### Item 5 (6 points)

Answer: (a) α = 0.1: ε_1 = 6, S_2 = 3.6; ε_2 = −2.6, S_3 = 3.34. α = 0.5: S_2 = 6; ε_2 = −5, S_3 = 3.5. (b) Volatility (0.6 + 0.26) ÷ 2 = 0.43; (3 + 2.5) ÷ 2 = 2.75. (c) The α = 0.5 path matches "faster and more volatile". The match is built in: ΔS = α·ε, so on the same record a larger α always gives larger updates, and both α values were chosen, not estimated. C.3 is a proposed study whose hypothesis concerns people's estimated α and a trait measure; the manuscript reports no results, and an invented path contains neither people nor measurements.

| Element | Points |
|---|---|
| α = 0.1 path: 3.6, 3.34 | 1 |
| α = 0.5 path: 6, 3.5 | 1 |
| Both volatilities: 0.43 and 2.75 | 1 |
| Names the α = 0.5 path as the match | 1 |
| Why not evidence: larger updates follow from the rule by construction (α chosen) | 1 |
| Why not evidence: C.3 is a proposal about people with no reported results | 1 |

Acceptable alternatives: for the last element, "the hypothesis is about a correlation with a trait measure, which our numbers do not contain."
Common errors: signed averages instead of volatility (0.17 and 0.25; no credit for that element); "the 0.5 path proves C.3" (0 for both last elements); noticing that both paths end near 3.4 and concluding α makes no difference (the paths differ at S_2 and in volatility).

### Item 6 (5 points)

Answer: (a) F̂ = 6, ε = −1, ΔS = −0.5. (b) F̂ = 8, ε = −3, ΔS = −1.5. (c) k = −1: under f(S) = S − 1, F̂ = 5 and ε = 0. So the same round is a mismatch under two rules and a perfect match under a third: whether feedback "confirmed" the simulation depends on the f the modeller chose. B.2 names f only as "a predictive function mapping the current simulation to expected emotional feedback" and does not specify it, so the report must state which f it used before "confirmed" means anything.

| Element | Points |
|---|---|
| (a) F̂ = 6, ε = −1, ΔS = −0.5 | 1 |
| (b) F̂ = 8 and ε = −3 | 1 |
| (b) ΔS = −1.5 | 1 |
| (c) k = −1 (F̂ = 5, ε = 0) | 1 |
| (c) "Confirmed" depends on the chosen f, which B.2 leaves unspecified, so the report must declare f | 1 |

Common errors: k = +1 (sign slip: F̂ = 7, ε = −2; 0 for the fourth element); "f(S) = S is SST's rule, so the round did not confirm" (0 for the fifth element).

### Item 7 (5 points)

Answer: (a) No-update rule: S_2 = 5 (ε 2), S_3 = 5 (no update), S_4 = 2.5 (ε −5). (b) Blank as 0: S_2 = 5, S_3 = 2.5 (ε −5), S_4 = 1.25 (ε −2.5). (c) Rehearsal 2 was cancelled: nothing was sampled, so there is no feedback from which to compute an error; reading it as 0 invents a cold rehearsal nobody observed. Rehearsal 3 did happen and was recorded as warmth 0 (the choir ignored the member): that is an observation and is updated normally under both paths.

| Element | Points |
|---|---|
| (a) 5, 5, 2.5 | 1 |
| (b) 5, 2.5, 1.25 | 1 |
| (c) Rehearsal 2: nothing sampled, so no error can be computed | 1 |
| (c) Reading the blank as 0 asserts a cold response nobody observed | 1 |
| (c) Rehearsal 3's 0 is an observed response and is updated normally | 1 |

Acceptable alternatives: a student who also mentions that reading the blank as ε = 0 would give the same numbers as (a) but claim an observed match earns credit toward the fourth element if the third and fifth are present.
Common errors: skipping rehearsal 3 as well ("0 means nothing"); this loses the fifth element (M2).

### Item 8 (5 points)

Answer:

| Event | ε | Valence | Grid cell |
|---|---|---|---|
| A (9, 6) | −3 | favorable | favorable, ε < 0 |
| B (2, 4) | +2 | unfavorable | unfavorable, ε > 0 |
| C (6, 6) | 0 | favorable | favorable, ε = 0 |
| D (3, 1) | −2 | unfavorable | unfavorable, ε < 0 |

Disconfirmatory: A, B and D (non-zero error: they do not match the prediction, in either direction; SST 2.2 ties disconfirmation to congruence with the predicted outcome). C confirms.

| Element | Points |
|---|---|
| Event A: ε and valence correct | 1 |
| Event B: ε and valence correct | 1 |
| Event C: ε and valence correct | 1 |
| Event D: ε and valence correct | 1 |
| Disconfirmatory events A, B, D (all three, C excluded) | 1 |

Common errors: A called unfavorable because ε < 0 (M1); disconfirmatory limited to A and D (negative errors only).

### Item 9 (6 points)

Answer (one version): *Under the stated conventions (f(S) = S, α = 0.5), the table shows how a number for Marit's state changes when supplied feedback values are fed through the B.2 rule: the state fell from 6 to 4, held while feedback matched it, and rose to 4.5. The record is invented and the arithmetic was done by hand, so it shows nothing about any brain. SST 2.3 claims that "This error signal is not purely cognitive", but that is the manuscript's claim, not something a subtraction can test, and SST 5.1 says the model "has not yet been validated through direct neural tracing studies". The numbers depend on α = 0.5, a classroom convention: with α = 0.25, rehearsal 1 would have lowered the state only to 5, and the zero errors in rehearsals 2 and 3 would have been errors of −1 and −0.75.*

| Element | Points |
|---|---|
| What the arithmetic shows (the state's path under the rule and conventions, from supplied numbers) | 1 |
| States explicitly that it shows nothing about a brain or a real person | 1 |
| Uses SST 2.3 accurately (as a claim the arithmetic cannot test) | 1 |
| Uses SST 5.1 accurately (not validated through direct neural tracing) | 1 |
| Names one declared convention the numbers depend on | 1 |
| Says correctly how a different choice would change the numbers | 1 |

Acceptable alternatives for the last two elements: f(S) = S (under f(S) = S − 1 the errors would all be 1 larger at the same states), the warmth scale, or the missing-round rule if the student explains it would matter for a record with blanks (this one has none: award the fifth element but not the sixth unless the student says that). Check the α = 0.25 numbers if given: S_2 = 5, then ε_2 = −1, S_3 = 4.75, ε_3 = −0.75. With α = 0.75: S_2 = 3, then ε_2 = +1.
Common errors: "The record is not proof but it is evidence for SST" (0 for the second element); quoting 5.0's "empirically grounded" as a status finding without 5.1 (no credit for the fourth element).

## Illustrative responses

*Illustrative, not real student work.*

**Item 9 (6 points)**

- **Strong (6/6):** *The table shows that if you start at 6 and apply S + 0.5·ε with f(S) = S, the supplied feedback takes the state down to 4, keeps it there for two rehearsals with zero error, then up to 4.5. It cannot show anything about Marit's brain or any real brain; Marit is invented and we did the subtraction. SST 2.3 says the error "is not purely cognitive", which is a claim about minds that this arithmetic can't reach, and SST 5.1 says the model "has not yet been validated through direct neural tracing studies". The result depends on α = 0.5, a classroom convention; with α = 0.25 the first update would be −1, not −2, so S_2 would be 5.* Every element.
- **Partial (3/6):** *The table shows the errors getting smaller and Marit's simulation updating. This doesn't prove it was her brain because it's just a model. SST says it is empirically grounded but not tested with neural tracing.* Shows (1); nothing about a brain (1); no 2.3 (0); 5.1 used in paraphrase, meaning intact (1); no convention (0, 0).
- **Misconception (1/6):** *The errors went from −4 to 0, which shows Marit's brain did compute an error and then corrected it, like SST 2.3 says. So the headline is mostly right but "proves" is too strong.* Describes the path loosely (1); treats the arithmetic as evidence about a brain (0); misuses 2.3 as support (0); no 5.1, no convention (0).
- **Revised after feedback (6/6):** after the teacher wrote "Who computed these errors? Which numbers did we choose?": *We computed the errors by hand from invented numbers using f(S) = S and α = 0.5, so the table shows only how the B.2 rule moves the state: 6 to 4, 4, 4, 4.5. It shows nothing about a brain. SST 2.3 says the error signal "is not purely cognitive" but our subtraction cannot test that, and SST 5.1 says the model "has not yet been validated through direct neural tracing studies". If α were 0.75 instead, the first update would be −3, so S_2 would be 3 and rehearsal 2 would have an error of +1.* Every element.

**Item 5 (6 points)**

- **Strong (6/6):** *α 0.1: 3.6, 3.34, volatility 0.43. α 0.5: 6, 3.5, volatility 2.75. The 0.5 path is faster and more volatile, which matches C.3's words, but that's automatic because ΔS = α·ε, so a bigger α always means bigger changes, and we picked both α values. C.3 is only a proposed experiment about people and a trait, with no results in the manuscript.*
- **Partial (4/6):** *0.1: 3.6, 3.34; 0.5: 6, 3.5. Volatility 0.43 and 2.75. The 0.5 one matches C.3, so the hypothesis looks right for Elif.* Four calculation and identification elements; neither "why not evidence" element.
- **Misconception (2/6):** *0.1: 3.6, 3.34; 0.5: 6, 3.5; volatility 0.17 and 0.25 (average change). The 0.1 path matches C.3 because it ends nearer its start. Anyway, a model can't prove things about people.* Both paths (2); signed volatility (0); wrong path named (0); no reason the match is built in (0); the closing remark names neither C.3's status as a proposal nor its lack of reported results, so it does not earn the last element (0).
- **Revised after feedback (6/6):** after the teacher wrote "Absolute values; and what makes the bigger α swing more?": *Volatility 0.43 and 2.75. The 0.5 path matches "faster and more volatile", but only because ΔS = α·ε makes a larger α give larger updates on any record we pick; and C.3 is a proposal with no results, about people's estimated α and a trait measure, not an invented path.*

## Use of results

- Item 1 or 8 weak: Lesson 1 crosswalk and Lesson 8 grid; Reteaching routine M1 for valence/sign confusion.
- Item 2 weak: Lesson 2 check table (units, range, direction).
- Items 3–4 weak: Lessons 3–4; for students who think α has a true value, Reteaching routine M3.
- Item 5(c), 6(c) or 9 overclaims: Lesson 5 non-example and Lesson 3 discussion question 3; these students revise one paragraph of their Q1 Project conclusion before Quarter 2 and add it to their portfolio.
- Item 7 weak: Reteaching routine M2 (one record, three ways).
- Item 4(b) "reaches 4": Reteaching routine M8.
- Strong across the paper: the Quarter 1 task in Student_Activities Extension.md (the (1 − α) proof and what α = 1 and α = 2 do).
