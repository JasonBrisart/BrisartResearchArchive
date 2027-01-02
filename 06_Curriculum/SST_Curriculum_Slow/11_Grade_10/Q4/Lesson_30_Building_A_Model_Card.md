# Lesson 30 — Building a Model Card
**Grade 10** · Affective Weight and Persistence · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | What must be declared for someone else to check our model? |
| **By the end** | Students show with a calculation that a rule's name does not fix its output, write a model card for the intensity-weighted rule that declares every convention, quotes its sources and names its tensions, and audit an invented card for missing or mislabelled declarations. |
| **Source** | SST Appendix B: Symbolic Loop Formalism — B.1 Core Loop Variables, B.2 Loop Dynamics; SST 3.2 Affective Weighting of Feedback; SST Abstract; SST 5.0 Limitations and Future Work; SST 5.1 Lack of Direct Neural Tracing; SST 5.2 Temporal Resolution Constraints; SST 5.3 Ambiguity in Subjective Valence; SST 5.4 Role of Memory and Narrative Coherence; SST Appendix C: Experimental Testing Paradigms — C.3 Emotional Feedback Learning Rate Calibration |
| **Before** | [Lesson 29 — Bounded Conclusions from a Study Report](Lesson_29_Bounded_Conclusions_From_A_Study_Report.md) |
| **After** | [Lesson 31 — Practice Final](Lesson_31_Practice_Final.md) |
| **Student material** | [Printout](Printouts/Lesson_30_Printout.md) · [Homework](Homework/Lesson_30_Homework.md) · [Q4 Project (due after this lesson)](Project/Q4_Project.md) |
| **Materials** | Printout (reproducibility problem, model card template, the worked fixed-α card, Group Larch's invented card); the year's convention list C1–C13 on the board; the Q4 Test follows this lesson in its own period |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

All year, every calculation has rested on choices the manuscript does not make: a scale, a predictive function, α values, a rule for missing rounds, an intensity code, a fitting method. Each was labelled "classroom convention, not a manuscript value" where it appeared. A **model card** collects them in one place so that someone else can reproduce the numbers and see exactly where the manuscript stops and the classroom model begins.

Definition taught today:

- **model card**: a one-page declaration of a classroom model: rule, conventions, source sections, tensions, what it can and cannot show.

The test of a card is practical: could a reader who has only the card and a record compute the same states? And could the reader tell, line by line, which parts are SST's and which are ours?

**Card sections used in this course:** (1) Name and purpose; (2) Rule, in plain text; (3) Declarations: scale, f, α values, intensity coding, missing rounds; (4) Not included (what the rule leaves out); (5) Sources, quoted exactly with sections; (6) Tensions; (7) What fits have shown and have not; (8) Use: invented records only.

**The misunderstanding this lesson prevents:** that naming a rule ("the intensity-weighted rule", "B.2") is enough for others to check it, and that a convention used often enough becomes part of SST.

## Opening Problem (7 minutes)

Two invented student groups were given the same Tavi round: S_1 = 6, F_1 = 2, intensity coded H. Both say they used "the intensity-weighted rule".

- Group Ash reports S_2 = 3.
- Group Birch reports S_2 = 3.6.

Ask: *Which group made a mistake?*

Work: ε = 2 − 6 = −4 (with f(S) = S). Group Ash used α_H = 0.75 (the Q2 lesson value, C7): ΔS = −3, S_2 = 3. Group Birch used α_H = 0.6 (the ratio-work value, C7): ΔS = −2.4, S_2 = 3.6.

Likely answers and responses:
- *Ash is right, 0.75 is the real value.* Ask: real according to what? SST gives no α value (B.1, B.2). Both are classroom conventions.
- *Neither made a mistake; they used different numbers.* Correct. Then: what would have prevented the confusion? (A declaration of α_H.) And what else could make two groups differ? (f, the scale, how H was decided.)

## Mini-Lesson (11 minutes)

Script: *A rule's name is not a rule. To check each other's work we need the declarations written down, separated from what the manuscript says. That one page is a model card.* Write the definition and the eight sections.

### Worked example

A model card for the fixed-α rule as used in Quarter 1 (on the printout):

| Section | Entry |
|---|---|
| Name and purpose | Fixed-α update, Grade 10 Quarter 1: run B.2 by hand on invented records. |
| Rule | S_{t+1} = S_t + α·ε_t, with ε_t = F_t − F̂_t and F̂_t = f(S_t). |
| Scale | Warmth 0–10, 0 coldest, 10 warmest, 5 neutral (C1, classroom convention, not a manuscript value). Star ratings rescaled by (stars − 1) × 2.5 (C2). |
| f | f(S) = S (C3, classroom convention). B.2 names f but does not specify it. |
| α | One α on every round; 0.5 unless a case states otherwise (C4, classroom convention). SST gives no value. |
| Missing rounds | No update; S carries over (C5, classroom convention). B.2 is silent on rounds with no F_t. |
| Not included | Intensity, decay, a confirm band. |
| Sources | B.1: α is "Learning rate (affective sensitivity or emotional weighting factor)". B.2: "where f is a predictive function mapping the current simulation to expected emotional feedback". |
| Tensions | 6: the Abstract's {S(t), R(t), E(t), F(t), A(t)} has no stated crosswalk to B.1's symbols. 9: SST 5.0 "empirically grounded" versus SST 5.1 "has not yet been validated through direct neural tracing studies". |
| Shown / not shown | Shown: the arithmetic of B.2 on invented records. Not shown: that any person's simulation updates this way, or anything neural. |
| Use | Invented records only; never applied to a real person. |

Reproducibility check: from the card alone, S_1 = 4, F_1 = 7 gives ε = 3, ΔS = 1.5, S_2 = 5.5. A reader can compute it, and can see that every number except the rule's form is ours.

### Non-example

A card line: *α = 0.5 (SST's learning rate).*

Why it is wrong: SST Appendix B gives α no value; 0.5 is convention C4. The line moves a classroom choice into the manuscript, which is exactly the confusion a card exists to prevent.

## Workshop (20 minutes)

### Guided practice

Build the card for the **intensity-weighted rule** together, section by section, on the printout template. Teacher model answer:

| Section | Entry |
|---|---|
| Name and purpose | Intensity-weighted update: a classroom model of SST 3.2, used to compare with the fixed-α rule on invented records. |
| Rule | S_{t+1} = S_t + α_t·ε_t, with α_t = α_H on rounds coded H and α_L on rounds coded L. |
| Scale | Warmth 0–10 (C1, classroom convention, not a manuscript value). |
| f | f(S) = S (C3, classroom convention). |
| α values | Stated per use: α_H = 0.75, α_L = 0.25 in Q2 lesson cases; α_H = 0.6, α_L = 0.2 in ratio-work records (C7, classroom convention). When estimated: mean update ratio per code (C8) or SSE on a declared grid (C13). |
| Intensity coding | L or H from the case description (C6, classroom convention), coded from delivery features recorded at the time, by a coder who has not seen ΔS; agreement between two coders reported. |
| Missing rounds | No update (C5, classroom convention). |
| Not included | Decay (C9), a confirm band (C10), surprise weighting; no term for memory beyond S_t. |
| Sources | SST 3.2: "emotionally intense or unexpected feedback carries greater weight and leads to stronger recalibration of the simulation engine". B.1: "Learning rate (affective sensitivity or emotional weighting factor)". Appendix A: "The weighting of feedback based on emotional intensity." |
| Tensions | 8: B.2 uses one α; 3.2 says intense or unexpected feedback carries greater weight; this rule is our way of expressing 3.2, not SST's. 6: the Abstract's A(t) "Affective weight" has no stated link to α. 9: SST 5.0 versus SST 5.1, and C.3 is a proposal with no results. |
| Shown / not shown | Shown on invented records: whether H and L update ratios differ, and that the answer can depend on the coder (Lesson 28). Not shown: that intensity causes the difference; anything about real people; anything neural (SST 5.1); the manuscript gives no coding rule, and SST 5.3 admits that SST "does not predict the valence or intensity of emotional responses in a universal way", so the codes are ours. |
| Use | Invented records only; never applied to a real person. |

Sentence starter for the shown/not-shown row: *On the invented records we used, this card lets a reader … It does not let anyone conclude … because ….*

### Independent application

Audit the invented card from **Group Larch** (printout). Find three problems and write the corrected line for each.

Group Larch's card (key lines):
- *Rule: S_{t+1} = S_t + α_t·ε_t; α_H = 0.75 and α_L = 0.25 are SST's weights for intense and mild feedback.*
- *Scale: warmth 0–10 (classroom convention). f(S) = S (classroom convention). Missing rounds: no update (classroom convention).*
- *Intensity: H or L.*
- *Status: SST is an empirically grounded model (SST 5.0).*

Expected answer:
1. **α values attributed to SST.** Correct line: *α_H = 0.75, α_L = 0.25 (C7, classroom convention, not manuscript values); SST gives no α value.*
2. **No intensity coding procedure.** Correct line: *Intensity coded L or H (C6, classroom convention) from delivery features recorded at the time, by a coder blind to ΔS; two coders, agreement reported.*
3. **Status reports 5.0 only.** Correct line: *SST 5.0 calls the model "empirically grounded"; SST 5.1 says it "has not yet been validated through direct neural tracing studies"; C.3 is a proposal with no results.*

Also accept, as an additional finding, a missing tensions section (tension 8 not named).

## Discussion (8 minutes)

1. *Our card is much longer than the rule. Is that a sign the model is weak?*

   *Expected reasoning:* No; it shows how much the manuscript leaves open (scale, f, α, missing rounds, intensity codes), which is true of any model with unstated parts. The card makes that visible rather than hiding it.

   *Common wrong answer:* *yes, SST should have given all of this.*

   *Response:* That is a fair criticism of the manuscript's specification, and a card is how we record it; it is not evidence about whether SST is true.

2. *Which line of the card would change if SST 3.2 turned out to be false for a record?*

   *Expected reasoning:* The shown/not-shown row (H and L ratios would not differ); the rule could still be written and run. A card records a model, not a belief.

   *Common wrong answer:* *we would delete the card.*

   *Response:* A card for a rule that did not fit is still useful; it tells others what was tried.

3. *Why does every card end with "invented records only"?*

   *Expected reasoning:* Because nothing in the card or the fits licenses describing, diagnosing or advising anyone; the manuscript's own status (5.1) and the dependence on our conventions both rule it out.

   *Common wrong answer:* *for privacy only.*

   *Response:* Privacy is one reason; evidence is the other.

## Exit and Close (4 minutes)

**Exit ticket**
1. A card says only *f: the usual one.* What goes wrong, with a number? (Use S = 5, F = 6, α = 0.5.)
2. Name one line of your card that comes from the manuscript and one that does not.

**Answers**
1. The reader cannot reproduce the update: with f(S) = S, ε = 1 and ΔS = 0.5; with f(S) = S − 1 (Lesson 6), ε = 2 and ΔS = 1.0. "The usual one" does not say which.
2. From the manuscript: the form of the B.2 rule, or any exact quotation with its section. Not from it: any of the scale, f, α values, intensity codes, missing-round rule.

Close: *The card is the last new idea of the year. Next lesson is the practice final, which brings back one kind of reasoning from each quarter.* The Q4 Project is due now and the Q4 Test follows in its own period.

## Support and extension

**Support.** Give students the convention list C1–C13 with a column *Used by this rule? yes/no* and have them tick before writing the card. Students who are unsure whether a line is SST's search B.1–B.2 and 3.2 for the number or phrase.

**Extension.** Write the shortest change to the intensity-weighted card that would make it express surprise as well as intensity (SST 3.2 says "intense or unexpected"), for example α_t = α_H or α_L plus 0.1 × |ε_t|, capped at 1 (classroom convention). Compute one round: ε = 5, H, α_H = 0.6 gives 0.6 + 0.5 = 1.1 before the cap, so α_t = 1 (capped) and ΔS = 5: the state jumps exactly to the feedback. Ask what the cap does and why it must be declared.

## Homework notes

Homework 30: a model card for the invented Tidemark harbour app, which updates its water-level estimate with a delta rule (S = 120 cm, reading 130 cm, α = 0.3: ε = 10, ΔS = 3, new estimate 123 cm).

- **Task 1 (1 point).** The update computed: ε = 10 cm, ΔS = 3 cm, S = 123 cm.
- **Task 2 (2 points).** Card entries for scale (centimetres, no rescaling needed), f (the estimate predicts the next reading: f(S) = S), α (0.3, set by the app's designers in this invented case), and missing readings. The case does not say what Tidemark does when a reading is missing, so any declared rule earns the declaration if it is labelled as the designers' (or the student's) choice rather than as a fact about the app: for example no update (S carries over), or a stated decay toward a declared level. An undeclared or unlabelled missing-reading line earns nothing for that declaration. 1 point for any three correctly declared entries, 1 point for the fourth plus a correctly stated "not included" line (for example no tide-table trend, or no weighting of storm readings).
- **Task 3 (2 points).** 1 point: the Tidemark card has no sources from SST and no tensions, because nothing about the app depends on SST's claims about identity or affect. 1 point: the arithmetic is identical to the class card from Lesson 30, so what makes that card about SST is only its declared interpretation and sources, not its fit. No credit for saying the app "has feelings" or that the fit supports SST.
