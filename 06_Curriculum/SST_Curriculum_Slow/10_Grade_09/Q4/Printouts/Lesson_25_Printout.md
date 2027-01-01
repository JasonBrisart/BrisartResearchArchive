# Lesson 25 Printout — Does the Formula Say What the Prose Says?
**Grade 9** · The SST Proposal · **Quarter 4** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

> SST 2.2: "The system is especially sensitive to disconfirmatory feedback"
> SST Appendix B.2: S_{t+1} = S_t + α·ε_t

A what-if, not one of Pell's records: Pell's simulation stands at 0. One week the archivist codes the callers +1. Another week, starting again from 0, the archivist codes them −1. Using only the B.2 rule with α = 0.5 (classroom convention, not a manuscript value), which week changes Pell's simulation more?

My guess (circle): the +1 week · the −1 week · the same

One reason: ____________________________________________________________

## Key idea

- A **formal counterpart** is the symbol or rule in Appendix B that expresses a claim made in the prose sections.
- **Identity compression** is "The consolidation of repeated successful simulations into a fixed identity construct" (SST Appendix A).
- To test a prose claim against the formula: say what the claim means, compute a pair of cases that would differ if the claim were in the formula, and compare.
- A missing counterpart is a gap between the prose and the formula. It does not show the prose claim is false.

Symbol–word table (SST Appendix B.1, B.2):

| Symbol | In words |
|---|---|
| S_t | The internal identity simulation at time step t |
| F_t | The external emotional feedback sampled at time step t |
| F̂_t | The predicted emotional feedback at time step t; F̂_t = f(S_t) |
| ε_t | ε_t = F_t − F̂_t, observed minus predicted |
| α | Learning rate; B.1: "Learning rate (affective sensitivity or emotional weighting factor)" |
| ΔS_t | The change at step t: ΔS_t = α·ε_t, so S_{t+1} = S_t + ΔS_t |

Conventions box (all classroom conventions, not manuscript values): feedback scale −3 (strongly disapproving) to +3 (strongly approving) · f(S) = S, so F̂_t = S_t · α = 0.5.

## Worked example

Two separate single steps, each starting from S_t = 0. We test the reading ‘disconfirmatory = less approving than predicted’.

| Case | t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|---|
| Approving week | 1 | 0 | 0 | 1 | 1 | 0.5 | 0.5 |
| Disapproving week | 1 | 0 | 0 | −1 | −1 | −0.5 | −0.5 |

Both updates are 0.5 in size. One α multiplies every error, so B.1–B.2 contain no counterpart for "especially sensitive" under this reading.

## Practice

**Part C — Counterpart table.** For each prose claim write the counterpart in B.1–B.5, or "none", or ‘named only’, and one reason.

Starters: *The counterpart is … because …* · *There is no counterpart because nothing in B.1–B.5 …* · *B.5 names this but …*

| # | Prose claim | Counterpart / none / named only | Reason |
|---|---|---|---|
| 1 | SST 2.3: "When the observed emotional feedback deviates from the predicted simulation, an affective prediction error is generated." | | |
| 2 | SST 2.3: the error "is encoded in physiological and emotional responses" | | |
| 3 | SST 2.4: "The simulation engine adapts by updating the internal model of self-in-context." | | |
| 4 | SST 2.4: "emotional valence associated with specific roles" | | |
| 5 | Abstract: R(t), "Role" | | |
| 6 | Abstract: A(t), "Affective weight" | | |
| 7 | SST 3.5: "the system compresses this pattern into a stabilized identity unit" | | |

**Part D — B.5 illustration.** B.5 writes C(S_{t-n}, …, S_t) → S* but gives no rule for C. Record of S values: 2, 1, 0.5, 0.75, 1, 1.

| Compression rule (classroom convention) | S* |
|---|---|
| ‘Last value’ | |
| ‘Mean of the last four values’ | |

What does this show about two analysts using B.5 on the same record? ______________________________

## On your own

Teodor, Fenwick Chess Club tournament announcer, second season (tournaments numbered from 1 again). The club secretary codes the players' response on the feedback scale. α = 0.5, f(S) = S (classroom conventions). S_1 = 1.

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 1 | | 1 | | | |
| 2 | | | 1 | | | |
| 3 | | | 1 | | | |
| 4 | | | 1 | | | |
| 5 | | | 1 | | | |
| 6 | | | 1 | | | |
| 7 | | | −1 | | | |

(a) How far does S move at tournament 7? ________

(b) If the −1 had come at tournament 1 (S_1 = 1), how far would S have moved? ________

(c) SST 3.5 says "This unit becomes resistant to further change." What does your table show B.2 does not do?

____________________________________________________________

## Exit ticket

1. α = 0.5, f(S) = S, S_t = −1. ΔS_t when F_t = 1: ______ ΔS_t when F_t = −3: ______
2. One prose feature with no formal counterpart, with its section: ______________________
3. What does B.5 leave unspecified? ______________________
