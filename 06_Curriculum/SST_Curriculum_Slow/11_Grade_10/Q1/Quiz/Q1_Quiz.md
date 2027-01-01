# Q1 Quiz — The Update Rule by Hand
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **15 minutes** · **20 points**

Name: ______________________  Date: ______________

Answer every item; show calculations. Conventions (classroom, not manuscript values): warmth 0–10; stars to warmth by (stars − 1) × 2.5; f(S) = S.

**1.** Symbols. *(4 points)*

(a) Match each symbol to its SST Appendix B.1 description. Write the letter.

| Symbol | Letter |
|---|---|
| S_t | |
| F_t | |
| F̂_t | |
| α | |

A. "Predicted emotional feedback at time t"
B. "Learning rate (affective sensitivity or emotional weighting factor)"
C. "Update to the simulation at time t, based on error signal"
D. "Internal identity simulation at time t"
E. "External emotional feedback sampled at time t"
F. "Affective prediction error at time t"

(b) The SST Abstract's list {S(t), R(t), E(t), F(t), A(t)} has no symbol for predicted feedback. A student concludes: *so predicted feedback is not part of SST; Appendix B added it.* In one or two sentences, say what is wrong with this conclusion.

**2.** Rafe, an invented member of a chess club, sets the weekly puzzle in the club newsletter. He predicted that members would rate this week's puzzle **3.5 stars out of 5** (the newsletter's form allows half stars). The members' response was logged as **warmth 8** on the 0–10 scale. *(4 points)*

(a) Are the two numbers on compatible scales? Say why or why not.
(b) Convert and compute ε.
(c) A classmate converted the prediction by multiplying the stars by 2.5 (3.5 × 2.5 = 8.75) and wrote ε = 8 − 8.75 = −0.75, so the members were cooler than Rafe predicted. Explain why this conversion does not line the two scales up, and what it does to the classmate's conclusion.

**3.** An invented kayaking-club member's state is 3. The club's response is warmth 8. The case states α = 0.4. Give F̂, ε, ΔS and the new state. *(4 points)*

**4.** Find the flaw. A student iterated a record where the state starts at 2, the feedback is warmth 6 every round, and α = 0.5. *(4 points)*

| Round | S_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|
| 1 | 2 | 4 | 2 | 4 |
| 2 | 4 | 2 | 2 | 6 |
| 3 | 6 | 0 | 0 | 6 |

The student concluded: *the state reached the feedback in round 2.*

(a) Identify the error and the row where it first appears.
(b) Give the correct S_3 and S_4.

**5.** A four-round record shows errors of 4, 2, 1 and 0.5. A club report says: *Round 4's error of 0.5 is inside the synchronization margin set by SST Appendix B.3, so the simulation is now synchronized.* Rewrite the report in two to four sentences so that it says only what the record can support. Use the wording of SST Appendix B.3. *(4 points)*
