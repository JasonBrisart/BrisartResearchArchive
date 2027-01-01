# Practice Sets
**Grade 10** · Affective Weight and Persistence · **Quarters 1–4** · **Practice, not scored**

Name: ______  Date: ______

One set per quarter, each on new invented cases. Set the quarter's practice set after its quiz; students may finish it before the test. Answers are in the teacher-only section at the end; print the student sections only.

Throughout, unless a task says otherwise: warmth is on a 0–10 scale with 5 neutral (C1); the prediction equals the state, f(S) = S (C3); the update is S_{t+1} = S_t + α·ε_t with ε_t = F_t − F̂_t (SST Appendix B.2). C1, C3 and every other C-numbered rule are classroom conventions, not manuscript values. Round only final answers to two decimals.

---

## Quarter 1 Practice Set — Mei's robotics team

Mei is an invented member of a school robotics team. Each round is a build review.

**A1. Scales.** (a) Before a review, Mei predicted the team's response would be 4 stars on a 1–5 scale. The team's response was logged as warmth 4 on the 0–10 scale. Rescale the prediction with (stars − 1) × 2.5 (C2) and compute ε. (b) A second log records a teammate's predicted response on a 0–10 **coldness** scale as 3 (coldness is warmth run backwards: warmth = 10 − coldness). The observed response is warmth 4. A classmate writes ε = 4 − 3 = 1. Find the flaw and give the correct ε.

**A2. One step.** Mei's state equals her rescaled prediction from A1(a). The observed warmth is 4; α = 0.5. Give F̂, ε, ΔS and the new state.

**A3. Three steps.** A different stretch of Mei's record: S_1 = 8; F_1 = 5, F_2 = 3, F_3 = 7; α = 0.5. Fill in the table.

| Round t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 8 | | 5 | | | |
| 2 | | | 3 | | | |
| 3 | | | 7 | | | |

**A4. A blank round.** S_1 = 5; α = 0.5; F_1 = 9; round 2: *review cancelled, workshop closed*; F_3 = 3. (a) Give S_2, S_3 and S_4 with the missing-round convention (C5). (b) Give S_4 if the blank is read as F = 0. (c) Reading the blank as ε = 0 gives the same numbers as (a). Why is it still a different claim?

**A5. Sign and valence.** For each review (F̂, F) give ε, the valence of the feedback, and whether it is disconfirmatory.

| Review | F̂ | F | ε | Valence (favorable / unfavorable / neutral) | Disconfirmatory? |
|---|---|---|---|---|---|
| a | 7 | 9 | | | |
| b | 9 | 6 | | | |
| c | 2 | 4 | | | |
| d | 4 | 1 | | | |
| e | 6 | 5 | | | |
| f | 3 | 3 | | | |

---

## Quarter 2 Practice Set — Juno's debate club

Juno is an invented member of a debate club. Intensity is coded H when the delivery is described as loud, sharp or emphatic and L when quiet, calm or brief, read from the description before any update is looked at (C6).

**B1. Three codes.** Code each event for intensity, valence and surprise (|ε|).

| Event | Delivery | F̂ | F |
|---|---|---|---|
| 1 | A judge says "solid" quietly | 6 | 7 |
| 2 | The audience cheers her rebuttal loudly, as she expected | 8 | 8 |
| 3 | The coach writes a brief note: "weak close" | 7 | 3 |
| 4 | The audience groans loudly at her opening | 3 | 2 |
| 5 | The chair says "time" in a level voice | 5 | 5 |
| 6 | A teammate shouts "brilliant!" when she expected a shrug | 4 | 9 |

Which event is mild but surprising? Which is intense but fully expected?

**B2. Two rules.** S_1 = 4. Round 1: F = 8, coded H. Round 2: F = 4, coded L. Round 3: F = 0, coded H. (a) Run the fixed-α rule with α = 0.5. (b) Run the intensity-weighted rule with α_H = 0.75 and α_L = 0.25 (C7), carrying this rule's own state. (c) Give the update ratio of each round under each rule.

**B3. A ratio table.** Six rounds from Juno's record:

| Round | ε | ΔS | Intensity | Time of meeting |
|---|---|---|---|---|
| 1 | 3 | 1.8 | H | morning |
| 2 | −2 | −1.2 | H | morning |
| 3 | 5 | 3.0 | H | morning |
| 4 | 4 | 0.8 | L | evening |
| 5 | −5 | −1.0 | L | evening |
| 6 | 2 | 0.4 | L | evening |

(a) Compute the update ratio for each round (C8). (b) Which rule fits better: a fixed α, or a rule with one α for H rounds and another for L rounds? (c) What else in the table could produce the same pattern? (d) Lay out a record that could separate the two, naming its cells.

---

## Quarter 3 Practice Set — Oskar's stage crew

Oskar is an invented member of a school stage crew.

**C1. Unrolling.** Fixed α = 0.25; S_1 = 8; F_1 = 4, F_2 = 4, F_3 = 0. (a) Compute S_2, S_3 and S_4 step by step. (b) Write S_4 as weights on S_1, F_1, F_2 and F_3 and check it. (c) Which feedback value has the largest weight, and why?

**C2. A decay grid.** After an update Oskar's state is 8. The next two weeks have no rehearsals. The record shows 6.75 after the first week and 5.8125 after the second. Baseline B = 3. (a) What does B.2 with C5 predict for the two weeks? (b) Compute the two states for each decay value d = 0.1, 0.25 and 0.5 with S_{t+1} = S_t − d·(S_t − B) (C9) and say which fits. (c) Compute the retention after the two weeks (C11). (d) Name one cost of adding d to the model.

**C3. Same state, different history.** Oskar and Remy, an invented crewmate, both have S = 5. Oskar's last three states were 5, 5, 5; Remy's were 9, 1, 5. Both receive F = 9, coded L; α = 0.5. (a) What does B.2 give for each? (b) The record shows Oskar 7 and Remy 6. Which assumption of B.2 does this challenge? Quote the SST 5.4 limitation that bears on it, with its section. (c) Give one rival explanation for Remy's smaller change that does not involve history.

**C4. Confirmed or revised.** With the confirm band |ε| ≤ 0.5 (C10), classify rounds with ε = 0.2, −0.5, 0.7 and −3. A crew log says Remy *dropped the props role altogether*. Can B.2 express that outcome?

---

## Quarter 4 Practice Set — a bus-arrival app and a quiz show

**D1. Grid search (non-social).** An invented bus-arrival app updates its estimate of the minutes until the next bus with a delta rule. Three recorded rounds (ε, ΔS), in minutes: (4, 1.6), (−5, −2.0), (2, 1.0). (a) Compute the SSE for α = 0.3, 0.4 and 0.5 (C13). (b) Which α fits best? (c) The arithmetic is the same as for Tavi's rehearsals. What does a good fit here show about affect or identity?

**D2. Two coders.** On *Spark Round*, an invented quiz show, the contestant Ola has five recorded rounds (ε, ΔS): (3, 1.8), (−4, −0.8), (5, 3.0), (−2, −1.2), (4, 0.8). Two coders coded the host's delivery without seeing ΔS. Coder P: H, L, H, H, L. Coder Q: H, L, L, H, H. (a) Compute the update ratios. (b) Using the mean ratio of each group, give α_H and α_L under each coder. (c) Give the inter-rater agreement. (d) What can be concluded about SST 3.2 from this record?

**D3. Constructs and indicators.** For *Spark Round*, the show's research team proposes these indicators. For each, name the construct it is meant to track and mark any circular definition; repair the circular one.

| Indicator | Construct? | Circular? |
|---|---|---|
| Before each answer, Ola turns a dial (0–10) for how warmly she expects the host to react | | |
| Two observers rate the host's reaction warmth (0–10) from the video, without seeing the dial | | |
| A round counts as intense if Ola's next dial setting moved by more than 2 | | |

---

## Teacher answers (teacher only)

### Quarter 1

- **A1.** (a) 4 stars → 7.5 (C2); ε = 4 − 7.5 = −3.5. (b) Coldness 3 = warmth 7; ε = 4 − 7 = −3. The classmate subtracted across a reverse-coded scale, which also flipped the sign.
- **A2.** F̂ = 7.5; ε = −3.5; ΔS = −1.75; new state 5.75.
- **A3.** Round 1: F̂ 8, ε −3, ΔS −1.5, S_2 6.5. Round 2: F̂ 6.5, ε −3.5, ΔS −1.75, S_3 4.75. Round 3: F̂ 4.75, ε 2.25, ΔS 1.125, S_4 5.875.
- **A4.** (a) 7, 7, 5 (ε_3 = 3 − 7 = −4). (b) S_3 = 7 − 3.5 = 3.5; ε_3 = −0.5; S_4 = 3.25. (c) ε = 0 claims feedback was sampled and matched the prediction; the record says nothing was sampled.
- **A5.** a: +2, favorable, yes. b: −3, favorable, yes. c: +2, unfavorable, yes. d: −3, unfavorable, yes. e: −1, neutral, yes. f: 0, unfavorable, no. Review b (favorable, negative error) and c (unfavorable, positive error) are the ones that separate sign from valence.

### Quarter 2

- **B1.** 1: L, favorable, 1. 2: H, favorable, 0. 3: L, unfavorable, 4. 4: H, unfavorable, 1. 5: L, neutral, 0. 6: H, favorable, 5. Mild but surprising: event 3. Intense but expected: event 2.
- **B2.** (a) Fixed: ε 4 → S_2 6; ε −2 → S_3 5; ε −5 → S_4 2.5. (b) Intensity: ε 4, ΔS 3 → S_2 7; ε −3, ΔS −0.75 → S_3 6.25; ε −6.25, ΔS −4.6875 → S_4 1.5625 (1.56). (c) Fixed: 0.5, 0.5, 0.5. Intensity: 0.75, 0.25, 0.75.
- **B3.** (a) 0.6, 0.6, 0.6, 0.2, 0.2, 0.2. (b) The two-α rule (0.6 on H, 0.2 on L) fits exactly; no single α fits. (c) Time of day: every H round was in the morning and every L round in the evening, so the pattern could come from time rather than intensity (a confound). (d) Crossed 2×2: H-morning, H-evening, L-morning, L-evening, at least two rounds per cell.

### Quarter 3

- **C1.** (a) ε −4 → S_2 7; ε −3 → S_3 6.25; ε −6.25 → S_4 4.6875. (b) Weights: S_1 0.421875, F_1 0.140625, F_2 0.1875, F_3 0.25 (sum 1). Check: 3.375 + 0.5625 + 0.75 + 0 = 4.6875. (c) F_3, the most recent; under fixed α the weight shrinks by (1 − α) for each round of age, whatever the feedback was like.
- **C2.** (a) 8, 8. (b) d 0.1: 7.5, 7.05. d 0.25: 6.75, 5.8125. d 0.5: 5.5, 4.25. d = 0.25 fits exactly. (c) (5.8125 − 3) ÷ (8 − 3) = 0.5625. (d) Any one: two more numbers to choose (d and B); the model can now fit more records, so a fit means less; SST does not specify a decay term.
- **C3.** (a) 7 for both. (b) State sufficiency; SST 5.4 says the model "underrepresents the role of autobiographical memory in simulation persistence". (c) Any one: Remy's feedback was delivered differently (intensity or source); a different f for Remy; a recording or rating error; responses that vary from case to case.
- **C4.** 0.2 confirmed; −0.5 confirmed (on the band's edge); 0.7 revised; −3 revised. No: B.2 can only move S; it has no way to discard a role.

### Quarter 4

- **D1.** (a) α 0.3: residuals 0.4, −0.5, 0.4 → SSE 0.57. α 0.4: 0, 0, 0.2 → SSE 0.04. α 0.5: −0.4, 0.5, 0 → SSE 0.41. (b) 0.4. (c) Nothing: the same arithmetic fits a bus app, so a fit cannot by itself show anything about affect or identity.
- **D2.** (a) 0.6, 0.2, 0.6, 0.6, 0.2. (b) P: α_H 0.6, α_L 0.2. Q: H rounds 1, 4, 5 → α_H ≈ 0.47; L rounds 2, 3 → α_L 0.4. (c) 3 of 5 agree (60%). (d) Under P the record looks like strong intensity weighting; under Q the contrast almost vanishes. Any conclusion about 3.2 depends on who coded intensity; with two coders this far apart, the record cannot support one.
- **D3.** Dial: an indicator of predicted feedback F̂ (and, under C3, of S); not circular. Observer ratings: an indicator of observed feedback F; not circular. "Intense if the next dial moved by more than 2": meant to track intensity, but circular, because it defines intensity by the change it is supposed to explain, so 3.2 could never fail. Repair: code intensity from the host's delivery (volume, words) from the audio, before anyone sees the dial changes.
