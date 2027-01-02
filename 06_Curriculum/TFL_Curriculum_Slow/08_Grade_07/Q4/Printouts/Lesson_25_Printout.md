# Lesson 25 Printout — Building The Argument
**Grade 7** · Persistence Is Not Accuracy · **Quarter 4** · **45 minutes**

Name: ______  Date: ______

## Opening problem

Two answers to the question *Does a long run show that a simulation was right?* Both are about Felix Moreau's Thursday Club Deck (13 invented cards from Fernmouth Junior Chess Club).

> **Answer A.** Core 2.3 says "Affective intensity functions exclusively as a persistence condition." So no.
>
> **Answer B.** In the Thursday Club Deck, long-running cards were accurate 4 of 7 times (57%) and short-lived cards 3 of 6 times (50%). So yes, a little.

What does Answer A leave out? ________________________________________________

What does Answer B leave out? ________________________________________________

## Key idea

An **argument outline** is an argument in five parts: claim · reason from the source · evidence from the records · counter-result · bounded conclusion.

| Part | Check it with this question |
|---|---|
| Claim | Is it no wider than the reason can carry? |
| Reason from the source | Is the manuscript sentence quoted exactly, with its section? |
| Evidence from the records | Which deck? Which counts? Which rates? Are the conventions labelled? |
| Counter-result | Was it stated before the records were examined? Was it met? |
| Bounded conclusion | What do the records show, and what do they not show? |

Our claim: *how long a simulation persisted is not, by itself, evidence that it was accurate.*

Our counter-result for this claim (stated before any deck is opened): *every long-running card is accurate and every short-lived card is inaccurate.*

The sources:
- Core 2.5: "Persistence of Sim(t) into the next cycle depends on E(t)"
- Core 2.3: "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting."
- Core 2.1, second table (the limit of our claim): "When prior state and incoming information align, the expectation is maintained; when they diverge, revision becomes more likely."

Conventions used in all three decks:
- The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ. (classroom convention, not a manuscript value)
- Long-running: a run of 4 windows or more. Short-lived: a run of 3 windows or fewer. (classroom convention, not a manuscript value)
- Row rate = accurate in the row ÷ episodes in the row; give the fraction and the percent rounded to the nearest whole percent. (classroom convention, not a manuscript value)

## Worked example — the Thursday Club Deck (13 invented cards, all written before the outcome)

Cards (run in windows; A accurate, I inaccurate): TC1 6 A · TC2 2 I · TC3 4 I · TC4 1 A · TC5 4 A · TC6 3 I · TC7 7 I · TC8 5 A · TC9 2 A · TC10 4 I · TC11 3 I · TC12 5 A · TC13 2 A

| | Accurate | Inaccurate | Row rate |
|---|---|---|---|
| Long-running | TC1, TC5, TC8, TC12 → 4 | TC3, TC7, TC10 → 3 | 4/7 = 57% |
| Short-lived | TC4, TC9, TC13 → 3 | TC2, TC6, TC11 → 3 | 3/6 = 50% |

If TC5 had run 3 instead of 4, the rows would be 3/6 = 50% and 4/7 = 57%: one card turns the difference round.

1. **Claim.** How long a simulation persisted is not, by itself, evidence that it was accurate.
2. **Reason from the source.** Core 2.5 gives the rule "Persistence of Sim(t) into the next cycle depends on E(t)". Core 2.3 says E(t) "does not contribute representational content to the integrated state and does not alter integration weighting." So what keeps a simulation active has no say in what it predicts, and whether a prediction is right depends on its content and on what happened.
3. **Evidence from the records.** In the Thursday Club Deck (θ = 5 and a 4-window cut-off, both classroom conventions) all four boxes are used: 4, 3, 3, 3. Long-running cards were accurate 4 of 7 times (57%), short-lived 3 of 6 (50%). Moving one card (TC5) would turn the difference round.
4. **Counter-result.** Stated before the cards were sorted: every long-running card accurate and every short-lived card inaccurate. Not met: three long-running cards were inaccurate and three short-lived cards were accurate.
5. **Bounded conclusion.** In these 13 invented cards, knowing a card's run did not tell us whether it was accurate; long-running cards were accurate a little more often, and one card changes that. The deck shows nothing about real minds and does not make a long run evidence for any single card. Core 2.1's second table does link fit with incoming information to what happens next, so the claim is only about the run's length, not about fit.

**Not a bounded conclusion:** *The Thursday Club Deck proves that persistence and accuracy are independent.* ("Proves" and "independent" both say far more than 13 invented cards can show.)

## Worked example — partly completed: the Stall Deck (13 invented cards, all written before the outcome)

Kind: **M** = about the market's fixed times; **C** = about what a customer would do. Selection note: Priya kept only the cards whose outcome she could see from her stall.

| Card | Kind | Sim(t) | Run | Accuracy |
|---|---|---|---|---|
| SD1 | M | the opening bell will ring at 8:00 | 5 | accurate |
| SD2 | C | the first customer will ask for goat's cheese | 2 | inaccurate |
| SD3 | M | the delivery van will pull in at 9:00 | 4 | accurate |
| SD4 | C | the man with the terrier will buy a whole wheel | 1 | inaccurate |
| SD5 | M | the warden will check the scales at 10:00 | 6 | accurate |
| SD6 | M | the noon whistle will sound at 12:00 | 3 | accurate |
| SD7 | C | the school cook will order ten blocks of cheddar | 4 | inaccurate |
| SD8 | C | a customer will ask for a discount before 10:00 | 2 | inaccurate |
| SD9 | M | the 13:00 stall check will start on time | 7 | accurate |
| SD10 | C | the woman in the red hat will come back for more brie | 3 | inaccurate |
| SD11 | C | the café owner will buy the last smoked cheese | 4 | accurate |
| SD12 | C | a child will ask to taste the blue cheese | 1 | inaccurate |
| SD13 | M | the fee collector will reach the stall at 11:00 | 5 | accurate |

| | Accurate | Inaccurate | Row rate |
|---|---|---|---|
| Long-running | | | |
| Short-lived | | | |

| Accurate / cards | M cards | C cards |
|---|---|---|
| Long-running | | |
| Short-lived | | |

1. **Claim.** How long a simulation persisted is not, by itself, evidence that it was accurate.
2. **Reason from the source.** As in the Thursday Club outline above (Core 2.5 rule; Core 2.3).
3. **Evidence from the records.** In the Stall Deck, long-running cards were accurate ___ of ___ times (___%) and short-lived cards ___ of ___ times (___%). Broken down by kind, ____________________________________________.
4. **Counter-result.** Stated before the deck was opened: ____________________. It was / was not met because ____________________.
5. **Bounded conclusion.** In these 13 invented cards, ____________________. This difference may be explained by ____________________. The deck does not show ____________________.

## On your own — the Night Tram Deck (12 invented cards, all written before the outcome)

Arlo Penn's cards from his late runs on tram Line 2 (run in windows; A accurate, I inaccurate): NT1 5 I · NT2 2 A · NT3 4 I · NT4 1 A · NT5 6 A · NT6 3 I · NT7 4 I · NT8 2 A · NT9 3 A · NT10 7 I · NT11 1 I · NT12 3 A

| | Accurate | Inaccurate | Row rate |
|---|---|---|---|
| Long-running | | | |
| Short-lived | | | |

Write all five parts.

1. Claim: ________________________________________________
2. Reason from the source: ________________________________________________
3. Evidence from the records: ________________________________________________
4. Counter-result: ________________________________________________
5. Bounded conclusion: ________________________________________________

## Exit ticket

1. Write the five parts of an argument outline in order.
2. Which part is faulty, and why? *Bounded conclusion: in the Stall Deck, long runs made Priya's simulations accurate.*
3. What makes a counter-result different from a result?
