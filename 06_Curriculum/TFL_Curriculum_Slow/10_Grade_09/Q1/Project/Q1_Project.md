# Q1 Project — A Model Card for the Kestrel Valley Model

**Grade 9** · The Formal System · **Quarter 1** · **Set in Lesson 1, due after Lesson 8** · **25 points**

Name: ______________________  Date set: ______________  Date due: ______________

## The task in plain words

A *model card* is a short document that travels with a model and tells a reader exactly what the model is, what it computes, where each part comes from, and what it cannot tell you. You will write a one-to-two-page model card for a classroom model run on a supplied invented dataset. Your card must keep three things apart: what the Core says, what the classroom model adds, and what neither says.

## The supplied material (invented)

**Kestrel Valley trailhead.** Bram, an invented hiker, stands at the trailhead deciding whether rain is about to start. Six separate one-cycle snapshots, unconnected to one another, have been coded on a 0–10 scale (classroom convention, not a manuscript value): 0 = "no rain is coming", 10 = "rain is certain to start now".

| Snapshot | `Input(t)` | `Minfo(t)` | `Sim(t)` | What was coded (for orientation only) |
|---|---|---|---|---|
| 1 | 7 | 3 | 5 | dark cloud over the ridge; a dry forecast remembered; expecting a few drops soon |
| 2 | 8 | 3 | 5 | the first spots on the path; the same remembered forecast; the same expectation |
| 3 | 4 | 6 | 6 | a hazy sky; last week's walk ended in rain; expecting rain later in the hour |
| 4 | 2 | 6 | 8 | bright gaps in the cloud; last week's rain remembered; expecting a downpour at the col |
| 5 | 9 | 5 | 4 | heavy drops on the map case; mixed memories of this valley; expecting it to pass |
| 6 | 6 | 6 | 6 | a uniformly grey sky; remembered walks that leaned slightly towards rain; a slight expectation of rain |

Two weight sets (classroom conventions, not manuscript values):

- **Weight set X** = (0.6, 0.2, 0.2)
- **Weight set Y** = (0.2, 0.2, 0.6)

No `F(t)` was recorded for any snapshot.

## Steps

1. **After Lesson 2.** Write the integration relation and the persistence rule exactly as Core 2.5 gives them, define every symbol, and say which declared variables appear in each line.
2. **After Lesson 2 (draft now; revise at the end).** Write a paragraph disclosing the source tension about affect in the Core 2.1 tables: what each passage says and where, which relation your model uses, and why.
3. **After Lesson 3.** Compute `F(t)` for all six snapshots under weight set X and under weight set Y. Show every product.
4. **After Lesson 4.** Add a column naming the dominant contribution for each snapshot under each weight set. Find at least one snapshot where the dominant contribution is not on the largest weight, and explain it with its numbers.
5. **After Lesson 5.** Build a three-column table — *What the Core says* / *What this model adds* / *What neither says* — with at least four entries in each column. Every Core entry needs a section number; every model entry needs the convention it comes from.
6. **After Lesson 8.** Write a paragraph on what these six snapshots cannot tell us. Look closely at snapshot 6 — compute it under any third weight set you like, and explain what you find. Use the term *underdetermined*.
7. Check every quotation against the passage it comes from.

## What to hand in

One model card (one to two pages, typed or handwritten) with these sections, in order:
1. **The model** — the relation, the persistence rule, symbols defined (step 1), and the conventions used (scale, weighted sum, weights X and Y).
2. **Results** — the `F(t)` tables for X and Y with products and a dominant-contribution column (steps 3–4).
3. **Where each part comes from** — the three-column table (step 5).
4. **A source tension** — the paragraph from step 2.
5. **What these data cannot show** — the paragraph from step 6.

## What is never scored

- Whether you think TFL is right, or which weight set you prefer.
- Any claim about what Bram, hikers, or anyone else really thinks or does — the case is invented, and the card should make no such claim.
- Handwriting, decoration or length beyond two pages.
- No personal information is asked for or used.
