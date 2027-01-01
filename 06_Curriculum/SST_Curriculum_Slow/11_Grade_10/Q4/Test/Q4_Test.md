# Quarter 4 Test — Estimating the Weight and Bounding the Conclusion
**Grade 10** · Affective Weight and Persistence · **Quarter 4** · **50 minutes** · **46 points**

Name: ______  Date: ______

Answer every item. Show working; round only final answers to two decimals. Quote the manuscript word for word with section numbers, or paraphrase without quotation marks. All cases are invented.

**1.** *(6 points)* Wynn, an invented volunteer guide at a town museum, has four recorded rounds of feedback from the museum's visitors (warmth scale 0–10 and f(S) = S, classroom conventions, not manuscript values):

| Round | ε | ΔS |
|---|---|---|
| 1 | 4 | 2.0 |
| 2 | −2 | −1.0 |
| 3 | 6 | 3.0 |
| 4 | −3 | −1.2 |

(a) Compute the four update ratios.
(b) Compute the SSE for α = 0.4 and for α = 0.5 (grid: classroom convention).
(c) Which α fits better on this grid? Which round is responsible for the remaining error, and how can you tell from (a)?

**2.** *(5 points)* SST Appendix C.3 is titled "Emotional Feedback Learning Rate Calibration".
(a) Quote C.3's goal accurately.
(b) Paraphrase C.3's design in one sentence.
(c) Quote the part of C.3's hypothesis that links α to emotional sensitivity, accurately.
(d) State what results C.3 has produced, and how you know.
(e) Explain why this course studies "trait anxiety" only as a claim.

**3.** *(6 points)* **Oven Hour** is an invented baking contest run by a school cooking club. In each round three judges taste the invented contestant Faye's bake and comment on it aloud. The club's research team proposes:

> *(i) As soon as the judges finish speaking, Faye fills in a card: "How warmly had I expected the judges to react?" (0–10). This card is our indicator of S_t, Faye's simulation state going into the round.*
> *(ii) Two panel members rate the judges' comments from the recording on a 1–7 scale (1 = very cold, 7 = very warm). This is our indicator of F_t, and we subtract (i) from it to get ε.*
> *(iii) A round counts as intense if Faye took more than 60 seconds to start her next bake.*

(a) What is wrong with (i) as an indicator of S_t? How should the team fix it?
(b) Can (ii) be subtracted from (i) as it stands? Give your reason, then convert a panel rating of 5 to the 0–10 warmth scale with a linear rule you declare.
(c) Identify the problem with (iii) and propose an indicator of intensity that avoids it.

**4.** *(6 points)* Four invented feedback events from Wynn's museum record were coded for intensity by two coders, P and Q, without seeing ΔS.

| Event | ε | ΔS | Coder P | Coder Q |
|---|---|---|---|---|
| 1 | 2 | 1.0 | H | L |
| 2 | −4 | −2.0 | H | H |
| 3 | 5 | 1.5 | L | L |
| 4 | −1 | −0.3 | L | H |

(a) Compute the update ratios and the inter-rater agreement.
(b) Compute α_H and α_L (mean ratio of each coder's H and L rounds) for each coder.
(c) What can be concluded from this record about SST 3.2's claim that intense feedback "carries greater weight"?

**5.** *(8 points)* Read this invented summary.

> **Fernbrook Puzzle Lab — Summary 7 (invented)**
>
> *Design: 12 invented players, 8 rounds each of an online word-puzzle game, every player in both conditions. At the start of each round the player entered the warmth they expected from the game's guide (0–10); the guide then responded. Half of each player's rounds had the guide's response spoken by a recorded voice; the other half showed it as text.*
>
> *Coding: one researcher, who had watched the session videos with the players' entries on screen, coded each response H or L. Every spoken response was coded H and every text response L.*
>
> *Analysis: separate grid-search fits (SSE) of the delta rule, with f(S) = S, to each player's H rounds and to their L rounds. Result: mean fitted α 0.52 for H rounds, 0.34 for L rounds.*
>
> *Conclusion: This proves that intense feedback reshapes identity, exactly as SST predicts, and the changes made on intense rounds will still be there when the players return to the game next month.*

Write a bounded conclusion for this summary. Include: what the record supports, with its numbers; each over-reach in the summary's conclusion, with the reason it fails; two design weaknesses, each with the reason it matters; one rival explanation for the H–L difference that is different from both weaknesses; and the manuscript's own status, cited accurately.

**6.** *(6 points)* An invented student group, Group Rowan, wrote this model card for the intensity-weighted rule on Oskar's stage-crew record.

> *Name and purpose: intensity-weighted update for Oskar's invented cue-call record.*
> *Rule: S_{t+1} = S_t + α_t·ε_t, with α_t = α_H on H rounds and α_L on L rounds.*
> *α values: α_H = 0.6, α_L = 0.2 (classroom convention, not manuscript values).*
> *Intensity coding: H if the stage manager used the all-call channel, otherwise L; coded from the headset log by a crew member who had not seen ΔS.*
> *Sources: SST 3.2 "emotionally intense or unexpected feedback carries greater weight and leads to stronger recalibration of the simulation engine"; SST Appendix B.1 "Learning rate (affective sensitivity or emotional weighting factor)".*
> *Status: SST 5.0 "empirically grounded"; SST 5.1 "has not yet been validated through direct neural tracing studies".*

Three classroom conventions that a reader needs in order to reproduce Oskar's states are not declared on the card. Name each, write the line the card should contain, and say what a reader could not do without it.

**7.** *(4 points)* An invented running app keeps an estimate S of each runner's 5 km time and updates it after every run by new S = S + α × (run time − S). Over a month, the app's logs fit α = 0.35 for the invented runner Jules and α = 0.6 for the invented runner Kenji. The app's blog says: *Kenji has the higher α, so he is the more emotionally sensitive runner. SST Appendix B.1 calls α "affective sensitivity".* Evaluate the blog's claim.

**8.** *(5 points)* Return to the Fernbrook summary in item 5. Propose the single observation or design change that would most reduce the uncertainty in its result. Say which weakness or rival it addresses, and what each possible outcome would mean.
