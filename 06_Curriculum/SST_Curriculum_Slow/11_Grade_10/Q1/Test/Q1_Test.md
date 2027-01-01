# Q1 Test — The Update Rule by Hand
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **50 minutes** · **46 points**

Name: ______________________  Date: ______________

Answer every item; show calculations and round only final answers to two decimals. Unless an item says otherwise, use these classroom conventions (not manuscript values): warmth 0–10 with 5 neutral; f(S) = S; α = 0.5; a round with no feedback sampled gets no update.

**1.** SST 2.1–2.5 name five components: Affective Simulation Engine (2.1), Real-Time Feedback Sampling (2.2), Prediction Error Detection (2.3), Role Recalibration (2.4) and Synchronization Stabilization (2.5). The SST Abstract lists five symbols, {S(t), R(t), E(t), F(t), A(t)}, "representing Simulation, Role, Environmental feedback, Feedback valence, and Affective weight." A student pairs them in order: 2.1 = S(t), 2.2 = F(t), 2.3 = E(t), 2.4 = R(t), 2.5 = A(t). *(4 points)*

(a) Choose two of the student's pairings that the manuscript's own descriptions give reason to doubt, and explain each.
(b) Two pairings share a word (Simulation; Role). Does a shared word make those pairings SST's? Say what the manuscript would need to state for any pairing to count as SST's.

**2.** Find the flaw. Freya, an invented editor of a school newspaper, predicted how the staff meeting would respond to her new front-page design. She used the meeting's feedback form, a 0–10 **coldness** scale on which coldness 0 means warmth 10 and coldness 10 means warmth 0, in equal steps, and predicted **coldness 1**. The meeting secretary logged the staff's response as **warmth 4**. A student wrote: ε = 4 − 1 = +3, so the staff were warmer than Freya predicted. Identify the flaw, compute the correct ε, and say what the correct sign means. *(4 points)*

**3.** Juno's debate-club state is 7. The club's response is warmth 4. The case states α = 0.25. *(5 points)*

(a) Give ε, ΔS and the new state.
(b) A classmate reruns the step with α = 1.8. Give the new state and explain what has happened, with reference to the feedback value.

**4.** Oskar's stage-crew state starts at 10. The crew's response is warmth 4 at every rehearsal. α = 0.5. *(6 points)*

(a) Complete three rows.

| Rehearsal | S_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|
| 1 | 10 | | | |
| 2 | | | | |
| 3 | | | | |

(b) State the pattern in the errors and what it implies about the state.

**5.** Elif, an invented member of a school garden club, starts at state 3. Two club sessions give warmth 9, then 1. *(6 points)*

(a) Run the update with α = 0.1 and with α = 0.5. Give S_2 and S_3 for each.
(b) Compute the volatility (mean absolute update per round; classroom convention) of each path.
(c) SST Appendix C.3's hypothesis ends "leading to faster and more volatile simulation updates". Which path matches that wording, and why is the match not evidence for the hypothesis?

**6.** Rafe's chess-club state is 6. The club's response is warmth 5. *(5 points)*

(a) Under f(S) = S, give F̂, ε and ΔS.
(b) Under f(S) = S + 2, give F̂, ε and ΔS.
(c) Find the rule of the form f(S) = S + k under which this round is a perfect match (ε = 0). What does that show about a club report that says *the feedback confirmed Rafe's simulation*?

**7.** An invented choir member's state starts at 4. α = 0.5. The record for three rehearsals reads: warmth 6; *rehearsal cancelled (snow)*; warmth 0 (*the choir ignored the member all evening*). *(5 points)*

(a) Give S_2, S_3 and S_4 under the no-update rule for missing rounds.
(b) Give S_2, S_3 and S_4 if the cancelled rehearsal is read as feedback 0.
(c) Explain why the record supports only the first path, and how rehearsal 3's 0 differs from rehearsal 2's blank.

**8.** Classify four feedback events (F̂, F): A (9, 6); B (2, 4); C (6, 6); D (3, 1). For each, give ε, the valence of the feedback (warmth above 5 favorable, below 5 unfavorable, 5 neutral) and its cell in the valence × error-sign grid. Then say which events are disconfirmatory in the sense of SST 2.2. *(5 points)*

**9.** Bounded conclusion. *(6 points)* An invented four-rehearsal record for Marit, a new member of an invented school brass band (state starts at 6, α = 0.5):

| Rehearsal | F_t | ε_t | S_{t+1} |
|---|---|---|---|
| 1 | 2 | −4 | 4 |
| 2 | 4 | 0 | 4 |
| 3 | 4 | 0 | 4 |
| 4 | 5 | 1 | 4.5 |

The band newsletter prints it with the headline: *This proves Marit's brain computed an error signal.* Write a bounded conclusion of four to six sentences: what the arithmetic shows; what it cannot show, using SST 2.3 and SST 5.1; and one declared convention the numbers depend on, with how a different choice would change them.
