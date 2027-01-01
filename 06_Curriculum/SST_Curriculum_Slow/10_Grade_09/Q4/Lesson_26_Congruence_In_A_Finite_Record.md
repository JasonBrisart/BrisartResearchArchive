# Lesson 26 — Congruence in a Finite Record
**Grade 9** · The SST Proposal · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | When may we call part of a finite record "congruent", and what can no finite record show? |
| **By the end** | Students apply a labelled threshold to an error record, locate a congruent run (or show there is none), show how the verdict changes with the threshold, and explain why no finite record shows the B.3 stability criterion. |
| **Source** | SST 2.5 Synchronization Stabilization · SST Appendix A: Defined Terms and Concepts · SST Appendix B.3 Stability Criterion · SST 5.5 Boundary Conditions and Pathological States |
| **Before** | [Lesson 25 — Does the Formula Say What the Prose Says?](Lesson_25_Does_The_Formula_Say_What_The_Prose_Says.md) |
| **After** | [Lesson 27 — Clinical Sections as Claims](Lesson_27_Clinical_Sections_As_Claims.md) |
| **Student material** | [Printout](Printouts/Lesson_26_Printout.md) · [Homework](Homework/Lesson_26_Homework.md) |
| **Materials** | Printout (2.5, Appendix A and B.3 quotations; Pell's five-step error record from Lesson 14; Nadia's error record; Dov's blank five-step table; Ilse's seven-step error record; threshold comparison table) |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Since Lesson 13 the class has said only ‘the error shrank in this run’. Today the manuscript's own word for the end of the loop, *synchronized*, comes in, and with it a problem.

What the manuscript says, in three places:

- SST 2.5: "Once simulations and feedback reach high congruence, the identity simulation becomes synchronized." It does not say how high "high" is.
- SST Appendix A defines synchronization stabilization as "The state achieved when internal simulations consistently match external feedback, resulting in a low-error, emotionally reinforced identity pattern". It does not say how many matches make "consistently".
- SST Appendix B.3: "When the prediction error approaches zero over successive iterations", written as the limit of ε_t as t goes to infinity, "the simulation is said to be synchronized, and the identity enters a stable attractor state."

B.3 is a statement about where the error goes as the steps continue without end. Any record a person can hold has a last row. Five small errors, or fifty, are compatible with the error approaching zero and also with it jumping back up at step fifty-one. So no finite record can show that B.3's criterion is met. This is source tension 10. The manuscript adds, in SST 5.5, that the model "has not yet been formally tested under conditions of identity disruption", and that "Investigating how simulation loops break down or become maladaptive in these contexts is a critical direction for future empirical validation". So, by its own account, it reports no test of what happens to the loop under the conditions 5.5 names. Grade 11 develops this tension; today it is disclosed and used.

To talk about finite records at all, the class needs its own rule, labelled as such.

**Congruent run** (term taught today): classroom convention: three or more consecutive steps with |ε_t| ≤ 0.5.

Both numbers in it (three steps; 0.5) are classroom conventions, not manuscript values. A different class could choose |ε_t| ≤ 0.25, and the same record would then get a different verdict. That is the point to make visible, not to hide.

Other conventions in use: feedback scale −3 to +3, f(S) = S, α = 0.5 (classroom conventions, not manuscript values).

**The misunderstanding this lesson prevents:** ‘A run of small errors shows the character is synchronized in SST's sense.’ A congruent run is a description of a finite stretch of a record under our threshold. B.3's synchronization is a claim about a limit that no record reaches. The lesson also revisits misconception M5: the 0.5 threshold looks official because it is used, but it is ours.

## Opening Problem (7 minutes)

Write Pell's error record from Lesson 14 on the board (printout, Opening problem): ε = −2, −1, 0.5, 0.25, 0.125 for his Sunday request show, weeks 1–5.

Ask: *Is Pell synchronized? Answer yes, no or cannot tell, with one reason.* Two minutes alone, then take answers.

- **‘Yes, the error is tiny by the end.’** Ask: tiny compared with what? Who chose that line? Record the answer as ‘depends on a threshold’.
- **‘No, ε never reached 0.’** Point out that B.3 does not ask for ε = 0 at some step; it asks about the error approaching zero "over successive iterations". Record as ‘depends what synchronized means’.
- **‘Cannot tell, there are only five weeks.’** This is the strongest answer. Ask the student to hold the reason; the Mini-Lesson makes it exact.

## Mini-Lesson (11 minutes)

Teacher script, in short:

- ‘Read B.3 with me. 'Approaches zero over successive iterations.' The formula writes t going to infinity. That means: keep going, and the error keeps closing in on zero, forever.’
- ‘How many rows does Pell's record have? Five. Could a record ever have infinitely many? No. So no record can *show* B.3. This is a feature of the definition, not of Pell.’
- ‘SST 2.5 and Appendix A use 'high congruence' and 'consistently match' without numbers. To describe a finite record we need numbers, so we choose them and label them: a congruent run is three or more consecutive steps with |ε_t| ≤ 0.5, classroom convention, not a manuscript value.’
- ‘|ε_t| means the size of the error, ignoring its sign. |−0.5| = 0.5, which counts, because the rule says 'less than or equal to'.’

### Worked example

Pell, Sunday request show, weeks 1–5 (computed in Lesson 14 with S_1 = 2, F = 0, 0, 1, 1, 1, α = 0.5, f(S) = S, all classroom conventions).

| t | ε_t | \|ε_t\| | \|ε_t\| ≤ 0.5? |
|---|---|---|---|
| 1 | −2 | 2 | no |
| 2 | −1 | 1 | no |
| 3 | 0.5 | 0.5 | yes |
| 4 | 0.25 | 0.25 | yes |
| 5 | 0.125 | 0.125 | yes |

Steps 3, 4 and 5 are three consecutive ‘yes’ rows. **Answer:** under the classroom convention, Pell's record contains a congruent run at steps 3–5. Bounded sentence: *Under our convention (|ε_t| ≤ 0.5 for three consecutive steps), weeks 3–5 of Pell's Sunday show form a congruent run; this record, which ends at week 5, cannot show that the error approaches zero as B.3 requires.*

### Non-example

Nadia, five Saltgate tours in November, ε = 0.5, −0.5, 1, 0.25, 0. A student writes: *‘Four of Nadia's five errors are 0.5 or less, so she has a congruent run and is synchronized.’* Two things are wrong. First, the ‘yes’ rows are steps 1, 2, 4, 5; step 3 (|1| = 1) breaks them into two runs of two, so there is no run of three consecutive steps. Counting ‘yes’ rows is not the same as finding consecutive ones. Second, even a real congruent run would not show B.3's synchronization.

## Workshop (20 minutes)

### Guided practice

Dov, Larch Hill Choir section leader. The choir librarian codes the section's response on the feedback scale. S_1 = −1, F = 0 at all five of his February rehearsals, α = 0.5, f(S) = S (classroom conventions). Fill the table together, one row at a time, then the last column. Support: the pre-headed table in the printout, and the starter *‘The 'yes' rows are … ; the longest unbroken stretch is steps … to …’*.

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} | \|ε_t\| ≤ 0.5? |
|---|---|---|---|---|---|---|---|
| 1 | −1 | −1 | 0 | 1 | 0.5 | −0.5 | no |
| 2 | −0.5 | −0.5 | 0 | 0.5 | 0.25 | −0.25 | yes |
| 3 | −0.25 | −0.25 | 0 | 0.25 | 0.125 | −0.125 | yes |
| 4 | −0.125 | −0.125 | 0 | 0.125 | 0.0625 | −0.0625 | yes |
| 5 | −0.0625 | −0.0625 | 0 | 0.0625 | 0.03125 | −0.03125 | yes |

Answer: a congruent run at steps 2–5 (step 2 counts because 0.5 ≤ 0.5). Then ask: in this invented run the error halves every step. Does that show B.3? Expected: no. The table shows five steps; the halving is a property of our fixed F and fixed α, and a sixth rehearsal coded −2 would produce ε_6 = −1.96875, breaking the pattern. Nothing in the record guarantees what comes next.

### Independent application

Ilse, Harrow Point Rowing Club, her seven November outings. The coach's coded record gives ε = 0, 0.5, −1, 0.25, −0.25, 0.5, 1. Students:

(a) mark each step against |ε_t| ≤ 0.5 and state any congruent run;
(b) redo the marking with the rival convention |ε_t| ≤ 0.25 and state any congruent run;
(c) write one bounded sentence that names the convention used, the run (or none), and what the record cannot show.

Expected answer:

| t | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| \|ε_t\| | 0 | 0.5 | 1 | 0.25 | 0.25 | 0.5 | 1 |
| ≤ 0.5? | yes | yes | no | yes | yes | yes | no |
| ≤ 0.25? | yes | no | no | yes | yes | no | no |

(a) Congruent run at steps 4–6 (steps 1–2 are only two). (b) With |ε_t| ≤ 0.25 there is no run of three: the longest stretch is steps 4–5. (c) For example: *Under the classroom convention |ε_t| ≤ 0.5, Ilse's outings 4–6 form a congruent run, which disappears under |ε_t| ≤ 0.25; outing 7's error of 1 shows the run did not continue, and no seven-step record can show the error approaching zero as B.3 defines synchronization.*

## Discussion (8 minutes)

1. ‘If Pell's Sunday record went on for fifty more weeks, all with tiny errors, then we could say B.3 is met.’
   *Expected reasoning:* Strong answer: no; fifty-five steps are still finitely many, and B.3 is about the error approaching zero as t goes to infinity. More data can make a long congruent run, which is worth reporting, but never shows the limit.
   *Common wrong answer:* ‘Yes, fifty is enough.’
   *Response:* Ask what number would be enough and where the manuscript gives it. It does not.
2. Ilse's record has a congruent run under 0.5 and none under 0.25. Which verdict is correct?
   *Expected reasoning:* Strong answer: neither is "correct" in SST's terms, because SST gives no threshold. Each verdict is correct *for its stated convention*, which is why the convention must be written into the conclusion.
   *Common wrong answer:* ‘0.5, because that's the one we use.’
   *Response:* Use misconception M5: ask for the section where 0.5 appears. It appears in none.
3. SST 5.5 says the model "has not yet been formally tested under conditions of identity disruption". What does that add to today's problem?
   *Expected reasoning:* Strong answer: even if a long run of small errors were recorded, the manuscript reports no test of the loop "under conditions of identity disruption" (SST 5.5). Saying that this is where a "stable attractor state" (B.3) would most be put to the test is our inference, and should be labelled as ours. The manuscript names this as untested; we report it as untested.
   *Common wrong answer:* Treating 5.5 as a statement about a kind of person.
   *Response:* 5.5 is a sentence about what the manuscript has not done; we discuss it as a claim about the text and apply it to no one.

## Exit and Close (4 minutes)

**Exit ticket**

1. ε = 0.5, 0.75, 0.25, −0.5, 0. Using the classroom convention, is there a congruent run? Where?
2. In one sentence: why can no finite record show the B.3 stability criterion?
3. Where in SST does the number 0.5 in our convention come from?

**Answers**

1. Yes: ‘yes’ rows are steps 1, 3, 4, 5; step 2 (|0.75|) breaks the first; steps 3–5 are a congruent run.
2. B.3 requires the error to approach zero "over successive iterations" as t goes to infinity, and a finite record stops at its last step, so it cannot show what happens after that.
3. Nowhere: it is a classroom convention, not a manuscript value.

Close: ‘We now have one honest way to describe a finite record and one plain sentence about what it cannot show. Tomorrow we turn to the sections of SST that are about clinical conditions, and we study them the same way: as claims, with their status, applied to no one.’

## Support and extension

- **Support:** give students a ruler-sized strip with a window three rows tall; they slide it down the ‘yes/no’ column and stop when all three rows read ‘yes’. This makes ‘consecutive’ physical.
- **Support for |ε_t|:** add an |ε_t| column before the yes/no column on every table (the printout does this for the worked example and guided practice).
- **Extension:** with S_1 = 2, F = 0 throughout and α = 0.5 (classroom conventions), the error halves every step: ε_t = −2, −1, −0.5, −0.25, … Find the first step at which |ε_t| ≤ 0.01. (Answer: |ε_t| = 2 × 0.5^(t−1); 2 × 0.5^7 = 0.015625 at t = 8 and 2 × 0.5^8 = 0.0078125 at t = 9, so step 9.) Then explain why this invented pattern, however long you compute it, is a property of the fixed numbers we chose rather than evidence about any system.

## Homework notes

New invented case: Linnet, the new ringing master at St Aldric's bell tower; the tower captain codes the band's response on the feedback scale. Conventions: feedback scale, f(S) = S, α = 0.5, congruent run threshold (all classroom conventions).

- **Task 1 (2 points).** S_1 = 2, F = 1, 1, 1, 1. ε = −1, −0.5, −0.25, −0.125; ΔS = −0.5, −0.25, −0.125, −0.0625; S_2..S_5 = 1.5, 1.25, 1.125, 1.0625 (1 point for the table, error carried forward allowed). Congruent run at steps 2–4 (|−0.5| counts) (1 point).
- **Task 2 (1 point).** ε = 0.5, 1, 0.5, −0.5, 0.75: ‘yes’ rows are steps 1, 3, 4; step 2 and step 5 break them; steps 3–4 are only two. No congruent run.
- **Task 3 (2 points).** The newsletter line says Linnet is synchronized because her last three errors were 0.25, 0 and −0.25. What the record shows (1 point): under the classroom convention these three steps form a congruent run. What it cannot show (1 point): that the error approaches zero over successive iterations as B.3 requires, since the record ends; the threshold is ours, not SST's. Mentioning 5.5 is creditworthy but not required.
