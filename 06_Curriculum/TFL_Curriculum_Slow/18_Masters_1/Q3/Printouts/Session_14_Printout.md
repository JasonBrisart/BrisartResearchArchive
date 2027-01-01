# Session 14 Printout — Power by Hand
**Master's Year 1** · Validity, Identification and Replication · **Quarter 3** · **100 minutes**

Name: ______  Date: ______

## Reading check and opening problem

**Preparation question.** Why does the Core give no effect size to plan on?

______________________________________________________________

Core 4.4: "These are described here as interpretive contours rather than as a fixed observational scheme."
Core 4.6: "The present account does not fix a single observational scheme, exclusion logic, or comparison procedure."

**Calculation warm-up** (20 minutes before class; use the formula card).

| Item | Your working | Your answer (say "per group" or "participants") |
|---|---|---|
| W1 between groups, d = .70, power .80 | | |
| W2 paired, dz = .60, power .80 | | |
| W3 between groups, d = .70, power .90 | | |

## Key idea

- **Statistical power** — the probability a study detects an effect of a stated size at a stated α.
- **Standardised mean difference (d)** — a difference in means divided by the pooled standard deviation; dz for paired differences.
- **Pilot inflation** — the tendency of an effect size chosen because a small pilot looked promising to overstate the true effect.

**Formula card.** Convention 10 (power, normal approximation, classroom): α = .05 two-sided (z = 1.96); power .80 (z = 0.84) or .90 (z = 1.28). Between groups: n per group = 2(z_α + z_β)²/d² (15.68/d² at .80; 20.995/d² at .90). Paired: n = (z_α + z_β)²/dz² (7.84/dz² at .80; 10.50/dz² at .90). Round **up**. SE of d ≈ √(2/n per group) for pilot discussion only.

| Question | Between groups (n per group) | Paired (n participants) |
|---|---|---|
| n from an effect size | 15.68 / d² (power .80) | 7.84 / dz² (power .80) |
| power from n | Φ(d × √(n/2) − 1.96) | Φ(dz × √n − 1.96) |
| smallest effect detectable with power .80 | √(15.68 / n) | √(7.84 / n) |
| linking the scales | dz = d / √(2(1 − ρ)), ρ = correlation between a person's two conditions (a planning assumption) | |

**Normal-curve table** Φ(z) (interpolate between columns):

| z | −2.0 | −1.9 | −1.8 | −1.7 | −1.6 | −1.5 | −1.4 | −1.3 | −1.2 | −1.1 | −1.0 | −0.9 | −0.8 | −0.7 | −0.6 | −0.5 | −0.4 | −0.3 | −0.2 | −0.1 | 0.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Φ(z) | .023 | .029 | .036 | .045 | .055 | .067 | .081 | .097 | .115 | .136 | .159 | .184 | .212 | .242 | .274 | .309 | .345 | .382 | .421 | .460 | .500 |

| z | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 | 1.1 | 1.2 | 1.3 | 1.4 | 1.5 | 1.6 | 1.7 | 1.8 | 1.9 | 2.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Φ(z) | .540 | .579 | .618 | .655 | .691 | .726 | .758 | .788 | .816 | .841 | .864 | .885 | .903 | .919 | .933 | .945 | .955 | .964 | .971 | .977 |

**A simulation to keep in mind.** Method: 200,000 simulated pilots, 12 participants per group, normally distributed scores, true d = .35; a pilot "looks promising" if its estimate is at least .50. Result: 36.5% look promising; their average estimate is .81; planning on each one's estimate gives a median of 29 per group; the average real power of those plans at the true .35 is .28.

## Pilot WV-2 (Dr Priya Saltmarsh, Corrie Vale Lab; invented)

A planned between-person Weather Vane study. Each participant plays all 12 trials at one stake (1 or 10 points, set by the program's fixed schedule; participants never choose it), all with fast flicker. Outcome: each participant's mean persistence run (strict rule). Analysis: two-group comparison of participant means.

- Pilot: 12 participants per group; d = .62.
- SESOI: d = .35 — about 0.3 probes in participants' mean persistence run, judged the smallest difference that stands clear of the session-to-session drift seen in practice runs (between-participant SD about 0.85 probes). *The SESOI is this study's choice; the manuscripts give no magnitudes (tension 2).*

## Worked example

| Step | Working | Result |
|---|---|---|
| Standard error of the pilot's d | √(2/12) | .41 |
| Pilot 95% interval | .62 ± 1.96 × .408 | [−.18, 1.42] |
| Per group, planning on the pilot | 15.68 / .3844 = 40.8 | 41 per group |
| Per group, planning on the SESOI | 15.68 / .1225 = 128.0 | 128 per group (256 participants) |
| Power of the 41-per-group plan if the true effect is .35 | Φ(.35 × √20.5 − 1.96) = Φ(−.375) | .35 |
| The pilot's own power at .35 | Φ(.35 × √6 − 1.96) = Φ(−1.10) | .14 |

**Non-example.** 'With 41 participants per group the study has 80% power.' Same formula, same α, same target. What makes the sentence unjustified? ______________________________________________

## Practice — a paired version of WV-2

Every participant plays both stakes (6 trials each, counterbalanced).

| Step | Your working | Your answer |
|---|---|---|
| Paired SESOI if ρ = .50 (planning assumption) | | |
| Participants needed, power .80 | | |
| Between-person design at power .90 | | |
| Paired design at power .90 | | |
| If ρ = .70 instead | | |
| If ρ = .30 instead | | |

1. Why does the paired plan need so many fewer people? ______________________________________________
2. What does the paired plan rest on that the between plan does not? ______________________________________________

Starter: "The paired plan needs ___ participants if ρ = ___; if ρ is lower, it needs ___, because ___."

## On your own — Pilot WV-2b (Corrie Vale Lab; invented)

A between-person pilot on the **bias** outcome (share of later fast-flicker displays read toward the sealed prediction). 16 participants per group; d = .55. The lab's SESOI for bias: d = .28 (a study choice with a stated measurement reason).

(a) The pilot's standard error and 95% interval.
(b) Per-group n planning on the pilot; per-group n planning on the SESOI.
(c) The power of the pilot-based plan if the true effect equals the SESOI.
(d) Participants needed in a paired design at the SESOI, with ρ = .50.
(e) The lab can afford 60 per group in a between design. What is the smallest effect it detects with power .80? Judge the plan in two sentences.

## Exit ticket

1. Participants per group for d = .60 at power .80?
2. A pilot with 10 per group found d = .70. Give one numerical reason not to plan on .70.
3. Participants needed for a paired design with dz = .50 at power .80?
