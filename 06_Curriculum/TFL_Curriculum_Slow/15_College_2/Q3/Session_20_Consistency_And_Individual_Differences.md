# Session 20 — Consistency and Individual Differences
**College Year 2** · Operationalisation and First Critique · **Quarter 3** · **75 minutes**

| | |
|---|---|
| **Question** | Are between-person differences on this measure consistent enough to mean anything? |
| **By the end** | Students compute Spearman's ρ by hand for a two-session measure, judge it against the course's instructional convention, and write what Core 5.3 does and does not let a study say about individual differences, including why consistency is not validity. |
| **Source** | Core 5.3 Generalizability and Individual Differences; Core 5.1 Quantifying Simulation Strength; classroom convention (ρ ≥ 0.70) |
| **Before** | [Session 19 — Non-Report Measures and Their Assumptions](Session_19_Non_Report_Measures_And_Assumptions.md) |
| **After** | [Session 21 — Writing the Referee Report](Session_21_Writing_The_Referee_Report.md) |
| **Student material** | [Printout](Printouts/Session_20_Printout.md) · [Homework](Homework/Session_20_Homework.md) |
| **Materials** | Printout (Wrenfield two-session data for measures X, Y and Z, ranking tables with d and d² columns, the convention box); clean copy of the Core Edition; calculators |
| **Timing** | Reading Check 10 · Short Lecture 15 · Problem Lab 30 · Discussion 15 · Wrap-Up 5 = 75 minutes |

## The idea

Studies often want to say that people *differ*: some hold simulations longer, some are more biased under ambiguity. Core 5.3 allows the idea: "Between-person variation may be understood as differences in how readily simulations persist, how quickly they fade, and how strongly contradiction redirects them." It then sets a condition: "Such differences remain meaningful only if the same underlying content and affective tendencies can still be followed with reasonable consistency."

A first, minimal check of that condition is whether a measure puts the same people in roughly the same order on two occasions. If the person who scored highest last week scores near the bottom this week, a single week's ranking cannot be read as a difference *between people*.

- **test–retest consistency**: the degree to which the same people keep the same order on a measure across two sessions.
- **Spearman's ρ**: rank correlation: ρ = 1 − 6Σd² / (n(n² − 1)), with d the difference in a person's ranks across the two sessions (no ties in this course).

ρ = 1 means identical order; ρ near 0, no relation between the orders; ρ = −1, exactly reversed order. Core 5.3 gives no number for "reasonable consistency", so the course uses one, labelled:

> **Consistency threshold.** ρ ≥ 0.70 is an instructional convention for "reasonable consistency" in this course; Core 5.3 gives no number.

Three limits to teach with the calculation:

1. **Small n.** With six people, one swap of neighbours changes ρ noticeably. A ρ from six invented participants is a teaching value, not a stable estimate.
2. **Consistency is not validity.** A measure can order people consistently and still be measuring something other than the construct (speaking speed, willingness to use the top of a scale). Session 6 made the same point about agreement: high κ does not show the code is about Sim(t).
3. **Core 5.3 is about following content and tendencies, not about a number.** A ρ above 0.70 is one piece of evidence that the measure follows something consistently; it does not show it follows "the same underlying content". That also needs the content-identifiable coding built in Quarter 1.

This session's case, the **Wrenfield two-session study** (invented): participants W11–W16, two sessions a week apart, the same Marsh Gate-style task with new clips each week. Three measures:
- **X**, persistence run (C1) for one high-intensity clip per session;
- **Y**, end-of-session vividness rating (1–7, as a whole-session judgement);
- **Z**, each participant's bias index (classroom convention, percentage points) on that session's ambiguous and clear trials.

| Participant | X S1 | X S2 | Y S1 | Y S2 | Z S1 | Z S2 |
|---|---|---|---|---|---|---|
| W11 | 7 | 6 | 4 | 6 | 12 | 9 |
| W12 | 3 | 4 | 6 | 2 | 4 | 13 |
| W13 | 5 | 3 | 2 | 5 | 20 | 18 |
| W14 | 8 | 8 | 7 | 3 | 8 | 3 |
| W15 | 2 | 2 | 3 | 7 | 16 | 6 |
| W16 | 6 | 7 | 5 | 4 | 1 | 0 |

Results (computed below): X ρ = 0.89; Y ρ = −0.77; Z ρ = 0.60.

**The misunderstanding this session prevents:** "If people score differently, they differ." One session's spread can be noise in the measure; only consistency across occasions lets a spread be read as a difference between people, and even then only on what the measure actually records.

## Reading Check (10 minutes)

**Assigned before the session:** Core 5.3.
**Why this section:** it gives the condition under which between-person differences mean anything in TFL.
**What to notice:** "remain meaningful only if" is a condition, not a finding; "reasonable consistency" has no number; and the object is "the same underlying content and affective tendencies", not a score.
**Preparation question:** Rank this list from smallest (rank 1) to largest: 14, 6, 22, 9, 17.
**Effort:** about 20 minutes.

**Check (3 minutes).**
*Answer:* ranks 3, 1, 5, 2, 4. If anyone ranked largest as 1, agree a convention for the course (smallest = rank 1) and point out that ρ is the same either way as long as both sessions are ranked the same way.

**Remaining 7 minutes:** opening problem on the printout. Look only at X for W11–W16 (S1 7, 3, 5, 8, 2, 6; S2 6, 4, 3, 8, 2, 7). Without calculating, do the same people come out high and low in both sessions? (Mostly: W14 is top both times, W15 bottom both times; W13 drops from middle to second-lowest.) Then glance at Y: same question. (No: W14 goes from top to second-lowest, W15 from second-lowest to top.)

## Short Lecture (15 minutes)

> Two questions: does the measure keep people in the same order, and how would we know if it didn't? Spearman's ρ answers the first with a number; Core 5.3 tells us why we need it.

Write the two definitions, the formula and the convention box.

### Worked example

**Measure X (persistence run, C1).**

| Participant | S1 | S2 | Rank S1 | Rank S2 | d | d² |
|---|---|---|---|---|---|---|
| W11 | 7 | 6 | 5 | 4 | 1 | 1 |
| W12 | 3 | 4 | 2 | 3 | −1 | 1 |
| W13 | 5 | 3 | 3 | 2 | 1 | 1 |
| W14 | 8 | 8 | 6 | 6 | 0 | 0 |
| W15 | 2 | 2 | 1 | 1 | 0 | 0 |
| W16 | 6 | 7 | 4 | 5 | −1 | 1 |

Σd² = 4; n = 6; n(n² − 1) = 6 × 35 = 210. ρ = 1 − (6 × 4)/210 = 1 − 24/210 = 0.8857, reported **0.89**.

Against the convention: 0.89 ≥ 0.70, so by the course's convention X shows reasonable consistency in these six invented participants. What Core 5.3 then lets us say: differences between these participants in persistence runs held their order across a week, which is one condition for reading them as between-person differences; it does not show the runs follow "the same underlying content" (that depends on the coding) or that the differences would hold in other people or tasks.

### Non-example

*"ρ = 0.89 shows that W14 is a person whose simulations persist more strongly than W15's."*

Three overreaches. ρ is about the order of the whole group, not about any one person. Six invented participants and one task cannot support a statement about "a person whose simulations persist" in general. And "simulations persist more strongly" turns a C1 run on two clips into a construct claim; Core 5.1 describes simulation strength "only through the persistence of identifiable content across windows and its influence on ambiguity-sensitive behavior", and X records only the first strand on one clip per session.

## Problem Lab (30 minutes)

### Guided practice (12 minutes)

Together, **measure Y** (end-of-session vividness) on the printout table. Let students rank; check ranks before d.

| Participant | S1 | S2 | Rank S1 | Rank S2 | d | d² |
|---|---|---|---|---|---|---|
| W11 | 4 | 6 | 3 | 5 | −2 | 4 |
| W12 | 6 | 2 | 5 | 1 | 4 | 16 |
| W13 | 2 | 5 | 1 | 4 | −3 | 9 |
| W14 | 7 | 3 | 6 | 2 | 4 | 16 |
| W15 | 3 | 7 | 2 | 6 | −4 | 16 |
| W16 | 5 | 4 | 4 | 3 | 1 | 1 |

Σd² = 62. ρ = 1 − (6 × 62)/210 = 1 − 372/210 = −0.7714, reported **−0.77**.

Reading: the order is largely *reversed*. Y fails the convention by a long way; between-person differences in vividness ratings cannot be read as differences between people from these data. Do not invent a story for the reversal (for example, "people who were vivid last week got bored"): with six invented people, a whole-session rating and no other evidence, the licensed statement is only that the order did not hold. Link to Session 2: Y is also the operational definition that meets neither strand of Core 5.1.

### Independent application (18 minutes)

Alone, **measure Z** (bias index per participant). Compute ρ, judge it against the convention, and write two sentences: what a study could say about between-person differences in bias from these data, and what it could not.

*Expected answer:*

| Participant | S1 | S2 | Rank S1 | Rank S2 | d | d² |
|---|---|---|---|---|---|---|
| W11 | 12 | 9 | 4 | 4 | 0 | 0 |
| W12 | 4 | 13 | 2 | 5 | −3 | 9 |
| W13 | 20 | 18 | 6 | 6 | 0 | 0 |
| W14 | 8 | 3 | 3 | 2 | 1 | 1 |
| W15 | 16 | 6 | 5 | 3 | 2 | 4 |
| W16 | 1 | 0 | 1 | 1 | 0 | 0 |

Σd² = 14. ρ = 1 − 84/210 = **0.60**. Below the 0.70 convention. Sentences, for example: *In six invented participants, per-person bias indices kept their order only moderately across a week (ρ = 0.60, below the course's 0.70 convention), so these data do not support reading differences in bias as consistent differences between people. A per-person index from one session's trials may be too noisy; more trials per person or a third session would be needed before Core 5.3's condition could be judged.*

Credit an answer that notes the convention's cut is arbitrary (0.60 versus 0.70 is not a sharp difference) if it still applies the stated convention.

## Discussion (15 minutes)

**Prompt 1.** *X has ρ = 0.89, so persistence is a stable trait of these people.*
*Expected reasoning:* The data show that six invented participants kept roughly the same order on one measure across one week. "Stable trait" claims across tasks, times and people; the data cover one task, two sessions, six people. Core 5.3's condition is necessary for reading differences as meaningful, not sufficient for calling them traits.
*Common wrong answer:* "0.89 is very high, so yes."
*Response:* "High compared with what? Swap W11 and W16 in session 2 and recompute." (Ranks S2 become 5, 3, 2, 6, 1, 4: d = 0, −1, 1, 0, 0, 0; Σd² = 2; ρ = 0.94. One swap moves ρ by 0.05; a stable trait would need far more than six people.)

**Prompt 2.** *Y has ρ = −0.77. That is a strong relationship, so Y is consistent in its own way.*
*Expected reasoning:* Test–retest consistency is about keeping the *same* order. A strong negative ρ means the order reversed; it is the opposite of consistency. It might reflect something about how ratings are used across sessions, but the measure cannot support between-person claims.
*Common wrong answer:* "Strength is the size of the number, so −0.77 is strong consistency."
*Response:* "Read the definition: 'keep the same order'. Did W14 keep the same place?" (Top, then second-lowest.)

**Prompt 3.** *If a measure is consistent, it measures the right thing.*
*Expected reasoning:* No. Consistency is necessary for between-person claims, not sufficient for validity. X could consistently track how much a person talks at probes, not how long a simulation persists; that needs the content-identifiable coding, blind coders and sealed records from Quarter 1.
*Common wrong answer:* "A measure that gives the same answer twice must be accurate."
*Response:* "A bathroom scale that always reads 2 kg heavy gives the same answer twice. What else would we need to check for X?"

## Wrap-Up (5 minutes)

**Exit ticket**
Four invented participants, two sessions: S1 3, 9, 5, 1; S2 2, 8, 4, 7.
1. Compute ρ.
2. Does it meet the course convention? What does that let a study say about Core 5.3's condition?

**Answers**
1. Ranks S1: 2, 4, 3, 1; ranks S2: 1, 4, 2, 3; d = 1, 0, 1, −2; Σd² = 6; n(n² − 1) = 4 × 15 = 60; ρ = 1 − 36/60 = **0.40**.
2. No (0.40 < 0.70, an instructional convention). The order did not hold well enough to read differences between these four as between-person differences; with n = 4 the estimate is also very unstable.

Close: "Next session pulls the quarter together: a whole report, refereed. Its authors make a claim about identity; bring Core 5.4 and Exploratory 4.3."

## Support and extension

**Support.** Students who make ranking errors use the printout's two-step method: first write the session's values in order with their participant codes, then number them 1–6 and copy the ranks back. Check Σd: it must be 0 (a quick error check). For students who compute ρ correctly but cannot interpret it, give the three-part sentence frame: "In [n] invented participants, [measure] kept / did not keep its order across [interval] (ρ = __, convention 0.70); this does / does not meet Core 5.3's condition for reading differences as between-person differences; it does not show ___."

**Extension.** Construct a six-person, two-session data set in which ρ is above 0.90 but the measure plainly does not track persistence of identifiable content (for example, it tracks the number of words a participant speaks at probes). Explain which Quarter 1 safeguard would expose it.

## Homework notes

Upwey two-session data (invented; [homework](Homework/Session_20_Homework.md)): seven participants U1–U7, persistence run (C1) in two sessions three days apart. S1: 4, 9, 2, 6, 11, 7, 3. S2: 5, 8, 3, 4, 10, 12, 2.

- **Task 1 (2 points).** Ranks S1: 3, 6, 1, 4, 7, 5, 2 (1); ranks S2: 4, 5, 2, 3, 6, 7, 1 (1).
- **Task 2 (3 points).** d = −1, 1, −1, 1, 1, −2, 1 (1); Σd² = 10 (1); n(n² − 1) = 7 × 48 = 336, ρ = 1 − 60/336 = 0.8214, reported 0.82 (1). Error carried forward from Task 1.
- **Task 3 (3 points).** Meets the 0.70 convention, labelled as an instructional convention (1); sentence on Core 5.3: order held across three days, one condition for reading differences in runs as between-person differences (1); limit: seven invented people, one task, and it does not show the runs follow "the same underlying content" (1).
- **Task 4 (2 points).** U6 moves from rank 5 to rank 7 (1); one reason that is not about the participant (for example, a coding difference between sessions, different clips, a probe interrupted) and the point that one case does not by itself show inconsistency (1).
