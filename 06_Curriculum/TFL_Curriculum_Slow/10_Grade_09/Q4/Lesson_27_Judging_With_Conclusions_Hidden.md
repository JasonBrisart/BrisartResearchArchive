# Lesson 27 — Judging with Conclusions Hidden
**Grade 9** · The Formal System · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | How do we judge arguments without being swayed by whether we like the conclusion? |
| **By the end** | Students score structural arguments against the five-part criteria with the conclusions folded out of sight, justify each score with a line from the argument, and explain why revealing a conclusion should not change the scores for the other four parts. |
| **Source** | Core 2.1 Core Variables; Core 2.5 Core Integration and Persistence Structure; Core 3.4 Variable Closure and Boundary Conditions; Core 4.6 Scope of Empirical Specification; Core 5.4 Scope and Interpretive Limits |
| **Before** | [Lesson 26 — The Strongest Other Side](Lesson_26_The_Strongest_Other_Side.md) |
| **After** | [Lesson 28 — Answering a Challenge](Lesson_28_Answering_A_Challenge.md) |
| **Student material** | [Printout](Printouts/Lesson_27_Printout.md) · [Homework](Homework/Lesson_27_Homework.md) |
| **Materials** | Printout 27 (criteria card, worked argument W, arguments P, Q, R and S each with its conclusion printed on a fold-under strip at the bottom, score grid) |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

A conclusion we like makes the reasons before it look better than they are; a conclusion we dislike does the reverse. Today students judge four arguments on one proposal — **add a fatigue variable** to the classroom model — with each argument's conclusion folded under, using the five parts of a structural argument from Lesson 25 as criteria. Each criterion is scored 0, 1 or 2 (a classroom judging scale, not a grade):

| Criterion | 2 | 1 | 0 |
|---|---|---|---|
| 1. Change stated | Says exactly what is added and where (bracket, rule, flag, convention) | Names the change vaguely | No change stated |
| 2. Manuscript position | Exact Core quote, right section, applied to the right point | Quote present but misapplied, or position stated without a quote | Missing or invented |
| 3. Permitted or not | Uses a Core 4.6 level or a Core 3.4 condition correctly | Verdict given with a weak or partly wrong reason | Missing |
| 4. Testability | Says what records could still contradict the changed model, or why none could | Mentions testability without saying how it changes | Missing, or claims no cost where there is one |
| 5. Bounded conclusion | Follows from parts 1–4, names conventions, says what is not shown | Follows but is not bounded | Does not follow, or overclaims |

Criteria 1–4 are scored with the conclusion hidden. Criterion 5 is scored after unfolding, and only on whether the conclusion *follows and is bounded* — never on whether the judge agrees with it.

The Core material the four arguments draw on: closure ("The model is fully defined by this declared variable set together with a belief-based prior constraint", Core 2.1; "It does not extend beyond the declared variables", Core 3.4); the boundary sentence "Where these conditions fall away, including under chaotic input, absent simulation content, or extreme physiological disruption, the framework's explanatory reach becomes limited." (Core 3.4); the permitted levels of Core 4.6; and E(t) as "the felt intensity attached to the current cycle" (Core 2.1).

**The misunderstanding this lesson prevents:** ‘The best argument is the one with the right answer.’ The strongest argument today reaches a conclusion that most students do not expect — it argues *for* a fatigue marker — and one of the arguments that reaches the popular verdict loses marks because its conclusion overclaims.

## Opening Problem (7 minutes)

Two verdicts on the board, with no reasons:
- Verdict 1: ‘Do not add fatigue to the model.’
- Verdict 2: ‘Add a fatigue marker to the model.’

Ask: "Which argument is better?" Then add the invented scenario printed on the printout: *Two invented judges scored four arguments on this proposal last term, with every conclusion visible. Judge 1 had already decided that fatigue should stay out of the model; Judge 2 had already decided that a fatigue marker should go in. Argument R ends ‘add a fatigue marker’.* Students predict in writing: whose score for R will be higher, and on which parts of an argument *should* the two judges' scores differ at all? Take three or four predictions aloud.

Likely answers and what to do:
- "Verdict 1 is better — fatigue is obviously different from the five variables." Ask: "You've judged a verdict. Where is the argument?" There is none; quality cannot be judged from a verdict.
- "We can't tell." Exactly — today's procedure takes that seriously.
- "Judge 2 will score R higher, because R agrees with Judge 2." The likely prediction, and the problem today solves: the reasons in R are the same lines for both judges, so their scores for those lines should not differ at all.
- Students arguing about real tiredness: redirect to the model: "We are judging arguments about a classroom model, not deciding anything about anyone."

Keep the class's majority prediction on the board; return to it in the Discussion.

## Mini-Lesson (11 minutes)

Script: "Fold the bottom strip of each argument under before you read it. Score parts 1 to 4 first. Only then unfold, score part 5, and ask yourself one question: did seeing the conclusion make me want to change any of the first four scores? If yes, that is the bias we are training out."

Walk through the criteria card row by row, with one example sentence for a 2 and a 0 from Lesson 25's arguments (Dev's E-scales-weights: part 2 scored 2 for "does not alter integration weighting", Core 2.3; Kit's 0–100 non-example: part 4 scored 0).

### Worked example

Argument W (invented), on the proposal ‘remove the rounding in the release rule; on release, Sim(t+1) = F(t) to one decimal’. Conclusion folded.

> 1. On release, Sim(t+1) is set to F(t) itself (e.g. 7.8) instead of the nearest whole number (8); nothing else changes.
> 2. The Core says nothing about rounding: Core 2.5 gives no numbers, and the rounding rule is classroom convention C4.
> 3. It changes only the precision at which a classroom value is carried, which on the course's reading sits at the level of "coding labels" (Core 4.6); it is not a "parameter value", because it changes a rule rather than a number, and no Core 3.4 defining condition is touched.
> 4. Testability is unchanged: the rule is fixed before the run, so a record can contradict the new run exactly as it could the old one.
> *(fold)* 5. So rounding should be removed from the course.

Scores with the conclusion hidden: 1 → 2 (exact change and a number); 2 → 2 (correctly reports silence and names the convention); 3 → 2 (correct level, condition checked); 4 → 2 (says why a record can still contradict). Unfold: 5 → 1. It follows (nothing argued against the change), but it is not bounded: it does not say the choice is a convention and that rounding changes values by at most 0.5 per release. Total 9 of 10.

Then the check: "Did the conclusion change your first four scores?" It should not have.

### Non-example

Invented judge's note on Argument P:

> P gets 0 out of 10, because fatigue should not be added to the model.

The judge scored the verdict, not the argument. P does state its change precisely (criterion 1 earns 2), so 0 is wrong on the criteria even though P is weak overall. A score must point to a line in the argument.

## Workshop (20 minutes)

### Guided practice

Read **Argument P** and **Argument Q** together, conclusions folded. Students fill the score grid; you model the reason column for P, then students do Q in pairs with the sentence starter "Criterion __ gets __ because the argument says ‘…’."

> **Argument P.** (1) Add fatigue inside the bracket as a fourth argument, Fat(t), with its own weight w4. (2) Tired people clearly take in the world differently, so a model of thinking without fatigue is incomplete. (3) Adding detail is always allowed. (4) A fourth weight just adds detail; nothing is lost. *(fold)* (5) So the Core should add fatigue as a fourth argument.

> **Argument Q.** (1) Fatigue does not need adding. (2) Fatigue is a feeling, so it is already E(t), and E(t) is outside integration: "Affective state is deliberately absent from this relation." (Core 2.5) (3) So nothing new is introduced. *(fold)* (5) So fatigue never makes any difference to the loop, and the proposal should be rejected.

Teacher scores and reasons:

| | 1 Change | 2 Position | 3 Permitted | 4 Testability | 5 Conclusion | Total |
|---|---|---|---|---|---|---|
| P | 2 — names a fourth argument and its weight | 0 — no quote; a claim about people, not the Core | 0 — ‘adding detail is always allowed’ ignores Core 4.6 and closure | 0 — claims no cost, but a fourth free weight makes the weights even more underdetermined (Lessons 8, 24) | 0 — tells the Core to change; overclaims | **2** |
| Q | 1 — states what it rejects only vaguely | 1 — exact quote, but the mapping is unsupported: E(t) is "the felt intensity attached to the current cycle" (Core 2.1), and the Core treats "extreme physiological disruption" as a boundary condition (Core 3.4), not as E(t) | 1 — tries absorption (a legitimate move, Lesson 10) with a doubtful mapping | 0 — no testability step | 0 — "never makes any difference" overclaims | **3** |

### Independent application

Students score **Argument R** and **Argument S** alone, conclusions folded, then unfold and score part 5.

> **Argument R.** (1) Add fatigue to the classroom model not as an argument but as a boundary flag: when a case description records severe fatigue, the run is marked ‘outside reach’ and not traced. Nothing inside the bracket or the persistence rule changes. (2) Core 3.4: "Where these conditions fall away, including under chaotic input, absent simulation content, or extreme physiological disruption, the framework's explanatory reach becomes limited." (3) The flag decides which task materials the model is applied to — "task materials" (Core 4.6) — and removes no defining condition of Core 3.4. (4) A flag could become a way to escape awkward records, like Lesson 11's free term. So the flag must be set from the case description *before* the trace is run, never after a mismatch; set that way, every traced record can still contradict the model. *(fold)* (5) Under the classroom conventions, adding a fatigue flag set in advance is a permitted adaptation that keeps the model testable; it shows nothing about how fatigue affects anyone and does not add a variable to TFL.

> **Argument S.** (1) Add Fat(t) as a fourth argument of integration with weight w4. (2) Core 2.1: "The model is fully defined by this declared variable set together with a belief-based prior constraint"; Core 3.4: "It does not extend beyond the declared variables". (3) No Core 4.6 level covers a new variable, so it is not permitted; closure is broken. (4) A fourth free weight means even more weight sets fit any record (Lesson 8), so the weights become harder to pin down. *(fold)* (5) Therefore fatigue has no effect on thinking, and TFL proves it.

Expected scores (teacher):

| | 1 | 2 | 3 | 4 | 5 | Total |
|---|---|---|---|---|---|---|
| R | 2 | 2 | 2 | 2 — names the escape risk and the fix | 2 — follows, names conventions, says what is not shown | **10** |
| S | 2 | 2 | 2 | 2 | 0 — does not follow; a model-structure argument cannot show anything about thinking, and the Core claims no such proof (Core 5.4 limits) | **8** |

Ranking: R, S, Q, P. Accept R 9 if a student gives criterion 3 a 1 with the reason that "task materials" is a stretch for a decision about whether to apply the model — a defensible reading. Accept S criterion 5 at 0 only; it overclaims however it is read.

## Discussion (8 minutes)

1. Return to the opening prediction. "R reaches ‘add a fatigue marker’. With the strip folded, would Judge 1 and Judge 2 have had any reason to score R's first four criteria differently? Did anyone here want to lower R's first four scores after unfolding?"
   *Expected reasoning:* Strong answer: no — criteria 1–4 were scored on lines that did not change; only criterion 5 looks at the conclusion, and R's follows. Common wrong answer: "R cheated by changing the proposal." Respond: part 1 asks for the change *stated precisely*; stating the most defensible version is allowed (Lesson 26) as long as it is stated openly.
2. S reaches the verdict many expected. Why does it lose two marks?
   *Expected reasoning:* Its last sentence claims something about thinking and about what TFL proves; parts 1–4 are about the model's structure and cannot support that. Common wrong answer: "Because rejecting is wrong." Respond: a bounded rejection would have scored 10.
3. Q quotes the Core exactly. Why does it still score low?
   *Expected reasoning:* An exact quote applied to the wrong point earns partial credit only; Q assumes fatigue is affect without support. Common wrong answer: "Quotes are always worth full marks." Respond with the criteria card: "applied to the right point".

## Exit and Close (4 minutes)

**Exit ticket**
1. Score this on criterion 4 only, with a reason: ‘The new tide term is chosen after each record, but that's fine because the Core allows parameter values.’
2. Which is better evidence that an argument is strong: (a) its conclusion matches yours; (b) each quote supports the exact point it is attached to?
3. Why is criterion 5 the only one scored after unfolding?

**Answers**
1. 0 — it claims no cost, but a term chosen after each record lets any record fit, so nothing could contradict the model (Lesson 11).
2. (b).
3. Because it is the only criterion about the conclusion; criteria 1–4 are about the reasons, which do not change when the strip is unfolded.

Close: "Fair judging is now a procedure, not a mood. Next lesson we are on the other end: someone challenges our argument, and we have to answer the actual point."

## Support and extension

**Support.** Give students the criteria card with one example sentence per cell already filled in from Argument W. For students who struggle to resist unfolding, have them score with a partner who holds the folded sheet. Students who find all four arguments at once too much can score P and R only (one weak, one strong).

**Extension.** Write a fifth argument, T, that reaches P's conclusion (‘add fatigue as a fourth argument’) and scores at least 7 of 10 on the criteria. Then say honestly which criterion is hardest to satisfy for that conclusion and why (hint: the Core 4.6 levels and closure).

## Homework notes

[Homework 27](Homework/Lesson_27_Homework.md), invented **Hilltop observatory**; proposal: ‘add "time since the last clear sky" as a fourth argument of integration’.

- **Task 1 (3 points).** Argument X (conclusion hidden) argues that the factor is absorbed into Minfo(t) as remembered context, citing Core 2.1's Minfo(t) definition ("previously stored context that becomes relevant again in the present cycle") and Core 4.6 "feature mappings"; it says testability is unchanged because no new weight is added; its folded conclusion is bounded. Expected scores 2, 2, 2, 2, 2. 1 point for scores within one point of these on at least four criteria; 2 points for a quoted line from X justifying at least four scores (1 point for two or three).
- **Task 2 (2 points).** Argument Y (for adding, cites no Core text, says ‘more variables mean more accuracy’, conclusion ‘add it’) scores about 2/10 (criterion 1 earns 2; others 0). 1 point: X is stronger, with a reason from the criteria. 1 point: unfolding does not change criteria 1–4 for either argument; any change the student made is named and withdrawn. Common error: scoring Y low because its conclusion is ‘add’ rather than because it has no quotes or testability step.
