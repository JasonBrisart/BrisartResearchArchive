# Vocabulary
**Grade 10** · Affective Weight and Persistence · **Quarters 1–4** · **Terms in lesson order**

Each term is given with the definition used in the lesson that teaches it, an example and a non-example from this year's invented cases. Use exactly these meanings in printouts, homework, assessments and projects. "Bounded conclusion" keeps its Grade 9 meaning: a conclusion that states what the record supports, what it does not, and the next observation that would decide.

## Quarter 1

**simulation state (S_t)** — Lesson 1
Definition: the number that stands for the internal identity simulation at round t in a classroom model; B.1 calls S_t "Internal identity simulation at time t".
Example: S_1 = 4, Tavi's state at the start of the Lesson 18 record (every record counts its rounds from t = 1).
Non-example: the warmth the section actually showed (that is F_t).

**observed feedback (F_t)** — Lesson 1
Definition: the feedback actually recorded at round t, on the case's declared scale.
Example: the section's response logged as warmth 4.
Non-example: the warmth Tavi expected (that is F̂_t).

**predicted feedback (F̂_t, read "F-hat")** — Lesson 1
Definition: the feedback the simulation expects at round t, produced from S_t by the predictive function.
Example: with f(S) = S and S_t = 6, F̂_t = 6.
Non-example: the state itself; S_t and F̂_t coincide only under the classroom convention f(S) = S.

**prediction error (ε_t)** — Lesson 1
Definition: observed minus predicted feedback at round t: ε_t = F_t − F̂_t.
Example: Tavi expects 6, gets 4: ε = −2.
Non-example: 6 − 4 = +2 (predicted minus observed).

**compatible scales** — Lesson 2
Definition: two quantities are on compatible scales when they use the same units, range and direction, so subtracting them is meaningful.
Example: a 4-star prediction rescaled to warmth 7.5 (C2) and an observed warmth 6.
Non-example: 4 stars subtracted directly from warmth 6.

**reverse-coded scale** — Lesson 2
Definition: a scale on which a higher number means less of the quantity of interest (for example a "coldness" scale used for warmth).
Example: coldness 2 recorded for a response of warmth 8.
Non-example: a 1–5 star scale, where more stars means more warmth.

**learning rate (α)** — Lesson 3
Definition: the number in B.2 that sets what fraction of the error is added to the state; B.1 describes it as "Learning rate (affective sensitivity or emotional weighting factor)".
Example: α = 0.5 (classroom convention C4) adds half of ε = 3 to the state.
Non-example: a value given by SST (the manuscript gives none).

**update (ΔS_t)** — Lesson 3
Definition: the change made to the state at round t: ΔS_t = α·ε_t.
Example: α = 0.5, ε = 3: ΔS = 1.5.
Non-example: the new state 5.5 (that is S_{t+1}, not the change).

**iteration** — Lesson 4
Definition: one pass through predict, compare and update, carrying the new state into the next round.
Example: S = 2 → 5 → 6.5 with F = 8 each round and α = 0.5.
Non-example: recomputing the same round twice from the same starting state.

**volatility** — Lesson 5
Definition: mean absolute update per round over a declared stretch of rounds (classroom convention C12, not a manuscript value).
Example: updates −3 and +1 give volatility 2.
Non-example: the mean of the signed updates (−1), which lets changes cancel.

**predictive function (f)** — Lesson 6
Definition: the rule that turns the state S_t into predicted feedback F̂_t; B.2 names it but does not specify it.
Example: f(S) = S − 1, an invented rule in which the simulation expects a little less than its state.
Non-example: the update rule S_{t+1} = S_t + α·ε_t.

**missing round** — Lesson 7
Definition: a round in which no feedback was sampled; it is not the same as feedback of 0 or an error of 0.
Example: a rehearsal cancelled for snow.
Non-example: a rehearsal where the section responded with warmth 0.

**valence** — Lesson 8
Definition: whether feedback is favorable or unfavorable: on the warmth scale, above 5 favorable, below 5 unfavorable, 5 neutral (classroom convention C1, not a manuscript value).
Example: F = 7 is favorable even when F̂ = 9.
Non-example: the sign of ε.

**disconfirmatory feedback** — Lesson 8
Definition: feedback that does not match the prediction, in either direction (non-zero error); the term is from SST 2.2.
Example: F̂ 3, F 6 (warmer than predicted).
Non-example: F̂ 3, F 3, even though the feedback is unfavorable.

## Quarter 2

**emotional salience modulation** — Lesson 9
Definition: Appendix A's term: "The weighting of feedback based on emotional intensity."
Example: the claim that an H round's feedback receives more weight than a neutral round's.
Non-example: the size of the error (that is surprise, which the Appendix A entry does not mention).

**intensity** — Lesson 10
Definition: how strongly feedback is delivered, coded L (low) or H (high) from the case description, separately from its valence (classroom convention C6, not a manuscript value).
Example: "the section cheers loudly" coded H.
Non-example: coding a round H because its warmth is 10.

**surprise** — Lesson 10
Definition: the size of the error regardless of sign: |ε_t|.
Example: F̂ 8, F 3: surprise 5.
Non-example: how loud the delivery was.

**fixed-α rule** — Lesson 11
Definition: the B.2 update with one α used on every round.
Example: α = 0.5 on H and L rounds alike.
Non-example: α_H = 0.75 on H rounds and α_L = 0.25 on L rounds.

**intensity-weighted rule** — Lesson 11
Definition: a classroom model of SST 3.2 in which α depends on the round's intensity code (convention C7).
Example: α_L = 0.25, α_H = 0.75 in Quarter 2 lesson cases.
Non-example: a rule in which α depends on |ε_t| only.

**update ratio** — Lesson 12
Definition: ΔS_t ÷ ε_t for one round: the weight the round actually received (classroom convention C8, not a manuscript value).
Example: ε = 4, ΔS = 1.2: ratio 0.3.
Non-example: ΔS = 1.2 compared with ΔS = 0.3 (that compares changes, not weights).

**confound** — Lesson 15
Definition: a second difference between conditions that could produce the same pattern as the one being tested.
Example: every H round also came from the conductor.
Non-example: a difference that is the same in both conditions, such as every round being on the warmth scale.

**delta rule** — Lesson 16
Definition: any update of the form new estimate = old estimate + rate × (observed − predicted); C.3's proposed measures include fitting a delta-rule learning model to estimate each participant's α (paraphrased).
Example: the Brightcast weather app moving its estimate from 20 °C to 21 °C after observing 24 °C at rate 0.25.
Non-example: a rule that adds the same fixed amount every round, whatever was observed.

## Quarter 3

**persistence** — Lesson 17
Definition: whether an update is still present at a declared later measurement, with the interval and what happened during it stated.
Example: Tavi's state, 6 right after the update, is 5.024 three rehearsals later with no feedback in between; part of the update is still present.
Non-example: a large change straight after the conductor shouted.

**immediate measure** and **delayed measure** — Lesson 18
Definition: an immediate measure is the state taken right after the update; a delayed measure is the state taken at the declared later point.
Example: S = 6 right after feedback; S = 5.024 three no-feedback rounds later.
Non-example: two states taken at the same round.

**retention interval** — Lesson 18
Definition: the declared stretch of rounds between an update and the later measurement of it.
Example: three rehearsals with no feedback.
Non-example: "some time later", with no stated length or contents.

**recency weight** — Lesson 19
Definition: the share of the current state contributed by one past feedback value when the update is unrolled.
Example: with α = 0.5, the most recent feedback has weight 0.5, the one before 0.25.
Non-example: α itself, which is the weight only of the most recent feedback.

**baseline** and **decay term** — Lesson 20
Definition: the baseline B is the declared level the state drifts toward; a decay term is an added part of a classroom model that moves the state back toward a declared baseline on rounds with no feedback (convention C9).
Example: S_{t+1} = S_t − 0.4·(S_t − 4): from 7 to 5.8.
Non-example: anything in B.2, which has no term acting on rounds without feedback.

**retention** — Lesson 21
Definition: (delayed S − baseline) ÷ (post-update S − baseline) (convention C11): the share of the change still present at the delayed measure.
Example: baseline 4, post-update 7, delayed 5.2: retention 0.4.
Non-example: the delayed state 5.2 on its own.

**rival explanation** — Lesson 21
Definition: a different account that would produce the same observed pattern.
Example: repetition, rather than intensity, producing higher retention.
Non-example: restating the same account in different words.

**state sufficiency** — Lesson 22
Definition: the assumption, built into B.2, that the current S_t alone fixes the next update; history matters only through S_t.
Example: Pell and Quin both at S = 6 get the same B.2 update from F = 3.
Non-example: a model in which Quin's earlier swings change the size of the next update.

**confirm band** — Lesson 23
Definition: the declared error size within which a round counts as "confirmed" (convention C10).
Example: |ε| ≤ 0.5, so ε = 0.3 is confirmed.
Non-example: "confirmed" meaning the feedback was favorable.

**overclaim** — Lesson 24
Definition: a conclusion that goes beyond what its record, or the manuscript's own testing status, can support.
Example: *intense praise permanently fixes who you are*, written about an invented four-round record.
Non-example: "in this invented record, retention was higher after three events than after one".

## Quarter 4

**sum of squared errors (SSE)** — Lesson 25
Definition: the total of (recorded − model-predicted)² over the rounds used to compare models.
Example: residuals 0.2 and −0.3 give SSE 0.13.
Non-example: summing the signed residuals (−0.1), which lets misses cancel.

**grid search** — Lesson 25
Definition: trying a short declared list of parameter values and keeping the one with the smallest SSE.
Example: α ∈ {0.2, 0.4, 0.6}, keeping 0.4.
Non-example: trying values after seeing which looks best, without declaring the list.

**construct / indicator** — Lesson 27
Definition: a construct is the thing a claim is about (for example the simulation state); an indicator is a recorded measurement proposed to track it.
Example: observers' warmth ratings of a host's reaction as an indicator of observed feedback.
Non-example: treating the rating as if it were the feedback itself, with nothing left to check.

**circular definition** — Lesson 27
Definition: defining a proposed cause by the outcome it is supposed to explain, so the claim cannot fail.
Example: "a round counts as intense if the self-rating changed a lot afterwards".
Non-example: intensity coded from the delivery before anyone sees ΔS.

**inter-rater agreement** — Lesson 28
Definition: the share of items on which two coders give the same code.
Example: two coders agree on 4 of 6 events: 4/6.
Non-example: the share of events coded H by one coder.

**model card** — Lesson 30
Definition: a one-page declaration of a classroom model: rule, conventions, source sections, tensions, what it can and cannot show.
Example: a card for the intensity-weighted rule listing C1, C3, C5, C6, C7, SST 3.2, B.1, B.2 and tensions 6, 8 and 9.
Non-example: a page that gives the rule's name and the fitted values only.
