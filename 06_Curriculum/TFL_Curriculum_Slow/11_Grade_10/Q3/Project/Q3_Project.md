# Quarter 3 Project — The Investigation Report

**Grade 10** · The Gate and the Commitments · **Quarter 3** · **25 points**

Name: ______  Date: ______

**Set:** Lesson 17. **Due:** after Lesson 24.

## The task in plain words

Investigate the Gate Box — a dice model of a persistence threshold and a fading rule — and write a report that someone else could use to repeat your investigation exactly. The Gate Box is a classroom model, not a mind: your report is about how the model behaves under the rules we chose.

You may run the investigation yourself (with a partner if you like; each person writes their own report), or, if your teacher agrees, write the report on the supplied Class 10D dataset below. Class 10D's runs were never worked in class: if you use them, every result in your report is your own calculation.

## Your investigation

- Choose two start values from 5 to 9 (the class reference question uses 5 and 8).
- Do at least 20 runs per start value, using your repaired protocol from Lesson 20.
- Rolling dice is a non-personal, low-stakes task; it is run in class with the teacher's approval.

## Supplied material

**Gate Box rules card** (every value is a classroom convention, not a manuscript value; Core 2.5 names a persistence threshold and conditions of fading but gives no numbers):

| Part | Rule |
|---|---|
| E | A counter on a track from 0 to 10; a run starts at the stated start value. |
| The gate | The Sim card sits on the gate while E is 4 or more (threshold 4). |
| One roll = one cycle | 1, 2 or 3: E falls by 1. 4 or 5: E falls by 2. 6: E rises by 1, never above 10. |
| Release | When E first falls below 4, the run is over. |

**Class 10D dataset** (invented; for use with your teacher's agreement). Count = the number of rolls up to and including the roll on which E first fell below 4. No run reached the 30-roll stop. Class 10D's method, as their teacher summarised it: start values 6 and 9; 20 runs per start; runs alternate, beginning with start 6; the die is rolled into a lined box, and any roll that leaves the box or rests against a side is rolled again and noted; each face is written down as it is rolled, and the count when the run ends; a mistake is struck through with one line and initialled; any run still going after 30 rolls is stopped (classroom convention).

**Start 6**

| Run | Faces in order | E after each roll | Count |
|---|---|---|---|
| 1 | 5, 3 | 4, 3 | 2 |
| 2 | 6, 3, 6, 6, 6, 5, 1, 4, 2 | 7, 6, 7, 8, 9, 7, 6, 4, 3 | 9 |
| 3 | 6, 1, 2, 1, 3 | 7, 6, 5, 4, 3 | 5 |
| 4 | 4, 2 | 4, 3 | 2 |
| 5 | 4, 5 | 4, 2 | 2 |
| 6 | 1, 5 | 5, 3 | 2 |
| 7 | 2, 1, 6, 2, 4 | 5, 4, 5, 4, 2 | 5 |
| 8 | 3, 2, 4 | 5, 4, 2 | 3 |
| 9 | 2, 1, 2 | 5, 4, 3 | 3 |
| 10 | 5, 5 | 4, 2 | 2 |
| 11 | 4, 2 | 4, 3 | 2 |
| 12 | 2, 1, 1 | 5, 4, 3 | 3 |
| 13 | 2, 2, 2 | 5, 4, 3 | 3 |
| 14 | 2, 3, 3 | 5, 4, 3 | 3 |
| 15 | 2, 5 | 5, 3 | 2 |
| 16 | 6, 6, 2, 2, 6, 2, 4, 3 | 7, 8, 7, 6, 7, 6, 4, 3 | 8 |
| 17 | 1, 3, 4 | 5, 4, 2 | 3 |
| 18 | 2, 2, 3 | 5, 4, 3 | 3 |
| 19 | 1, 3, 3 | 5, 4, 3 | 3 |
| 20 | 5, 5 | 4, 2 | 2 |

**Start 9**

| Run | Faces in order | E after each roll | Count |
|---|---|---|---|
| 1 | 1, 5, 6, 6, 3, 1, 3, 3, 3 | 8, 6, 7, 8, 7, 6, 5, 4, 3 | 9 |
| 2 | 4, 6, 3, 2, 4, 4 | 7, 8, 7, 6, 4, 2 | 6 |
| 3 | 6, 2, 1, 3, 1, 6, 3, 4, 1 | 10, 9, 8, 7, 6, 7, 6, 4, 3 | 9 |
| 4 | 5, 4, 3, 4 | 7, 5, 4, 2 | 4 |
| 5 | 5, 1, 4, 1 | 7, 6, 4, 3 | 4 |
| 6 | 6, 2, 5, 2, 1, 2, 4 | 10, 9, 7, 6, 5, 4, 2 | 7 |
| 7 | 3, 5, 3, 5 | 8, 6, 5, 3 | 4 |
| 8 | 3, 4, 1, 5 | 8, 6, 5, 3 | 4 |
| 9 | 6, 3, 3, 1, 4, 1, 2 | 10, 9, 8, 7, 5, 4, 3 | 7 |
| 10 | 3, 5, 5, 3 | 8, 6, 4, 3 | 4 |
| 11 | 2, 3, 3, 6, 5, 1, 3 | 8, 7, 6, 7, 5, 4, 3 | 7 |
| 12 | 6, 3, 3, 2, 1, 6, 2, 6, 6, 3, 4, 2, 6, 1, 1 | 10, 9, 8, 7, 6, 7, 6, 7, 8, 7, 5, 4, 5, 4, 3 | 15 |
| 13 | 5, 5, 4 | 7, 5, 3 | 3 |
| 14 | 1, 2, 6, 5, 3, 3, 4 | 8, 7, 8, 6, 5, 4, 2 | 7 |
| 15 | 6, 4, 2, 1, 6, 1, 4, 3 | 10, 8, 7, 6, 7, 6, 4, 3 | 8 |
| 16 | 2, 2, 6, 5, 2, 6, 4, 1 | 8, 7, 8, 6, 5, 6, 4, 3 | 8 |
| 17 | 2, 4, 3, 2, 1 | 8, 6, 5, 4, 3 | 5 |
| 18 | 4, 3, 2, 4 | 7, 6, 5, 3 | 4 |
| 19 | 5, 2, 5, 4 | 7, 6, 4, 2 | 4 |
| 20 | 4, 6, 6, 3, 4, 3, 3, 4 | 7, 8, 9, 8, 6, 5, 4, 2 | 8 |

## Steps

1. **Question and outcome definition** (Lesson 17). One question the Gate Box can answer; an outcome definition that gives exactly one count for any run.
2. **Method** (Lessons 18–20). Your repaired protocol, the change list, and the question log your peer runner wrote. If you use the 10D dataset, turn 10D's method summary into a numbered protocol and add any line a reader would still need (there are at least two decisions the summary leaves open). End the method with a short **rationale**: Core 4.6 says the account "does not fix a single observational scheme, exclusion logic, or comparison procedure". For each of the three, point to the protocol line that fixes it and say in one sentence why you chose it that way.
3. **Contemporaneous record** (Lesson 20). The original record sheets, not a copy. If you use 10D, say so and attach the tables above.
4. **Results** (Lesson 21). For each condition: number of runs, mean, median, range, and a frequency table. Results sentences with no interpretation.
5. **Limits** (Lessons 22–23). At least two limits of the investigation, at least one property the Gate Box has built in by construction, at least one of the tendencies Core 4.4 says an empirical translation would need to make visible that your Gate Box record cannot (with the reason), and a conventions box listing every number you used that the manuscripts do not give.
6. **Bounded conclusion** (Lesson 23). What was found, under which conditions, and what it does not show.

## What to hand in

- The report (about two pages, plus the record sheets and question log).
- Headings: Question · Method · Record · Results · Limits and conventions · Conclusion.

## What is never scored

- Whether your results match Class 10D, another group, or the long-run values the rules imply.
- Whether your results "fit" TFL. Agreement with TFL earns nothing.
- Anything personal: the report is about the model and the method, and nothing else belongs in it.
