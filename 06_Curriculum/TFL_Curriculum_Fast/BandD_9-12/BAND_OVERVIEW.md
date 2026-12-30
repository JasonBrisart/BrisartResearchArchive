# Band D Overview — Grades 9-12

**Unit title:** TFL as a Formal System

**Sessions:** 12
**Session length:** 50 minutes
**Suggested pacing:** Four weeks of daily 50-minute periods

---

## What Students Learn

Band D treats TFL as a formally specified, testable system. Students work directly with the integration function and persistence condition, reason about parameter changes, design a study, and state a falsification condition.

The band's defining outcome: **students must be able to argue against the framework as competently as they argue for it.**

## The Formal Content

```
F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)

Sim(t+1) = Sim(t),  if  E(t) > θ_persistence
```

Students must be able to explain why `E(t)` appears in the second relation and not the first.

## Session Arc

| Day | Title | Core move |
|---|---|---|
| 1 | The Declared Variable Set | Closure — nothing beyond five variables |
| 2 | The Integration Function | Reading and using the relation |
| 3 | Weights and Behavior | Reasoning about parameter change |
| 4 | The Persistence Gate | Why `E(t)` is structurally separate |
| 5 | Loop Tracing | Hand-tracing multiple cycles |
| 6 | Guarantees | What the architecture commits to |
| 7 | Operationalization | Linking parameters to observables |
| 8 | Alternative Explanations | Uncertainty, arousal, habit |
| 9 | Adjudication | Designing to distinguish |
| 10 | Falsification | Stating what would count against |
| 11 | Scope and Invalid Application | Rejection as a skill |
| 12 | Final Assessment | Study design and defense |

## Prerequisites

Band C is strongly recommended. Students entering cold should complete Micro-Lessons C1-C4 first.

## Assessment Summary

| Instrument | Points | Time | When | Weight |
|---|---|---|---|---|
| Homework sets (5) | 20 each | 30 min each | After Days 2, 4, 6, 8, 10 | 20% (4% each) |
| Quizzes (3) | 20 each | 15 min each | Check periods after Days 3, 8, 11 | 15% (5% each) |
| Midterm | 60 | 40 min | Check period after Day 6 | 25% |
| Final examination | 80 | 40 min | Inside Day 12 | 40% |

**Gate requirement:** The final requires a stated falsification condition and a correctly identified invalid application. Both are required to pass the final regardless of other scores.

## Standing Rules

1. Prediction accuracy is never graded.
2. A study built on an unmeasurable `Sim(t)` is not a valid TFL study.
3. Over-application is a scored error.
4. Keep affect low-stakes. TFL is not a clinical model and no assessment may frame it as one.

## Materials

- Notebooks or lab books
- Index cards
- Timer
- Whiteboard access for trace work

## School calendar

Every slot is one 50-minute class period. Lessons and check periods are the same length, so the unit drops straight into a timetable. This calendar is shared with SST Fast.

**Default:** 5 periods per week (daily). **Total:** 16 periods across 4 weeks (20 periods, 4 spare for assemblies, absences and catch-up).

| Period | Week | Content |
|---:|---:|---|
| 1 | 1 | Day 1 |
| 2 | 1 | Day 2 |
| 3 | 1 | Day 3 |
| 4 | 1 | Check: Quiz 1 |
| 5 | 1 | Day 4 |
| 6 | 2 | Day 5 |
| 7 | 2 | Day 6 |
| 8 | 2 | Check: Midterm |
| 9 | 2 | Day 7 |
| 10 | 2 | Day 8 |
| 11 | 3 | Check: Quiz 2 |
| 12 | 3 | Day 9 |
| 13 | 3 | Day 10 |
| 14 | 3 | Day 11 |
| 15 | 3 | Check: Quiz 3 |
| 16 | 4 | Day 12 (final) |

**Check periods** (50 min): quiz periods: 5 setup, 15 quiz, 2 micro-lessons x 10, 5 feedback, 5 close. Midterm period: 5 setup, 40 exam, 5 close. The final runs inside Day 12. Micro-lessons in a check period are chosen from the band's `micro_lessons/` folder to reteach whatever the quiz shows is weakest.

**Block schedule (90-minute blocks):** join any two consecutive periods into one block by dropping the first period's closing 5 minutes and the second period's opening 5 minutes (100 - 10 = 90). If the second period is a quiz or exam, keep its setup and take the 5 minutes from the first period's Compare stage instead.
