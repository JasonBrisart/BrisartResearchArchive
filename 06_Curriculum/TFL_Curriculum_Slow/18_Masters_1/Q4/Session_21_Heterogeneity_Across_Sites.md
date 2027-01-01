# Session 21 — Heterogeneity Across Sites
**Master's Year 1** · Validity, Identification and Replication · **Quarter 4** · **100 minutes**

| | |
|---|---|
| **Question** | Do four sites estimate one effect — and does Q1's decisive choice explain the spread? |
| **By the end** | Students compute Q, df and I² for a set of site estimates and read them correctly (including when I² = 0 means nothing); split the sites by a candidate moderator, compute the within-subgroup Q and the share of Q the moderator accounts for; say why a moderator found this way is a hypothesis and how to test it; and judge whether site differences can be read as the between-person differences Core 5.3 describes. |
| **Source** | Core 5.3 Generalizability and Individual Differences; Core 4.6 Scope of Empirical Specification (open parameter values and coding labels); Session 4's robustness grid (the partial-match rule as the decisive choice) |
| **Before** | [Session 20 — Did It Replicate?](Session_20_Did_It_Replicate.md) |
| **After** | [Session 22 — Which Edition Did It Test?](Session_22_Which_Edition_Did_It_Test.md) |
| **Student material** | [Printout](Printouts/Session_21_Printout.md) · [Homework](Homework/Session_21_Homework.md) |
| **Materials** | Printout (OG-M protocol and site table, Convention 4, Convention 14, Convention 15, Q worksheet, the imprecise-sites table, subgroup worksheet, OG-M wave 2 table, exit ticket); calculators; clean copies of the Core Edition |
| **Timing** | Reading Check 10 · Short Lecture 20 · Problem Lab 40 · Discussion 25 · Wrap-Up 5 = 100 minutes |

## The idea

Session 20 compared two studies. With two, a disagreement can be sampling error or a real difference, and there is little power to tell which. With several sites running one protocol, the question can be asked properly: is the spread of site estimates larger than sampling error alone would produce? **Heterogeneity** is *variation among study or site estimates beyond what sampling error explains.*

Two statistics, both from Convention 14:

- The **Q statistic**: *Σw(d − pooled)², compared with df = k − 1.* Each site's squared distance from the pooled estimate is weighted by its precision. If every site estimated the same effect, Q would on average be about equal to its df. Q well above df means more spread than sampling error predicts.
- **I²**: *(Q − df)/Q, set to 0 when Q < df: the share of variation attributed to real differences.* It is a share of the *variation among estimates*, not a share of participants, sites or anything else.

A **moderator** is *a study or site feature (e.g. partial-match rule) that accounts for heterogeneity.* The check used in this course: split the sites by the candidate feature, compute Q inside each subgroup around that subgroup's own pooled estimate, and compare the sum of the within-subgroup Q values with the total Q. Whatever the split removes is the share of Q the feature accounts for. A feature found this way after the data is a hypothesis, not a finding (Discussion, Prompt 2).

**Convention 14 (pooling and heterogeneity):** w = 1/SE²; pooled = Σw·d/Σw; SE = √(1/Σw); 95% CI = ±1.96·SE; prediction interval for a replication = d_orig ± 1.96·√(SE_orig² + SE_rep²); Q = Σw(d − pooled)², df = k − 1; I² = (Q − df)/Q, 0 if negative. Fixed-effect only.

'Fixed-effect only' matters today. A fixed-effect pooled estimate assumes one common effect. When I² is large, that assumption is doubtful, and the pooled number describes no site in particular. This course does not teach models that estimate a distribution of effects; it teaches students to say when a single pooled number should not be the headline.

What the manuscript adds. Core 5.3 reads: "Between-person variation may be understood as differences in how readily simulations persist, how quickly they fade, and how strongly contradiction redirects them. Such differences remain meaningful only if the same underlying content and affective tendencies can still be followed with reasonable consistency." The first sentence permits variation; it does not predict any particular amount. The second sentence sets a condition. Sites that code content by different rules are not following "the same underlying content ... with reasonable consistency", so spread that tracks the coding rule is evidence about the rule, not about people. The rule itself is one of the choices Core 4.6 leaves open ("parameter values" and "coding labels" may be adapted) and neither edition fixes (tension 2): that is why it can differ between sites at all.

The misunderstanding this session exists to prevent: **'Spread across sites shows that people differ, as Core 5.3 says.'** Heterogeneity is a fact about estimates. Whether it is a fact about people depends on whether the sites measured the same thing the same way.

## Reading Check (10 minutes)

**Assigned reading:** Core 5.3 Generalizability and Individual Differences (two sentences).

- **Why assigned:** a multi-site study is the first place where between-person and between-site variation can be confused. Core 5.3 is the passage a programme will cite when its sites disagree.
- **What to notice:** "may be understood as" (a permission, not a prediction); the three dimensions of variation (persist, fade, redirect); and the condition "remain meaningful only if", with its object "the same underlying content and affective tendencies".
- **Preparation question:** *What must stay "followed with reasonable consistency" across sites?*
- **Effort:** 15 minutes before class.

**In class (10 minutes).** Four minutes on the preparation question. *Answer:* "the same underlying content and affective tendencies". In a multi-site study that means the same simulation content identified by the same rule (sealed prediction, same codes, same partial-match rule) and the same affective manipulation or measure at every site. A common answer is 'the same participants' or 'the same results'. Response: 'The sentence is about what is *followed*, the content and the tendencies, not about what is found. What in a protocol decides how content is followed?'

Six minutes: students read the OG-M protocol on the printout and mark every element the network fixed and the one it did not.

**OG-M** (invented; Five Harbours Replication Network, coordinated by Dr Jonah Westerley). Orchard Gate Task: a cart approaches a gate and the participant predicts which of three rows (east, middle, west) it will enter. The network fixed, for all four sites: stakes 1 or 10 points between person (89 participants per group per site); fog on every prediction trial (ambiguity held constant); *the 4-second window is a study convention; Core 4.6 requires fixed temporal windows but neither edition gives a length*; *probes every 20 seconds — a study convention*; blind M / P / N coding; a persistence run of 2 or more (study convention); the analysis. It left the partial-match rule to each site's existing codebook (the Halden Methods Unit's Orchard Gate studies in Sessions 7–11 used the strict rule; the network did not fix one). Sites 1 and 3 used the lenient rule; sites 2 and 4 the strict rule.

**Convention 4 (partial-match rules):** "Strict: only a probe naming the same predicted outcome counts as a match. Lenient: a probe naming the same event with a different or unspecified outcome also counts. Both are study conventions."

| Site | Rule | d (stakes effect on persistence run) | SE |
|---|---|---|---|
| 1 | lenient | .40 | .15 |
| 2 | strict | .10 | .15 |
| 3 | lenient | .55 | .15 |
| 4 | strict | .05 | .15 |

## Short Lecture (20 minutes)

**Script (about 7 minutes).** *Four sites, one protocol, four numbers from .05 to .55. Each has a standard error of .15, so each could easily land a quarter of a standard deviation from the truth by chance. Is a spread of half a standard deviation more than that? Q answers by adding up the squared distances from the pooled estimate, each weighted by how precise the site is, and comparing the total with what pure sampling error would give, about one unit per degree of freedom. I² turns the excess into a share: of all the variation we see among these four estimates, how much is more than chance? It is not the share of sites that show the effect, and it is not the share of participants. And it tells you nothing about why the sites differ. For that you need a candidate, a moderator, and you have one, because Session 4 told you which choice decides Lantern Corridor results.*

### Worked example

Q, df and I² for OG-M. Every site has SE .15, so every weight is 1/.0225 = 44.44, and the pooled estimate is the simple mean.

| Site | d | w | d − pooled | (d − pooled)² | w × (d − pooled)² |
|---|---|---|---|---|---|
| 1 | .40 | 44.44 | .125 | .015625 | 0.694 |
| 2 | .10 | 44.44 | −.175 | .030625 | 1.361 |
| 3 | .55 | 44.44 | .275 | .075625 | 3.361 |
| 4 | .05 | 44.44 | −.225 | .050625 | 2.250 |
| | | Σw = 177.78 | | | **Q = 7.67** |

Pooled = Σw·d/Σw = (44.44 × 1.10)/177.78 = **.275**; SE = √(1/177.78) = .075; 95% CI [.128, .422]. df = 4 − 1 = **3**. I² = (7.67 − 3)/7.67 = **.61, so 61%**.

Stated answer: Q is about two and a half times its df. About 61% of the variation among the four site estimates is attributed to real differences between sites rather than to sampling error. A single fixed-effect estimate of .275 describes none of the sites well: two sites are near .5 and two near 0.

A note for the teacher: if a student brings a χ² p-value for Q (about .05 here), accept it, and point out that with four sites the test has little power. This course reads Q against its df and reports I² (Convention 14).

### Non-example

The same four estimates, but each site had only about 12 participants per group, so each SE is .40 (w = 6.25).

| Site | d | SE |
|---|---|---|
| 1 | .40 | .40 |
| 2 | .10 | .40 |
| 3 | .55 | .40 |
| 4 | .05 | .40 |

Q = 6.25 × .1725 = 1.08; df = 3; Q < df, so I² = 0. A report says: *'I² = 0%: the four sites agree, so the effect is homogeneous.'*

It looks right: the statistic says zero. It is wrong for an exact reason. The estimates are exactly as far apart as before; only their precision changed. I² = 0 here means the spread is no larger than sampling error *at this precision* would produce, and with SEs of .40 sampling error could produce almost any spread. Imprecise sites cannot show that they disagree, so they cannot show that they agree either. Only the standard errors differ from the worked example, which is the feature being taught.

## Problem Lab (40 minutes)

### Guided practice

(20 minutes, pairs.) Split OG-M by partial-match rule. The printout supplies the subgroup worksheet.

| Subgroup | Sites | Pooled (equal weights) | Within-subgroup Q |
|---|---|---|---|
| Lenient | 1, 3 | (.40 + .55)/2 = **.475** | 44.44 × (.075² + .075²) = 44.44 × .01125 = **0.50** |
| Strict | 2, 4 | (.10 + .05)/2 = **.075** | 44.44 × (.025² + .025²) = 44.44 × .00125 = **0.06** |

Sum of within-subgroup Q = 0.56. Q accounted for by the rule = 7.67 − 0.56 = 7.11, which is **93%** of the total Q (7.11/7.67).

Points to draw out:
- The lenient sites estimate about half a standard deviation; the strict sites estimate almost nothing. Inside each subgroup the sites agree closely (within-subgroup Q well below its df of 1).
- This is Session 4's decisive choice again. In LC-G every significant cell used the lenient rule; here the lenient rule accounts for nearly all the spread between sites. Two paradigms and two labs now point the same way, which is worth saying in a methods memo; it is still not a test of the rule.
- Core 5.3: the sites did not follow "the same underlying content ... with reasonable consistency": under the lenient rule a probe about the cart entering a different row counts as a match. The spread is evidence about the rule, so it cannot be offered as Core 5.3 between-person variation.
- The claim the network can write is conditioned on the rule (Convention 7's habit of conditioning on the decisive choice): *with lenient coding the stakes effect on persistence runs is about d = .48 at two sites; with strict coding it is about d = .08 at two sites.*

Support (printout): the sentence starter 'The rule accounts for ___ of Q, so ___; but because ___, the rule is not yet shown to be the cause.'

### Independent application

(15 minutes, alone; last 5 minutes checking.) **OG-M wave 2** (invented). A year later the network ran four more sites, and this time let each site choose both the partial-match rule and the window (4 or 6 seconds; *the 6-second window is a study convention; Core 4.6 requires fixed temporal windows but neither edition gives a length*). Each site had SE .12.

| Site | Window | Rule | d |
|---|---|---|---|
| 5 | 4 s | lenient | .44 |
| 6 | 4 s | strict | .06 |
| 7 | 6 s | lenient | .38 |
| 8 | 6 s | strict | .12 |

Tasks: (a) pooled estimate, Q, df, I²; (b) split by window and by rule, with within-subgroup Q for each split; (c) which feature accounts for the spread, and one thing wave 2 shows that wave 1 could not.

*Expected answer.*
(a) w = 1/.0144 = 69.44 each; pooled = 1.00/4 = **.25**; deviations .19, −.19, .13, −.13; squares sum .106; Q = 69.44 × .106 = **7.36**; df = 3; I² = (7.36 − 3)/7.36 = **59%**.
(b) Window: 4 s {.44, .06} pooled .25, within Q = 69.44 × (.19² + .19²) = 5.01; 6 s {.38, .12} pooled .25, within Q = 69.44 × (.13² + .13²) = 2.35; sum 7.36 = the total: **the window accounts for none of Q**. Rule: lenient {.44, .38} pooled .41, within Q = 69.44 × (.03² + .03²) = 0.125; strict {.06, .12} pooled .09, within Q = 0.125; sum 0.25: **the rule accounts for (7.36 − 0.25)/7.36 = 97%**.
(c) The rule again. In wave 2, window and rule are crossed (each window has one lenient and one strict site), so the rule's pattern cannot be produced by the window, which wave 1 could not show because wave 1 fixed the window. It still cannot exclude every other way the lenient sites differ from the strict sites (Prompt 2). Accept a student who notes that the window subgroups have identical pooled estimates (.25 and .25) as the clearest sign that the window does nothing here.

## Discussion (25 minutes)

**Prompt 1.** The network's newsletter writes: 'The spread across OG-M's sites shows what Core 5.3 describes: people at different sites differ in how readily simulations persist.' Respond.
*Expected reasoning:* Core 5.3's first sentence allows such differences; its second makes them meaningful "only if the same underlying content and affective tendencies can still be followed with reasonable consistency." OG-M's sites did not follow content consistently: two counted partial matches and two did not, and the rule accounts for 93% of Q. The spread is evidence about a coding choice the manuscripts leave open, not about people. To read site differences as Core 5.3 variation, the network would need every site to code content by one rule and then still find spread.
*Common wrong answer:* 'Yes: Core 5.3 predicts variation, so heterogeneity supports TFL.'
*Response:* 'Does Core 5.3 *predict* variation, or *permit* it on a condition? Read the second sentence aloud, then tell me whether OG-M meets its condition.' If the student holds that the sites might differ in people as well, agree that they might, and ask what design would show it (one rule everywhere).

**Prompt 2.** With two sites per rule, does OG-M show that the partial-match rule *causes* the difference?
*Expected reasoning:* No. The rule accounts for the spread statistically, but it is confounded with everything else that distinguishes sites 1 and 3 from sites 2 and 4: participants, language, coders, local habits. It was also found after the data, so it is an exploratory moderator. Two cheap tests are available. Re-code every site's probes under *both* rules; the rule is a scoring choice, so this needs no new participants, and if the strict sites' effect rises under lenient re-coding (and the lenient sites' falls under strict), the rule is implicated directly. Then, for a confirmatory test, register the rule as a moderator, or assign it within sites, before the next wave.
*Common wrong answer:* 'Yes: the within-subgroup Q is almost zero, so the rule explains it.'
*Response:* 'It explains it *statistically*. Name one other difference between sites 1 and 3 and sites 2 and 4 that would produce exactly this table.' Then: 'Which of the two tests costs no participants at all?'

**Prompt 3.** Should the network's headline be the pooled d = .275 (95% CI [.13, .42])?
*Expected reasoning:* Not as the headline. With I² = 61%, a fixed-effect pooled estimate assumes a single effect that the data argue against; .275 is close to no site's estimate. The informative report is the rule-conditioned pair (about .48 lenient, about .08 strict), the Q and I² values, and a statement that the rule was not prespecified as a moderator. The pooled number may appear, labelled as resting on the one-effect assumption.
*Common wrong answer:* 'Yes. Pooling always gives the best estimate, and the CI excludes zero.'
*Response:* 'The best estimate of *which* single quantity? Point to the site whose effect is .275.' Then ask the student to write the headline sentence conditioned on the rule.

## Wrap-Up (5 minutes)

**Exit ticket**
1. Three sites have d = .20, .35 and .50, each with SE .10. Give the pooled estimate, Q, df and I².
2. Five sites, each with SE .45, give I² = 0%. May the report say the sites estimate one effect?
3. Which phrase in Core 5.3 must hold before site differences can be read as between-person differences?

**Answers**
1. Pooled .35; Q = 100 × (.0225 + 0 + .0225) = 4.5; df = 2; I² = (4.5 − 2)/4.5 = 56%.
2. No. With SEs of .45, sampling error could produce almost any spread; I² = 0 says only that the spread is no larger than that.
3. "followed with reasonable consistency" (of "the same underlying content and affective tendencies").

Closing sentence: 'OG-M's sites disagreed about a coding rule, not about TFL. Next session two studies agree perfectly well with their predictions, and we ask which edition's claim they were predictions of.'

## Support and extension

**Support.** Students who lose track in the Q table should compute one column at a time and check the running sum against 7.67. For students who read I² as a proportion of sites, put the non-example beside the worked example: same estimates, I² of 61% and 0%. Ask what changed, and whether the sites themselves changed.

**Extension.** For OG-M wave 1, compute the pooled estimate and 95% CI for each rule subgroup (equal weights: SE = √(1/88.89) = .106). Then decide whether the lenient–strict difference should be reported as a confirmatory or an exploratory finding, and write the preregistration entry that would make a wave 3 test of the rule confirmatory, including how the rule would be assigned.

## Homework notes

**Homework 21 (Weir Gauge Task, dataset WG-21; 10 points).** Five sites ran one Weir Gauge protocol; the protocol left the probe interval to each site. Sites 1, 3 and 5 probed every 15 seconds; sites 2 and 4 every 30 seconds (both study conventions). Estimates: site 1 .48 (SE .12); site 2 .14 (SE .10); site 3 .52 (SE .16); site 4 .10 (SE .08); site 5 .41 (SE .20).

- **Task 1 (4 points):** (1) weights 69.44, 100, 39.06, 156.25, 25.00; Σw = 389.76. (1) Σwd = 33.33 + 14.00 + 20.31 + 15.63 + 10.25 = 93.52; pooled = **.240**; SE = √(1/389.76) = .051; 95% CI [.141, .339]. (1) Q = **11.85** (site terms 4.00, 1.00, 3.06, 3.06, 0.72). (1) df = 4; I² = (11.85 − 4)/11.85 = **66%**. Error carried forward: a wrong pooled value used correctly loses only that point. Common error: an unweighted mean (.33), which ignores that site 4 carries the largest weight.
- **Task 2 (3 points):** (1) 15-second sites: Σw = 133.51; pooled .479; within Q = 0.18. (1) 30-second sites: Σw = 256.25; pooled .116; within Q = 0.10. (1) Sum 0.28; the interval accounts for (11.85 − 0.28)/11.85 = 98% of Q.
- **Task 3 (3 points):** (1) Core 5.3: the sites did not follow content with the same probe schedule, so the spread cannot be read as between-person differences in "how readily simulations persist"; it tracks an open choice. (1) The moderator is exploratory: the interval was not registered as a moderator and is confounded with the sites. (1) A test: thin the 15-second sites' probes to every second probe (a 30-second schedule) and re-score the persistence runs; this needs no new participants, and if their effect falls to the 30-second sites' level, the interval is implicated. Accept 'assign the interval at random within each site in the next wave' for this point.
