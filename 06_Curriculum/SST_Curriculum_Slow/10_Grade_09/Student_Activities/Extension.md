# Extension Tasks
**Grade 9** · The SST Proposal · **Quarter 1–4** · **60 minutes per task**

One deeper task per quarter, run alongside the lesson named in each heading (see the [activity guide](00_ACTIVITY_GUIDE.md)). Each task deepens the reasoning of that quarter; none is simply more practice. Every case is invented, and every number the manuscript does not give is labelled as a classroom convention. Extensions are not scored; strong work may go into the portfolio. Teacher notes follow each task.

---

## Quarter 1 — The manuscript's own names (alongside Lesson 7)

Lesson 7 lined up three lists. The manuscript has a fourth set of names: the headings of Appendix A: Defined Terms and Concepts. Some match the section headings exactly; some do not.

**Task.**

1. Build a second crosswalk with two columns: each Appendix A heading, and the section heading it seems to define (from 2.1–2.5 and 3.1–3.5, plus any other section). Mark each pair *same words*, *different words, same idea (stated)*, *different words, possible match* or *no counterpart*.
2. Two pairs need close reading: Appendix A ‘Role Calibration’ against 2.4 Role Recalibration, and Appendix A ‘Identity Compression’ against 3.5 Role Compression and Identity Fixation. For each, quote the Appendix A definition and the first sentence of the section, and say whether the difference in names changes what is claimed.
3. Name one section heading in 2.1–2.5 that has no Appendix A entry at all.
4. Judge: which one naming difference would matter most to someone trying to test SST, and why? (Two or three sentences.)

**Teacher notes.**

- Same words: Affective Simulation Engine (2.1); Simulation Branching (3.3 Simulation Branching and Divergence — the heading adds "and Divergence"); Synchronization Stabilization (2.5).
- Different words, possible match: Affective Prediction Error (a thing) / 2.3 Prediction Error Detection (a process); Role Calibration / 2.4 Role Recalibration; Recursive Simulation Loop / 3.1 Recursive Simulation Updating; Emotional Salience Modulation / 3.2 Affective Weighting of Feedback; Identity Compression / 3.5 Role Compression and Identity Fixation; Feedback Synchronization / 2.5 (Appendix A also has a separate ‘Synchronization Stabilization’ entry, so the match is possible only). Feedback Decoupling corresponds to the heading of 4.4; students name it as a heading match only.
- No Appendix A entry: 2.2 Real-Time Feedback Sampling.
- Role Calibration: "The adaptive process of modifying one’s internal identity simulation based on new social feedback" (SST Appendix A); 2.4 begins "The simulation engine adapts by updating the internal model of self-in-context." ‘Re-’ suggests calibrating again after an earlier calibration; the definitions describe the same updating. Most students judge the difference small; accept either judgement with reasons.
- Identity Compression: "The consolidation of repeated successful simulations into a fixed identity construct" (SST Appendix A); 3.5 begins "Once repeated simulations yield consistent, low-error outcomes across multiple contexts, the system compresses this pattern into a stabilized identity unit." The section heading adds *fixation* and is about roles; the section adds the condition "across multiple contexts", which the Appendix A definition lacks. A strong judgement: this matters most for testing, because a test of compression needs to know whether one context is enough.

---

## Quarter 2 — Why α above 1 overshoots (alongside Lesson 15)

Lesson 15 found overshoot at α = 1.5. This task finds out exactly when the gap between S and the feedback shrinks, holds or grows.

**Task.** Keep the feedback constant at F (any value). Under f(S) = S (classroom convention), B.2 gives S_{t+1} = S_t + α·(F − S_t).

1. Subtract F from both sides and show that S_{t+1} − F = (1 − α)(S_t − F). In words: each step multiplies the gap between S and F by (1 − α).
2. Take S_1 = 3 and F = 1, so the first gap is 2. Without the update rule, use only the gap rule to predict the gaps for three steps at α = 0.5, 1, 1.5, 2 and 2.5 (all classroom conventions). Then check each by computing S with B.2.
3. For which values of α does the gap shrink, hold its size, or grow? Which of those runs leave the −3..+3 feedback scale, and what does that tell you about using a fixed scale with a large α?
4. One sentence: does any of this tell you which α a real person has? (Look at what Appendix B says about α: a name and a gloss, but no value.)

**Teacher notes.**

- Step 1: S_{t+1} − F = S_t − F + α(F − S_t) = (S_t − F) − α(S_t − F) = (1 − α)(S_t − F).
- Gaps (S − F) after steps 1–3, and S values:
  - α = 0.5: gaps 1, 0.5, 0.25; S = 2, 1.5, 1.25.
  - α = 1: gaps 0, 0, 0; S = 1, 1, 1.
  - α = 1.5: gaps −1, 0.5, −0.25; S = 0, 1.5, 0.75 (overshoot, shrinking).
  - α = 2: gaps −2, 2, −2; S = −1, 3, −1 (same size, flipping sign).
  - α = 2.5: gaps −3, 4.5, −6.75; S = −2, 5.5, −5.75 (growing, flipping sign).
- The gap shrinks when (1 − α) is between −1 and 1, that is for α between 0 and 2; it holds its size at α = 2; it grows for α above 2. Overshoot (sign flipping) happens for any α above 1. The α = 2.5 run leaves the −3..+3 scale at step 2: a large α can produce predictions the class scale cannot hold, one more reason the scale and α are conventions to be chosen together and declared.
- Step 4: no. B.1 names α and glosses it as "Learning rate (affective sensitivity or emotional weighting factor)" but gives no value; every α in this task is a classroom choice, the manuscript reports no estimate of α for anyone, and nothing in this task is about any person.

---

## Quarter 3 — Designing an indicator set (alongside Lesson 23)

Lesson 18 critiqued single indicators. This task designs a set of indicators for one component and finds its weakest link.

**Task.** Choose **one** component: 2.2 sampling or 2.4 recalibration. Work with an invented setting of your own choosing (a hobby club, a shop, a station — no real people, and nothing about any student or anyone students know).

1. Quote the SST section's key sentence for your component, with its section.
2. Propose three indicators, each from a different source (for example, a coder's record, a timed log, a written statement by the invented character). For each: what it measures, what it misses, and one thing other than the component that could move it.
3. Draw the chain from what is recorded to the construct: *record → indicator → component*. Mark which link in your chain is the weakest.
4. SST 5.3 says "Emotional responses to feedback are context-dependent and idiosyncratic." Explain which of your indicators this sentence threatens most, and why.
5. Finish with a bounded conclusion of two sentences: what the set could show, and what it could not.

**Teacher notes.** Strong work keeps indicator and construct apart (Lesson 18: an indicator ‘is not the construct itself’), uses at least one indicator that is not a self-description, and locates the weakest link honestly — usually the step from a coder's judgement to what reached or changed inside the character. For 2.2, a good set pairs a log of which messages were opened (when) with a coder's record of replies; its weakest link is that opening is not decoding. For 2.4, a good set separates stated expectation, action and self-description (Lesson 5); its weakest link is that "the internal model of self-in-context" (SST 2.4) is never recorded directly. The 5.3 answer should name the coder-based indicator, and say that applying 5.3 to coding is the student's inference: if responses are idiosyncratic, the same coded response may mean different things to different characters. Reject designs that collect data about the student or classmates.

---

## Quarter 4 — Compression in depth and an added counterpart (alongside Lesson 25)

**(a) B.5 in depth.** SST Appendix B.5 defines "a compression function" C(S_{t-n}, …, S_t) → S*, where S* is "a compressed, trait-like identity construct representing stable simulation convergence across time" (SST Appendix B.5). It gives no rule for C.

Two invented records, each computed with B.2, f(S) = S and α = 0.5 (classroom conventions):

- *Record P* — Senna, new caller at the Ridgeway bingo nights: S_1 = 1, F = 3, 1, 2, 2, 2, giving S_1 … S_6 = 1, 2, 1.5, 1.75, 1.875, 1.9375.
- *Record Q* — Arlo, new usher at the Westcliff bandstand: S_1 = 2, F = −1, −1, 2, 2, 2, giving S_1 … S_6 = 2, 0.5, −0.25, 0.875, 1.4375, 1.71875.

1. Check both records by computing them yourself.
2. Apply three classroom compression rules to each: ‘last value’, ‘mean of the last four values’ and ‘median of all values’. Report the three S* values for each record.
3. For which record do the three rules disagree most? Why?
4. Write the rule a study would have to declare *before* seeing its data, and say why choosing it afterwards would be a problem.
5. B.5 also does not say what S* does next. Write one sentence saying what is missing between B.5 and B.2.

**(b) An added formal counterpart for SST 2.2.** SST 2.2 says "The system is especially sensitive to disconfirmatory feedback", and Lesson 25 showed that B.2 alone does not express this. Build your own counterpart: use α₋ = 0.75 when ε_t < 0 and α₊ = 0.25 when ε_t ≥ 0 (classroom conventions).

1. Start at S_1 = 1 and run two steps with F = 0, then F = 2. Then run the same two steps with a single α = 0.5.
2. Compare the two runs.
3. Write one plain sentence saying that the two-rate rule is an added assumption, not SST's rule, and one sentence on what SST 3.2 says that even your rule may not capture (Grade 10 takes this up).

**Teacher notes.**

- (a) Record P: last value 1.9375; mean of last four (1.5 + 1.75 + 1.875 + 1.9375) ÷ 4 = 7.0625 ÷ 4 = 1.765625; median of all six (1, 1.5, 1.75, 1.875, 1.9375, 2) = (1.75 + 1.875) ÷ 2 = 1.8125. Record Q: last value 1.71875; mean of last four (−0.25 + 0.875 + 1.4375 + 1.71875) ÷ 4 = 3.78125 ÷ 4 = 0.9453125; median of all six (−0.25, 0.5, 0.875, 1.4375, 1.71875, 2) = (0.875 + 1.4375) ÷ 2 = 1.15625. The rules disagree most on Q, because Q has not settled: its values are still moving after a change in feedback, so ‘where it is now’ and ‘where it has been’ differ. A study must declare C (and n) in advance; choosing after seeing the data lets the analyst pick the S* that suits a conclusion. Missing between B.5 and B.2: any rule by which S* changes later updates (for example, by lowering α), so B.5 cannot by itself produce 3.5's "resistant to further change".
- (b) Two-rate run: ε_1 = 0 − 1 = −1, ΔS_1 = −0.75, S_2 = 0.25; ε_2 = 2 − 0.25 = 1.75, ΔS_2 = 0.4375, S_3 = 0.6875. Single α = 0.5: ε_1 = −1, ΔS_1 = −0.5, S_2 = 0.5; ε_2 = 1.5, ΔS_2 = 0.75, S_3 = 1.25. The two-rate rule moves further after the disapproving step and less after the approving one, so it expresses one reading of 2.2. It is an added assumption. SST 3.2 says "emotionally intense or unexpected feedback carries greater weight": weight by intensity or surprise, not only by sign, which neither rule here expresses.
