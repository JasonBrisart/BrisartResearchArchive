# Quarter 4 Quiz — Key
**Grade 9** · The Formal System · **Quarter 4** · **15 minutes** · **20 points**

Teacher only.

**Administration.** One 15-minute period after Lesson 28, 20 points: short items at about three-quarters of a minute a point. Word counts (by script): 695 words to read — 34.8 per point, within the Grade 9 limit of 40; the model answers below total 167 words — 8.3 per point, within the limit of 10. Full marks never need more than the model answer's length.

## Alignment and source

| Item | Lesson(s) | Manuscript section(s) or classroom convention | What it assesses |
|---|---|---|---|
| 1 | 25 (with 11, 16) | Core 2.5, 4.6; the reporting precision, weights and θ are classroom conventions | Recognising the missing testability step and writing it for a change no lesson argued: what a coarser report does to which records can contradict a run |
| 2 | 25 | Core 4.6 (permitted and not-permitted lists), Core 3.4 | Applying the permitted-adaptation test: choosing, from the printed Core 4.6 box, the phrase that settles each verdict |
| 3 | 26 | Core 5.4 | Judging a steelman by the partner test and repairing it |
| 4 | 28 (with 16) | Classroom conventions C2–C4 | Classifying replies to a challenge aimed at a trace conclusion, on a case no lesson uses |

## Marking rules

- Points are awarded element by element, as in the tables below; an element is either earned or not.
- Item 2 prints Core 4.6 in a box: the phrase element is earned by copying the words that settle the verdict. Elsewhere a clear paraphrase earns the point.
- Length earns nothing. A short answer that contains every element earns full marks; the model answers below show the expected length.
- Agreeing with TFL, or with a proposal, earns nothing. A student who argues a different verdict from the key with a correct Core reason earns the verdict element (alternatives listed per item).
- No item depends on any student's own views or experience.

## Item-by-item key

### Item 1 (4 points)

**Answer.** Part 4, cost to testability. ‘Every persist-or-release decision and `Sim(t+1)` value is unchanged: `E(t)` decides persistence, and release already rounds. Nothing is chosen after the record, so a record can still contradict a run — but a mismatch smaller than the rounding step (run 4.6, record 4.8) no longer shows. A small cost.’

*Teacher note.* Part 5 is present as Effie's last sentence. The cost is in how finely a run can be contradicted: whole-number reports still differ when the run and the record differ by a whole step, so this is a small loss of testability, not a free value.

| Element | Points |
|---|---|
| Names the missing part: cost to testability | 1 |
| Decisions and `Sim(t+1)` values unchanged, because `E(t)` decides persistence and release already rounds | 1 |
| A record can still contradict a run: no value is chosen after the record | 1 |
| The cost: differences smaller than the rounding step can no longer show (with an example or a clear statement) | 1 |

Acceptable alternatives: a worked check for the second element (for example ‘F = 5.4 still releases to 5 and is reported as 5’). For the last element, ‘records that differ by less than half a unit from the run now agree with it’. Common errors: naming "bounded conclusion" as missing (part 5 is present as the last sentence; 0 for the first element, the others marked on their merits); ‘no cost at all, because it is only a reporting rule’ (0 for the last element); ‘it can never be contradicted now’ (0 for the third element: whole-number reports still differ when the run and the record differ by a whole step).

### Item 2 (6 points)

**Answer.** (a) Permitted — "task materials". (b) Not permitted — it eliminates "belief-constrained retrieval". (c) Permitted — "equivalent measurement channels".

*Teacher note.* (b) Core 3.4 also lists "belief-constrained interpretation under ambiguity" among the defining conditions. (c) The same input is recorded through a different, convertible channel.

| Element | Points |
|---|---|
| (a) verdict: permitted | 1 |
| (a) phrase: "task materials" | 1 |
| (b) verdict: not permitted | 1 |
| (b) phrase: "belief-constrained retrieval" (from the not-permitted list) or "belief-constrained interpretation under ambiguity" (Core 3.4) | 1 |
| (c) verdict: permitted | 1 |
| (c) phrase: "equivalent measurement channels" | 1 |

Acceptable alternatives: for (a), "feature mappings" if the student explains the cards are re-mapped to the variables. For (c), "signal-processing settings" (the conversion table) or "coding labels" (a new route to the same 0–10 codes) earns the phrase point if the student says what the phrase covers here. Common errors: (b) marked permitted as a "retrieval function" — a retrieval function may change *how* memory is brought forward, but this proposal removes the belief prior's constraint altogether, which is what Core 4.6 forbids; (c) marked not permitted because "the Core never mentions sound meters" (silence is not prohibition).

### Item 3 (4 points)

**Answer.** No. S2 fails: "everyone knows" rests on a claim about people, and "obviously wrong" overclaims, so a supporter would not sign it. Rewrite: ‘Core 5.4 limits affect to persistence and reentry, so other affective factors can enter a classroom model only as labelled conventions, fixed before the run.’

*Teacher note.* The supporters propose only a labelled convention (S3), so S2's "obviously wrong" claims more than they do. A good rewrite keeps the case strong: it adds nothing to TFL itself and is consistent with S3.

| Element | Points |
|---|---|
| Verdict: a supporter would not sign it as written | 1 |
| Identifies S2 as the failing sentence | 1 |
| Reason: rests on a claim about people / overclaims, so it fails the partner test | 1 |
| Rewrite that a supporter would sign: sourced or defensible, no overclaim, consistent with S3 | 1 |

Acceptable alternatives: a student who says the steelman *would* be signed except for S2 earns the first element. Common errors: judging the proposal ("mood should not be added") instead of the steelman — 0 for the reason element; a rewrite that weakens the case into a strawman (e.g. ‘some people like mood’) — 0 for the rewrite.

### Item 4 (6 points)

**Answer.** (a) Engaging — it sizes the release (0.4) and shows that "mainly through `Input(t)`" still holds (2.0 against 0.4). (b) Restating — it repeats the bounding, which nobody disputed; the point was the release. (c) Conceding and bounding — it accepts the point and adds the release to the conclusion.

| Element | Points |
|---|---|
| (a) type: engaging | 1 |
| (a) reason: answers the release point with its size and shows the conclusion still holds | 1 |
| (b) type: restating | 1 |
| (b) reason: repeats the bounding, which was not the point raised | 1 |
| (c) type: conceding and bounding | 1 |
| (c) reason: accepts the point and narrows or rewrites the conclusion to include it | 1 |

Acceptable alternatives: (b) described as "answers a different point" earns both (b) elements. A student who calls (a) "conceding" because it admits the release added 0.4 earns the (a) reason element only if the reason notes that the reply keeps the original conclusion. Common errors: calling (c) "losing" or "restating"; calling (b) "engaging" because it is about bounding (it does not mention the release).

## Illustrative responses

*Illustrative, not real student work.*

**Item 1 (4 points)**
- **Strong (4/4).** ‘Part 4, testability, is missing. Decisions do not change — E decides them, and a release already rounds F, so every Sim value is the same as before. Nothing is chosen after the record, so a record can still contradict a run. But coarser: a run at 4.6 and a record at 4.8 both say 5 now, so small mismatches stop showing. A small cost, no free value.’ All four elements.
- **Partial (2/4).** ‘The testability part is missing. It is still testable because nothing is picked after the record.’ Names the part (1) and the third element (1); nothing on decisions staying the same (0) or on the coarser report (0).
- **Misconception (1/4).** ‘The bounded conclusion is missing, because it doesn't say what it doesn't show. Whole numbers are less precise, so the model can never be contradicted now.’ Wrong part named (0); decisions not addressed (0); "never contradicted" is wrong (0); the loss of precision is noticed (1).
- **Revised after feedback (4/4).** After the comments *Part 5 is the last sentence — which part is really missing?* and *Could a record that differs by a whole unit still contradict?*, the student writes: ‘Part 4 is missing. Decisions and Sim values are unchanged because E decides and release already rounds; nothing is fitted after the record, so a record can still contradict a run — but only by a whole step now, so a 4.6 run and a 4.8 record no longer disagree.’

**Item 3 (4 points)**
- **Strong (4/4).** ‘No. S2 would not be signed: "everyone knows" is a claim about people, and "obviously wrong" overclaims — the supporters only want a labelled convention (S3). Rewrite: Core 5.4 limits affect to persistence and reentry, so any further affective factor in a classroom model must be a labelled convention; a mood code fixed before the run is one, and it adds nothing to TFL itself.’
- **Partial (2/4).** ‘No, S2 is weak. Rewrite: Mood matters a lot.’ Verdict and sentence (2); no reason (0); rewrite still overclaims without support (0).
- **Misconception (1/4).** ‘No, a supporter would not sign it, because mood should not be added: E(t) is not in the bracket (Core 2.5).’ The verdict element is earned (1), but no sentence is identified (0), the reason judges the proposal instead of the steelman (0), and there is no rewrite (0).
- **Revised after feedback (3/4).** ‘No — S2 fails the partner test because it claims something about people that a careful supporter would not rest the case on. Rewrite: Core 5.4 leaves room for a labelled mood convention.’ Verdict, sentence, reason (3); the rewrite is acceptable in direction but too thin to show the convention is fixed before the run and adds nothing to TFL (0).

## Use of results

| Pattern | Send back to |
|---|---|
| Item 1: names the wrong part, or cannot say whether or how finely a record can still contradict | Lesson 25 (five-part frame) and Lesson 11 (testable claim); Practice_Sets Q4 |
| Item 2: "never mentioned, so forbidden", or no phrase chosen from the box | Lesson 25 non-example; Reteaching M8 routine (silence is not denial) |
| Item 3: judges the proposal instead of the steelman | Lesson 26 partner test; rerun the Lesson 26 guided card G |
| Item 4: treats conceding and bounding as losing, or misses that (b) answers a different point | Lesson 28 two-step check (underline the point) and its R1–R6 table; Lesson 16 (the cause inside the model) |
