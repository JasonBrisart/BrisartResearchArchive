# Lesson 16 Printout — What a Trace Can Show
**Grade 9** · The Formal System · **Quarter 2** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

An invented Harbour Town newsletter prints: *Classroom model proves sea-wall watchers grow surer every minute!*

List every word or phrase in the headline that the trace cannot support, and say why.

_______________________________________________________________

_______________________________________________________________

## Key idea

**Bounded conclusion:** A conclusion that says what the evidence shows, under which conventions, and what it does not show.

Four checks for any statement about a trace:

1. Does it name the model and its conventions?
2. Does it report what the run shows accurately, with the right cause inside the model? (`E(t)` never enters F.)
3. Does it say what the run does not show?
4. Does it avoid claims about a person and claims that TFL has these numbers?

A trace cannot show: anything about a real person; that TFL has these numbers (the Core gives none; Core 2.5 says its compact form "is offered only as a notational summary"); that TFL is right; what `E(t)` did to F.

Core 4.6: "Any public rendering of the loop should therefore be read only as one illustrative expression of the framework rather than as the framework itself."

Mabli (invented) waits on the Harbour Town sea wall for the high-tide siren (0 = "the siren is certainly not sounding now", 10 = "the siren is certainly sounding now"). Completed trace (weights 0.4, 0.2, 0.4; threshold 5; `Sim(1)` = 8; classroom conventions):

| Cycle | Input | Minfo | Sim | 0.4·Input | 0.2·Minfo | 0.4·Sim | F(t) | E(t) | Sim(t+1) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 4 | 8 | 0.8 | 0.8 | 3.2 | 4.8 | 7 | 8 |
| 2 | 3 | 5 | 8 | 1.2 | 1.0 | 3.2 | 5.4 | 2 | 5 |
| 3 | 7 | 5 | 5 | 2.8 | 1.0 | 2.0 | 5.8 | 6 | 5 |
| 4 | 8 | 6 | 5 | 3.2 | 1.2 | 2.0 | 6.4 | 7 | 5 |
| 5 | 9 | 6 | 5 | 3.6 | 1.2 | 2.0 | 6.8 | 6 | — |

## Worked example

Statement S2: *Mabli's mind settled at 6.8.*

| Check | Result |
|---|---|
| 1. Model and conventions named? | No. |
| 2. Accurate about the run? | No. F was still rising at cycle 5. |
| 3. Says what it does not show? | No. |
| 4. Avoids claims about a person / TFL numbers? | No. Treats a coded record as a person's mind. |

Rewrite: *In this run of the classroom model (weights 0.4, 0.2, 0.4; threshold 5; release with rounding; all classroom conventions) on an invented coded record, F was 6.8 at cycle 5 and still rising. The run shows what these conventions do with these codes; it does not show what any person expects, and the value 6.8 depends on the chosen conventions.*

Not a bounded conclusion: *Because the record is invented and the weights are conventions, nothing can be concluded from this trace.* (Too weak: it drops what the run does show.)

## Practice

- **S1.** *The model proves the grey evening made Mabli lose hope at cycle 2.*
- **S2.** *Mabli's mind settled at 6.8.*
- **S3.** *TFL predicts that people waiting for a siren drop their first expectation after two cycles.*
- **S4.** *Under weights (0.4, 0.2, 0.4), threshold 5 and the release rule, the classroom model's F rises from 5.4 to 6.8 once E(t) climbs back above 5.*
- **S5.** *In this run of the classroom model (weights 0.4, 0.2, 0.4; threshold 5; release with rounding; all classroom conventions) on an invented record, F rose from 4.8 to 6.8, mainly because the Input contribution rose from 0.8 to 3.6; the release after cycle 2 replaced Sim 8 with 5 and lowered each later F by 1.2. The run does not show what any person expects or that TFL has these values.*

| Statement | Check 1 | Check 2 | Check 3 | Check 4 | Rank (1 = most defensible) |
|---|---|---|---|---|---|
| S1 | | | | | |
| S2 | | | | | |
| S3 | | | | | |
| S4 | | | | | |
| S5 | | | | | |

Rewrite S4 as a bounded conclusion:

_______________________________________________________________

_______________________________________________________________

## On your own

Osian (invented) waits at the Harbour Town ice plant for the ice lorry to pull in (0 = "the lorry is certainly not pulling in now", 10 = "the lorry is certainly pulling in now"). Weights 0.5, 0.3, 0.2; threshold 5; `Sim(1)` = 5; classroom conventions:

| Cycle | Input | Minfo | Sim | Contributions | F(t) | E(t) | Sim(t+1) |
|---|---|---|---|---|---|---|---|
| 1 | 5 | 5 | 5 | 2.5 + 1.5 + 1.0 | 5.0 | 7 | 5 |
| 2 | 6 | 7 | 5 | 3.0 + 2.1 + 1.0 | 6.1 | 8 | 5 |
| 3 | 6 | 7 | 5 | 3.0 + 2.1 + 1.0 | 6.1 | 5 | 5 |
| 4 | 6 | 7 | 5 | 3.0 + 2.1 + 1.0 | 6.1 | 3 | — |

(a) An invented commentator writes: *Osian's hopes froze in cycles 2–4 because his feelings sank from 8 to 3.* Which checks does it fail, and why?

_______________________________________________________________

_______________________________________________________________

(b) Write a bounded conclusion about this run. Frame: "In this run (conventions: ___), on an invented record, ___ happened, mainly because ___. This does not show ___."

_______________________________________________________________

_______________________________________________________________

## Exit ticket

1. Define *bounded conclusion*.

   _______________________________________________________________

2. Which check does this fail? *The trace shows that a rising E(t) raises F(t).*

   _______________________________________________________________

3. Name two things a correct trace of the classroom model can never show.

   _______________________________________________________________
