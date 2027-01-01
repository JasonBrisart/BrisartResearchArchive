# Lesson 10 Homework — Computing Prediction Error
**Grade 9** · The SST Proposal · **Quarter 2** · **25 minutes** · **5 points**

Name: ______  Date: ______

**Kettle Row Farmers' Market** (invented). Osei is the market's new stall-row announcer. Before each market day he writes the response he expects from shoppers to his announcements; after each market day the market steward codes the shoppers' actual response. Both use the feedback scale: −3 strongly disapproving to +3 strongly approving, 0 neutral (classroom convention, not a manuscript value). Each market day is one time step.

| t (market day) | F̂_t | F_t | ε_t |
|---|---|---|---|
| 1 | 1 | 1 | |
| 2 | 0 | 2 | |
| 3 | 2 | 0 | |
| 4 | −1 | −2 | |

## Task 1 — Compute (2 points)

Complete the ε_t column using ε_t = F_t − F̂_t. Show the subtraction for market day 4.

## Task 2 — Read the largest positive error (1 point)

On which market day was the shoppers' coded response more approving than Osei predicted, and by how much?

## Task 3 — Reverse the coding (2 points)

The steward decides to recode everything with +3 = strongly disapproving. Rewrite F̂_2 and F_2 on the reversed scale and compute the new ε_2. Then write one sentence explaining why the sign changed.
