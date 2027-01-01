# Lesson 19 Printout — When The Data Disagrees
**Grade 7** · Persistence Is Not Accuracy · **Quarter 3** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

The Quayside Deck is open. Fill in the four-box table from the card list below, then mark each of your sealed counter-results.

| | Accurate | Inaccurate | Row total | Row rate |
|---|---|---|---|---|
| Long-running | | | | |
| Short-lived | | | | |

| Our counter-result for… | Met or not met? | The card(s) or rates that decide it |
|---|---|---|
| claim (a) | | |
| claim (b) | | |
| claim (c), rewritten | | |
| claim (d) | | |

**The Quayside Deck** (20 invented cards; all prospective; runs counted with θ = 5)

| Card | Character | Sim(t) | Event type | Run | Outcome | Accuracy |
|---|---|---|---|---|---|---|
| Q1 | Arlo | the 12:10 tram will be waiting at Beacon Stop when he arrives at 12:08 | timetabled | 5 | it was waiting | accurate |
| Q2 | Otto | the 10:00 ferry will leave the island pontoon at 10:00 | timetabled | 6 | left at 10:00 | accurate |
| Q3 | Nell | the booked 9:30 barge will enter the lock at 9:30 | timetabled | 4 | entered at 9:30 | accurate |
| Q4 | Marisol | the noon siren on the harbour wall will sound at 12:00 | timetabled | 5 | sounded at 12:00 | accurate |
| Q5 | Priya | the market bell will ring at 8:00 to open the hall | timetabled | 4 | rang at 8:00 | accurate |
| Q6 | Felix | round 2 of the club evening will start at 18:30, as printed | timetabled | 7 | started at 18:30 | accurate |
| Q7 | Arlo | the depot's 14:00 shift change will happen at 14:00 | timetabled | 4 | happened at 14:00 | accurate |
| Q8 | Otto | the fuel barge will come alongside at 11:15, as booked | timetabled | 5 | alongside at 11:15 | accurate |
| Q9 | Priya | the first customer after 10:00 will buy goat's cheese | other | 6 | bought goat's cheese | accurate |
| Q10 | Felix | his opponent will trade queens before move 20 | other | 5 | queens stayed on until move 31 | inaccurate |
| Q11 | Nell | the 13:00 lock opening will start on time | timetabled | 2 | started at 13:00 | accurate |
| Q12 | Marisol | the harbour tide board will be updated at 15:00 | timetabled | 1 | updated at 15:00 | accurate |
| Q13 | Otto | the 12:30 crossing will leave on time | timetabled | 3 | left at 12:30 | accurate |
| Q14 | Arlo | a passenger at Mill Junction will ask him for a timetable | other | 2 | nobody asked | inaccurate |
| Q15 | Priya | the customer in the red scarf will buy two cheeses | other | 3 | bought one | inaccurate |
| Q16 | Felix | his opponent will push her h-pawn next | other | 1 | she moved her queen | inaccurate |
| Q17 | Nell | the narrowboat will tie up at the left bollard | other | 2 | tied up at the right bollard | inaccurate |
| Q18 | Marisol | a gull will land on the rain gauge before 16:00 | other | 1 | no gull landed | inaccurate |
| Q19 | Otto | the cyclist will be first off the ferry | other | 3 | a van was first off | inaccurate |
| Q20 | Priya | the van driver will ask for a receipt | other | 2 | no receipt was asked for | inaccurate |

*Selection note:* only episodes whose outcome was known within one hour of the card being written were put in the deck. *Timetabled* means the Sim(t) is about an event with a printed or booked time.

Conventions (classroom conventions, not manuscript values): The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ. Long-running: a run of 4 windows or more. Short-lived: a run of 3 windows or fewer. Row rate = accurate in the row ÷ episodes in the row; give the fraction and the percent rounded to the nearest whole percent.

## Key idea

- An **alternative explanation** is another explanation that would produce the same result.
- **Selection** is which episodes got into a record, and why.
- An **overclaim** is a conclusion that says more than the evidence or the manuscripts support. A **bounded conclusion** states what the evidence shows and what it does not show.

An honest report: (1) what the deck shows, with numbers; (2) every card kept; (3) an alternative explanation; (4) selection; (5) a bounded conclusion.

## Worked example

**Fully worked — the honest report on the Quayside Deck.**
1. In the Quayside Deck (20 invented, prospective cards), 9 of 10 long-running cards were accurate (90%) and 3 of 10 short-lived cards were accurate (30%).
2. All 20 cards are in the table. Our counter-result for claim (a) was not met; our counter-result for claim (b) was met by card Q10.
3. Only episodes whose outcome was known within an hour were included, so the deck cannot speak for episodes with later outcomes.
4. In this deck, long-running cards were accurate much more often. The deck does not show that running long made any card accurate, it does not settle any single card (Q10 ran long and was wrong), and it shows nothing about real minds.

**Partly completed — the alternative explanation.** Tick the cards as you count.

| | Timetabled: accurate / cards | Other: accurate / cards |
|---|---|---|
| Long-running | ___ / ___ | ___ / ___ |
| Short-lived | ___ / ___ | ___ / ___ |

An alternative explanation is ______________. It would produce the same result because ______ of the 10 long-running cards were ______________, but only ______ of the 10 short-lived cards were, and ______________ cards were accurate ______ out of ______ times whatever their run.

## Practice

Why is "event type *caused* the difference" too strong? ____________________________________________

## On your own

**The Ridge Set** — 12 invented cards Marisol kept at Beacon Hill weather station.

| | Accurate / cards |
|---|---|
| Long-running | 1 / 6 |
| Short-lived | 5 / 6 |

| | Storm-arrival cards: accurate / cards | Scheduled-reading cards: accurate / cards |
|---|---|---|
| Long-running | 0 / 5 | 1 / 1 |
| Short-lived | 0 / 1 | 5 / 5 |

*Selection note:* Marisol kept cards only on days with a storm warning.

A pupil writes: *"The Ridge Set proves long runs make simulations wrong."*

1. Row rates: long ______ short ______
2. Honest report (what it shows · kept in full · selection · bounded conclusion):

   ____________________________________________________________

   ____________________________________________________________
3. Alternative explanation, with numbers from the breakdown:

   ____________________________________________________________
4. The overclaim in the pupil's sentence:

   ____________________________________________________________

## Exit ticket

An invented 10-card set: long-running 4 cards (4 accurate); short-lived 6 cards (1 accurate).

1. Which is the honest report?
   - A: *This set proves that long runs are right.*
   - B: *In this set, 4 of 4 long-running cards and 1 of 6 short-lived cards were accurate; the set does not show why.*
2. Name one kind of alternative explanation you would check, and what you would need to know to check it.

   ____________________________________________________________
