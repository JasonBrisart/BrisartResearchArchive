# Lesson 1 Printout — Reading The Persistence Rule
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

> *Arlo Penn drives tram Line 2 in Fernmouth. In heavy rain he approaches Mill Junction; the points ahead are hard to see. He sees a blurred signal lamp. He remembers the points were set left on Monday. He expects "the points will be set to the left track". He feels the pressure of a late-running tram. He eases the brake.*

a. Label the five declared variables, and say whether a belief prior is given.

| Variable | Entry from the account |
|---|---|
| `Input(t)` | |
| `Minfo(t)` | |
| `Sim(t)` | |
| `E(t)` | |
| `F(t)` | |
| Belief prior | |

b. Correct this sentence: *Arlo was so tense that he expected the points to be set left.*

______________________________________________________________________

______________________________________________________________________

## Key idea

The **persistence rule** is Core 2.5's sentence "Persistence of Sim(t) into the next cycle depends on E(t)".

- It is about **carrying forward**: whether a `Sim(t)` that already exists stays active into the next window.
- Core 2.3: "Affective intensity functions exclusively as a persistence condition." E(t) "does not contribute representational content to the integrated state and does not alter integration weighting."
- The rule gives **no number**, **no length**, says nothing about **what** the simulation predicts, and nothing about **whether it comes true**.

Three bins for any statement:

| Bin | Ask |
|---|---|
| **consistent** | Does it give E(t) the carry-forward job, and nothing more? |
| **inconsistent** | Does it give E(t) a say in content, or put E(t) inside F(t)? |
| **the rule is silent** | Is it about a number, a length, where content came from, or whether it was right — which the rule does not address? |

**Two passages that disagree.** The course writes `F(t) = Integration[Input(t), Minfo(t), Sim(t)]` (Core 2.5).

| Core 2.1, second table (Integrated current state row) | Core 2.5 |
|---|---|
| "The current state reflects the best available integration of input, memory, simulation, and affect." | "Affective state is deliberately absent from this relation." |

The first Core 2.1 table marks E(t) "Persistence control only — not an integration input", and Core 2.3 agrees with Core 2.5. We follow Core 2.3 and 2.5 and report that one row reads differently.

## Worked example (Arlo)

| Statement | Bin | Decided by |
|---|---|---|
| Arlo's pressure made it more likely that "the points will be set to the left track" was carried into the next window. | consistent | Core 2.5 rule; Core 2.1 second table: "When intensity remains elevated, a simulation is more likely to continue" |
| Arlo's pressure is one of the things combined into his F(t). | inconsistent | Core 2.5: "Affective state is deliberately absent from this relation." |
| The rule tells us whether the points really were set left. | silent | the rule is about carrying forward only |

**Watch out:** *The rule says Arlo's simulation lasted because the points were set left.* This is **silent**, not consistent. The rule names E(t) as what persistence depends on; it does not link lasting to being right.

## Worked example — partly completed: Otto's crossing, card 1 (done aloud with the teacher)

> *Otto Lind is a deckhand on the Gull Island ferry. On a foggy morning crossing he watches for the pontoon light. Through the fog he sees a faint glow somewhere ahead. He remembers that on the last foggy crossing the light first showed to the left of the bow. He expects "the pontoon light will appear to the left of the bow". His E(t) is described as high: a tight, sharp alertness. He moves to the left rail with the rope ready.*

Cut out the eight cards at the bottom of this page.

| Card | Bin | Decided by (sentence or section) |
|---|---|---|
| 1 Otto's high E(t) made the simulation say "left". | ______________ | Where did "left" come from? The account says he remembers ______________________. Core 2.3: E(t) "does not contribute ______________________". So E(t) cannot be where "left" came from. |

## Practice (with your partner) — cards 2–4

| Card | Bin | Decided by (sentence or section) |
|---|---|---|
| 2 | | |
| 3 | | |
| 4 | | |

Sentence starters: *Where did the content come from? The account says … / This gives E(t) the job of … , which Core … allows / rules out. / The rule does not mention … , so it is silent.*

## On your own

| Card | Bin | Decided by (sentence or section) |
|---|---|---|
| 5 | | |
| 6 | | |
| 7 | | |
| 8 | | |

## Statement cards (cut out)

| | |
|---|---|
| **1** Otto's high E(t) made the simulation say "left". | **2** Otto's high E(t) made it more likely the simulation carried into the next window. |
| **3** The rule says how many windows Otto's simulation lasts. | **4** The rule says whether "left" is right. |
| **5** E(t) is one of the things combined into Otto's F(t). | **6** If Otto's E(t) had been low, the simulation would still say "left of the bow"; it would just be less likely to carry into the next window. |
| **7** The rule gives the level of E(t) needed for the simulation to carry. | **8** The persistence rule describes what Otto keeps thinking about for the rest of the day. |

## Exit ticket (quick check on Grade 6 — not scored)

Use Arlo's account from the opening problem.

1. How long is one TFL window? ____________________________________________

2. Pass or fail the identifiability rule:
   (i) "the points will be set to the left track" ________
   (ii) "something will be off at the junction" ________

3. A five-column trace shows Arlo's `Sim(t)` "points set left" in windows 2–5 and "points set right" in window 6. Give the persistence run in windows, and its length at 200 ms (label the convention).

   ______________________________________________________________________
