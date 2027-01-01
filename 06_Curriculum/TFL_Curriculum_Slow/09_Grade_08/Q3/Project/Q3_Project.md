# Quarter 3 Project — Audit of the Snow-Gate Report
**Grade 8** · Contradiction and Limits · **Quarter 3** · **25 points**

Name: ______  Date: ______

**Set:** Lesson 17. **Due:** before the Quarter 3 Test (after Lesson 24).

## The task

Bettina Ross has written a short report about a record kept at the invented Orrin Pass, a mountain road with a snow gate. The report makes five claims and draws a conclusion. Its appendix contains the full record it was based on. Your job is to **audit the report against its own appendix**: find what each claim rests on, decide which assumption is weakest, trace where the report goes wrong, say what happens to each claim, and write the claim the report should have made.

Everything in this project is invented, and nothing personal is needed or used.

## The material

**The report**

> **Hamish Rowe's closure simulation at Orrin Pass** — by Bettina Ross
>
> Hamish Rowe keeps the snow gate at the foot of Orrin Pass. On the afternoon of the record his simulation was A: ‘the pass will close before 4 pm’. I took his gate-hut record (Appendix) and sampled it every 4 windows from window 4. That gave the log below. E(t) is coded 0–10. I used the regime rule card with a cut-off of 2.
>
> | Window | 4 | 8 | 12 | 16 | 20 | 24 |
> |---|---|---|---|---|---|---|
> | Sim(t) | A | A | A | A | A | A |
>
> My findings:
> 1. Hamish's simulation persisted unbroken for all 24 windows.
> 2. It was active in every sampled window.
> 3. No recurrence occurred: the simulation never left and came back.
> 4. The record shows escalation: E(t) rose from 5 at the contradiction in window 2 to 7 at the end, a rise of 2.
> 5. Hamish is the kind of keeper who cannot let go.
>
> Conclusion: the snow gate makes Hamish more and more anxious all afternoon, and the log proves it.

**Appendix — Hamish's full gate-hut record.** Hamish kept the Input(t), Sim(t) and Match columns himself through the afternoon, numbering windows 1–24 across two sheets. One volunteer coded E(t) that evening with a printed word list.

| Window | Input(t) | Sim(t) | Match | E(t) (persistence only) |
|---|---|---|---|---|
| 1 | snow starts falling at the summit marker | A | agrees | 4 |
| 2 | the road authority radios: ‘no closure planned today’ | A | contradicts | 5 |
| 3 | the snow-plough passes, heading up the pass | A | unclear | 5 |
| 4 | a lorry driver says the top bends are getting slippery | A | agrees | 5 |
| 5 | the snowfall eases | A | unclear | 4 |
| 6 | the sun shows weakly through cloud | A | unclear | 3 |
| 7 | a coach party asks Hamish the way to the café | — | — | 4 |
| 8 | the wind picks up and blows snow across the road | A | agrees | 5 |
| 9 | the plough comes back down, its blade raised | A | unclear | 5 |
| 10 | the gate's warning lights run their self-test | A | unclear | 6 |
| 11 | the radio crackles; a message is cut off | A | unclear | 6 |
| 12 | a car slides gently into the verge and drives on | A | agrees | 6 |
| 13 | the temperature board shows −2 °C | A | unclear | 5 |
| 14 | Hamish refills the grit bin | — | — | 4 |
| 15 | a cyclist stops at the hut to fix a puncture | — | — | 4 |
| 16 | fresh snow begins on the upper bends | A | agrees | 5 |
| 17 | traffic thins to a few cars | A | unclear | 6 |
| 18 | the snow-pole at the second bend is half buried | A | agrees | 6 |
| 19 | the radio: the authority is ‘watching the summit’ | A | unclear | 7 |
| 20 | a four-by-four turns back at the gate | A | unclear | 7 |
| 21 | the light starts to fade | A | unclear | 6 |
| 22 | Hamish signs for a parcel at the hut | — | — | 5 |
| 23 | the summit webcam screen shows only white | A | unclear | 6 |
| 24 | a gust shakes the gate | A | unclear | 7 |

## Cards you will need

**Conventions** (classroom conventions, not manuscript values): windows are numbered 1, 2, 3 …; neither edition gives a window length, and this course uses none. E(t) is coded from 0 (no affective intensity) to 10 (very high); the manuscripts give no scale. A recurrence needs A, then a gap of at least one window, then A; a gap at the end of a record is not a recurrence.

**Sampling rules** (classroom convention): (i) a gap of k or more windows is always caught; (ii) a gap shorter than k windows may be missed; (iii) a recurrence shows in a log only as A, then a sample without A, then A again.

**Regime rule card** (classroom convention; Core 3.1 names the regimes but gives no numbers). R0: no window marked ‘contradicts’ → the card does not apply. R1: first window marked ‘contradicts’; fewer than 4 windows after it → too short to classify. R2: after-count = windows after it in which A (not A′) is active. R3: after-count 0 or 1 → rapid resolution. R4: exactly 2 → unclassified. R5: 3 or more → **escalation** if (a) E(t) in the last window minus E(t) in the first contradiction window is 2 or more **and** (b) a later window is marked ‘contradicts’; otherwise **sustained recurrence**.

**Two-column ranking** (classroom convention): how much of the claim needs it (all / part / little); reason to doubt it (high / some / low, with the reason). Weakest = needed by all, with the highest doubt; if two tie, the one whose failure would make the claim collapse rather than narrow.

**Consequence check** (Lesson 22; classroom convention, not a manuscript value): still true exactly as worded → survives; if not, do the new facts mark out a part where it still holds? → narrows (same words, with that limit); otherwise → collapses.

**Person rule** (course rule): we never apply TFL to a real person — not a student, a family member or a public figure — and never use it to diagnose, explain or treat anyone. Regime words describe records, not people.

**Five-part audited claim** (classroom convention): claim · evidence (window numbers) · assumptions (weakest marked) · limits · bounded conclusion (naming the conventions used).

**Two Core sentences for Part 5.** "These regimes are defined by changes across windows in simulation recurrence, affective intensity, and the degree of alignment or mismatch between simulation and incoming input." (Core 3.1) · "Any public rendering of the loop should therefore be read only as one illustrative expression of the framework rather than as the framework itself." (Core 4.6)

## Steps

Work on each part after the lesson named.

1. **What the claims rest on** (after Lesson 17). Audit findings 1–4: for each, find at least one assumption and test it with the falsity test. If you are tempted to list a sentence that only says the finding again, mark it ‘restatement’ and leave it out of your list.
2. **The weakest** (after Lesson 18). Put the assumptions under findings 1 and 3 into a two-column ranking, decide which is the weakest, and justify your choice with the rule.
3. **Hidden and method assumptions** (after Lessons 19–20). Find what the report's *method* assumes without saying so: the sampling interval, and what finding 4 assumes about the rule card.
4. **The failure, traced** (after Lesson 22). Use the appendix. Re-run the regime rule card on the full record. For each finding, decide whether it survives, narrows or collapses, and justify the decision with the windows that show it. Then judge what must happen to finding 5 and to the conclusion, and why.
5. **The claim the report should have made** (after Lesson 24). Draft a five-part audited claim about Hamish's record to replace Bettina's conclusion, using one of the two Core sentences below with its section. Then revise your draft once, checking each part against the five-part list.

## What to hand in

Parts 1–5, clearly headed, on no more than two sides of paper. Tables may be hand-drawn.

## What is never scored

Whether you agree with TFL. Whether the pass really closed. How neat your tables are. Nothing personal is ever asked for or scored.
