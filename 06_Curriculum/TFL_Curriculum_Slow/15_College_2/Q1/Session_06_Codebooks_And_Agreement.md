# Session 6 — Codebooks and Agreement
**College Year 2** · Operationalisation and First Critique · **Quarter 1** · **75 minutes**

| | |
|---|---|
| **Question** | Can two blind coders who follow the codebook agree on whether a later response matches the earlier one? |
| **By the end** | Students compute percent agreement and Cohen's kappa by hand, apply a codebook repair and recompute, trace remaining disagreements to missing rules and write the next rule, name all four capture failures, and explain why agreement does not show that a code is about Sim(t). |
| **Source** | Core 3.4 Variable Closure and Boundary Conditions ("Simulation coding" row); classroom conventions 3 (agreement threshold) and 6 (partial-match rule) |
| **Before** | [Session 5 — Confabulation and Prespecification](Session_05_Confabulation_And_Prespecification.md) |
| **After** | [Session 7 — What Report Cannot Carry](Session_07_What_Report_Cannot_Carry.md) |
| **Student material** | [Printout](Printouts/Session_06_Printout.md) · [Homework](Homework/Session_06_Homework.md) |
| **Materials** | Printout (the 10-item preparation table, the κ formula and frame, the 20 Marsh Gate response pairs with both coders' codes, codebook v1 and the repair rule, the blank 2×2 tables, the blinding paragraph, exit ticket); calculators |
| **Timing** | Reading Check 10 · Short Lecture 15 · Problem Lab 30 · Discussion 15 · Wrap-Up 5 = 75 minutes |

## The idea

A sealed, scoreable record (Sessions 4–5) is the first half of a Sim(t) capture. The second half is deciding, for each later response, whether it reports the same content. Core 3.4 states what this decision is for: "The active simulation must remain identifiable so later cycles can be compared against it." The comparison is done by people following written rules, and the rules can be bad.

Terms:

- **codebook** — the written rules that assign every possible response to exactly one code, with worked examples including borderline and unscoreable cases.
- **blind coding** — coding by someone who does not know the condition, the hypothesis or the outcome of the trial being coded.
- **percent agreement** — the proportion of items two coders code identically.
- **Cohen's kappa (κ)** — agreement corrected for chance: κ = (Pₒ − Pₑ) / (1 − Pₑ), where Pₒ is observed agreement and Pₑ the agreement expected from each coder's code proportions.
- **capture failure** — one of four ways a Sim(t) record fails: leading prompt, unscoreable content, retrospective reconstruction, unblinded coding.
- **partial-match rule** — the codebook rule that decides whether a response sharing some but not all of the identified content counts as a match.

Why correct for chance? Two coders who each say "Match" most of the time will agree often even if they decide independently. For two codes, Pₑ = (A's Match proportion × B's Match proportion) + (A's No proportion × B's No proportion).

Two conventions are introduced here and used identically all year:

> **Agreement threshold.** κ ≥ 0.60 is an instructional convention for "acceptable agreement" in this course, not a manuscript value or a universal standard.

> **Partial-match rule (Marsh Gate and similar tasks).** Same agent and same action = Match (M), whatever the timing word; same agent, different action = Partial (P); different agent or no content = No match (N); unscoreable responses are excluded and counted.

For agreement in this session, coders record Match or No match; a Partial counts as No match. The three-way M/P/N distinction does its main work in Session 11, when runs of probes are scored.

The point students most often miss (misconception 6): agreement is a property of the *coding*, not of the *construct*. Two coders can agree perfectly on a code that has nothing to do with whether the later content matches the earlier simulation. High κ shows the rule is applied consistently; it cannot show the rule tracks Sim(t).

## Reading Check (10 minutes)

**Assigned:** Core 3.4, the "Simulation coding" row of the table: "The active simulation must remain identifiable so later cycles can be compared against it." **Why:** matching is the coding task. **What to notice:** "so later cycles can be compared against it": the code exists to compare later content with an earlier record, which is what two coders must do the same way. **Preparation question:** compute Pₒ for the 10-item table on the printout. **Effort:** about 20 minutes.

*Check (4 minutes).* The table: Coder A M M N M N N M M N M; Coder B M N N M N M M M N M. Identical on items 1, 3, 4, 5, 7, 8, 9, 10 → Pₒ = 8/10 = **0.80**. Ask: is 0.80 good? Take answers, then: "A codes Match on 6 of 10 and B on 6 of 10. How often would they agree by chance?" Pₑ = 0.6 × 0.6 + 0.4 × 0.4 = 0.52; κ = (0.80 − 0.52)/(1 − 0.52) = 0.28/0.48 = 0.58. Do not dwell; the Short Lecture works it properly.

*Remaining 6 minutes.* Read the Core 3.4 cell again. "Compared against it" — by whom, with what rule? The Core does not say. The codebook is the study's answer, and a study choice to be declared.

## Short Lecture (15 minutes)

*Script.* "Wrenfield coders Saskia Lund (Coder A) and Dev Arran (Coder B) each coded 20 Marsh Gate response pairs. In each pair, the first response was given at the grey screen and sealed; the second was given at a later probe. The question for each pair: does the later response report the same content? They worked from codebook v1, which had one rule: *Match if the later response describes the same expected event as the first.*" The 20 pairs and both coders' codes are on the printout.

### Worked example

Before repair: both Match 9, both No 6, A Match–B No 3, A No–B Match 2.

1. Pₒ = (9 + 6)/20 = 15/20 = **0.75**.
2. A's Match proportion = (9 + 3)/20 = 0.60; A's No = 0.40. B's Match proportion = (9 + 2)/20 = 0.55; B's No = 0.45.
3. Pₑ = 0.60 × 0.55 + 0.40 × 0.45 = 0.33 + 0.18 = **0.51**.
4. κ = (0.75 − 0.51)/(1 − 0.51) = 0.24/0.49 = 0.4898 → **κ = 0.49**.
5. Against the convention: 0.49 < 0.60, so the codes are not yet usable. The response is to repair the codebook and recode, not to choose one coder's codes.

Then look at *where* they disagreed (pairs 16–20). Pair 16: "The bus pulls out straight away." / "The bus pulls out in a minute or so." Saskia: Match; Dev: No — he read the change of timing as a different event. Pair 19: "The man at the stop gets on the bus." / "The man at the stop waves the bus down." Dev: Match ("same man, same moment"); Saskia: No. Codebook v1 said nothing about either situation. The repair is the partial-match rule.

### Non-example

After the repair, Saskia recodes the pairs again for a second check. This time she codes with the session sheet beside her, which shows which clips were in the high-intensity condition. Her codes and Dev's now agree on 19 of 20 pairs. It looks like the codebook is working. It is not evidence of that: Saskia knew the condition and, perhaps without meaning to, resolved borderline pairs in the high-intensity clips toward Match. That is the fourth capture failure, **unblinded coding**. The repair is procedural: coders work from an export that shows only pair numbers and the two responses, with condition, hypothesis and outcome removed; agreement is computed only on blind codes.

## Problem Lab (30 minutes)

### Guided practice

Apply the partial-match rule to the five disagreement pairs. For each, decide the code under the rule and whether the disagreement is resolved. Support: the printout's decision column asks "Same agent? Same action? → M / P / N".

| Pair | First response / later response | Under the rule | Resolved? |
|---|---|---|---|
| 16 | "The bus pulls out straight away." / "The bus pulls out in a minute or so." | Same agent, same action, timing word differs → M | Yes: Dev recodes to Match |
| 17 | "The van turns into the side road." / "The delivery lorry turns into the side road." | Is the van the lorry? The rule does not say how to decide "same agent" when the description changes | No |
| 18 | "The cyclist stops at the stop line." / "The cyclist pulls in behind the bus." | Same agent; is "pulls in behind the bus" the same action as "stops at the stop line"? The rule does not say | No |
| 19 | "The man at the stop gets on the bus." / "The man at the stop waves the bus down." | Same agent, different action → P → No match | Yes: Dev recodes to No |
| 20 | "Someone crosses the road." / "The woman with the pram crosses." | "Someone" names no particular agent; the rule does not say | No |

Recount after repair: both Match 10, both No 7, A Match–B No 2 (pairs 17, 18), A No–B Match 1 (pair 20).

- Pₒ = 17/20 = **0.85**.
- A Match = 12/20 = 0.60 (unchanged); B Match = 11/20 = 0.55 (Dev moved one pair each way).
- Pₑ = 0.60 × 0.55 + 0.40 × 0.45 = **0.51**.
- κ = (0.85 − 0.51)/0.49 = 0.34/0.49 = 0.6939 → **κ = 0.69**, which meets the κ ≥ 0.60 instructional convention.

Students should notice that Pₑ did not change: the repair raised agreement without changing how often each coder said Match.

### Independent application

Alone:

(a) Write **one** further codebook rule that would resolve at least two of the three remaining disagreements (17, 18, 20). Include one worked example for the codebook, and say which pairs it resolves and which code each gets.

(b) Name all four capture failures, and for each write which session's procedure protects against it.

*Expected answers.* (a) Several rules work; for example: *"Agent identity: two descriptions name the same agent if the clip's agent list (prepared by the lab before coding) contains only one agent fitting both; 'someone', 'a person' or 'a vehicle' with no further description is treated as no particular agent, so the pair is at most Partial."* With an agent list showing one large vehicle at the side road, pair 17 → M; pair 20 → P (No match). Pair 18 needs an action rule (e.g. a short list of actions the lab treats as the same, prepared before coding: "stops", "waits", "pulls in" = stopping); accept a rule that resolves 17 and 18 instead. Credit requires: one general rule (not a ruling on one pair), a worked example, and correct codes for the pairs claimed. (b) Leading prompt — Session 4 (prompt names no outcome); unscoreable content — Session 4 (prompt asks for one specific outcome; unscoreable answers excluded and counted); retrospective reconstruction — Session 5 (sealed records); unblinded coding — Session 6 (coders see only pair numbers and responses).

## Discussion (15 minutes)

1. *Two coders code whether each later response contains more than eight words. They agree on all 20 pairs: κ = 1.00. Does this code measure whether Sim(t) persisted?*

   *Expected reasoning:* No. κ shows the rule is applied consistently. Word count has no bearing on whether the later content matches the earlier simulation. Agreement is necessary for a usable code, not sufficient for a valid one: whether the code tracks the construct is a separate question (construct validity, Session 10).

   *Common wrong answer:* "Yes — perfect agreement means it's a good measure."

   *Response:* "Good at what? Tell me what this code would say about pair 10, where the cyclist brakes and then the bus pulls out."

2. *After repair, Dev's codes changed on two pairs and Saskia's on none. Does that mean Saskia is the better coder and the lab should use her codes?*

   *Expected reasoning:* No. Both coded under a rule that did not cover those pairs; Saskia happened to resolve them the way the new rule does. Choosing a coder after seeing the results is itself a decision taken after the data; the lab writes the rule, both coders recode, and κ is recomputed. Coder disagreements are information about the codebook.

   *Common wrong answer:* "Yes — she got them right."

   *Response:* "Right according to which rule? It didn't exist when she coded them."

3. *Is κ = 0.60 a standard set by the manuscripts or by the field?*

   *Expected reasoning:* Neither, for this course. It is an instructional convention for "acceptable agreement", labelled as such. Neither edition gives any agreement threshold; Core 4.6 leaves the observational scheme to the study. A real study should state and justify its threshold in advance.

   *Common wrong answer:* "It's the standard — everyone uses it."

   *Response:* "Find it in either edition." Then: "So if a study used 0.70 instead, would it be breaking a rule, or making a different declared choice?"

## Wrap-Up (5 minutes)

**Exit ticket**
1. n = 10: both Match 6, both No 2, A Match–B No 1, A No–B Match 1. Compute Pₒ, Pₑ and κ.
2. Which capture failure: "The coder listened to each participant's whole session recording, including the clip endings, before coding."
3. In one sentence: why can κ not show that a code is about Sim(t)?

**Answers**
1. Pₒ = 0.80; A Match 0.70, B Match 0.70; Pₑ = 0.49 + 0.09 = 0.58; κ = 0.22/0.42 = 0.52 (0.5238).
2. Unblinded coding (the coder knew the outcome).
3. κ measures whether two coders apply the same rule the same way; whether the rule tracks the construct is a separate question.

*Close.* "We now have a full Sim(t) capture: prompt, sealing, codebook, blind coders, agreement. Next session asks what such a record cannot carry, however well it is made." Reminder: the Pellam Station project needs Pₒ and κ with working; today's frame is the one to use.

## Support and extension

- **Support.** A 2×2 frame with the cells labelled *both M · A M, B No · A No, B M · both No* and the margins shaded; students fill cells, add margins, and then compute Pₑ from the margins only. Write the reminder beside it: "Pₑ uses the margins, Pₒ uses the diagonal."
- **Extension.** Construct two invented 20-pair tables with the same Pₒ = 0.85 but very different κ (one where both coders say Match on almost every pair, one where they split evenly). Compute both κ values and explain what it means for a study when nearly every pair is a Match.

## Homework notes

Glenrothes coding table (invented, n = 20). Tasks and marking:

- **Task 1 (4 points).** Pₒ = (10 + 5)/20 = 0.75 (1); A Match = 11/20 = 0.55, B Match = 14/20 = 0.70 (1); Pₑ = 0.55 × 0.70 + 0.45 × 0.30 = 0.385 + 0.135 = 0.52 (1); κ = 0.23/0.48 = 0.4792 → 0.48 (1). Error carried forward.
- **Task 2 (2 points).** 0.48 is below the κ ≥ 0.60 instructional convention, so the codes are not yet usable (1); next step: find the disagreements, repair the codebook with a general rule, have both coders recode blind, recompute (1). "Use Coder A's codes" earns 0 for the second point.
- **Task 3 (2 points).** Unblinded coding: Coder B ran the sessions and heard the outcomes (1). Repair: a coder who did not run the sessions works from an export without condition or outcome (1).
- **Task 4 (2 points).** κ shows consistency of applying the rule (1); whether the rule tracks whether the later content matches the earlier simulation is a different question that agreement cannot answer (1).
