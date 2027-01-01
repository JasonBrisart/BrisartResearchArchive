# Lesson 16 — What a Trace Can Show
**Grade 9** · The Formal System · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | What can we honestly conclude from a trace? |
| **By the end** | Students rank five statements about a completed trace using four checks (names the model and its conventions; reports what the run shows, with the right cause inside the model; says what it does not show; makes no claim about a person or about TFL's numbers), rewrite an overclaim into a bounded conclusion, and reject a statement that is too weak to be a conclusion. |
| **Source** | Core 2.5 Core Integration and Persistence Structure; Core 4.6 Scope of Empirical Specification; Core 5.4 Scope and Interpretive Limits |
| **Before** | [Lesson 15 — Repair and Re-run](Lesson_15_Repair_And_Rerun.md) |
| **After** | [Lesson 17 — Five Dimensions, One Model](../Q3/Lesson_17_Five_Dimensions_One_Model.md) |
| **Student material** | [Printout](Printouts/Lesson_16_Printout.md) · [Homework](Homework/Lesson_16_Homework.md) |
| **Materials** | Printout (Mabli's completed five-cycle trace with contributions, the five statements, the four-check table, Osian's four-cycle trace, conclusion frame); the five statements on separate strips per group for ranking |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Students can now build, audit and repair a trace. The last skill of the quarter is saying what a trace means. The pull is strong in two directions. One is to say too much: "the model shows that Mabli grew surer the siren was coming", as if an invented record run through classroom conventions told us about a person, or about TFL. The other is to say too little: "you can't conclude anything from a made-up example". Neither is right.

**Bounded conclusion:** A conclusion that says what the evidence shows, under which conventions, and what it does not show.

What a trace *does* show: what the classroom model, with these conventions, does to these codes. That is real and checkable; Lessons 14 and 15 showed it can be wrong and can be corrected. It can also show *why* inside the model: which contribution moved F, and where a release changed the next simulation — including a release whose effect only shows in later cycles.

What a trace *does not* show:

- anything about a real person (the record is invented, and the codes are assigned by us);
- that TFL has these numbers (the Core gives no weights and no threshold value; its compact form "is offered only as a notational summary", Core 2.5; this is source tension 2);
- that TFL is right (the trace computes what the model says; it is not a record that could support or contradict TFL);
- anything about what `E(t)` "did" to F (by rule T1 it never enters F).

The Core itself frames renderings this way: "Any public rendering of the loop should therefore be read only as one illustrative expression of the framework rather than as the framework itself." (Core 4.6). And the Core limits what TFL attributes: it "does not attribute agency, volition, goals, or selfhood to internal processes" (Core 5.4).

Today's trace is new. Invented **Mabli** waits on the Harbour Town sea wall for the high-tide siren (0 = "the siren is certainly not sounding now", 10 = "the siren is certainly sounding now"). The case says she starts out sure the siren is due, coded `Sim(1)` = 8. Weights (0.4, 0.2, 0.4), threshold 5 (all classroom conventions):

| Cycle | Input | Minfo | Sim | 0.4·Input | 0.2·Minfo | 0.4·Sim | F(t) | E(t) | Sim(t+1) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 4 | 8 | 0.8 | 0.8 | 3.2 | 4.8 | 7 | 8 |
| 2 | 3 | 5 | 8 | 1.2 | 1.0 | 3.2 | 5.4 | 2 | 5 |
| 3 | 7 | 5 | 5 | 2.8 | 1.0 | 2.0 | 5.8 | 6 | 5 |
| 4 | 8 | 6 | 5 | 3.2 | 1.2 | 2.0 | 6.4 | 7 | 5 |
| 5 | 9 | 6 | 5 | 3.6 | 1.2 | 2.0 | 6.8 | 6 | — |

From cycle 1 to cycle 5, F rose by 2.0. The Input contribution rose by 2.8 (0.8 to 3.6), the Minfo contribution by 0.4 (0.8 to 1.2), and the Sim contribution *fell* by 1.2 (3.2 to 2.0), because the release after cycle 2 replaced 8 with 5. Check: 2.8 + 0.4 − 1.2 = 2.0. The release happened in cycle 2, but its effect only shows from cycle 3 on: had the simulation persisted, cycles 3–5 would have given 7.0, 7.6 and 8.0.

**The misunderstanding this lesson prevents:** "A trace's numbers tell us what a person thinks or will do."

## Opening Problem (7 minutes)

On the board (also on the printout):

> An invented Harbour Town newsletter prints: *Classroom model proves sea-wall watchers grow surer every minute!*
> List every word or phrase in the headline that the trace cannot support.

Students list alone (3 minutes), then compare.

- *"proves"*: a run of a model computes; it does not prove anything about the world.
- *"sea-wall watchers"*: the record is one invented character with assigned codes.
- *"grow surer"*: F rose to 6.8 on a scale whose meaning we chose; F is a model output, not a person's state.
- *"every minute"*: the cycle count comes from the invented record; the Core gives no cycle length.

Some students will say ‘the whole thing is wrong’. Push back: is *anything* in it supportable? (That F rose over five cycles in this run.)

Close: "Today we learn to write the sentence the newsletter should have printed."

## Mini-Lesson (11 minutes)

Script:

> A bounded conclusion has three parts. What the evidence shows. Under which conventions. What it does not show. Write those three on your page.

> Four checks for any statement about a trace:
> 1. Does it name the model and its conventions?
> 2. Does it report what the run shows accurately, with the right cause inside the model?
> 3. Does it say what the run does not show?
> 4. Does it avoid claims about a person and claims that TFL has these numbers?

> Check 2 is the one people miss. Look at cycle 3. `E(3)` climbed from 2 to 6 and F rose from 5.4 to 5.8. It is tempting to say E's rise raised F. It did not: E is never in the F line. The Input contribution rose by 1.6 (1.2 to 2.8), and the Sim contribution fell by 1.2 because of the release after cycle 2 — the release is where E acted, and it pulled F *down*.

> And a bounded conclusion is not an empty one. 'Nothing can be concluded' fails check 2: the run does show something.

### Worked example

Statement S2: *Mabli's mind settled at 6.8.*

| Check | Result |
|---|---|
| 1. Model and conventions named? | No. |
| 2. Accurate about the run? | No. F was still rising at cycle 5 (6.4 to 6.8); nothing "settled". |
| 3. Says what it does not show? | No. |
| 4. Avoids claims about a person / TFL numbers? | No. "Mabli's mind" treats an invented, coded record as a person's mind. |

Rewrite: *In this run of the classroom model (weights 0.4, 0.2, 0.4; threshold 5; release with rounding; all classroom conventions) on an invented coded record, F was 6.8 at cycle 5 and still rising. The run shows what these conventions do with these codes; it does not show what any person expects, and the value 6.8 depends on the chosen conventions.*

### Non-example

*Because the record is invented and the weights are conventions, nothing can be concluded from this trace.*

This sounds careful, but it is not a bounded conclusion: it says nothing about what the evidence shows. The run does show something definite: under these conventions, F rose from 4.8 to 6.8, mostly through the Input contribution, while the release after cycle 2 held later values down. A bounded conclusion keeps that and states its limits.

## Workshop (20 minutes)

### Guided practice

Groups receive the five statements on strips and rank them from most to least defensible, then fill the four-check table for each (printout).

- **S1.** *The model proves the grey evening made Mabli lose hope at cycle 2.*
- **S2.** *Mabli's mind settled at 6.8.* (worked above)
- **S3.** *TFL predicts that people waiting for a siren drop their first expectation after two cycles.*
- **S4.** *Under weights (0.4, 0.2, 0.4), threshold 5 and the release rule, the classroom model's F rises from 5.4 to 6.8 once E(t) climbs back above 5.*
- **S5.** *In this run of the classroom model (weights 0.4, 0.2, 0.4; threshold 5; release with rounding; all classroom conventions) on an invented record, F rose from 4.8 to 6.8, mainly because the Input contribution rose from 0.8 to 3.6; the release after cycle 2 replaced Sim 8 with 5 and lowered each later F by 1.2. The run does not show what any person expects or that TFL has these values.*

Expected ranking and reasons:

| Rank | Statement | Why |
|---|---|---|
| 1 | S5 | Passes all four checks; cause correctly attributed (Input contribution; the release lowers each later F by 0.4·(8 − 5) = 1.2). |
| 2 | S4 | Names conventions and gets the numbers right, but "once E(t) climbs back above 5" implies E's rise caused the rise. It fails check 2 (the rise came from Input, and the one thing E did — the release — pulled F down) and check 3 (no limits stated). |
| 3 | S3 | Attributes classroom numbers to TFL (tension 2: the Core gives no threshold value or cycle count) and generalises from one invented record to "people waiting for a siren". |
| 4–5 | S1, S2 | Both make claims about a person. S1 adds an emotion the model does not compute and the word "proves"; S2 misreads the run ("settled"). Accept either order with reasons. |

Then each group rewrites S4 into a bounded conclusion. Expected: *Under weights (0.4, 0.2, 0.4), threshold 5 and the release rule (classroom conventions), the classroom model's F rose from 5.4 in cycle 2 to 6.8 in cycle 5, through the Input contribution (1.2 to 3.6). E(t) climbing back above 5 only meant the new simulation persisted; it never entered F, and the release after cycle 2 had lowered each later F by 1.2. This is one run on invented codes and shows nothing about any person.*

### Independent application

A second new trace. Invented **Osian** waits at the Harbour Town ice plant for the ice lorry to pull in (0 = "the lorry is certainly not pulling in now", 10 = "the lorry is certainly pulling in now"). Weights (0.5, 0.3, 0.2), threshold 5, `Sim(1)` = 5 (classroom conventions):

| Cycle | Input | Minfo | Sim | Contributions | F(t) | E(t) | Sim(t+1) |
|---|---|---|---|---|---|---|---|
| 1 | 5 | 5 | 5 | 2.5 + 1.5 + 1.0 | 5.0 | 7 | 5 |
| 2 | 6 | 7 | 5 | 3.0 + 2.1 + 1.0 | 6.1 | 8 | 5 |
| 3 | 6 | 7 | 5 | 3.0 + 2.1 + 1.0 | 6.1 | 5 | 5 |
| 4 | 6 | 7 | 5 | 3.0 + 2.1 + 1.0 | 6.1 | 3 | — |

Tasks: (a) An invented commentator writes: *Osian's hopes froze in cycles 2–4 because his feelings sank from 8 to 3.* Apply the four checks. (b) Write a bounded conclusion about this run.

Expected answers: (a) Fails check 4 (a person's hopes and feelings); fails check 2: F was the same in cycles 2–4 because the three integration inputs were identical (6, 7, 5), not because of `E(t)`, which fell from 8 to 3 while F did not move; `E(4)` = 3 only means the simulation would be released after cycle 4 (`Sim(5)` = 6), which this record does not reach. Fails checks 1 and 3. (b) Example: *In this run (weights 0.5, 0.3, 0.2; threshold 5; release with rounding; classroom conventions) on an invented record, F rose from 5.0 to 6.1 and then stayed at 6.1 for cycles 2–4, because the three integration inputs did not change; E(t) fell from 8 to 3 in those cycles but never enters F. The run shows how these conventions treat these codes; it says nothing about any person and gives no TFL values.*

## Discussion (8 minutes)

1. *S4 had the right numbers. Why did it rank below S5?*
   *Expected reasoning:* Because a conclusion's cause matters, not just its numbers. "Once E(t) climbs back above 5" suggests affect raised F, which breaks the Core's exclusion of affect from integration (Core 2.5). The rise came through Input; the one thing E did in this run was trigger the release after cycle 2, which pulled later F values down. Common wrong answer: "It is fine; E did rise and F did rise." Respond: in which line of the rules card can E change F? And which way did the release push F?

2. *Is "nothing can be concluded" ever the right answer about a trace?*
   *Expected reasoning:* Only about questions the trace cannot reach (people, TFL's numbers, whether TFL is right). About the run itself, something can always be concluded if the trace is correct. Common wrong answer: "Yes, because the record is invented." Respond: an invented record still has a correct run; what did F do in it? Defaulting to "nothing" confuses a bounded conclusion with an empty one.

3. *Core 4.6 says a rendering should be read "only as one illustrative expression of the framework rather than as the framework itself". How does that apply to our classroom model?*
   *Expected reasoning:* Our model is a classroom rendering with conventions the Core does not give. Its outputs illustrate how a loop with these rules behaves; they are not TFL's outputs. Common wrong answer: ‘Our model is TFL with numbers filled in.’ Respond: which of our numbers is in the Core? None; so ‘TFL predicts … after two cycles’ (S3) misreads what the run is.

## Exit and Close (4 minutes)

**Exit ticket**

1. Define *bounded conclusion*.
2. Which check does this fail? *The trace shows that a rising E(t) raises F(t).*
3. Name two things a correct trace of the classroom model can never show.

**Answers**

1. A conclusion that says what the evidence shows, under which conventions, and what it does not show.
2. Check 2 (wrong cause inside the model): E never enters F (rule T1; Core 2.5). Also fails 1 and 3.
3. Any two: what a real person thinks, feels or will do; that TFL has these values; that TFL is right; what E(t) does to F.

Close: "This quarter: closure, its cost and its limits; then the trace, its errors and what it can show. The Q2 test follows in its own period, and the project is due. Next quarter we ask which of the Core's controllable dimensions our model actually has."

The Q2 test ([Q2 Test](Test/Q2_Test.md)) follows this lesson in its own period. The Q2 project ([Q2 Project](Project/Q2_Project.md)) is due before the test.

## Support and extension

**Support.** Give students the three-part frame on a card: "In this run (conventions: ___), on an invented record, ___ happened, mainly because ___. This does not show ___." Students fill it for S5 first (copying is fine), then for the independent trace.

**Extension.** Take Mabli's trace and change only the threshold to 2 (classroom convention). `E(2)` = 2 is now at the threshold, so the simulation is never released, and the run gives F 4.8, 5.4, 7.0, 7.6, 8.0. Write one bounded conclusion that covers both runs and says what changing the threshold did and did not change.

## Homework notes

The homework ([Homework](Homework/Lesson_16_Homework.md)) uses a new invented case: Yara at the Harbour Town cable-car station, expecting the car to arrive. Weights (0.3, 0.5, 0.2), threshold 5, `Sim(1)` = 7. Rows (Input, Minfo, E): (3, 8, 8), (2, 8, 6), (2, 6, 3), (1, 6, 2). F: 6.3 (persist → 7), 6.0 (persist → 7), 5.0 (release → 5), 4.3.

- **Task 1 (2 points: 1 point for (a) and (b) both classified with a reason, 1 point for (c)).** (a) *Yara gave up expecting the cable car* → overclaim (a person; "gave up" is not in the model). (b) *Nothing follows from a made-up trace* → too weak (the run shows F fell from 6.3 to 4.3). (c) The statement naming the conventions, the fall from 6.3 to 4.3 and its limits → bounded.
- **Task 2 (2 points).** Contributions change from cycle 1 to cycle 4: Input 0.9 → 0.3 (−0.6), Minfo 4.0 → 3.0 (−1.0), Sim 1.4 → 1.0 (−0.4, from the release after cycle 3); total −2.0. The Minfo contribution fell most (1 point for the three changes, 1 point for naming Minfo).
- **Task 3 (1 point).** A bounded conclusion with all three parts (what the run shows, the conventions, what it does not show). Example: *In this run (weights 0.3, 0.5, 0.2; threshold 5; release with rounding; classroom conventions) on an invented record, F fell from 6.3 to 4.3, mainly through the Minfo contribution; this shows how these conventions treat these codes, not what any person expects.*
