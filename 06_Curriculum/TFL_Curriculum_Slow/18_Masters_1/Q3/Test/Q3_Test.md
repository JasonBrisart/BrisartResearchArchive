# Quarter 3 Test — Glasshouse Valve Task
**Master's Year 1** · Validity, Identification and Replication · **Quarter 3** · **100 minutes** · **38 points**

Name: ______  Date: ______

Answer all six items; every rule, formula and value you need is printed below, and the studies, team and numbers are invented.

**The Glasshouse Valve Task (study conventions).** In a glasshouse a gardener is about to open one of four valves (A, B, C or D). The participant types a sealed prediction of which valve opens. *The 3-second window is a study convention; Core 4.6 requires fixed temporal windows but neither edition gives a length.* Steam on the panes sets ambiguity (clear or steamy). A correct prediction earns 1 or 10 tokens; the program sets the stake from a schedule fixed before the session, and participants never choose it. After each trial comes a filler task. *Probes every 18 seconds — a study convention.* Blind coders apply the strict rule (*Strict: only a probe naming the same predicted outcome counts as a match. Lenient: a probe naming the same event with a different or unspecified outcome also counts. Both are study conventions.*); the persistence run is the number of consecutive matched probes from the first. Bias is the share of later steamy displays read toward the predicted valve.

**Printed rules and formulas.**
- **Convention 8:** *Arousal is treated as equated if the 90% CI for the high-minus-low difference lies inside ±0.5 scale points (study convention).*
- **Convention 10** (power, normal approximation, classroom): α = .05 two-sided (z = 1.96); power .80 (z = 0.84) or .90 (z = 1.28). Between groups: n per group = 2(z_α + z_β)²/d² (15.68/d² at .80; 20.995/d² at .90). Paired: n = (z_α + z_β)²/dz² (7.84/dz² at .80). Round **up**. Power between groups ≈ Φ(d × √(n/2) − 1.96). Smallest effect detectable with power .80 between groups = √(15.68/n). Φ(−0.9) = .184; Φ(−0.8) = .212.
- **Design effect** = 1 + (m − 1) × ICC; effective sample size = total trials ÷ design effect; reliability of a participant's mean of m trials = m × ICC ÷ (1 + (m − 1) × ICC).
- **Convention 12** (Holm): *α = .05; the family is the set of tests declared in the preregistration.* Holm procedure: sort p-values ascending; compare the i-th smallest with α/(m − i + 1); reject until the first failure, then stop.
- **Convention 13:** *Equivalent if the 90% CI lies wholly inside ±bound; different if the 95% CI excludes 0; otherwise inconclusive. Bounds come from the prespecified SESOI.* If both hold: "different but negligible".
- **Convention 16:** *The SESOI is this study's choice; the manuscripts give no magnitudes (tension 2).*
- **Deviation:** any difference between the preregistration and what was done; classified disclosed/undisclosed and consequential/inconsequential.
- **Confirmatory status:** a claim keeps it only if the test behind it ran as registered or every deviation is disclosed and inconsequential.
- **Course rule for undisclosed deviations:** an undisclosed deviation removes confirmatory status from the claims it touches as reported, even if it later proves inconsequential; disclosing it with a reanalysis showing the verdict unchanged restores it.

---

**1.** Audit the fragment of the GV-1 preregistration below: identify three elements a preregistration needs that it lacks or leaves unusable, explain what each gap allows to happen, and repair each one. *(7 points)*

Core 4.1, first bullet: "When affective support attached to an active simulation increases while ambiguity is held constant, the model is expected to maintain that simulation across more successive windows and for longer durations."

Core 4.5: "TFL is intended to remain distinguishable from uncertainty-only, arousal-only, and habit-based accounts."

> **GV-1 preregistration (fragment).** *Hypothesis:* higher stakes (1 vs 10 tokens) lengthen persistence runs at a fixed steam level (Core 4.1, "Persistence"). *Primary outcome:* persistence run, strict rule. *Design:* within person, stakes × steam (clear or steamy), 12 trials per cell; each valve sequence is shown four times, balanced across cells. *Sample:* 90 participants. *Analysis:* paired comparison of participants' high- and low-stakes means; 95% and 90% CIs reported for every effect, including the steam effect and the change across repeated showings. *Checks:* rated intensity and rated arousal (1–7) after each block; arousal judged by Convention 8. *Decision:* 'If the 95% CI for the stakes effect lies wholly above 0, H1 is supported. If it includes 0, the result is inconclusive.' *Exclusions:* 'Participants who do not engage properly with the task will be removed.' *Stopping:* fixed sample; no interim looks.

---

**2.** A second team plans a between-person study of stakes on bias (each participant plays every trial at one stake; outcome: each participant's bias share). *(7 points)*

(a) Its SESOI is d = .25 and it wants power .90. How many participants does it need? Include the working. (4 points)
(b) A rival lab proposes the same study with 40 participants per group. Compute the smallest effect that study detects with power .80 and its power at the SESOI, and evaluate whether it can test the claim. (3 points)

---

**3.** The team's between-person stakes study has a budget of 800 trials and can recruit at most 120 participants. A pilot puts the ICC of single-trial persistence runs at .25. The draft allocation is 50 participants × 16 trials (25 at each stake). The study has two aims: the stakes comparison, and a Core 5.3 claim about how readily the valve prediction persists in different participants. *(6 points)*

Core 5.3: "Such differences remain meaningful only if the same underlying content and affective tendencies can still be followed with reasonable consistency."

(a) Give the design effect and the effective sample size of the draft allocation. (2 points)
(b) Propose a better allocation of the 800 trials within the recruitment cap and justify it with numbers, saying what your allocation does for each aim. (4 points)

---

**4.** Study GV-2 was preregistered with one confirmatory family: the five tests below, to be corrected together by Holm's procedure at α = .05. *(6 points)*

| Test | Core prediction | Operation | p |
|---|---|---|---|
| T1 | 4.1 Persistence | stakes on persistence run, steam fixed | .009 |
| T2 | 4.1 Bias under ambiguity | longer runs → more steamy displays read toward the predicted valve | .020 |
| T3 | 4.1 Resolution through contradiction | a contradicting valve → shorter runs | .38 |
| T4 | 4.2 Simulation constraint | after a trained-valve block, predictions under steam shift toward the trained valve | .003 |
| T5 | 4.2 Retrieval bias | after the trained-valve block, recall favours trained-valve trials | .013 |

(a) Apply Holm: set out each rung's threshold and decision, and say which tests are rejected. (2 points)
(b) How many tests would Bonferroni reject? (1 point)
(c) Which analysis does the report present as its confirmatory result, and why? (1 point)
(d) After seeing the results, the analyst proposes to report T3 on its own 'because contradiction is a different mechanism', leaving a family of four. Work out whether this changes any decision here, then decide whether it is allowed and justify your answer. (2 points)

---

**5.** Two studies test Core 2.3's null claim. In each, the team keeps fixed what is shown (the valve display), what is recalled (a note about yesterday's watering, read before the trial) and what is predicted (a sealed prediction that the program assigns on test trials), and varies only the stakes; rated intensity is higher at 10 tokens in both. Outcome: the share of ambiguous readings in the same window that point toward the sealed prediction (percentage points, 10 tokens minus 1 token). Bounds: ±4, from the team's prespecified SESOI. *(6 points)*

Core 2.3: "It does not contribute representational content to the integrated state and does not alter integration weighting."

| Study | Estimate | 90% CI | 95% CI |
|---|---|---|---|
| GV-E1 | 1.05 | [−1.8, 3.9] | [−2.35, 4.45] |
| GV-E2 | −1.6 | [−5.2, 2.0] | [−5.89, 2.69] |

(a) Give the Convention 13 verdict for each study, with the reason. (2 points)
(b) Formulate a bounded conclusion about Core 2.3 for each study. (3 points)
(c) A colleague says GV-E2 'fits the second Core 2.1 table, which lists affect among what the current state integrates'. Reply in two sentences. (1 point)

---

**6.** The GV-D preregistration declared three confirmatory claims, each tested at α = .05 — C1: stakes lengthen persistence runs; C2: stakes increase bias (two-sided test); C4: the stakes effect on persistence is larger under steam (interaction) — and a manipulation-check claim, C3: arousal is equated across stakes (Convention 8, 90% CI). The GV-D report and an audit of its data show four deviations. *(6 points)*

| Deviation | What the audit found |
|---|---|
| (a) | Probe codes are reported as 'same / partial / none' instead of the registered 'M / P / N'; a footnote gives the one-to-one mapping. These codes score persistence runs, the outcome of C1 and C4. |
| (b) | C2 was tested one-sided 'because TFL predicts a direction'; the Methods section says so. Two-sided p = .07; one-sided p = .035. |
| (c) | C3 is reported with a 95% CI for the arousal difference, [−0.3, 0.4], instead of the registered 90% CI; the report does not mention the change. The registered 90% CI is [−0.24, 0.34]. |
| (d) | Data from 12 pilot participants were added to the sample for the interaction test (C4); the report does not mention it. With the registered sample only, p = .11 instead of the reported .04. |

Core 4.6: "Adaptations are permitted at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings."

(a) Audit each deviation: classify it as disclosed or undisclosed and as consequential or inconsequential, and justify each classification. (4 points)
(b) Decide which of C1–C4 keep confirmatory status as reported, and explain. (2 points)
