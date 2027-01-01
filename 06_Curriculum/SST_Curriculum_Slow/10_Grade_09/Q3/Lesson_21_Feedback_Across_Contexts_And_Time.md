# Lesson 21 — Feedback Across Contexts and Time
**Grade 9** · The SST Proposal · **Quarter 3** · **50 minutes**

| | |
|---|---|
| **Question** | What would show that feedback from different contexts is "integrated across time"? |
| **By the end** | Students can compute the mean error size (mean of \|ε\|) for each of several contexts, leaving missing values out, explain why the signed mean can hide error, write a bounded conclusion saying what side-by-side context summaries do and do not show about SST 3.4's temporal integration, and write a one-sentence status statement for 3.4's neural claim using SST 5.1. |
| **Source** | SST 3.1 Recursive Simulation Updating · 3.4 Temporal Integration of Role Feedback · 5.0 Limitations and Future Work · 5.1 Lack of Direct Neural Tracing |
| **Before** | [Lesson 20 — Branching Is a "May" Claim](Lesson_20_Branching_Is_A_May_Claim.md) |
| **After** | [Lesson 22 — What the Manuscript Says It Lacks](Lesson_22_What_The_Manuscript_Says_It_Lacks.md) |
| **Student material** | [Printout](Printouts/Lesson_21_Printout.md) · [Homework](Homework/Lesson_21_Homework.md) |
| **Materials** | Printout (the two-shop opening problem, Pell's three-context table with stated expectations and codes, the week-order table, Dov's three-context ε table, status-sentence frame, exit ticket); calculators optional |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

SST 3.4 proposes:

- **temporal integration** — SST's proposal that "feedback from one context is integrated across time, producing a temporally cumulative identity model" (SST 3.4).

3.4 goes on: "The lateral entorhinal cortex is implicated in such temporal integration processes (Tsao et al., 2018), allowing for stable trait-like roles to emerge from repeated interactions." SST 3.1 adds that each new simulation incorporates "both past experiences and new contextual inputs".

Today's calculation is a summary of error per context. The **mean error size** for a context is the average of the error sizes with their signs ignored: add the values of |ε| and divide by how many there are. Missing values (written "—") are left out of both the sum and the count; they are never replaced by 0 (Lesson 11). Why ignore signs? Errors of +1 and −1 cancel in a signed mean, so a context with large errors in both directions can show a signed mean of 0. The signed mean answers a different question: was feedback, on average, more or less approving than expected?

The key reasoning step: a table of per-context summaries puts contexts side by side. Integration, as 3.4 states it, is about feedback in one context affecting the identity model that is carried into others over time. Side-by-side summaries cannot show that. What could bear on it is a time-ordered record asking whether expectations in one context change after feedback in another — and SST does not say how integration should show up in such a record, so any reading of it is the reader's inference.

The neural sentence is a claim with a citation. The cited study was not supplied to us, and SST 5.1 says SST "has not yet been validated through direct neural tracing studies" and "the model remains theoretical until mapped via imaging, lesion, or stimulation methods". SST 5.0, by contrast, calls SST "a coherent and empirically grounded model" (the tension from Lesson 8). A status sentence reports both without choosing between them.

The misunderstanding this lesson exists to prevent: **numbers summarised by context show how contexts are combined** — and, inside the arithmetic, misconception M3 (a missing value counted as 0).

## Opening Problem (7 minutes)

On the board: two invented market stalls each record how far off their daily bread order was (loaves ordered minus loaves wanted), over four days.

| Day | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Stall A | +3 | −3 | +3 | −3 |
| Stall B | 0 | +1 | 0 | −1 |

Ask: *Which stall's ordering was further off?* Pairs, two minutes.

- "Both average 0, so they're equally good." Ask: was stall A ever close? (Never: 3 loaves off every day.)
- "A, because its numbers are bigger." Yes — and ask how to make that into one number. (Average the sizes: A 3, B 0.5.)

Name the tool: mean error size. Then: "SST adds a claim about errors in different places being combined over time. Today: what can our tool show about that?"

## Mini-Lesson (11 minutes)

Script: "Pell, the Radio Kestrel host, also announces at the Sunday farmers' market and hosts the community-hall quiz night on Wednesdays. The radio occasions are his Saturday request shows 10–13. Each setting has its own coder. All codes are on the feedback scale −3 to +3, a classroom convention, not a manuscript value. ε is the code minus Pell's stated expectation."

Pell's three-context table (printout):

| Context (coder) | Occasion | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Radio, Saturday request shows 10–13 (station archivist) | Stated expectation | +1 | +1 | 0 | +1 |
| | Code | 0 | +1 | +1 | +1 |
| Market (market organiser) | Stated expectation | −1 | 0 | 0 | +1 |
| | Code | +1 | +1 | +1 | +1 |
| Quiz night (hall secretary) | Stated expectation | +1 | +1 | +1 | 0 |
| | Code | +1 | +1 | 0 | +1 |

### Worked example

Radio:
- ε = code − stated expectation: 0 − 1 = −1; 1 − 1 = 0; 1 − 0 = 1; 1 − 1 = 0. So ε = −1, 0, 1, 0.
- |ε| = 1, 0, 1, 0. Sum 2. Count 4. Mean error size = 2 ÷ 4 = 0.5.
- Signed mean = (−1 + 0 + 1 + 0) ÷ 4 = 0. The signed mean says radio feedback was, on average, as approving as expected; the mean error size says he was still half a point off per show.

Stated answer: radio mean error size 0.5; signed mean 0.

### Non-example

"Pell's mean error size was 1 at the market and 0.5 on radio and at quiz night, so the market feedback was integrated into his radio and quiz-night roles." This uses SST's word but the numbers cannot carry it: each mean is computed inside one context. Nothing in three side-by-side averages shows feedback from one context affecting another. A difference between contexts is a difference, not a combination.

## Workshop (20 minutes)

### Guided practice

Market and quiz night, together, using the same three lines (ε, |ε|, mean).

- Market: ε = 1 − (−1) = 2; 1 − 0 = 1; 1 − 0 = 1; 1 − 1 = 0. ε = 2, 1, 1, 0. Mean error size = 4 ÷ 4 = 1. Signed mean = 1 (every error ≥ 0: market feedback was more approving than he said he expected, every time but the last).
- Quiz night: ε = 0, 0, −1, 1. Mean error size = 2 ÷ 4 = 0.5. Signed mean = 0.

Then the week-order table (printout): occasions happened in the order radio (Saturday) → market (Sunday) → quiz night (Wednesday) each week, for four weeks. Ask: "If market feedback were carried into the other contexts, what might a reader look for?" Let students suggest: Pell's stated expectations on radio and quiz night rising after the market's approving surprises. Look: radio expectations +1, +1, 0, +1; quiz night +1, +1, +1, 0 — no rise.

Write the bounded conclusion together (frame on the printout):

"In this record, Pell's mean error size was 0.5 on radio, 1 at the market and 0.5 at quiz night; market feedback was more approving than he said he expected. The per-context numbers do not show whether feedback from one context was integrated into another (SST 3.4). His stated expectations elsewhere did not rise after the market's approving feedback; SST does not say how integration would show in stated expectations, so this is indeterminate for 3.4, not evidence against it."

### Independent application

Dov, Larch Hill Choir, in three contexts (printout; ε values given, coded on the feedback scale, classroom convention, not a manuscript value):

| Context | ε, occasions 1–4 |
|---|---|
| Alto sectional | 1, −1, 0, 2 |
| Full choir | 0, —, −1, −2 |
| Village fete | −1, 0, 0, 1 |

Students: (a) compute the mean error size for each context; (b) write a two-sentence bounded conclusion about what the numbers show and do not show about temporal integration; (c) write one status sentence for 3.4's neural claim using 5.1.

Expected answer:
- (a) Sectional (1 + 1 + 0 + 2) ÷ 4 = 1. Full choir (0 + 1 + 2) ÷ 3 = 1 (the missing value is left out; counting it as 0 would give 0.75, which is wrong). Fete (1 + 0 + 0 + 1) ÷ 4 = 0.5.
- (b) Example: "Dov's mean error size was 1 in sectionals and full choir and 0.5 at the fete. These side-by-side numbers do not show whether feedback in one context was carried into another, which is what SST 3.4 proposes."
- (c) Example: SST 3.4 says "The lateral entorhinal cortex is implicated in such temporal integration processes", citing a study we have not seen; SST 5.1 says the model "has not yet been validated through direct neural tracing studies".

## Discussion (8 minutes)

1. "Radio's signed mean is 0. Can we say Pell had no prediction error on radio?"
   *Expected reasoning:* No: errors of −1 and +1 cancelled. The mean error size (0.5) shows he was off on average.
   *Common wrong answer:* "Zero means accurate."
   *Response:* Use stall A from the opening.
2. "What kind of record would bear on 3.4's claim?"
   *Expected reasoning:* A time-ordered record across contexts that asks whether feedback in one context is followed by changes in another — for example, whether expectations in all contexts move after a run of strong feedback in one. Strong answers add that SST does not specify the expected pattern, so the reader must state what they are looking for and label it as their inference.
   *Common wrong answer:* "More occasions in each context."
   *Response:* More occasions inside each context still give per-context summaries; ask what would have to be recorded between contexts, in time order.
3. "SST 3.4 names a brain region and cites a study. Isn't that evidence?"
   *Expected reasoning:* It is a claim with a citation. The study was not supplied, so we have not checked it; SST 5.1 says SST "has not yet been validated through direct neural tracing studies". SST 5.0's "empirically grounded" sits beside that. A status sentence reports both.
   *Common wrong answer:* "A brain region makes it scientific."
   *Response:* What did the manuscript itself say about its testing status?

## Exit and Close (4 minutes)

**Exit ticket**

Ilse's errors as club treasurer (invented, feedback scale, classroom convention): −2, —, 1, 0.

1. Compute the mean error size.
2. What would the answer be if the missing value were wrongly counted as 0?
3. One sentence: does this number show anything about temporal integration?

**Answers**

1. (2 + 1 + 0) ÷ 3 = 1.
2. 3 ÷ 4 = 0.75.
3. No: it summarises one context; integration concerns feedback being carried across contexts over time (SST 3.4).

Close: "Every limit today came from our records. Next lesson the limits come from SST itself: section 5 lists what the manuscript says it lacks, and we match each limitation to the conclusion it blocks."

## Support and extension

- Support: give students a three-line strip for each context — "ε: ___ · |ε|: ___ · sum ÷ count: ___" — with the count box separate, so a missing value is visibly dropped from the count.
- Support: for the bounded conclusion, the printed frame has three slots: what the numbers are, what they do not show, why (3.4's wording).
- Extension: invent a four-week, two-context record (your own numbers) in which a reader would say "the radio feedback seems to be carried into the market", state exactly what pattern you built in, and then name one rival explanation for that pattern that has nothing to do with integration.

## Homework notes

Homework 21 (Fenwick Chess Club: Teodor in three contexts).

- Task 1 (2 points): away-match announcing (0 + 1 + 1 + 0) ÷ 4 = 0.5; junior coaching (2 + 1 + 0) ÷ 3 = 1, missing value left out (not 0.75); newsletter (1 + 0 + 0 + 1) ÷ 4 = 0.5. 2 points for all three correct with the missing value handled; 1 point if one is wrong or the missing value is counted as 0.
- Task 2 (2 points): a bounded conclusion naming what the numbers show (coaching had the largest mean error size) (1) and that side-by-side summaries do not show feedback carried across contexts, with 3.4 cited (1).
- Task 3 (1 point): a status sentence quoting or closely tied to SST 3.4's neural claim and citing SST 5.1's "has not yet been validated through direct neural tracing studies"; mentions that the cited study was not supplied or not checked.
