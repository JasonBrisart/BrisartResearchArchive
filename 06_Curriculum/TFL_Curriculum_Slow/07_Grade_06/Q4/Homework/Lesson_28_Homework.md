# Lesson 28 Homework — Checking The Notation
**Grade 6** · Naming The System · **Quarter 4** · **20 minutes** · **5 points**

Name: ______________________  Date: ______________

Bo is firing pots in the kiln at the Harbourtown pottery. She watches the small test cone through the spyhole: when the cone bends over, the pots are done.

> **Window 1.** The tip of the test cone starts to bend. Bo remembers that last month's firing went too far when the cone bent past halfway. She expects the cone tip to touch the shelf before she counts to sixty. She is moderately worried. She reaches for the damper handle.
> **Window 2.** The cone bends a little further. She still expects the tip to touch the shelf before she counts to sixty. Her worry stays moderate. She grips the damper handle.
> **Window 3.** The cone is bent halfway. She remembers again that last month's firing went too far when the cone bent past halfway. She still expects the tip to touch the shelf before she counts to sixty. Her worry stays moderate. She pulls the damper half out.

A fictional classmate wrote this trace (200 ms windows and low / medium / high E(t), both classroom conventions, not manuscript values):

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) | Belief |
|---|---|---|---|---|---|---|
| 1 | cone tip starting to bend | last month's firing went too far when the cone bent past halfway | the cone tip will touch the shelf before I count to sixty | tip bending, went too far past halfway last month, tip on the shelf before sixty: reach for the damper | medium | kilns run hot |
| 2 | cone bending further | not given | worried | bending further, tip on the shelf before sixty: grip the damper | medium | glazes always run |
| 3 | cone bent halfway | last month's firing went too far when the cone bent past halfway | the cone tip will touch the shelf before I count to sixty | halfway bend + last month's firing + shelf before sixty + worry | medium | I'm a careful potter |

## Task 1 — The faults (3 points)

There are three notation faults. For each, write where it is, which Core definition it breaks (with the section), and the repair, using only the narration.

| Fault | Where | Definition broken (section) | Repair |
|---|---|---|---|
| | | | |
| | | | |
| | | | |

## Task 2 — Leave it alone (1 point)

One cell looks empty or wrong but is correct. Name it and say why it is correct.

## Task 3 — Which fault matters for persistence? (1 point)

In one sentence: which fault would mislead someone looking for a persistence run, and why?
