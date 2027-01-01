# Lesson 19 — The Logbook Problem
**Grade 11** · Measurement and Rivals · **Quarter 3** · **50 minutes**

| | |
|---|---|
| **Question** | Can the records someone chose to keep tell us what happened? |
| **By the end** | Students compute a rate in a full record, in a kept subset and in the rounds left out; explain how the choice of records produced the difference; show that selection can hide a difference as well as create one; and write an inclusion rule fixed before data collection. |
| **Source** | Core 4.6 Scope of Empirical Specification |
| **Before** | [Lesson 18 — Within Each Level](Lesson_18_Within_Each_Level.md) |
| **After** | [Lesson 20 — Who Codes Knows Too Much](Lesson_20_Who_Codes_Knows_Too_Much.md) |
| **Student material** | [Printout](Printouts/Lesson_19_Printout.md) · [Homework](Homework/Lesson_19_Homework.md) |
| **Materials** | Printout (Tomas's logbook summary, the full-record summary, the by-stake table, inclusion-rule frame); calculators |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Lessons 17 and 18 dealt with what moved alongside the stake. Today the distortion comes from somewhere else: from which records reached the analysis at all.

A **selection effect** is a distortion caused by which records were kept or included, rather than by what happened. The test for one is simple: did the rule that decided whether a record was kept depend on what happened in it? If Tomas writes up a round because it was "notable", and repeats are what make a round notable to someone watching for persistence, then the kept records over-represent repeats by construction.

Selection is not always bad. A rule fixed in advance that does not look at the outcome (every round; every third round; every round except those both coders call uncodeable) keeps a fair share. The trouble starts when the keeping decision is made by someone who has seen the round.

Core 4.6 says the account "does not fix a single observational scheme, exclusion logic, or comparison procedure". So no manuscript rule decides which rounds count. The researcher must write that rule, before the data exist, and report how many records each condition lost to it.

Selection can also hide a difference. If the rule keeps rounds in a way that has nothing to do with stake but a lot to do with repeats, both conditions can be pushed to the same high rate. The independent application shows this.

**The misunderstanding this lesson prevents (misconception 6):** "The records we kept are the records that happened."

## Opening Problem (7 minutes)

On the board: Tomas Reyes kept a logbook during three Lantern sessions he ran on one day. He wrote up the rounds he found notable. His logbook has 40 rounds; in 28 of them the participant wrote the same card again in the next round. Tomas writes: *Repeats in 70% of rounds — persistence is the norm in the Lantern Task.*

Ask: "What would you want to see before accepting 70%?"

Likely answers and what to do:
- "All the rounds, not just the notable ones." Yes. Ask what made a round notable to Tomas. (Probably a run of the same card, because that is what he was watching for.)
- "More participants." A bigger sample of notable rounds would give a bigger sample of the same distortion. Park it.
- "70% seems believable." Ask: if Tomas had written up only rounds where the prediction changed, what rate would the logbook show?

## Mini-Lesson (11 minutes)

> The task program records every round automatically. So we can see what Tomas left out.

Write: full record for the same three sessions: 120 rounds, 36 repeats.

> Three rates, not two. The rate in everything, the rate in what was kept, and the rate in what was left out. The last one tells you how the keeping worked.

Write the definition of **selection effect**, then the test question: *Did the decision to keep a record depend on what happened in it?*

### Worked example

| Records | Rounds | Repeats | Repeat rate |
|---|---|---|---|
| Full record (three sessions) | 120 | 36 | 36 ÷ 120 = 30% |
| Logbook (kept) | 40 | 28 | 28 ÷ 40 = 70% |
| Left out | 120 − 40 = 80 | 36 − 28 = 8 | 8 ÷ 80 = 10% |

1. The full record says repeats happened in 30% of rounds.
2. The logbook says 70%, more than twice as high.
3. The left-out rounds have a 10% rate: Tomas kept most of the repeats (28 of 36) and few of the non-repeats (12 of 84). The keeping depended on the outcome.
4. Conclusion: the 70% describes Tomas's choice of rounds, not the task. The 30% is the rate for these sessions.
5. Fix: log every round (the program already does), and write the inclusion rule before the session.

### Non-example

*Priya analyses only every third round (rounds 3, 6, 9, …), a rule she wrote before the sessions, to save coding time. Her subset has 40 rounds.*

This is a subset, but not a selection effect: the rule picks rounds by position, without looking at what happened in them. Its repeat rate should come out near the full record's 30%, give or take chance. (It could still be a problem if something about every third round were special in the task, for example if the stake changed every three rounds; checking that is part of writing the rule.)

## Workshop (20 minutes)

### Guided practice

Write an inclusion rule for the Calder Street Lantern study. Frame on the printout (headings only): *Which records enter the analysis · Who decides, and when · What may exclude a record · How exclusions are reported*.

Expected (model): *Every round of every session, as recorded by the task program, enters the analysis. A round is excluded only if both coders, working separately, code its prediction "uncodeable". The number of excluded rounds is reported for each stake and blur condition. This rule was written on (date), before the first session.* Discuss why exclusions are reported by condition: if uncodeable predictions are commoner at high blur, the exclusion rule itself could shift a comparison.

### Independent application

The same 120 rounds and Tomas's same logbook, split by stake (on the printout):

| Records | High stake | Low stake |
|---|---|---|
| Full record | 24 repeats of 60 rounds | 12 repeats of 60 rounds |
| Logbook | 21 repeats of 30 rounds | 7 repeats of 10 rounds |

Students answer: (a) the four rates and the high-minus-low gap in each record; (b) what the logbook would lead someone to conclude about stake, and what the full record shows; (c) explain how the logbook produced its result.

Expected answer: (a) Full record: 40% versus 20%, gap 20 points. Logbook: 70% versus 70%, gap 0 (little or no difference, Convention 10, classroom convention). (b) The logbook suggests stake makes no difference; the full record shows high-stake rounds were followed by repeats twice as often. (c) Tomas kept rounds that looked notable, which mostly meant repeats, in both conditions, so both kept rates were pushed up to the same high level; the selection hid a 20-point difference. (Check: the logbook totals agree with the worked example, 28 of 40.)

## Discussion (8 minutes)

1. Tomas did not lie about any round. Is the logbook wrong?

   *Expected reasoning:* Each entry is accurate; the set is not representative. A selection effect needs no false record, only a keeping rule that depends on the outcome. That is why the rule, not the honesty of the recorder, is what must be fixed in advance.

   *Common wrong answer:* "No, it's just a smaller sample."

   *Response:* Put the three rates side by side (30%, 70%, 10%) and ask whether a smaller random sample would give 70% and leave behind 10%.

2. Why does it matter that the inclusion rule is written before the session?

   *Expected reasoning:* A rule written after seeing the rounds can be chosen, even without meaning to, to keep the rounds that fit the hoped-for result. It is the same reason the persistence rule had to be prespecified in Lesson 6. Core 4.6 leaves "exclusion logic" to the researcher, so the researcher's rule must be fixed where it cannot respond to the data.

   *Common wrong answer:* "As long as the rule is sensible it doesn't matter when it was written."

   *Response:* Ask the class to write a sensible-sounding rule after the fact that would give Tomas 70% (for example, "rounds where the participant was clearly engaged") and ask how a reader could tell.

3. The independent application showed the logbook hiding a difference. Which way does a selection effect push a comparison?

   *Expected reasoning:* Either way. It depends on how the keeping rule relates to each condition. Here it pushed both conditions toward the same high rate; a rule that kept more high-stake repeats than low-stake ones would have exaggerated the gap.

   *Common wrong answer:* "Selection always makes results look better for the theory."

   *Response:* Point at the logbook row in the by-stake table: the result that would have pleased a TFL supporter was in the full record, not the logbook.

## Exit and Close (4 minutes)

**Exit ticket**
1. Define selection effect.
2. A full record has 200 rounds with 50 repeats; a "highlights" file has 20 rounds with 14 repeats. Give the three rates (full, kept, left out).
3. Which of these is a selection effect: (A) analysing the first 10 rounds of every session, chosen in advance; (B) analysing the rounds the session leader marked "interesting"?

**Answers**
1. A distortion caused by which records were kept or included, rather than by what happened.
2. Full 25%; kept 70%; left out 36 of 180 = 20%.
3. B (the marking depended on what the leader saw happen). A is chosen in advance without looking, though it could still mislead if the first rounds of a session differ from later ones (an order issue, not a selection effect).

Close: "We now log every round and fix the rule first. Next lesson asks whether the person who turns a round's writing into a code can be trusted not to see what they expect."

## Support and extension

- **Support:** students who compute only two rates get the three-row table with the "Left out" row's subtractions already set up (120 − 40, 36 − 28). The third rate is what shows the selection.
- **Support:** for the by-stake table, have students first check that the four logbook and full-record cells add back to the totals in the worked example, so they see it is the same data split.
- **Extension:** suppose a coder excludes uncodeable predictions, and these are 2 of 60 high-stake rounds but 14 of 60 low-stake rounds, all of them non-repeats. Recompute the full-record low-stake rate after exclusion (12 of 46 = 26.1%) and the high-stake rate (24 of 58 = 41.4%). How much did a reasonable-sounding exclusion rule move the gap? (From 20 points to 15.3.) What should the report say?

## Homework notes

Netherby Shell Game study (invented): an observer watching participants predict which of three shells hides a bead kept a "highlights sheet". The game's own tally shows the full record.

- **Task 1 (2 points).** Full record 18 of 90 = 20%; highlights 15 of 24 = 62.5%; left out 3 of 66 = 4.5% (half a point each for the first two, 1 point for the left-out rate with its working). Error carried forward if the left-out subtraction uses a wrong earlier figure correctly.
- **Task 2 (2 points).** Mechanism: the observer chose rounds after seeing them, and repeats were what made rounds stand out, so the sheet over-represents repeats (1 point). Inclusion rule fixed in advance that does not depend on the outcome, with exclusions (if any) and their reporting stated (1 point). Model: *Every round recorded by the game's tally is analysed; none is excluded; written before the first game.*
- **Task 3 (1 point).** "Leaving out boring rounds" is the selection: boring rounds are mostly non-repeats, so leaving them out raises the rate whatever happened. Each kept record can be accurate while the set misleads.
