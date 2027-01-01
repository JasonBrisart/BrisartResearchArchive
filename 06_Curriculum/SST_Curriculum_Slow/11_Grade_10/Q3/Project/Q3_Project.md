# Quarter 3 Project — A Persistence Audit
**Grade 10** · Affective Weight and Persistence · **Quarter 3** · **25 points**

Set in Lesson 17 · due after Lesson 24

## The task

The invented Cobble Hill Folk Ensemble has kept a record for two of its fiddlers, Ari and Bo. Both started at the same state, received the same feedback, and then had three rehearsals cancelled. The only difference the record notes is the intensity of the first round: Ari's was coded H (the ensemble's director stopped the run-through and praised Ari loudly), Bo's was coded L (the player beside Bo said a quiet "well done"). The SST Abstract claims that "Affective intensity governs simulation persistence". Your job is to decide, from this record, what it does and does not show about persistence, and to write it up as a one-page audit.

## The supplied record (invented)

Conventions for this project, all classroom conventions, not manuscript values: warmth scale 0–10 (C1); f(S) = S (C3); fixed α = 0.5; intensity coded L or H from the delivery (C6); baseline B = 4, the state before the first update; retention = (delayed S − B) ÷ (post-update S − B) (C11).

| Rehearsal t | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| F_t (both) | 10 | 7 | 7 | 7 | — | — | — |
| Ari's round code | H | L | L | L | — | — | — |
| Bo's round code | L | L | L | L | — | — | — |
| Record of Ari's S_{t+1} | 7 | 7 | 7 | 7 | 6.4 | 5.92 | 5.536 |
| Record of Bo's S_{t+1} | 7 | 7 | 7 | 7 | 6.4 | 5.92 | 5.536 |

S_1 = 4 for both. Rehearsals 5–7 were cancelled: nothing was sampled.

## Steps

1. **B.2 path.** Compute S_2 to S_5 for each fiddler with B.2 (show ε and ΔS for each round). Then state what B.2 with C5 (no feedback, no update) predicts for S_6, S_7 and S_8, and the mismatch with the record at each.
2. **Name the measures.** State the immediate measure, the retention interval (which rehearsals, and what happened in them), and the delayed measure. Explain why rehearsals 2–4 do **not** count as part of the retention interval.
3. **Decay grid.** Using the decay term C9 (classroom convention), S_{t+1} = S_t − d·(S_t − B) on rounds with no feedback, compute the three-round path from 7 toward B = 4 for d = 0.1, d = 0.2 and d = 0.4. Compare each path with the record and choose the d that matches best. Do this for each fiddler.
4. **Retention.** Compute each fiddler's retention at the delayed measure. Compare Ari (H) with Bo (L).
5. **The claim.** Quote the Abstract's persistence claim exactly with its section. Say whether this record's result runs with it, against it, or cannot bear on it, and why.
6. **Audit.** Write one page: what the record shows, what it does not show, the assumption you added to get your result (the decay term), the manuscript's status (SST 5.1) and the limitation it names about memory (SST 5.4), and the next observation that would tell more.

## What to hand in

- A calculation sheet with the tables from Steps 1, 3 and 4.
- The one-page audit (Steps 2, 5 and 6 can be part of it).

## What is never scored

Whether your conclusion agrees with SST; whether you think intensity "should" matter; any personal information (none is asked for). The record is invented and says nothing about real people. You are scored on calculation, on stating what you added, and on how well your conclusion matches what the record can support.
