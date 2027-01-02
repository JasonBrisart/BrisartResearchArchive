# Lesson 11 — When Subtraction Is Not Allowed
**Grade 9** · The SST Proposal · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | When can an error not be computed from a record? |
| **By the end** | Students inspect a record before computing, name the flaw (incompatible scales, reversed coding, missing value), and either repair it with a stated step or refuse the subtraction with a reason; they write missing values as "—" and average only the errors that exist. |
| **Source** | SST Appendix B: Symbolic Loop Formalism — B.1 Core Loop Variables; B.2 Loop Dynamics (step 2, Error Calculation) |
| **Before** | [Lesson 10 — Computing Prediction Error](Lesson_10_Computing_Prediction_Error.md) |
| **After** | [Lesson 12 — The Function Nobody Specified](Lesson_12_The_Function_Nobody_Specified.md) |
| **Student material** | [Printout](Printouts/Lesson_11_Printout.md) · [Homework](Homework/Lesson_11_Homework.md) |
| **Materials** | Printout (pre-flight checklist, Records A, B and C, Fenwick record D, Larch Hill record E, exit ticket); feedback scale card from Lesson 10 |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

ε_t = F_t − F̂_t (SST Appendix B.1) is a subtraction, and a subtraction is only meaningful when both numbers measure the same thing in the same units in the same direction. B.1 cannot guarantee that for us: it says F̂_t is "Predicted emotional feedback at time t" and F_t is "External emotional feedback sampled at time t" but gives no scale for either. Whoever builds a record must make them comparable, and whoever reads a record must check that they are before computing.

Two terms are taught today:

- **compatible scales** — Two values are on compatible scales when they measure the same thing, in the same units, in the same direction; only then may one be subtracted from the other.
- **missing value** — A value the record does not contain; it is written "—" and never replaced by 0.

Three flaws, three different responses:

| Flaw | What it looks like | Response |
|---|---|---|
| Incompatible scales | prediction in stars 1–5, feedback on −3..+3 | **Refuse.** No subtraction. Say what the record would need. |
| Reversed coding | feedback coded with +3 = disapproving, prediction with +3 = approving | **Repair, and say so.** Recode one column (multiply by −1), state the recoding, then subtract. |
| Missing value | a row with no F or no F̂ | **Keep the gap.** Write "—" for that ε; compute any summary from the rows that exist and say how many. |

Why not convert stars to the −3..+3 scale? Because any conversion (for example 1 star = −2 … 5 stars = +2) is a new rule nobody in the record chose. It might be a sensible classroom convention, but then it must be declared and its result reported as depending on it. Today's rule for Grade 9: if the record does not give a conversion, do not invent one; refuse and say what is missing.

Why not write 0 for a missing value? Because on our scale 0 is a *value*: neutral feedback. A lost recording is not neutral feedback; it is no feedback in the record. Writing 0 invents an observation, and it changes every average that includes it.

**The misunderstanding this lesson prevents (M3):** "a missing or unknown value counts as 0 (or as disapproval)."

## Opening Problem (7 minutes)

On the board:

> Fenwick Chess Club (invented). Before tournament 1, Teodor rated the response he expected from players at **4 stars out of 5**. The club secretary coded the players' actual response at **−1** on the −3..+3 scale.
> A club member writes: ε_1 = −1 − 4 = −5, "so Teodor was badly off".

Ask: "Is the member's error right?" (2 minutes alone, 2 in pairs, 3 whole class.)

Likely answers and what to do:
- "Yes, −1 − 4 = −5." The arithmetic is right; ask what "4 stars" and "−1" each measure. How far apart are 4 stars and −1? Nobody can say without a rule linking them.
- "4 stars is like +1 or +2, so the error is about −2 or −3." Good instinct, but ask who chose that conversion. Record it on the board as "a conversion we invented"; the Mini-Lesson treats that as a declared choice at most.
- "You can't subtract stars from scale points." Strong. Ask what the record would need (both values on one scale, or a stated conversion).

## Mini-Lesson (11 minutes)

Script:

> Before you compute an error, run a pre-flight check. Three questions. One: same thing? Is F̂ a prediction of the same response that F codes? Two: same scale and direction? Same units, and does + mean approving in both columns? Three: both present? If any F or F̂ is missing, that row has no error.
>
> If question 1 or the scale part of question 2 fails, refuse: write "not computable" and what is missing. If only the direction fails, repair by recoding one column and write down that you did. If question 3 fails, write a dash and leave it.

### Worked example

Record C (invented): Harrow Point Rowing Club, Ilse's June outings 1–4. The coach's recording of outing 4 was lost.

| t (outing) | F̂_t | F_t | ε_t |
|---|---|---|---|
| 1 | 1 | 0 | 0 − 1 = −1 |
| 2 | 1 | 1 | 1 − 1 = 0 |
| 3 | 0 | 1 | 1 − 0 = 1 |
| 4 | 1 | — (recording lost) | — |

Pre-flight: same thing (yes), same scale and direction (yes, both −3..+3, + = approving), both present (no, at outing 4). So ε_4 = —.

Mean error of the outings that have one: (−1 + 0 + 1) ÷ 3 = 0 ÷ 3 = 0, "over 3 of 4 outings".

### Non-example

The same record with the lost recording typed in as 0: ε_4 = 0 − 1 = −1, and the "mean error over 4 outings" becomes (−1 + 0 + 1 − 1) ÷ 4 = −1 ÷ 4 = −0.25. The calculation is tidy but it reports an outing where the crew was coded neutral and Ilse was 1 point off, which nobody observed. The difference between 0 and −0.25 is produced entirely by a value that does not exist.

## Workshop (20 minutes)

### Guided practice

Do Records A and B together, using the pre-flight checklist printed on the printout (*Same thing? · Same scale and direction? · Both present? · Decision · Result*).

**Record A** (invented): Fenwick Chess Club, Teodor, first-season tournaments 1–3. Expectation in stars 1–5; feedback on −3..+3.

| t | F̂_t (stars 1–5) | F_t (−3..+3) |
|---|---|---|
| 1 | 4 | −1 |
| 2 | 3 | 0 |
| 3 | 5 | 2 |

Expected: same thing, yes; same scale, **no**. Decision: refuse. Result: "ε not computable for any tournament: expectation and feedback are on different scales and the record gives no conversion. It would need both on one scale, or a stated conversion rule declared as a convention."

**Record B** (invented): Saltgate Lighthouse Museum, Nadia, July tours 1–3. Nadia's expectation is on the usual scale (+3 = strongly approving). The volunteer coordinator's sheet, at the top, says: "+3 = visitors strongly bored, −3 = visitors strongly engaged".

| t | F̂_t (+3 = approving) | F_t as written (+3 = bored) |
|---|---|---|
| 1 | 1 | −2 |
| 2 | 2 | 0 |
| 3 | 0 | 1 |

Expected: same thing, yes (both describe the visitors' response, assuming "engaged" is the approving end); same scale, yes; same direction, **no**. Decision: repair. Recode F by multiplying by −1: F = 2, 0, −1. Then ε = 2 − 1 = 1; 0 − 2 = −2; −1 − 0 = −1. Result: "ε = 1, −2, −1, after recoding the coordinator's column so that + = approving." Without the repair a student would get −3, −2, 1: two of three errors with the wrong sign or size.

Point out the assumption in Record B: we are treating "engaged" as the approving end. That is a reading of the record, and the result sentence should say so.

### Independent application

**Record D** (invented): Fenwick Chess Club, Teodor, first-season tournaments 4–7.

| t | F̂_t | F_t | Note in the record |
|---|---|---|---|
| 4 | 1 | 2 | |
| 5 | 0 | — | secretary absent; no code |
| 6 | 2 | 1 | |
| 7 | — | 0 | Teodor wrote no expectation |

**Record E** (invented): Larch Hill Choir, Dov, two rehearsals in January of his second year (numbered 1–2). Dov's expectation: "the altos will clap about 3 times when I give the note". The choir librarian's code for the altos' response: +1.

Tasks: (a) run the pre-flight check on D, compute every ε that exists and the mean of the existing errors; (b) a club member says the mean for D is 0 because "the two blanks count as nothing happening". Say what is wrong in one sentence. (c) Decide for Record E: compute, repair or refuse? Give the reason.

Expected answers: (a) ε_4 = 2 − 1 = 1; ε_5 = —; ε_6 = 1 − 2 = −1; ε_7 = —. Mean over the 2 tournaments that have an error: (1 + (−1)) ÷ 2 = 0. (b) The blanks are not "nothing happening"; they are values the record does not contain. Writing 0 for F_5 would give ε_5 = 0 − 0 = 0 by accident, and writing 0 for F̂_7 would give ε_7 = 0 − 0 = 0: the mean would be 0 ÷ 4 = 0 again, but only by coincidence, and it would claim four observations where there are two. (Accept any answer that says blanks are not zeros and the count of observations would be wrong.) (c) Refuse: "number of claps" is a count, not a code on the −3..+3 scale; they are not the same units. The record would need Dov's expectation on the librarian's scale.

Note for the teacher: in (b) the zero-filled mean happens to equal the correct mean. Use that: the numbers agree here, but the claim ("over 4 tournaments") is false. A method that is right only by coincidence is still wrong.

## Discussion (8 minutes)

1. "In Record B we multiplied by −1. In Record A we refused. Why not 'repair' Record A too?"
   *Expected reasoning:* Strong: reversing direction is a fact stated on the coordinator's sheet; the repair uses only information in the record. Converting stars to scale points needs a rule nobody gave; any rule we pick becomes part of the result.
   *Common wrong answer:* "Because stars are harder."
   *Response:* It is not difficulty, it is where the rule comes from.
2. "Could a silent audience be coded 0 instead of '—'?"
   *Expected reasoning:* Strong: yes, if the coder *observed* a silent audience and judged it neutral, 0 is a value. "—" is for when nothing was coded. The question is whether an observation exists, not whether the audience made noise.
   *Common wrong answer:* "Silence always means 0" or "silence means disapproval".
   *Response:* Both are claims about what silence meant; only the coder's code tells us, and the coder may not have been there.
3. "Does SST say how to handle missing feedback?"
   *Expected reasoning:* Strong: no. B.2 says "At each time step t, the system performs the following" (SST Appendix B.2) and assumes F_t exists at every step. Handling gaps is our rule.
   *Common wrong answer:* "B.2 says to skip them."
   *Response:* Ask them to find the sentence; it is not there.

## Exit and Close (4 minutes)

**Exit ticket**
1. F̂ = 2 (on −3..+3), F = "4 out of 10" (a different rating sheet). Compute, repair or refuse?
2. Errors: 1, —, −1, 2. Give the mean of the errors that exist and say over how many steps.
3. Why is "—" not the same as 0 on our scale?

**Answers**
1. Refuse: different scales, no conversion given. 2. (1 − 1 + 2) ÷ 3 = 2 ÷ 3; accept "2/3 over 3 steps" (as a fraction; the decimal does not terminate). 3. On our scale 0 is a value meaning neutral feedback; "—" means no value was recorded.

Close: "Every error so far came from a stated expectation. Next lesson the prediction must come from the simulation itself, through a rule B.2 names but never writes down."

## Support and extension

- **Support:** students who rush to compute fill the pre-flight columns before they may write any ε. Give a highlighter for column headings: if the two headings name different scales, stop.
- **Support:** for the recoding step, write each recoded value next to its original with an arrow (−2 → 2) so the change is visible.
- **Extension:** Record A could be rescued by a declared conversion. Propose one (for example 1 star = −2, 2 = −1, 3 = 0, 4 = +1, 5 = +2), compute ε under it (tournament 1: −1 − 1 = −2; 2: 0 − 0 = 0; 3: 2 − 2 = 0), then propose a second plausible conversion that gives different errors (for example 1 star = −3, 2 = −1.5, 3 = 0, 4 = 1.5, 5 = 3, giving −2.5, 0, −1). Write what the disagreement shows about reporting a conversion as a classroom convention.

## Homework notes

Homework: Brackenfield Allotment Society (invented); Maren, the new plot-allocation secretary; the society's treasurer codes members' response.

- Task 1 (1 point): Record A refuse: Maren's expectation is a count of thank-you notes; the treasurer's code is on −3..+3. Decision and reason both needed for the point.
- Task 2 (2 points): Record B: recode the treasurer's column (+3 = annoyed) by multiplying by −1: F = 2, −1 (1). Then ε = 2 − 1 = 1 and −1 − 2 = −3 (1). Without recoding the errors would be −3 and −1.
- Task 3 (2 points): Record C: ε = 1, —, −1, 0 (1); mean of existing errors = (1 − 1 + 0) ÷ 3 = 0, over 3 meetings (1). A mean over 4 with a 0 for the gap (ε_2 = 0 − 1 = −1, mean −1 ÷ 4 = −0.25) earns 0 for the mean.
