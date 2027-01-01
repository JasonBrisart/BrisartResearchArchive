# Lesson 13 Printout — Writing a Weighted Rule
**Grade 10** · Affective Weight and Persistence · **Quarter 2** · **50 minutes**

Name: ______  Date: ______

## Opening problem

SST Appendix B.1 describes α as "Learning rate (affective sensitivity or emotional weighting factor)".
Are *affective sensitivity* and *emotional weighting factor* the same thing? Invent an example where they would come apart.

______________________________________________

## Key idea

**Two readings of B.1's parenthesis**
1. *Affective sensitivity*: one setting for the whole system, the same every round (matches B.2's single α).
2. *Emotional weighting factor*: a weight on each piece of feedback, which may differ by round (matches SST 3.2). A rule that writes α_t has adopted this reading.

**The Abstract's symbols** {S(t), R(t), E(t), F(t), A(t)} stand for "Simulation, Role, Environmental feedback, Feedback valence, and Affective weight" (SST Abstract). B.1 never uses A(t), and the manuscript gives no crosswalk. Writing α_t = A(t) is an assumption we add (tension 6).

**Declaration checklist**
1. **Input**: what decides α_t (intensity code, surprise |ε_t|, or both).
2. **Values**: every number, labelled "classroom convention, not a manuscript value".
3. **Range**: 0 < α_t ≤ 1 for every round the scale allows (cap if needed).
4. **Reading**: which reading of B.1 the rule adopts.
5. **Silence**: what the manuscript does not supply (no α values; no stated A(t)–α link).
6. **Coverage**: which of 3.2's conditions the rule leaves out.

**Starter designs** (classroom models, not manuscript rules)
- Design A (intensity): α_t = 0.25 on L rounds, 0.75 on H rounds (convention C7).
- Design B (surprise): α_t = 0.2 + 0.1·|ε_t|, capped at 1.

## Worked example

Tavi: S_t = 3, F_t = 7, coded H. ε_t = 4.

| | Design A | Design B |
|---|---|---|
| α_t | 0.75 | 0.2 + 0.1 × 4 = 0.6 |
| ΔS_t | 3 | 2.4 |
| S_{t+1} | 6 | 5.4 |
| Range check | 0.25 and 0.75 are in (0, 1] | at \|ε\| = 10, 1.2: cap needed |
| Reading of B.1 | weighting factor | weighting factor |
| Leaves out | unexpected condition | intense condition |

## Practice

**Design D**: α_t = b + 0.1·|ε_t|, b = 0.1 (L) or 0.4 (H), capped at 1 (classroom conventions).

| ε_t | code | α_t before cap | α_t used | ΔS_t |
|---|---|---|---|---|
| 1 | L | | | |
| 5 | L | | | |
| 1 | H | | | |
| 5 | H | | | |
| 8 | H | | | |

Checklist for Design D:

| Point | Design D |
|---|---|
| Input | |
| Values | |
| Range | |
| Reading | |
| Silence | |
| Coverage | |

## On your own

A classmate proposes **rule E**: α_t = 0.3·|ε_t|, no cap.

(a) Which condition of 3.2 does E model? ______
(b) Round S_t = 3, F_t = 7: α_t = ______ ΔS_t = ______ S_{t+1} = ______
(c) What goes wrong? How would you repair it? ______________________

(d) **Your rule card**

| Point | My rule |
|---|---|
| Rule | α_t = |
| Input | |
| Values (labelled) | |
| Range | |
| Reading | |
| Silence | |
| Coverage | |

## Exit ticket

1. ε_t = −2, coded L. Design A: α_t = ______ ΔS_t = ______ Design B: α_t = ______ ΔS_t = ______
2. A rule writes α with a round index t. Which reading of B.1 has it adopted? ______
3. True or false: the manuscript states that A(t) is α. ______
