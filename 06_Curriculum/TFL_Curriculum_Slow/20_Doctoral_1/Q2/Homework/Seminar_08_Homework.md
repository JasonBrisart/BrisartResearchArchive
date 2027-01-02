# Seminar 8 Homework — The Fernacre Alarm Specification
**Doctoral Year 1** · Specification Audit · **Quarter 2** · **about 2 hours** · **10 points**

Name: ______  Date: ______

Work alone. This specification is invented for this course and is **not** TFL: it is a transfer case for the dependency rule (Card 8).

## The Fernacre alarm specification

An alarm watches a reading r(t) between 0 and 1, taken at checks t = 1, 2, 3, ...

- An alarm that is off **switches on** at a check when r(t) ≥ 0.7.
- At every check the control room sets an **urgency** value u(t) ≥ 0.
- An alarm that is on **stays on** into the next check 'depending on urgency'.
- A **reset** switches the alarm off 'when readings contradict the alarm'. A reset overrides urgency.

The specification leaves three points open. For each, a background setting and an alternative:

| Point | Background setting | Alternative setting |
|---|---|---|
| U: staying on | current urgency: stays on iff u(t) ≥ 3 | accumulated urgency: stays on iff the sum of u over the alarm's current run ≥ 6 |
| R: reset | one contradicting reading (r(t) < 0.3) switches it off | only two contradicting readings in a row switch it off |
| W: switching on again | an alarm that has been on before needs r(t) ≥ 0.7 again | an alarm that has been on before needs only r(t) ≥ 0.6 |

Consequence list:

- **A1** 'Higher urgency keeps the alarm on longer.'
- **A2** 'A single contradicting reading shortens the alarm.'
- **A3** 'An alarm that has been on before switches on again more readily.'
- **A4** 'An alarm never stays on through a reading below 0.3.'

An invented reviewer's draft marks these five cells: **U × A1**, **R × A2**, **W × A2**, **R × A4**, **W × A3**.

## Task 1 (5 points)

Verify each of the five supplied cells (1 point each). For each, give a short case (the readings and urgency values, with the one point changed), the status of the consequence under the background and under the alternative, and your verdict: mark or no mark. Two of the supplied marks are wrong.

## Task 2 (3 points)

Complete the matrix for all twelve cells (three points × four consequences). Give each point's dependency count, the ranking, and the statement of what the ranking is relative to. Name any idle point.

## Task 3 (2 points)

Give one change, either to the background or to the consequence list, that changes a count. Show the change: which cell gains or loses its mark, and why.

---

**Optional, not scored.** Which of your Q2 project points would you expect to carry the most marks against the Consequence List, and on which items?

**Printed for reference.**

- **Card 8 · Dependency rule.** Fix a background rendering and a consequence list. Mark point P and consequence C when changing only P's setting (to another admissible setting) changes C's status (holds, fails, vacuous). P's dependency count is its number of marks. Rank points by count. Equal counts share a rank, and any further ordering is a labelled judgement. A count of zero makes the point idle for that list and background. State the background and the list with every ranking. Classroom convention: the manuscripts give no such rule.
- **Statuses and the directional check.** In a specification, a consequence holds, fails, or is vacuous (its condition cannot occur). A directional consequence holds when the stated quantity moves in the stated direction for some change of the stated condition and never in the opposite direction; otherwise it fails. Check case by case. Classroom convention: the manuscripts give no such rule.
