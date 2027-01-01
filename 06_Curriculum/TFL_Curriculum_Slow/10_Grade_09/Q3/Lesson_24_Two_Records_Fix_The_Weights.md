# Lesson 24 — Two Records Fix the Weights
**Grade 9** · The Formal System · **Quarter 3** · **50 minutes**

| | |
|---|---|
| **Question** | When do records pin down the classroom weights, and what does that show? |
| **By the end** | Students write one equation per record, solve two records for the classroom weights, check a third record against the estimate, explain why a record with equal inputs and a different F fits no weights at all, and state in a bounded sentence what the estimate shows. |
| **Source** | Core 2.5 Core Integration and Persistence Structure; Core 4.6 Scope of Empirical Specification |
| **Before** | [Lesson 23 — Parameters Elsewhere](Lesson_23_Parameters_Elsewhere.md) |
| **After** | [Lesson 25 — Anatomy of a Structural Argument](../Q4/Lesson_25_Anatomy_Of_A_Structural_Argument.md) |
| **Student material** | [Printout](Printouts/Lesson_24_Printout.md) · [Homework](Homework/Lesson_24_Homework.md) |
| **Materials** | Printout (Lesson 8 recap, Pier 3 records A–D, equation frame, records E–H, bounded-conclusion frame, exit ticket); calculators |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

In Lesson 8 one Pier 3 record (Input 4, Minfo 6, Sim 8, coded F 6.0) fitted more than one weight set: under the classroom model the weights were **underdetermined** — any (w2, w3) with w2 + 2·w3 = 1 fitted. Lesson 23 showed how a cooling constant is estimated from records and then checked. Today does the same for the classroom weights.

Everything here sits on the classroom model (C1–C2: weighted sum on a 0–10 scale, weights at least 0 and adding to 1 — classroom conventions, not manuscript values). Core 2.5 names "Relative integration weights" and gives no values; Core 4.6 permits "parameter values" as an adaptation and "does not fix a single observational scheme". So any weights we find are an **estimate** (Lesson 23): values worked out from records under a stated model.

**The method.** Because w3 = 1 − w1 − w2, the model can be rewritten so each record gives one equation in two unknowns:

F − Sim = w1·(Input − Sim) + w2·(Minfo − Sim)

Two records → two equations → solve for w1 and w2 → w3 = 1 − w1 − w2. A third record then *checks* the estimate.

**Two things records can show that are not about weights.**
1. If all three inputs are equal (say 5, 5, 5), then F = 5·(w1 + w2 + w3) = 5.0 for *any* weights adding to 1. A record with equal inputs and F ≠ 5.0 fits no weights at all. The problem is then the model's form, the coding, or the record — changing weights cannot help.
2. If solving gives a negative weight, the records do not fit the model's rule that weights are at least 0.

**The misunderstanding this lesson prevents (M6):** ‘One record is enough to know the weights’ — and its follow-on, ‘once two records fix the weights, we know how the person integrates’. The estimate is a fact about the classroom model and these invented records, under our coding. It is not TFL's weights (the Core gives none) and not a property of any person.

## Opening Problem (7 minutes)

Printout, section 1. Recap of Lesson 8: record A (4, 6, 8, F 6.0) fits (0.4, 0.2, 0.4) and (0.2, 0.6, 0.2). A second Pier 3 record arrives: **B (Input 0, Minfo 10, Sim 5, coded F 4.0)**.

Task: *Which of the two Lesson 8 weight sets fits record B as well?* (3 minutes, then 4 minutes sharing.)

Expected working: (0.4, 0.2, 0.4): 0 + 2.0 + 2.0 = **4.0** ✓. (0.2, 0.6, 0.2): 0 + 6.0 + 1.0 = **7.0** ✗.

Likely answers and what to do with each:
- **‘The first one — so those are the weights.’** Ask: we only tested two sets. Could a third set fit both A and B? (The Mini-Lesson shows no other set does.)
- **‘Neither — I got 4.4.’** Usually 0.2·10 computed as 0.2 + 10 or similar; re-check one product aloud.
- **‘Both fit A, so we still can't tell.’** Point at B: the second record is exactly what separates them.

## Mini-Lesson (11 minutes)

*Script.* ‘Testing guesses one at a time can miss. Let's make each record give an equation.’ Derive the rewritten form on the board from F = w1·Input + w2·Minfo + (1 − w1 − w2)·Sim. ‘Every record gives one line: F minus Sim equals w1 times Input minus Sim, plus w2 times Minfo minus Sim. Classroom model, classroom conventions — the Core gives no weights.’

### Worked example

Records A (4, 6, 8, F 6.0) and B (0, 10, 5, F 4.0).

1. Record A: 6.0 − 8 = w1·(4 − 8) + w2·(6 − 8) → −2 = −4·w1 − 2·w2 → **2·w1 + w2 = 1**.
2. Record B: 4.0 − 5 = w1·(0 − 5) + w2·(10 − 5) → −1 = −5·w1 + 5·w2 → **w1 − w2 = 0.2**.
3. Add the two equations: 3·w1 = 1.2 → **w1 = 0.4**; then w2 = 0.4 − 0.2 = **0.2**; w3 = 1 − 0.4 − 0.2 = **0.4**.
4. Check both records: A: 0.4·4 + 0.2·6 + 0.4·8 = 1.6 + 1.2 + 3.2 = 6.0 ✓. B: 0 + 0.2·10 + 0.4·5 = 2.0 + 2.0 = 4.0 ✓.

Stated answer: under the classroom model, records A and B fit exactly one weight set, (0.4, 0.2, 0.4). Lesson 8's family (w2 + 2·w3 = 1) contained it; record B picked it out.

### Non-example

*‘Record A gives 2·w1 + w2 = 1, and the weights add to 1, so that's two equations — solved.’* It has two equations, which is why it looks finished. But the sum-to-1 rule was already used to get rid of w3; it is not new information. Three unknowns, two independent facts: still underdetermined, exactly as in Lesson 8.

## Workshop (20 minutes)

### Guided practice

Two more Pier 3 records (printout, section 4). With the estimate (0.4, 0.2, 0.4), check each.

- **Record C (Input 6, Minfo 6, Sim 1, coded F 4.0).** 0.4·6 + 0.2·6 + 0.4·1 = 2.4 + 1.2 + 0.4 = **4.0** ✓ — fits. The estimate survived a check it could have failed.
- **Record D (Input 5, Minfo 5, Sim 5, coded F 7.0).** Estimate gives 2.0 + 1.0 + 2.0 = 5.0 ✗. Then the key step together: *could any other weights fit D?* F = 5·w1 + 5·w2 + 5·w3 = 5·(w1 + w2 + w3) = 5·1 = **5.0** for every allowed weight set. So **no** weights fit D. The problem is not the weights; it is the model's form (a weighted sum cannot leave the range of its inputs), the coding of D, or the record itself.

Support frame on the printout: ‘Record ___ gives ___ under the estimate; the coded F is ___; so it fits / does not fit. If it does not fit, could other weights fit? ___ because ___.’

### Independent application

Records from an invented Scarth Moor trailhead study (0 = no rain, 10 = rain certain), same classroom model:

| Record | Input | Minfo | Sim | Coded F |
|---|---|---|---|---|
| E | 6 | 2 | 9 | 4.5 |
| G | 1 | 8 | 3 | 5.8 |
| H | 3 | 7 | 5 | 6.0 |

(a) Write the equations for E and G. (b) Solve for the weights. (c) Check H. (d) One bounded sentence on what the estimate shows.

Expected:
(a) E: 4.5 − 9 = w1·(6 − 9) + w2·(2 − 9) → −4.5 = −3·w1 − 7·w2 → **3·w1 + 7·w2 = 4.5**. G: 5.8 − 3 = w1·(1 − 3) + w2·(8 − 3) → **−2·w1 + 5·w2 = 2.8**.
(b) Multiply the first by 2 and the second by 3: 6·w1 + 14·w2 = 9 and −6·w1 + 15·w2 = 8.4; add: 29·w2 = 17.4 → **w2 = 0.6**; then 3·w1 = 4.5 − 4.2 = 0.3 → **w1 = 0.1**; **w3 = 0.3**.
(c) H: 0.1·3 + 0.6·7 + 0.3·5 = 0.3 + 4.2 + 1.5 = **6.0** ✓.
(d) *Under the classroom weighted-sum model and the 0–10 coding, records E and G fit only the weights (0.1, 0.6, 0.3), and record H agrees; this shows these invented records are consistent with that model, not that TFL has these weights or that any person integrates this way.*

## Discussion (8 minutes)

1. *‘Records A, B and C all fit (0.4, 0.2, 0.4). So now we know the Pier 3 weights.’*
   *Expected reasoning:* We know that *under the classroom model and coding* these records fit only those weights, and one further record agreed. We do not know TFL's weights — the Core gives none (Core 2.5) — and a different model form might fit the same records with different numbers. Common wrong answer: ‘yes, three records prove it’. Respond: compare with mug 1 in Lesson 23 — k = 0.1 was ‘mug 1's constant *under C7*’.
2. *‘Record D fits no weights. What should a careful study team do with it?’*
   *Expected reasoning:* Not delete it and not invent a sixth term to absorb it (Lesson 11: a free term fits anything and costs testability). Check the record and the coding first; if they hold, the weighted-sum form is in doubt. Common wrong answer: ‘the weights changed for that record’. Respond: *no* weights fit equal inputs with F = 7.0 — changing them cannot help.
3. *‘Do two records always fix the weights?’*
   *Expected reasoning:* No. Two records fix them only if their equations are independent. Two records whose equations are multiples of each other (for example, one record exactly twice as far from Sim on both inputs, with F scaled the same way) give one equation twice — still underdetermined. Strong students may also note that a record with equal inputs gives no equation at all (0 = 0 if F equals the inputs' common value). Common wrong answer: ‘yes, two equations always solve two unknowns’. Respond: write out two equations that are multiples of each other and ask the class to solve them — they get a whole line of answers.

## Exit and Close (4 minutes)

**Exit ticket**
1. Record (7, 7, 7, coded F 6.0). Can any classroom weights fit it? Why?
2. Does record (2, 4, 9, coded F 5.2) fit the estimate (0.4, 0.2, 0.4)?

**Answers**
1. No. With equal inputs, F = 7·(w1 + w2 + w3) = 7.0 for any weights adding to 1; 6.0 fits none.
2. 0.4·2 + 0.2·4 + 0.4·9 = 0.8 + 0.8 + 3.6 = **5.2** — yes, it fits.

Close: ‘This quarter we found what our model has and lacks, added fading, asked what a study would need, read disagreeing records, sorted what the Core says, denies, excludes and leaves silent, and estimated parameters. Test next period on Lessons 17–24. The project is due before it. In Quarter 4 we use all of this to argue about changes to the model.’

## Support and extension

- **Support.** Pre-printed equation frame for each record: ‘___ − ___ = w1·(___ − ___) + w2·(___ − ___)’. Students fill the numbers from the record row before simplifying. For solving, offer the ‘add the equations’ route for A and B (where w2 cancels) before the multiply-then-add route for E and G.
- **Extension.** Drop the rule that weights add to 1. With three unknowns w1, w2, w3, how many records are needed? Build three invented records that fix the weights and a fourth that checks them; then explain what record D would show in this freer model (it could now fit: e.g. weights adding to 1.4).

## Homework notes

Invented records from the Platform 2 station study (5 points). All values invented; weights are classroom conventions.
- **Task 1 (3 points)** — records J (8, 2, 4, F 4.4) and K (2, 6, 10, F 6.0). Equations: J: 4.4 − 4 = w1·4 + w2·(−2) → 2·w1 − w2 = 0.2; K: 6.0 − 10 = w1·(−8) + w2·(−4) → 2·w1 + w2 = 1 (1 point for both equations). Add: 4·w1 = 1.2 → w1 = 0.3, w2 = 0.4 (1 point), w3 = 0.3 and both records checked (1 point). Error carried forward.
- **Task 2 (1 point)** — record L (5, 1, 9, F 4.6): 1.5 + 0.4 + 2.7 = 4.6, fits.
- **Task 3 (1 point)** — record M (3, 3, 3, F 4.0): fits no weights, because equal inputs force F = 3.0; the form, coding or record is at fault, not the weights.
