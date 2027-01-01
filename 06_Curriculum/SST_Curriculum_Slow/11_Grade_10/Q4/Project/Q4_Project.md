# Quarter 4 Project — Model Card for a Weighted Update
**Grade 10** · Affective Weight and Persistence · **Quarter 4** · **25 points**

Name: ______  Date: ______

**Set:** Lesson 25. **Due:** after Lesson 30.

## The task

You are given an invented record of eight training sessions for Esme, the new captain of the invented Saltmarsh Junior Lifeguard Club. After each session the coaches gave the team feedback on Esme's leadership of the drills. Two coders, X and Y, coded each session's feedback as high (H) or low (L) intensity from delivery notes, without seeing the updates. You will estimate the weights in the record, compare a fixed-α rule with an intensity-weighted rule under each coder's codes, and publish a model card that lets someone else check every number.

## The material

Warmth scale 0–10 (classroom convention C1) and f(S) = S (classroom convention C3); neither is a manuscript value. The record gives each session's prediction error ε and recorded update ΔS.

| Session | ε | ΔS | Coder X | Coder Y |
|---|---|---|---|---|
| 1 | 7 | 4.2 | H | H |
| 2 | −1 | −0.2 | L | L |
| 3 | −9 | −5.4 | H | H |
| 4 | 3 | 0.6 | L | H |
| 5 | 8 | 4.8 | H | L |
| 6 | −2 | −0.4 | L | L |
| 7 | −6 | −3.6 | H | H |
| 8 | 4 | 0.8 | L | L |

## Steps

1. **Ratios.** Compute the update ratio ΔS ÷ ε for every session (Lesson 12, Lesson 25).
2. **Agreement.** Compute the inter-rater agreement between X and Y, and list the sessions they disagree on (Lesson 28).
3. **Fixed-α rule.** Use the mean of the eight ratios as the fixed α. Compute the predicted ΔS (α × ε) for each session, the residuals (recorded − predicted) and the SSE (Lesson 25).
4. **Intensity-weighted rule.** Use α_H = 0.6 and α_L = 0.2 (classroom convention C7). Compute the SSE twice: once with Coder X's codes and once with Coder Y's codes.
5. **Compare.** Which rule fits better under each coder? Explain in two or three sentences why the answer depends on who coded intensity.
6. **Model card** (one page; Lesson 30). Sections: name and purpose; rule; declarations (scale, f, α values and how they were obtained, intensity coding and who coded, missing-round rule); not included; sources quoted exactly with section numbers (at least SST 3.2 and SST Appendix B.1); tensions (at least 8 and 9); shown and not shown; use.
7. **Bounded conclusion** (one paragraph): what your card and calculations can support, what they cannot, including the status of SST Appendix C.3 and SST 5.1, and the next observation that would decide between the coders.

## What to hand in

- A calculation sheet with Steps 1–5 (tables with working).
- The one-page model card (Step 6).
- The bounded-conclusion paragraph (Step 7).

## What is never scored

- Whether you think SST is right or wrong. A well-argued conclusion either way can earn full marks.
- Neatness or length beyond what the steps ask for.
- Anything about you: the project uses only the invented record above.
