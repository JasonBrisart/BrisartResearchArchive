# Extension Tasks
**Grade 10** · Affective Weight and Persistence · **Quarters 1–4** · **One task per quarter**

One deeper task per quarter, available any time after the quarter's fourth lesson. Each task asks for an argument, not more of the same calculation. Classroom conventions are labelled where they appear (classroom convention, not a manuscript value). Teacher answers are at the end.

---

## Quarter 1 — Why the error shrinks by the same factor

Take the update in SST Appendix B.2 with f(S) = S (C3) and the same feedback value F at every round.

1. Show algebraically that ε_{t+1} = (1 − α)·ε_t. Start from ε_{t+1} = F − S_{t+1} and substitute the update rule.
2. Use your result to say what happens to the error for α = 0.5, α = 1 and α = 2. Check each with a three-round table starting from S_1 = 4 with F = 6.
3. For which values of α does the error shrink in size every round? For which does it flip sign? Explain why the course's convention C4 (α between 0 and 1) rules out the behaviours you found outside that range, and why SST itself does not.

---

## Quarter 2 — Two readings of α at once

SST Appendix B.1 describes α as "Learning rate (affective sensitivity or emotional weighting factor)". Lesson 13 read the parenthesis two ways: a sensitivity that belongs to the whole system and is the same every round, or a weight that belongs to each round's feedback. A student proposes using both readings at once: α_t = s·w_t, where s is a sensitivity (one number for the whole record) and w_t is a round weight, w_H on H rounds and w_L on L rounds. Every number in this task is a classroom convention, not a manuscript value.

1. An invented record has update ratios ΔS_t ÷ ε_t (C8) of 0.6 on every H round and 0.2 on every L round. Find three different sets of values (s, w_H, w_L) that reproduce every ratio exactly.
2. Explain why no record of errors and updates, however long, can tell your three sets apart. Then write the one extra declaration that would let s, w_H and w_L each be estimated from this record, and give the values it produces.
3. Describe a second kind of record that could separate a difference in s from a difference in the w values without that declaration, and say what pattern in it would point to each. Then say what the manuscript itself settles about the question.

---

## Quarter 3 — How long an old update lasts under a fixed α

1. Unroll the update with fixed α and f(S) = S for four rounds and show that the weight of a feedback value k rounds old (k = 1 for the most recent) is α(1 − α)^(k − 1), and that the weight on the starting state S_1 after n rounds is (1 − α)^n.
2. Show that all the weights add to 1.
3. Explain why, under a fixed α, two feedback values of the same age always have the same weight, however intense each was. Then let α depend on intensity (C7): does the intensity of a round now control how *fast* its contribution fades, or only how *large* it starts? Use your answer to explain why the Abstract's claim "Affective intensity governs simulation persistence" (SST Abstract) cannot be written in B.2 without a new term.

---

## Quarter 4 — The least-squares α

The Q4 project (Esme's lifeguard-club record) estimated a single fixed α as the mean of the eight update ratios (0.4). A second way is to choose the α that makes the sum of squared errors as small as possible over every value, not just a grid.

1. For a record of rounds (ε_t, ΔS_t), the SSE of a fixed α is Σ(ΔS_t − α·ε_t)². Show that it is smallest at α* = Σ(ε_t·ΔS_t) ÷ Σε_t². (Expand the square, or complete the square in α.)
2. Compute α* for the Q4 project record (ε, ΔS): (7, 4.2), (−1, −0.2), (−9, −5.4), (3, 0.6), (8, 4.8), (−2, −0.4), (−6, −3.6), (4, 0.8).
3. Compute the SSE at α* and compare it with the SSE at the mean ratio 0.4 (10.4).
4. Explain why α* differs from the mean ratio. Which rounds count for more in α*, and what does that have to do with the coder question in the project?

---

## Teacher answers (teacher only)

**Quarter 1.** (1) ε_{t+1} = F − S_{t+1} = F − S_t − α(F − S_t) = (1 − α)(F − S_t) = (1 − α)ε_t. (2) From S_1 = 4, F = 6: α = 0.5: S = 4, 5, 5.5, 5.75; ε = 2, 1, 0.5 (halves). α = 1: S = 4, 6, 6, 6; ε = 2, 0, 0 (the state jumps to the feedback; the past is erased). α = 2: S = 4, 8, 4, 8; ε = 2, −2, 2 (flips sign forever, never shrinks). (3) The error shrinks in size when |1 − α| < 1, that is 0 < α < 2; it flips sign when α > 1; for α > 2 it grows. C4 keeps α between 0 and 1 so the state moves toward the feedback without overshooting; SST gives no range or value for α, so these limits are the course's choice.

**Quarter 2.** (1) Any three sets with s·w_H = 0.6 and s·w_L = 0.2, for example (1, 0.6, 0.2), (0.5, 1.2, 0.4) and (0.2, 3, 1). (2) A record contains only ε_t and ΔS_t, so it fixes only the products s·w_H and s·w_L, which are the ratios; multiplying s by any number k and dividing both w values by k leaves every update unchanged, so the sets are indistinguishable from any length of record. One declaration fixes the rest: for example w_L = 1 (L rounds as the reference weight) gives s = 0.2 and w_H = 3; or s = 1 gives w_H = 0.6 and w_L = 0.2. The estimates mean nothing without the declaration, and the declaration is a classroom choice. (3) The model has to say what s and w belong to: if the w values belong to the kind of feedback (the same for everyone) and s belongs to the person or the setting, compare records from two invented members whose rounds were coded the same way, or one member in two settings. If every ratio in one record is the same multiple of the matching ratio in the other (the H ÷ L ratio stays 3), the difference sits in s; if the H ÷ L ratio itself changes, the w values differ. Even then the names are a modelling choice: B.1's parenthesis joins the two readings with "or" and gives no rule, and B.2 uses one α with no round index, so the manuscript settles neither reading (Lesson 13; tension 8).

**Quarter 3.** (1) S_5 = (1 − α)^4·S_1 + α(1 − α)^3·F_1 + α(1 − α)^2·F_2 + α(1 − α)·F_3 + α·F_4; the feedback k rounds old has weight α(1 − α)^(k − 1). (2) The weights form a geometric series: α[1 + (1 − α) + … + (1 − α)^(n − 1)] + (1 − α)^n = 1 − (1 − α)^n + (1 − α)^n = 1. (3) Under fixed α the weight depends only on age, so intensity cannot make one update outlast another. With α depending on intensity, a round's own α sets the size of its contribution when it enters; after that, its contribution shrinks by (1 − α_s) at each later round s, which depends on the later rounds' codes, not its own. Intensity controls how large an update starts, not how fast it fades; persistence governed by intensity needs a term such as an intensity-dependent decay (Lesson 20), which B.2 does not have.

**Quarter 4.** (1) SSE(α) = ΣΔS² − 2αΣεΔS + α²Σε²; setting the derivative −2ΣεΔS + 2αΣε² to zero, or completing the square, gives α* = ΣεΔS ÷ Σε². (2) ΣεΔS = 29.4 + 0.2 + 48.6 + 1.8 + 38.4 + 0.8 + 21.6 + 3.2 = 144; Σε² = 49 + 1 + 81 + 9 + 64 + 4 + 36 + 16 = 260; α* = 144 ÷ 260 ≈ 0.554. (3) ΣΔS² = 84; SSE(α*) = 84 − 144² ÷ 260 ≈ 4.25, lower than 10.4 at 0.4. (4) The mean ratio gives every round equal say; α* weights each round by ε², so large-error rounds count more. In this record the rounds with ratio 0.6 (H under coder X) have larger errors (7, −9, 8, −6) than the rounds with ratio 0.2 (−1, 3, −2, 4), so α* sits well above 0.4. Which rounds are "large" does not depend on the coders, but whether those rounds are the H rounds does: the estimate of a single α is coder-free, the intensity contrast is not. The project itself uses the mean ratio 0.4; α* is a second, different estimate.
