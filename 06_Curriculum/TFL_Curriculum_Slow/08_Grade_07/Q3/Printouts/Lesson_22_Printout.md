# Lesson 22 Printout — Designing A Fair Record
**Grade 7** · Persistence Is Not Accuracy · **Quarter 3** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

Clara (a fictional Grade 7 student) drafts a sheet for recording invented simulation episodes at Fernmouth Junior Chess Club. It is a paper design only; nobody collects any data.

| Name | What they felt | Did it come true? |
|---|---|---|
| Felix | really strongly that he'd win | yes |

Using only this row, can you tell:
1. what exactly Felix expected? ______________________
2. whether it was written before the game ended? ______________________
3. how long the simulation persisted? ______________________

## Key idea

A **record design** is the list of columns a record must have and the rule for filling in each one. Every column earns its place by preventing a mistake.

Rules you will need (classroom conventions, not manuscript values):
- E(t) is coded from 0 (no intensity described) to 10 (the highest intensity in the case).
- The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ.
- A simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it. The persistence run is the number of windows in which it is active.
- Identifiability rule: a Sim(t) entry passes only if a second reader, given the record and what happened next, could decide whether it came true.
- Accurate: the outcome record shows that everything the Sim(t) said would happen did happen. Inaccurate: the outcome record shows that at least one part did not happen. Cannot be judged: the entry fails the identifiability rule, or there is no outcome record.
- An entry is prospective only if its written-at time is earlier than its outcome-known time; an entry written at the same time or later is back-filled. Back-filled entries are listed separately and left out of every table and rate; they are never deleted.

From the Core: "The active simulation must remain identifiable so later cycles can be compared against it." (Core 3.4) · Introspective report "cannot bear the full interpretive weight of the model on its own" (Core 5.2).

## Worked example

**Fully worked — three columns.**

| Column | Filling rule | Prevents |
|---|---|---|
| Sim(t) | The expected outcome, written so it passes the identifiability rule (for example 'I will win tonight's first-round game'). | Entries that can never be judged. |
| Written at | The clock time the Sim(t) entry was written (for example 19:05). | Back-filling going unnoticed (M7). |
| Outcome known at | The clock time the outcome became known (for example 19:48). With "written at", lets anyone apply the prospective rule. | Guessing whether an entry was prospective (M7). |

**Partly completed — three more columns.**

| Column | Filling rule | Prevents |
|---|---|---|
| E(t) by window | E(t) on the 0–10 coding scale for each window, coding ______ only, never ______. | |
| θ | The value used, written on the sheet and labelled ______. | |
| Run | Counted from the ______ column with the ______ rule, never from the ______. | |

**Not a fair design (why?):**

| Card id | Sim(t) | Feeling score 0–10 (how confident the player felt) | Run | Right? |
|---|---|---|---|---|

____________________________________________________________

## Practice

Finish the design. *Fill in ______ by ______, so that ______.*

| Column | Filling rule | Prevents |
|---|---|---|
| Card id | | |
| Outcome record | | |
| Accuracy label | | |
| Selection notes | | |

## On your own

Fill one sample row from this invented episode.

> *At the Thursday club evening, Felix writes a card at 19:05, during the opening moves of his first-round game: 'my opponent will resign before move 40'. The record keeper codes E(t) for the five windows in which the simulation is recorded as 8, 7, 6, 5, 4. The sheet uses θ = 5. The outcome record, written by the club's scorer: his opponent resigned on move 33, at 19:48. The sheet holds every first-round game from that evening for which a card was written before move 10.*

| Card id | Sim(t) | Written at | E(t) by window | θ | Run | Outcome record | Outcome known at | Accuracy label | Selection notes |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

Prospective or back-filled? ______ Why? ______________________

## Exit ticket

Each column rule has a fault. Name the mistake it lets in and fix the rule.

1. *E(t): write how sure the player says they were, 0–10.*

   ____________________________________________________________
2. *Written at: fill in at the end of the evening when the sheet is tidied.*

   ____________________________________________________________
