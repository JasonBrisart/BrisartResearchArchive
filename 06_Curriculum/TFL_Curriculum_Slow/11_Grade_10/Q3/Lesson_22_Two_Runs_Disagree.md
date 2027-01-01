# Lesson 22 — Two Runs Disagree

**Grade 10** · The Gate and the Commitments · **Quarter 3** · **50 minutes**

| | |
|---|---|
| **Question** | Why might a second class get different results with "the same" method? |
| **By the end** | Students diagnose a disagreement between two Gate Box datasets in a fixed order — compare protocols, check records against the rules, re-score on a common outcome definition — and then judge whether what remains is larger than the variation chance alone produces in samples of that size. |
| **Source** | No new manuscript content; method work on a classroom model. Core 4.6 Scope of Empirical Specification leaves the observational scheme open, which is exactly why two renderings can differ in how they count. |
| **Before** | [Lesson 21 — Results Before Interpretation](Lesson_21_Results_Before_Interpretation.md) |
| **After** | [Lesson 23 — What the Model Cannot Show](Lesson_23_What_The_Model_Cannot_Show.md) |
| **Student material** | [Printout](Printouts/Lesson_22_Printout.md) · [Homework](Homework/Lesson_22_Homework.md) |
| **Materials** | Printout (the Class 10F dataset with faces and 10F's recorded counts; the Class 10C summaries and 5-run block means; Team Plover's five runs; a diagnosis frame); Lesson 21 printout for the 10C runs; calculators. |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

**Replication** is running the same method again, by other people or at another time, to see whether the results agree. When results disagree, the tempting conclusion is that one class "got it wrong" or that the model is unreliable. Usually neither is true. There are three different sources of disagreement, and they must be checked in order, because the later checks only make sense once the earlier ones are done:

1. **Protocol difference** — the two methods were not actually the same (start values, outcome definition, cap, stop rule). Found by comparing protocols line by line and by recomputing counts from the recorded faces.
2. **Recording error** — the method was the same but runs were recorded wrongly. Found by checking each run's faces against the rules card.
3. **Chance** — the method and records are fine, and dice simply vary. Judged last, by comparing the remaining difference with how much results of that sample size vary within one dataset.

This order of checks, with its yardstick, is a **comparison procedure** — the third thing Core 4.6 says the account leaves open ("does not fix a single observational scheme, exclusion logic, or comparison procedure"). Because the manuscript fixes none, the class fixes this one and uses it every time, rather than choosing how to compare after seeing which comparison looks best.

Today's invented data: **Class 10F** says it used the Gate Box rules card and reports start-5 and start-8 means of 1.3 and 4.1 rolls — well below 10C's 2.2 and 5.3. Its record shows faces, and the faces reveal that 10F did not count the roll on which E fell below 4. Re-scored on 10C's definition (add 1 to every count, which is valid because no 10F run reached the 30-roll stop), 10F's means become 2.3 and 5.1 — within 0.1 and 0.2 of 10C.

Then a harder case: **Team Plover** did five start-5 runs with 10C's protocol and got a mean of 3.6. Every run checks out against the rules, and they counted the crossing roll. The yardstick for chance comes from 10C itself: split 10C's 20 start-5 runs into four blocks of five, and the block means are 2.0, 2.2, 1.8 and 2.8. Plover's 3.6 is higher than any of them — but five runs is a small sample. (Teacher information, computed exactly from the rules: about 1 in 20 sets of five start-5 runs has a mean of 3.6 or more.) The honest diagnosis is "no protocol or recording difference found; chance in a small sample is plausible; more runs would tell."

The misunderstanding this lesson prevents is a replication form of *"if I could run it, anyone can"*: assuming that two classes using one rules card used one method.

## Opening Problem (7 minutes)

Put up the two reports:

| | Class 10C | Class 10F |
|---|---|---|
| Start-5 mean (20 runs) | 2.2 rolls | 1.3 rolls |
| Start-8 mean (20 runs) | 5.3 rolls | 4.1 rolls |
| Method statement | "Gate Box rules card" | "Gate Box rules card" |

Ask: **"Both classes say they used the same rules. List every reason you can think of for the difference."** (3 minutes in pairs, then collect.)

Likely answers and what to do with each — write them in three columns on the board as they come, without naming the columns yet:

- "They counted differently" / "different start values" / "they forgot the cap" → *protocol difference*.
- "They made mistakes moving the counter" / "wrote numbers in the wrong column" → *recording error*.
- "Dice are random" / "they were unlucky" → *chance*.
- "10F's dice were loaded" → a fair suggestion; it would show up as unusual face frequencies in the record. Park it under recording/materials, and note that it can be checked too.

Then name the columns and say: today we check them in this order, left to right.

## Mini-Lesson (11 minutes)

*Script, in short steps.*

"**Replication** is running the same method again, by other people or at another time, to see whether the results agree. 'The same method' is the catch. Before asking whether results agree, check the methods are the same."

"Order of checks. One: compare the protocols — especially the outcome definition. Two: check the records — recompute a few counts from the faces. Three: if a definitional difference turns up, re-score one dataset on the other's definition. Only then, four: is what remains bigger than chance?"

"For chance we need a yardstick: how much do results vary *within* one dataset when nothing differs? Split 10C's 20 start-5 runs into blocks of five: the block means are 2.0, 2.2, 1.8, 2.8. That spread — a whole roll between the lowest and highest — is what chance does to five-run means under one method."

### Worked example

Class 10F, start 5 (printout). Look at three runs:

| 10F run | Faces | E after each roll | 10F's count |
|---|---|---|---|
| 2 | 4 | 3 | 0 |
| 12 | 3, 3 | 4, 3 | 1 |
| 13 | 6, 4, 3 | 6, 4, 3 | 2 |

1. **Protocol check.** On 10C's definition run 2 is 1 roll, run 12 is 2, run 13 is 3. 10F's counts are one less every time: 10F counted the rolls *before* the crossing roll. Every one of 10F's 40 runs follows this pattern.
2. **Record check.** Recompute E from the faces for these runs: all correct. No recording error found.
3. **Re-score.** Add 1 to every 10F count. This is valid because every 10F run ended by crossing (none reached the 30-roll stop). Re-scored start-5 mean: 1.3 + 1 = **2.3** (sum 26 + 20 = 46; 46 ÷ 20 = 2.3). Re-scored median: 10F's ordered counts have 10 zeros then 1s, so the median moves from 0.5 to **1.5**. Range: **1 to 8**.
4. **What remains.** 10C 2.2 against 10F re-scored 2.3: a difference of 0.1 roll — far smaller than the spread of 10C's own block means.
5. **Diagnosis.** "Most of the disagreement came from different outcome definitions. On a common definition the start-5 means differ by 0.1 roll, which is within the variation seen inside 10C."

### Non-example

"10F's results are wrong; they should be thrown out and only 10C used."

It sounds decisive. But 10F's records are complete and correctly recorded; they used a different, perfectly usable definition. Throwing them out loses 40 good runs, and "wrong" hides the real finding: the rules card alone does not fix the method, because it says nothing about counting. Nothing was wrong with 10F's dice or arithmetic.

## Workshop (20 minutes)

### Guided practice

Class 10F, start 8 (printout), in pairs with the diagnosis frame (7 minutes).

| Step | Start 8 |
|---|---|
| Protocol check | Same pattern: 10F count = rolls − 1 (e.g. run 9, faces 4, 1, 4, E 6, 5, 3, recorded 2; on 10C's definition 3). |
| Record check | Recompute two runs from faces: correct. |
| Re-score | Recorded sum 82; re-scored sum 82 + 20 = 102; mean **5.1**. Recorded median 4 → re-scored **5**. Re-scored range **3 to 9**. |
| What remains | 10C 5.3 against 10F 5.1: **0.2 roll**. |
| Diagnosis | Definitional difference explains nearly all of it; 0.2 is within chance variation for 20 runs. |

Support: the frame on the printout has these five rows with the first cell of each filled.

### Independent application

**Team Plover** (invented) ran 10C's protocol — start 5, crossing roll counted — but only five times (printout):

| Run | Faces | E after each roll | Count |
|---|---|---|---|
| 1 | 3, 5 | 4, 2 | 2 |
| 2 | 6, 1, 6, 2, 6, 3, 5 | 6, 5, 6, 5, 6, 5, 3 | 7 |
| 3 | 4 | 3 | 1 |
| 4 | 2, 6, 2, 4 | 4, 5, 4, 2 | 4 |
| 5 | 6, 3, 1, 2 | 6, 5, 4, 3 | 4 |

Mean 18 ÷ 5 = 3.6 against 10C's 2.2. Students work through the four checks and write a diagnosis (8 minutes).

*Expected answer.* Protocol: same as 10C (start 5, crossing roll counted — run 3 has count 1 for one roll). Records: every run's E values follow from its faces; every count is the roll on which E first fell below 4. No protocol or recording difference. Chance: Plover's 3.6 is above all four of 10C's five-run block means (1.8 to 2.8), so it is unusual, but a five-run mean can be pulled up by a single long run (run 2, 7 rolls). Diagnosis: "No protocol or recording difference found. With only five runs, chance is a plausible explanation; Plover should do more runs with the same protocol before anyone concludes the results disagree." Full credit does **not** require the 1-in-20 figure; it requires the order of checks and the refusal to call Plover wrong.

## Discussion (8 minutes)

1. **"After re-scoring, does 10F replicate 10C?"**

   *Expected reasoning:* On a common definition the results agree closely (0.1 and 0.2 roll), so yes for the results — but strictly 10F ran a different method, and the agreement was found only by re-scoring. The useful lesson is about the rules card: it needs an outcome definition attached.

   *Common wrong answer:* "no, the numbers were different."

   *Response:* The raw numbers were answers to different questions.

2. **"Could we have diagnosed 10F if they had written only their counts?"**

   *Expected reasoning:* Not with confidence — the faces showed what 10F was counting. With counts alone, "one roll lower" could be a definition, a recording habit or chance. This is why Lesson 20 insisted on faces.

   *Common wrong answer:* "yes, it's obvious they're one lower."

   *Response:* Only obvious because we could see run 2 recorded as 0 after one roll.

3. **"Team Plover's mean is unusually high. Should their runs be dropped?"**

   *Expected reasoning:* No — nothing in their method or record is wrong; dropping runs because their numbers look unusual is choosing results after seeing them.

   *Common wrong answer:* "drop them, they're an outlier group."

   *Response:* Unusual is exactly what chance sometimes produces; the cure is more runs, not fewer.

## Exit and Close (4 minutes)

**Exit ticket**

1. Class 10J did 20 start-6 runs and did not count the crossing roll; no run reached the stop. Their mean was 2.4. What is their mean on the crossing-roll-counts definition?
2. Two classes' means disagree. What do you check first, and why first?

**Answers**

1. 3.4 (add 1 to every count, so the mean rises by exactly 1).
2. The protocols, especially the outcome definition — if the methods differ, comparing the numbers for chance is comparing different questions.

Closing sentence: "We can now say what our runs found and why two sets of runs differ. Next lesson asks the harder question: what could the Gate Box never have found, whatever we rolled?"

## Support and extension

- **Support.** Give the four checks as a flow chart on a card: *protocols same? → records correct? → re-score if needed → compare remainder with the block-mean spread.* For the re-score, show on three runs that adding 1 to each count adds 1 to the mean before asking students to use the shortcut.
- **Extension.** Explain why the shortcut "add 1 to the mean" would fail if some 10F runs had been stopped at 30 rolls. (A stopped run never crossed, so there is no crossing roll to add; those runs would need to be handled by the stop rule, not re-scored.) Then compute the 10C start-8 block means (runs 1–5, 6–10, 11–15, 16–20) and use them as the yardstick for the 0.2 difference. (They are 5.0, 5.8, 4.4 and 6.0 — a spread of 1.6 rolls among five-run means, so 0.2 between two twenty-run means is small.)

## Homework notes

**Ember Wheel, Groups North and South** (invented), 10 runs each from L = 4.

- **Task 1 (1 point).** South's run 2 (Green; L 2; recorded 0) and run 4 (Yellow, Red, Red, Green; L 5, 4, 3, 1; recorded 3) show that South did not count the spin that put the lamp out (½). That is a difference in the observational scheme — what is counted — which the groups each fixed for themselves because the manuscript fixes none (½).
- **Task 2 (2 points).** South recorded sum 18, mean 1.8. Re-scored: add 1 to each count → sum 28, mean **2.8** (1 point for the value, 1 point for saying why adding 1 is valid — every run ended with the lamp going out, none was stopped).
- **Task 3 (2 points).** Remaining difference 3.0 − 2.8 = **0.2** spin (½ point). Judgement: no other protocol difference is stated; 0.2 in ten-run means is small; it cannot be explained further from these data (1 point). What would check it: both groups do more runs with one written definition (½ point).
