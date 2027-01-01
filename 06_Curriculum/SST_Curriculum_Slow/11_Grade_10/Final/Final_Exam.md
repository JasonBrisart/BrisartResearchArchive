# Final Examination — Affective Weight and Persistence
**Grade 10** · Affective Weight and Persistence · **Quarter 4** · **50 minutes** · **50 points**

Name: ______  Date: ______

Work alone; calculator allowed, no notes; every case is invented; show every step and round only final answers to two decimals; quote the manuscript word for word with its section number, or paraphrase without quotation marks.

Unless an item says otherwise, use these classroom conventions (not manuscript values): warmth is on a 0–10 scale with 5 neutral (C1); the prediction equals the state, f(S) = S, so F̂_t = S_t (C3); the update is S_{t+1} = S_t + α·ε_t with ε_t = F_t − F̂_t (SST Appendix B.2).

---

**1.** *(5 points)* Idris, an invented member of a school jazz band, predicted the band's response to his first solo on the band's feedback form, which runs in equal steps from **1 = very warm** to **9 = very cold**: he predicted **2**. The band's response was logged as **warmth 6** on the 0–10 warmth scale. The band handbook converts form scores to warmth with warmth = (9 − form score) × 1.25 (a classroom convention, not a manuscript value). His state before the solo equals his converted prediction, and the case states α = 0.4. (a) Check the handbook rule at both ends of the form, and say what the rule fixes about the two scales. (b) Compute F̂, ε, ΔS and the new state. (c) A bandmate converts with (form score − 1) × 1.25 instead. Give the ε this produces, and evaluate the bandmate's rule: what does it get wrong, and what does it do to the direction of the update?

---

**2.** *(5 points)* Arlo, an invented member of a swim club, has S_1 = 9. The coach's response is warmth 1 at each of the next two sessions (F_1 = 1, F_2 = 1). (a) Compute ε, ΔS and the state after each session with α = 0.25, and again with α = 0.75. (b) Compute the volatility of each path (mean absolute update per round, C12). (c) A club newsletter prints the α = 0.75 path as *Arlo's real learning rate*. Evaluate the newsletter's claim: say what the two paths do show, why neither can reveal Arlo's learning rate, and propose the record and the method that would be needed to estimate one (and what even that estimate would describe).

---

**3.** *(4 points)* Bea, an invented member of a garden club, has S_1 = 2; α = 0.5. The record for three club meetings reads:

- Meeting 1: warmth 6
- Meeting 2: *no meeting (the garden was closed for a holiday)*
- Meeting 3: warmth 9

(a) Give S_2, S_3 and S_4 using the classroom convention for a round in which no feedback was sampled. (b) A volunteer's spreadsheet filled the blank with 0. Give S_4 under that reading, and decide whether the record supports that reading, with your reason. (c) A separate round from Bea's record has F̂ = 7 and F = 6. Give ε, say whether the feedback is favorable, unfavorable or neutral, and decide whether the round counts as disconfirmatory feedback, the term SST 2.2 uses in "The system is especially sensitive to disconfirmatory feedback". Justify your answer.

---

**4.** *(6 points)* Dov, an invented member of a school orienteering club, has S_1 = 3. Round 1: F_1 = 9, delivered as loud applause, coded **H**. Round 2: F_2 = 2, delivered as a quiet remark, coded **L**. (a) Compute S_2 and S_3 under the fixed-α rule with α = 0.5. (b) Compute S_2 and S_3 under the intensity-weighted rule with α_H = 0.75 and α_L = 0.25. (c) Declare the conventions your answers depend on, saying which come from the manuscript and which are classroom conventions. Then decide which of them the difference between your two values of S_3 comes from, and justify your answer.

---

**5.** *(5 points)* Hana is an invented actor in a youth theatre. Three rounds of her record give the prediction error, the recorded update and who gave the feedback:

| Round | ε | ΔS | Feedback from |
|---|---|---|---|
| 1 | 4 | 1.0 | a fellow actor |
| 2 | −5 | −3.5 | the director |
| 3 | −2 | −0.5 | a fellow actor |

A cast member writes: *Round 2 moved Hana's state three and a half times as far as round 1, so the most surprising round got the greatest weight, just as SST 3.2 says.* (a) Compute the update ratio ΔS_t ÷ ε_t for each round. (b) Decide whether this record shows a bigger weight for round 2 or only a bigger change, and explain why comparing the sizes of the changes alone cannot decide this. (c) Name the rival explanation, visible in the record, that competes with surprise. Then propose the one further round that would best tell the two apart, and say what each explanation predicts for its update ratio.

---

**6.** *(4 points)* Zola keeps the invented record of a cycling club. She coded each piece of feedback to riders as H or L intensity and found update ratios of about 0.6 on H rounds and about 0.2 on L rounds. She then notices that every H round was given at the end-of-ride meeting in front of the whole club, and every L round was given one-to-one during the ride. (a) Name the confound and explain why it stops the record from supporting the intensity-weighted rule. (b) Zola proposes to fix it next season by also giving some H feedback one-to-one during the ride and comparing those rounds with the one-to-one L rounds. Evaluate her fix: what could it show, and what could it not? (c) Lay out a design that separates the two factors completely, naming its cells and how many rounds you want in each, and say what pattern of ratios would favour intensity and what pattern would favour the setting.

---

**7.** *(6 points)* Cass, an invented member of a climbing club, has S_1 = 4; fixed α = 0.6; F_1 = 9, F_2 = 4, F_3 = 1. Round 3's feedback was a shouted rebuke from the instructor, coded H. (a) Compute S_2, S_3 and S_4 step by step, then write S_4 as weights on S_1, F_1, F_2 and F_3 and check that it gives the same S_4. (b) A teammate says: *F_3 has the biggest weight, 0.6, which shows that intense feedback carries greater weight.* Evaluate the claim, and say in what sense your weights do fit SST 3.4's phrase "producing a temporally cumulative identity model". (c) The next two club nights are cancelled. Give the two states B.2 predicts with the missing-round convention (C5), then the two states under a decay term with d = 0.5 toward baseline B = 5, S_{t+1} = S_t − d·(S_t − B) (classroom convention C9). What would a record of Cass's state after those two nights have to show to favour each model?

---

**8.** *(5 points)* An invented café volunteer team kept this record. Each condition is one volunteer's change produced by feedback; the delayed measure was taken after two weeks with no feedback. Baseline = 2 in every condition.

| Condition | Feedback that made the change | Post-update S | Delayed S |
|---|---|---|---|
| A | one H event | 7 | 5.5 |
| B | three L events | 7 | 4 |
| C | one L event | 4.5 | 3 |

(a) Compute the retention for each condition, (delayed S − baseline) ÷ (post-update S − baseline) (classroom convention C11). (b) Find the pair of conditions that can test intensity and the pair that can test repetition, justify each choice, and say what each comparison shows in this record. (c) A team note says: *A against B proves intensity, not repetition, governs persistence.* Evaluate the note, and propose the one condition the team would need to add to make the comparison it wants. (d) What does B.2 with C5 predict for the delayed states? SST 5.4 says that SST "underrepresents the role of autobiographical memory in simulation persistence": in one or two sentences, say what B.2's prediction and this record together show about that admission.

---

**9.** *(5 points)* Fen, an invented member of a bell-ringing society, has two recorded rounds (ε, ΔS): round 1 (4, 1.2); round 2 (−2, −0.8). (a) Using the sum of squared errors over these two rounds, compare α = 0.25 and α = 0.5 and say which fits better (classroom convention C13). (b) Two coders coded intensity without seeing ΔS. Coder X: round 1 L, round 2 H. Coder Y: round 1 H, round 2 L. Using update ratios, give α_H and α_L under each coder, and the coders' inter-rater agreement. (c) Decide whether the change of coder alters your answer to (a), and say what it does alter. SST 5.3 says that SST "does not predict the valence or intensity of emotional responses in a universal way": explain what this means for settling the coders' disagreement.

---

**10.** *(5 points)* An invented science-fair poster states:

> *SST's α proves that intense feedback reshapes identity.*

Three extracts from the manuscript, printed exactly:

- SST Appendix B.2, on what α does in the update: "modulating how strongly feedback reshapes identity"
- SST Appendix A, Emotional Salience Modulation: "SST posits that highly affective feedback exerts greater influence on simulation recalibration than neutral feedback."
- SST Appendix C.3, the end of its hypothesis: "leading to faster and more volatile simulation updates"

Write a bounded conclusion of four to six sentences in reply. It must: quote SST 3.2's weighting sentence and SST Appendix B.1's description of α exactly, with sections, and state the tension between them; say whether the Abstract's A(t) can be taken to be α; cite SST 5.0 and SST 5.1, and say what kind of statement the C.3 extract is; explain where the poster's words "reshapes identity" come from and why that source cannot support the poster; and say what this year's invented records can and cannot support.
