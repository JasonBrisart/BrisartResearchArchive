# Lesson 27 Homework — Same Content, Different Persistence
**Grade 6** · Naming The System · **Quarter 4** · **20 minutes** · **5 points**

Name: ______________________  Date: ______________

Ravi fishes from the end of Harbourtown pier on two calm evenings. Belief prior (both evenings): a float that dips twice always means a fish is taking the bait. Windows are 200 ms (classroom convention, not a manuscript value); E(t) uses low / medium / high (classroom convention, not a manuscript value).

On both evenings, Input(t) and Minfo(t) are exactly the same in every window:

| Window | Input(t) (both evenings) | Minfo(t) (both evenings) |
|---|---|---|
| 1 | float sitting still on flat water | not given |
| 2 | float dips once, then a second time | an hour earlier the float dipped twice just before a mackerel took the bait |
| 3 | float bobs back up, half out of the water | not given |
| 4 | float tilts a little to one side | not given |
| 5 | float still; a small ripple beside it | not given |
| 6 | float bobs once, gently | not given |
| 7 | float still | not given |
| 8 | float rocks in a passing boat's wash | not given |

Sim(t) and E(t):

| Window | Monday Sim(t) | Monday E(t) (persistence only) | Thursday Sim(t) | Thursday E(t) (persistence only) |
|---|---|---|---|---|
| 1 | not given | low | not given | high |
| 2 | a fish will pull the float under | low | a fish will pull the float under | high |
| 3 | a fish will pull the float under | low | a fish will pull the float under | high |
| 4 | a fish will pull the float under | low | a fish will pull the float under | high |
| 5 | no simulation active | low | a fish will pull the float under | high |
| 6 | no simulation active | low | a fish will pull the float under | high |
| 7 | no simulation active | low | a fish will pull the float under | high |
| 8 | no simulation active | low | a fish will pull the float under | high |

## Task 1 — The runs (2 points)

Give the persistence run of "a fish will pull the float under" on each evening, in windows and in seconds under the 200 ms convention.

## Task 2 — Is it a fair pair? (1 point)

Say whether these two evenings make a fair pair for seeing what E(t) does, and why.

## Task 3 — Correct Jem (2 points)

Jem, fishing beside Ravi, says: "On Thursday his high E(t) made him expect a fish." Correct Jem in two sentences: say what E(t) did not do and what it did, with a Core section.
