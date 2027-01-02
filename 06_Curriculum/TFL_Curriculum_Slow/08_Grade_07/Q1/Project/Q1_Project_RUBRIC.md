# Quarter 1 Project Rubric — The Swing Bridge Record
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **25 points**

Teacher only.

## Task summary

Students work through an invented record of three simulations held by Mags Thorne, the Heron Quay swing-bridge operator. They compute runs at θ = 5 (S1 decays, S2 is replaced, S3 is released), recompute at θ = 7 and explain the direction and the two unchanged runs, name each ending with the Lesson 5 decision steps, judge Mags's "S1 versus S3" comparison against the Lesson 6 checklist, rewrite the newsletter's everyday use of *persistent*, and label every convention with the Core sections behind it. Set in Lesson 1; due after Lesson 8, before the test.

| Criterion | Points | Full | Partial | Substantive error | Missing |
|---|---|---|---|---|---|
| Runs at θ = 5 | 6 | For each record, the E(t) column (1) and the run (1): S1 9, 7, 5, 3 → run 4; S2 9, 8, 7 → run 3 (replaced in window 4); S3 8, then stated 2 → run 2. | Columns right but one or two runs counted as carries (S1 "3", S2 "2", S3 "1"): column points kept, run points lost for those records. Error carried forward: a run counted correctly from a wrong column earns the run point. | S2 run given as 9 or more (the replacement ignored); S3 faded as 8, 6, 4 (the stated value ignored). 0 for that record. | A record not attempted: 0 for that record. |
| Recalculation at θ = 7 and direction explained | 4 | S1 at θ = 7: 9, 7, 5 → run 3 (1); S2 still 3 and S3 still 2 (1); direction: raising θ never lengthens a run — S1 got shorter because E(3) = 5 now fails (1); why S2 and S3 did not change: S2 ended by replacement while E(t) was 9, 8, 7, all at or above 7; S3's E(1) = 8 is at or above 7 and the stated 2 is below both thresholds (1). | Correct runs with the direction stated but no reason for the unchanged runs (3); or the reason given only for one of S2 / S3 (3). | Says raising θ makes runs longer, or recomputes S1 as longer than 4 (0 for the direction point and any point that depends on it). | No recalculation: 0. |
| Endings named with Core 2.3 | 4 | S1 decayed — E(4) = 3 reached by a fading step of 2 (1); S2 replaced — E(3) = 7 is at or above θ and a different `Sim(t)` is active in window 4 (1); S3 released — recorded fall 8 → 2 = 6, larger than the fading rate 2 (1); states that the labels are a classroom reading of Core 2.3's "released, replaced, or allowed to decay" and the Core gives no test for telling them apart (1). | Labels right without the deciding detail (lose 1 per record, to a minimum of 1 for the three labels together if all are right). | S3 called decayed, or S1 called released "because it went below θ" (0 for that record). | No endings: 0. |
| Fair-comparison judgement | 4 | Not fair (1); names at least two differences besides E(1): the content differs (different `Sim(t)`), and S3 has a recorded window (its run ended by a recorded drop, not by fading) (1); notes that ambiguity is not recorded for either, so it cannot be shown to be held constant, or that half the gap comes from the recorded drop (if S3 had faded normally: 8, 6, 4 → run 3, so the gap to S1's 4 would be 1 window instead of 2) (1); describes a fair version: the same `Sim(t)`, same ambiguity, same θ and fading rate, no recorded windows or the same ones, only E(1) differing (1). | "Not fair" with one second difference (2); or a fair version described without naming what was wrong (2). | Calls it fair because E(1) differs and S1 lasted longer; or says "mattered more" is the same as a higher E(1) and stops there (0 for the judgement point; other points still available). | No judgement: 0. |
| Everyday versus technical rewrite | 3 | Identifies the everyday sense (a trait of a person, not a `Sim(t)` counted in windows) (1); rewrites without *persist/persistent*, meaning kept, e.g. *Mags keeps working on a problem until it is sorted* (1); explains that the technical term is about a simulation across windows on a short timescale (Core 5.4) and the course never uses it to describe a person (1). | Correct sense and rewrite with no explanation (2); or explanation without a rewrite (2). | Calls the line technical, or uses the record (e.g. S1's run of 4) as evidence that Mags is persistent (0 for the sense point and the explanation point). | Not attempted: 0. |
| Conventions labelled and sections cited | 4 | θ (5 and 7), the run-counting rule, the fading rule and the ending labels each labelled as classroom conventions, not manuscript values (2); at least two correct citations, e.g. Core 2.5 for the persistence rule or the threshold being named without a value, Core 2.3 for the three ending words, Core 4.1 for "while ambiguity is held constant" (2). | Some conventions labelled (1 of 2); one correct citation (1 of 2). | A convention presented as a Core value (e.g. "θ = 5 (Core 2.5)") — 0 for the labelling points; a section cited for something it does not say — that citation earns 0. | No labels and no citations: 0. |

Total: 6 + 4 + 4 + 4 + 3 + 4 = 25.

## Reference values

| Record | θ = 5: E(t) while active | Run | Ending | θ = 7: E(t) while active | Run | Ending |
|---|---|---|---|---|---|---|
| S1 | 9, 7, 5, 3 | 4 | decayed | 9, 7, 5 | 3 | decayed |
| S2 | 9, 8, 7 | 3 | replaced (window 4) | 9, 8, 7 | 3 | replaced |
| S3 | 8, 2 (stated) | 2 | released (fall 6 > rate 2) | 8, 2 (stated) | 2 | released |

- S1 versus S3: runs 4 and 2. If S3 had simply faded at rate 2: 8, 6, 4 → run 3. So with the recorded drop removed, the gap shrinks from 2 windows to 1, and content still differs.
- Seconds are not required. If a student converts, at 200 ms per window (classroom convention, not a manuscript value): S1 0.8 s, S2 0.6 s, S3 0.4 s at θ = 5; S1 0.6 s at θ = 7.
- Accept for Step 4 a student who argues that "mattered more to me" is Mags's own report and is not the same as the recorded E(t); this is a good point and can stand in for the ambiguity point if it is tied to the record (E(1) 9 versus 8).
- No points depend on whether any simulation came true; the record gives no outcomes.

## Use of results

- Low on *Runs at θ = 5*: run-counting slips (carries counted instead of active windows) → reteach with Lesson 2's non-example and its number-line-and-counters support; replacement or stated values ignored → Lesson 4 guided practice and Lesson 5 decision steps.
- Low on *Recalculation*: direction wrong → Lesson 3 (pass-mark opening) and the Reteaching routine for M2.
- Low on *Endings*: drop-below-θ read as "released" → Lesson 5 non-example; work through the decision steps on two fresh records.
- Low on *Fair comparison*: only E(1) noticed → Lesson 6 checklist; practise with the Quarter 1 practice set in Student_Activities.
- Low on *Everyday versus technical*: the record used as evidence of a trait → Lesson 7 Discussion prompt 3 and the Reteaching routine for M5.
- Low on *Conventions and sections*: "θ = 5 (Core 2.5)" → Lesson 8 Discussion prompt 1 and the Reteaching routine for M8.
