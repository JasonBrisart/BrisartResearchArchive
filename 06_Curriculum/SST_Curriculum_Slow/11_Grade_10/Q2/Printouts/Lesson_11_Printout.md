# Lesson 11 Printout — One Alpha or Many
**Grade 10** · Affective Weight and Persistence · **Quarter 2** · **50 minutes**

Name: ______  Date: ______

## Opening problem

Tavi's state is S = 5. At one rehearsal the section cheers loudly (H) and the recorded warmth is F = 9. Under B.2 with α = 0.5 (classroom convention, not a manuscript value) the update is ΔS = 0.5 × 4 = 2. A cellist says: 'That cheering was intense, so it should count for more than 2.'

Using only B.1 and B.2, can this round count for more than 2? What would have to change?

______________________________________________

## Key idea

| SST 3.2 Affective Weighting of Feedback | SST Appendix B.1 and B.2 |
|---|---|
| "emotionally intense or unexpected feedback carries greater weight and leads to stronger recalibration of the simulation engine" | α: "Learning rate (affective sensitivity or emotional weighting factor)" (B.1). Update: S_{t+1} = S_t + α·ε_t (B.2). α has no round index. |

**Tension 8.** If one α serves every round, intensity has no way into the update. 3.2 says intense feedback carries greater weight. The manuscript does not say how the two fit together.

- **fixed-α rule**: the B.2 update with one α used on every round. Today α = 0.5 (classroom convention C4).
- **intensity-weighted rule**: a classroom model of SST 3.2 in which α depends on the round's intensity code (convention C7). Today α_L = 0.25, α_H = 0.75 (classroom convention, not a manuscript value).
- Both rules: f(S) = S (classroom convention C3), so F̂_t = S_t and ε_t = F_t − S_t.
- **Each rule carries its own state.** Never use one rule's S_t in the other rule's table.

## Worked example

Tavi, S_1 = 5. Round 1 F = 9 (H); round 2 F = 5 (L); round 3 F = 1 (H).

Fixed-α rule (α = 0.5)

| t | S_t | F_t | code | ε_t | α | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|---|
| 1 | 5 | 9 | H | 4 | 0.5 | 2 | 7 |
| 2 | 7 | 5 | L | −2 | 0.5 | −1 | 6 |
| 3 | 6 | 1 | H | −5 | 0.5 | −2.5 | 3.5 |

Intensity-weighted rule (α_L = 0.25, α_H = 0.75)

| t | S_t | F_t | code | ε_t | α | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|---|
| 1 | 5 | 9 | H | 4 | 0.75 | 3 | 8 |
| 2 | 8 | 5 | L | −3 | 0.25 | −0.75 | 7.25 |
| 3 | 7.25 | 1 | H | −6.25 | 0.75 | −4.6875 | 2.5625 |

Same record; final states 3.5 and 2.5625.

## Practice

Tavi, S_1 = 6. Round 1 F = 2 (L: the stand partner says quietly, 'we were lost there'); round 2 F = 8 (H: the section stamps and applauds Tavi's fingering idea); round 3 F = 7 (L: the conductor nods and says 'good').

Support line: *S_t = __, so F̂_t = __; ε_t = __ − __ = __; α = __ because the code is __; ΔS_t = __ × __ = __; S_{t+1} = __.*

| t | Fixed α 0.5: ε_t | ΔS_t | S_{t+1} | Intensity rule: ε_t | α | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|---|
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |

In round 3, which way does each rule move Tavi's state? ______________________

## On your own

Tavi, S_1 = 7. Round 1 F = 3 (H: players groan loudly at a tempo change); round 2 F = 4 (H: the conductor shouts 'again, and this time together!'); round 3 F = 9 (L: a viola player says quietly, 'that worked').

| t | Fixed α 0.5: ε_t | ΔS_t | S_{t+1} | Intensity rule: ε_t | α | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|---|
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |

Round 2 was intense. What did the intensity-weighted rule do to Tavi's state in round 2, and why?
______________________________________________

## Exit ticket

1. S = 4, F = 8, coded H. S_{next} under the fixed-α rule (α = 0.5): ______ Under the intensity-weighted rule: ______
2. Same S and F, coded L. S_{next} under the intensity-weighted rule: ______
3. Which SST passage does each rule follow? ______________________
