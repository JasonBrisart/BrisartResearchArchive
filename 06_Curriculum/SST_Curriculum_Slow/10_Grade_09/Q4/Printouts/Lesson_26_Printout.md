# Lesson 26 Printout — Congruence in a Finite Record
**Grade 9** · The SST Proposal · **Quarter 4** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

Pell's errors for his Sunday request show, weeks 1–5 (from Lesson 14): ε = −2, −1, 0.5, 0.25, 0.125.

Is Pell synchronized? Circle: yes · no · cannot tell

One reason: ____________________________________________________________

## Key idea

What the manuscript says:

- SST 2.5: "Once simulations and feedback reach high congruence, the identity simulation becomes synchronized."
- SST Appendix A, synchronization stabilization: "The state achieved when internal simulations consistently match external feedback, resulting in a low-error, emotionally reinforced identity pattern"
- SST Appendix B.3: "When the prediction error approaches zero over successive iterations" (the limit of ε_t as t goes to infinity) "the simulation is said to be synchronized, and the identity enters a stable attractor state."
- SST 5.5: the model "has not yet been formally tested under conditions of identity disruption".

What we add:

- **Congruent run:** classroom convention: three or more consecutive steps with |ε_t| ≤ 0.5. Both numbers are ours, not the manuscript's.
- |ε_t| is the size of the error without its sign: |−0.5| = 0.5.
- A congruent run describes a stretch of a finite record. It is not B.3's synchronization, which no record with a last row can show.

## Worked example

Pell, Sunday request show, weeks 1–5.

| t | ε_t | \|ε_t\| | \|ε_t\| ≤ 0.5? |
|---|---|---|---|
| 1 | −2 | 2 | no |
| 2 | −1 | 1 | no |
| 3 | 0.5 | 0.5 | yes |
| 4 | 0.25 | 0.25 | yes |
| 5 | 0.125 | 0.125 | yes |

Steps 3–5: a congruent run under our convention. The record ends at week 5, so it cannot show the error approaching zero as B.3 requires.

**Not like this:** Nadia's errors are 0.5, −0.5, 1, 0.25, 0. ‘Four of five are small, so she has a congruent run.’ Wrong: step 3 breaks the stretch, leaving two runs of two.

## Practice

Dov, Larch Hill Choir, five February rehearsals in his second year. The choir librarian codes the section's response. S_1 = −1, F = 0 at every rehearsal, α = 0.5, f(S) = S, feedback scale −3 to +3 (all classroom conventions, not manuscript values).

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} | \|ε_t\| ≤ 0.5? |
|---|---|---|---|---|---|---|---|
| 1 | −1 | | 0 | | | | |
| 2 | | | 0 | | | | |
| 3 | | | 0 | | | | |
| 4 | | | 0 | | | | |
| 5 | | | 0 | | | | |

Starter: *The ‘yes’ rows are … ; the longest unbroken stretch is steps … to …*

Congruent run? ____________ Does this table show B.3? Why or why not? ______________________________

## On your own

Ilse, Harrow Point Rowing Club. The coach's coded record gives these errors for her November outings 1–7.

| t | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| ε_t | 0 | 0.5 | −1 | 0.25 | −0.25 | 0.5 | 1 |
| \|ε_t\| | | | | | | | |
| ≤ 0.5? | | | | | | | |
| ≤ 0.25? | | | | | | | |

(a) Congruent run under |ε_t| ≤ 0.5: ____________

(b) Congruent run under the rival convention |ε_t| ≤ 0.25: ____________

(c) One bounded sentence naming the convention, the run (or none), and what the record cannot show:

____________________________________________________________

## Exit ticket

1. ε = 0.5, 0.75, 0.25, −0.5, 0. Congruent run (classroom convention)? Where? ______________
2. Why can no finite record show the B.3 stability criterion? ______________________________
3. Where in SST does the 0.5 in our convention come from? ______________
