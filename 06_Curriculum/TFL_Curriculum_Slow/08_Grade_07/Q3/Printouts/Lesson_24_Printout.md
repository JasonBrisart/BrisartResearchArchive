# Lesson 24 Printout — Auditing A Study Report
**Grade 7** · Persistence Is Not Accuracy · **Quarter 3** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

Jonah (a fictional Grade 7 student) wrote this report on an invented deck.

> *Claim: Long-running cards in the Tram Depot Deck are accurate more often than short-lived ones.*
> *Table (made Friday 15:20): Long-running: 4 of 6 accurate = 67%. Short-lived: 2 of 12 accurate = 17%.*
> *Counter-result (written Friday 15:40): if long-running cards are accurate less often than short-lived ones, my claim is wrong.*
> *Conclusion: The Tram Depot Deck shows that persistence makes simulations accurate.*

Without looking at the cards, which sentence would you check first, and why?

____________________________________________________________

**The Tram Depot Deck** (12 invented cards, all Arlo's, from one week at the Line 2 depot; runs counted with θ = 5)

| Card | Sim(t) | Written at | Outcome known at | Run | Accuracy |
|---|---|---|---|---|---|
| T1 | the 6:40 will leave the depot with all doors working | 06:10 | 06:40 | 5 | accurate |
| T2 | the relief driver will arrive before 07:00 | 06:20 | 06:58 | 2 | accurate |
| T3 | the rails at Mill Junction will be clear of leaves | 07:05 | 07:30 | 4 | inaccurate |
| T4 | the depot ticket machine will be refilled at 09:00 | 09:20 | 09:00 | 6 | accurate |
| T5 | the sander on tram 7 will work on the hill | 09:40 | 10:05 | 1 | inaccurate |
| T6 | the inspector will board at Beacon Stop | 10:10 | 10:25 | 3 | accurate |
| T7 | the points heater will be switched on at 11:00 | 10:30 | 11:00 | 4 | accurate |
| T8 | tram 4 will come back from the workshop before noon | 10:45 | 11:50 | 2 | inaccurate |
| T9 | the depot clock will be reset to the right time | 12:30 | 12:15 | 5 | accurate |
| T10 | the 13:10 will leave with fewer than 20 passengers | 12:50 | 13:10 | 3 | inaccurate |
| T11 | the lunchtime relief will swap drivers at Beacon Stop at 13:30 | 13:00 | 13:30 | 6 | inaccurate |
| T12 | it will start raining before the 15:00 run | 14:10 | 15:00 | 2 | inaccurate |

## Key idea

An audit gives, for each fault: **what is wrong · the rule it breaks · the fix**. After each fix, check the numbers again.

Rules (classroom conventions, not manuscript values):
- The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ.
- An entry is prospective only if its written-at time is earlier than its outcome-known time; an entry written at the same time or later is back-filled. Back-filled entries are listed separately and left out of every table and rate; they are never deleted.
- Long-running: a run of 4 windows or more. Short-lived: a run of 3 windows or fewer. Only prospective, judged episodes (accurate or inaccurate) enter the four-box table.
- Row rate = accurate in the row ÷ episodes in the row; give the fraction and the percent rounded to the nearest whole percent.
- A counter-result is a result, stated before the records are examined, that would count against a claim.
- A table of counts can support a pattern claim; it cannot support a claim that something *makes* something happen.

## Worked example

**Fully worked — F1, back-filled cards.**
- Compare *written at* with *outcome known at* for every card.
- T4: written 09:20, outcome known 09:00 → back-filled. T9: written 12:30, outcome known 12:15 → back-filled. All others prospective.
- T4 and T9 are both long-running and accurate, and Jonah counted them.
- Fix: list T4 and T9 separately (never deleted). Long row = T1, T3, T7, T11 → 2 of 4 = 50%.

**Partly completed — F2, the short row.**

*Jonah divided by ______, which is ______. The rule says divide by ______. The short row is cards ______________, so the rate is ______ of ______ = ______.*

## Practice

Fault log

| # | What is wrong | Rule broken | Fix |
|---|---|---|---|
| F1 | T4 and T9 (back-filled) are in the long row | prospective rule | list separately; long 2/4 = 50% |
| F2 | | | |
| F3 | | | |
| F4 | | | |

## On your own

1. Corrected four-box table:

| | Accurate | Inaccurate | Row total | Row rate |
|---|---|---|---|---|
| Long-running | | | | |
| Short-lived | | | | |

Set aside (back-filled): ______________

2. Rewrite Jonah's conclusion as a bounded conclusion. Include both corrected rates, the set-aside cards, what the counter-result's timing means, and what the table does not show.

   ____________________________________________________________

   ____________________________________________________________

   ____________________________________________________________

## Exit ticket

A report line about an invented deck: *"Out of 7 short-lived cards, 3 were accurate and 4 inaccurate, so the short row rate is 3 ÷ 4 = 75%."*

1. The fault: ______________________
2. The correct rate: ______________________
