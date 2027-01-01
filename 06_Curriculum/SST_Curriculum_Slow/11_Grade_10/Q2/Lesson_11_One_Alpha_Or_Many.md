# Lesson 11 — One Alpha or Many
**Grade 10** · Affective Weight and Persistence · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | Do a fixed-α rule and an intensity-weighted rule give the same path through the same record? |
| **By the end** | Students quote SST 3.2 and the B.1 α line, state the tension between them, and run one record under both rules, round by round, giving every state exactly. |
| **Source** | SST 3.2 Affective Weighting of Feedback; SST Appendix B.1 Core Loop Variables; SST Appendix B.2 Loop Dynamics |
| **Before** | [Lesson 10 — Intensity, Valence and Surprise](Lesson_10_Intensity_Valence_And_Surprise.md) |
| **After** | [Lesson 12 — Bigger Change or Bigger Weight?](Lesson_12_Bigger_Change_Or_Bigger_Weight.md) |
| **Student material** | [Printout](Printouts/Lesson_11_Printout.md) · [Homework](Homework/Lesson_11_Homework.md) |
| **Materials** | Printout (the two passages side by side, two-rule calculation tables for three Tavi records, exit ticket); calculators |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

This lesson teaches source tension 8: two passages of the same manuscript that do not fit together without an added assumption.

- **SST 3.2** says "emotionally intense or unexpected feedback carries greater weight and leads to stronger recalibration of the simulation engine".
- **SST Appendix B.1** defines α as "Learning rate (affective sensitivity or emotional weighting factor)", and **B.2** updates with S_{t+1} = S_t + α·ε_t, "modulating how strongly feedback reshapes identity" (B.2, said of α).

In B.2, α carries no round index: as written, one α serves every round. Then the size of an update depends only on ε_t. Intensity (Lesson 10) is not part of ε_t, so under B.2 as written an intensely delivered round and a calmly delivered round with the same error produce exactly the same update. That is hard to square with 3.2. The manuscript does not say how the two passages fit together, and we do not decide for it. We write down both readings as rules and compare what they do.

Two rules, both used on the same record:

- **fixed-α rule**: the B.2 update with one α used on every round. Here α = 0.5 (classroom convention C4, not a manuscript value).
- **intensity-weighted rule**: a classroom model of SST 3.2 in which α depends on the round's intensity code (convention C7): α_L = 0.25 on L rounds and α_H = 0.75 on H rounds (classroom convention, not a manuscript value). The two values average 0.5, so neither rule moves "more" on average; they differ only in where the weight goes.

Both rules keep f(S) = S (classroom convention C3), so F̂_t = S_t and ε_t = F_t − S_t. Note what the intensity-weighted rule leaves out: 3.2's *unexpected* condition. Lesson 12 takes that up.

**The misunderstanding this lesson prevents.** Students assume that the two rules differ only on H rounds. They differ on every round after the first H round, because each rule carries its own state forward, so later errors differ too. A record can only be compared with a rule if the rule's whole path is computed from S_1.

## Opening Problem (7 minutes)

Board: *Tavi's state is S = 5. At one rehearsal the section cheers loudly (H) and the recorded warmth is F = 9. Under B.2 with α = 0.5 (classroom convention) the update is ΔS = 0.5 × 4 = 2. A cellist says: 'That cheering was intense, so SST says it should count for more than 2.'*

Ask: 'Using only B.1 and B.2, can this round count for more than 2? What would have to change?' Pairs, 3 minutes.

- *"Use a bigger α."* Then ask: for this round only, or for every round? B.2 has one α and no rule for changing it.
- *"No, B.2 gives 2."* Correct for B.2 as written. Then ask: does 3.2 agree?
- *"The error would have to be bigger."* Sharp: under one α, the only route to a bigger update is a bigger error. Intensity is not in the error.

Close: "Today we put the two readings side by side and run both."

## Mini-Lesson (11 minutes)

Script: "Here are the two passages. Read them aloud. Where does the intensity of the cheering enter B.2? It doesn't: B.2 has F_t, F̂_t, ε_t, S_t and one α. So either α changes from round to round, which B.2 does not say, or intensity does not affect weight, which 3.2 contradicts. That is tension 8. We don't settle it by arguing; we write each reading as a rule and see where they come apart."

Write both rules on the board and the column headings: **t · S_t · F_t · code · ε_t · α · ΔS_t · S_{t+1}**.

### Worked example

Tavi, S_1 = 5. Feedback: round 1 F = 9 (H, the section cheers loudly); round 2 F = 5 (L, the conductor calmly says 'fine'); round 3 F = 1 (H, the conductor stops the rehearsal and says sharply, 'Second violins, that was a mess').

**Fixed-α rule (α = 0.5)**

| t | S_t | F_t | code | ε_t | α | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|---|
| 1 | 5 | 9 | H | 4 | 0.5 | 2 | 7 |
| 2 | 7 | 5 | L | −2 | 0.5 | −1 | 6 |
| 3 | 6 | 1 | H | −5 | 0.5 | −2.5 | 3.5 |

**Intensity-weighted rule (α_L = 0.25, α_H = 0.75)**

| t | S_t | F_t | code | ε_t | α | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|---|
| 1 | 5 | 9 | H | 4 | 0.75 | 3 | 8 |
| 2 | 8 | 5 | L | −3 | 0.25 | −0.75 | 7.25 |
| 3 | 7.25 | 1 | H | −6.25 | 0.75 | −4.6875 | 2.5625 |

Read the result: same record, final states 3.5 and 2.5625 (difference 0.9375). Round 2's error is −2 under one rule and −3 under the other, because the states going into round 2 differ (7 versus 8).

### Non-example

A student runs the intensity-weighted rule but computes round 2's error from the fixed-α state: ε_2 = 5 − 7 = −2, ΔS = 0.25 × (−2) = −0.5, S_3 = 7.5.

This looks reasonable because −2 is "the" round 2 error they already found. It is wrong: each rule must carry its own state. Under the intensity-weighted rule S_2 = 8, so ε_2 = −3. Mixing paths produces a state that neither rule predicts.

## Workshop (20 minutes)

### Guided practice

Tavi, S_1 = 6. Round 1 F = 2 (L: the stand partner says quietly, 'we were lost there'); round 2 F = 8 (H: the section stamps and applauds Tavi's fingering idea); round 3 F = 7 (L: the conductor nods and says 'good').

Fill the fixed-α table together, then pairs fill the intensity-weighted table, checking with the support line: *S_t = __, so F̂_t = __; ε_t = __ − __ = __; α = __ because the code is __; ΔS_t = __ × __ = __; S_{t+1} = __.*

| t | Fixed α 0.5: ε_t | ΔS_t | S_{t+1} | Intensity rule: ε_t | α | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|---|
| 1 | −4 | −2 | 4 | −4 | 0.25 | −1 | 5 |
| 2 | 4 | 2 | 6 | 3 | 0.75 | 2.25 | 7.25 |
| 3 | 1 | 0.5 | 6.5 | −0.25 | 0.25 | −0.0625 | 7.1875 |

Point out round 3: under the fixed-α rule Tavi's state *rises*, and under the intensity-weighted rule it *falls* slightly, on the same feedback. The direction of a later update can differ between rules.

### Independent application

Tavi, S_1 = 7. Round 1 F = 3 (H: players groan loudly at a tempo change); round 2 F = 4 (H: the conductor shouts 'again, and this time together!'); round 3 F = 9 (L: a viola player says quietly, 'that worked').

Expected answer:

| t | Fixed α 0.5: ε_t | ΔS_t | S_{t+1} | Intensity rule: ε_t | α | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|---|
| 1 | −4 | −2 | 5 | −4 | 0.75 | −3 | 4 |
| 2 | −1 | −0.5 | 4.5 | 0 | 0.75 | 0 | 4 |
| 3 | 4.5 | 2.25 | 6.75 | 5 | 0.25 | 1.25 | 5.25 |

Final states 6.75 and 5.25. Ask early finishers: "Round 2 was intense. Why did the intensity-weighted rule not change Tavi's state at all?" (Because ε_2 = 0: the H weight multiplies an error of zero. Intensity alone moves nothing in this rule.)

## Discussion (8 minutes)

1. **In the worked example, rounds 1 and 3 are both H. Why is the gap between the final states (0.9375) not just the sum of two H-round differences?**

   *Expected reasoning:* Each rule carries its own state, so after round 1 the errors differ (round 2: −2 versus −3; round 3: −5 versus −6.25), and the differences compound.

   *Common wrong answer:* "because 0.75 − 0.5 = 0.25, twice."

   *Response:* Ask the student to check that idea against the tables (it predicts the wrong numbers).

2. **Does the intensity-weighted rule say everything 3.2 says?**

   *Expected reasoning:* No; it models the intense condition only. The unexpected condition is not given its own weight (a big error gives a big update under both rules, but that is not extra weight, as Lesson 12 will show).

   *Common wrong answer:* "yes, it weights emotional feedback."

   *Response:* Reread the "or" in 3.2.

3. **A student gives round 3 of the worked example α_H because F = 1 is very cold. Is that the right reason?**

   *Expected reasoning:* Right code, wrong reason; the code comes from the delivery (stopped the rehearsal, said sharply), not from the low warmth number (Lesson 10).

   *Common wrong answer:* "cold feedback is always intense."

   *Response:* Point back to card 3 of Lesson 10 (cold and quiet, L).

## Exit and Close (4 minutes)

**Exit ticket**
1. S = 4, F = 8, coded H. Give S_{next} under the fixed-α rule (α = 0.5) and under the intensity-weighted rule.
2. Same S and F, but coded L. Give S_{next} under the intensity-weighted rule.
3. Which SST passage does each rule follow?

**Answers**
1. ε = 4. Fixed: 4 + 0.5 × 4 = 6. Intensity-weighted: 4 + 0.75 × 4 = 7.
2. 4 + 0.25 × 4 = 5.
3. Fixed-α rule: B.2 as written (one α, defined in B.1). Intensity-weighted rule: a classroom model of 3.2's intense condition.

Close: "Both rules make bigger changes when the error is bigger. Next lesson asks whether a bigger change means a bigger weight, which is what 3.2 actually claims."

## Support and extension

**Support.** Give students who lose their place a strip with the five steps for one round (find S_t → ε_t → choose α from the code → ΔS_t → S_{t+1}), and have them run the fixed-α table to the end before starting the other table, so the two paths never mix.

**Extension.** Keep the worked-example record but swap the codes (round 1 L, round 2 H, round 3 L). Predict before computing whether the final state will be above or below 3.5, then compute. (Intensity rule: ε 4, α 0.25 → 6; ε −1, α 0.75 → 5.25; ε −4.25, α 0.25 → 4.1875. It ends above 3.5: the big negative round now gets the small weight.)

## Homework notes

Homework: [Lesson 11 Homework](Homework/Lesson_11_Homework.md), Mei's robotics team (invented). 5 points. S_1 = 1; F = 9 (H), 5 (L), 3 (L).

- **Task 1 (2 points).** Fixed α 0.5: ε 8, ΔS 4, S 5; ε 0, ΔS 0, S 5; ε −2, ΔS −1, S 4. All three states correct 2; two correct (or one slip carried forward correctly) 1.
- **Task 2 (1 point).** Intensity-weighted: ε 8, α 0.75, ΔS 6, S 7; ε −2, α 0.25, ΔS −0.5, S 6.5; ε −3.5, α 0.25, ΔS −0.875, S 5.625. Point for all three states (error carried forward accepted).
- **Task 3 (1 point).** Final states 4 and 5.625; difference 1.625. The intensity-weighted rule ends higher because the big rise came on the H round (weight 0.75) and both falls came on L rounds (weight 0.25). Note that session 2 is a match under the fixed-α rule (ε 0) but a fall under the intensity rule (ε −2), because each rule carries its own state.
- **Task 4 (1 point).** A statement of tension 8 that names both passages: 3.2 says intense or unexpected feedback carries greater weight; B.1/B.2 give one α for every round. Point requires both passages named with their sections.
