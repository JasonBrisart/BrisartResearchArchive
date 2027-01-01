# Lesson 14 — Two Rules, One Record
**Grade 10** · Affective Weight and Persistence · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | Which rule better fits a recorded set of updates, and can the record actually decide? |
| **By the end** | Students compute update ratios and each rule's predicted ΔS_t for a recorded set of rounds, say which rule fits, and then find that a second feature of the rounds (who gave the feedback) fits equally well, so they identify which rounds, if any, could tell the two apart. |
| **Source** | SST 3.2 Affective Weighting of Feedback; SST Appendix B.2 Loop Dynamics |
| **Before** | [Lesson 13 — Writing a Weighted Rule](Lesson_13_Writing_A_Weighted_Rule.md) |
| **After** | [Lesson 15 — Separating Intensity from Source](Lesson_15_Separating_Intensity_From_Source.md) |
| **Student material** | [Printout](Printouts/Lesson_14_Printout.md) · [Homework](Homework/Lesson_14_Homework.md) |
| **Materials** | Printout (the six-round Tavi record without and then with the source column, prediction tables for three rules, the five-round independent record, exit ticket); calculators. The printout's Practice section reveals who gave each round's feedback: have students fold the printout so the Practice section stays hidden until after the worked example |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

A rule *fits* a record when, given each round's error, it predicts each round's recorded change. With ratios this is quick: a rule fits if the α it assigns to each round equals that round's update ratio.

Today's rules:

- **fixed-α rule** with α = 0.4, the mean of the record's ratios (classroom convention for this lesson: the mean ratio is the natural single α to try).
- **intensity-weighted rule** with α_L = 0.2 and α_H = 0.6 (convention C7, the values used in records built for ratio work; classroom convention, not a manuscript value).

On the record below, the intensity-weighted rule predicts every round exactly and the fixed-α rule misses every round. That looks like support for SST 3.2's intensity condition.

Then the twist. Every H round in the record also came from the conductor, and every L round from a fellow player. A **source rule** (α = 0.6 for the conductor, 0.2 for a peer, a classroom model invented for this lesson) fits exactly as well. Two rules with different meanings fit the same numbers perfectly. The record cannot choose between them, because the feature 3.2 names (intensity) and a feature 3.2 never mentions (who spoke) change together in every round. Neither 3.2 nor B.2 includes the source of feedback; if source were doing the work, SST's account of weighting would be missing something.

The term for this is introduced next lesson. Today students meet the problem and learn to spot the rounds that *could* discriminate: a round where intensity and source disagree.

**The misunderstanding this lesson prevents.** *A rule that fits every round is the right explanation.* A perfect fit shows the numbers are consistent with the rule, not that the rule's feature is the one doing the work.

## Opening Problem (7 minutes)

Show the record **without** the source column:

| Round | ε_t | ΔS_t | intensity |
|---|---|---|---|
| 1 | 2 | 0.4 | L |
| 2 | −3 | −0.6 | L |
| 3 | 1 | 0.2 | L |
| 4 | 4 | 2.4 | H |
| 5 | −2 | −1.2 | H |
| 6 | −5 | −3.0 | H |

Ask pairs to compute the ratios for rounds 1 and 4 and then bet: fixed α or intensity-weighted rule? 3 minutes.

- *"Intensity: 0.2 versus 0.6."* Ask them to check rounds 2 and 5 before betting everything.
- *"Fixed, because the changes are all small."* Ask them to compute a ratio; the size of a change is not the weight (Lesson 12).
- *"Can't tell from two rounds."* Good caution; the next step uses all six.

## Mini-Lesson (11 minutes)

Script: "Each rule says what α each round should have. The ratio says what α each round actually had. Where they match, the rule predicts the change exactly. Let's check all six rounds against both rules."

### Worked example

| Round | ε_t | ΔS_t | intensity | ratio | Fixed (α 0.4): predicted ΔS | miss | Intensity rule: α | predicted ΔS | miss |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 0.4 | L | 0.2 | 0.8 | −0.4 | 0.2 | 0.4 | 0 |
| 2 | −3 | −0.6 | L | 0.2 | −1.2 | 0.6 | 0.2 | −0.6 | 0 |
| 3 | 1 | 0.2 | L | 0.2 | 0.4 | −0.2 | 0.2 | 0.2 | 0 |
| 4 | 4 | 2.4 | H | 0.6 | 1.6 | 0.8 | 0.6 | 2.4 | 0 |
| 5 | −2 | −1.2 | H | 0.6 | −0.8 | −0.4 | 0.6 | −1.2 | 0 |
| 6 | −5 | −3.0 | H | 0.6 | −2.0 | −1.0 | 0.6 | −3.0 | 0 |

(miss = recorded − predicted.) The fixed-α rule misses every round; the total size of its misses is 0.4 + 0.6 + 0.2 + 0.8 + 0.4 + 1.0 = 3.4. The intensity-weighted rule misses none. Provisional conclusion: in this record, intense rounds received three times the weight of low-intensity rounds.

### Non-example

*The fixed-α rule fits too: the mean ratio is 0.4, and α = 0.4 is the mean.*

It sounds right because 0.4 really is the average weight. But fitting means predicting each round. α = 0.4 predicts 0.8 for round 1, where the record shows 0.4, and 1.6 for round 4, where it shows 2.4. A rule that gets the average right while missing every single round does not fit; it hides the pattern the rounds show.

## Workshop (20 minutes)

### Guided practice

Students unfold the Practice section: rounds 1–3 were remarks from a fellow player (peer); rounds 4–6 came from the conductor.

Together, write the source rule (α = 0.2 for a peer, 0.6 for the conductor; classroom model) and fill its prediction column:

| Round | source | α | predicted ΔS | recorded ΔS |
|---|---|---|---|---|
| 1 | peer | 0.2 | 0.4 | 0.4 |
| 2 | peer | 0.2 | −0.6 | −0.6 |
| 3 | peer | 0.2 | 0.2 | 0.2 |
| 4 | conductor | 0.6 | 2.4 | 2.4 |
| 5 | conductor | 0.6 | −1.2 | −1.2 |
| 6 | conductor | 0.6 | −3.0 | −3.0 |

Then ask the guiding questions on the printout: *Which rule fits better, intensity or source? (Neither; both fit every round.) What would a round have to look like to tell them apart? (An H round from a peer, or an L round from the conductor.) How many such rounds does this record contain? (None.)*

Sentence frame: *Both rules fit because in every round, intensity H goes with ______ and intensity L goes with ______. A round that could tell them apart would be ______.*

### Independent application

A different stretch of Tavi's record, with intensity and source both given:

| Round | ε_t | ΔS_t | intensity | source |
|---|---|---|---|---|
| 1 | 3 | 0.6 | L | peer |
| 2 | −4 | −2.4 | H | conductor |
| 3 | 2 | 0.4 | L | peer |
| 4 | −1 | −0.6 | H | conductor |
| 5 | 5 | 3.0 | H | peer |

Students compute the ratios, predict ΔS for round 5 under the intensity-weighted rule and under the source rule, and say which round is informative and what it suggests.

Expected answer: ratios 0.2, 0.6, 0.2, 0.6, 0.6. Rounds 1–4 fit both rules. Round 5 (H from a peer) is the only informative round: intensity rule predicts 0.6 × 5 = 3.0 (matches); source rule predicts 0.2 × 5 = 1.0 (misses by 2.0). So this stretch favours intensity over source, but on a single round; a strong answer says one round is thin evidence (one coding decision or one unusual rehearsal could produce it) and asks for more rounds of that kind.

## Discussion (8 minutes)

1. **In the six-round record, both the intensity rule and the source rule fit every round. What may we conclude about SST 3.2?**

   *Expected reasoning:* The record is consistent with 3.2's intensity condition, and equally consistent with a source effect 3.2 does not mention; it cannot tell them apart.

   *Common wrong answer:* "3.2 is confirmed because its rule fits."

   *Response:* Ask which rule the student would pick if the conductor rule had been proposed first.

2. **Where in SST is the source of feedback mentioned as a reason for weight?**

   *Expected reasoning:* Nowhere in 3.2, Appendix A's entry, or B.2; if source turned out to matter, the model as written would be missing a factor.

   *Common wrong answer:* "the conductor is just more intense."

   *Response:* That may be true in a real orchestra, which is exactly why the two cannot be separated without the right rounds.

3. **In the independent record, one round discriminated. Is one round enough?**

   *Expected reasoning:* It points one way, but a single round can be produced by a coding decision or something unusual about that rehearsal; several rounds of each mixed kind are needed.

   *Common wrong answer:* "yes, it matched exactly."

   *Response:* Ask how confident they would be if round 5 had been coded L by a second coder.

## Exit and Close (4 minutes)

**Exit ticket**
Record: round 1 (ε 2, ΔS 1.2, H, conductor); round 2 (ε −3, ΔS −0.6, L, peer); round 3 (ε 4, ΔS 0.8, H, peer).
1. Compute the three ratios.
2. Which round can tell the intensity-weighted rule from the source rule, and which rule does it favour?

**Answers**
1. 0.6, 0.2, 0.2.
2. Round 3 (H from a peer). Its ratio 0.2 matches the source rule (peer 0.2), not the intensity rule (H 0.6, predicting 2.4). On this single round, source is favoured over intensity, the opposite of the independent record.

Close: "Two records, two answers, and in each case a single round decided it. Next lesson: how to build a record in which intensity and source cannot travel together."

## Support and extension

**Support.** Students colour-code the record: highlight H rounds in one colour and conductor rounds in another. Where every highlight overlaps, the rounds cannot separate the two features. The rounds that carry only one colour are the informative ones.

**Extension.** Using the six-round record plus the five-round independent record (eleven rounds), compute the mean ratio of H-peer rounds, H-conductor rounds, L-peer rounds and L-conductor rounds. Which cells are empty? (H-peer: one round, 0.6; H-conductor: five rounds, 0.6; L-peer: five rounds, 0.2; L-conductor: none.) Explain why the empty cell matters for any conclusion.

## Homework notes

Homework: [Lesson 14 Homework](Homework/Lesson_14_Homework.md), Oskar's stage crew (invented). 5 points.

Record: (3, 0.75, L, crew), (−2, −0.5, L, crew), (4, 2.8, H, stage manager), (−1, −0.7, H, stage manager), (5, 1.25, L, crew), (−3, −2.1, H, stage manager).

- **Task 1 (2 points).** Ratios 0.25, 0.25, 0.7, 0.7, 0.25, 0.7. All six correct 2; four or five correct 1.
- **Task 2 (1 point).** An intensity-weighted rule with α_L = 0.25 and α_H = 0.7 fits every round; a single fixed α cannot (it would need 0.25 and 0.7 at once). Point for both statements.
- **Task 3 (2 points).** Every H round came from the stage manager and every L round from crew (1 point); so a source rule (stage manager 0.7, crew 0.25) fits equally well, and the record cannot say whether intensity or source goes with the larger weight; an H round from crew or an L round from the stage manager is needed (1 point).
