# Lesson 27 — Same Deck, Different Convention
**Grade 7** · Persistence Is Not Accuracy · **Quarter 4** · **45 minutes**

| | |
|---|---|
| **Question** | Would our table say the same thing under a different threshold or cut-off — and what sets the threshold anyway? |
| **By the end** | Students re-sort one deck under two other cut-offs, recompute its runs under a different threshold and re-sort it, say which results are convention-dependent and which are not, and state plainly that the manuscripts leave open what sets the persistence threshold, citing Core 2.5, 4.6 and 5.3. |
| **Source** | Core 2.5 Core Integration and Persistence Structure ("A persistence threshold"); Core 4.6 Scope of Empirical Specification ("parameter values"); Core 5.3 Generalizability and Individual Differences |
| **Before** | [Lesson 26 — Which Challenges Land](Lesson_26_Which_Challenges_Land.md) |
| **After** | [Lesson 28 — Persistence And Accuracy Elsewhere](Lesson_28_Persistence_And_Accuracy_Elsewhere.md) |
| **Student material** | [Printout](Printouts/Lesson_27_Printout.md) · [Homework](Homework/Lesson_27_Homework.md) |
| **Materials** | Printout (the Fernmouth Casebook with E(1), fading rate, run at θ = 5 and accuracy for all 16 cards; three blank four-box tables; a θ = 6 recalculation column; the three source passages); calculators allowed; a class results board with four rows (cut-off 3, cut-off 4, cut-off 5, θ = 6) |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Two numbers sit under every four-box table the class has made: the persistence threshold θ = 5, which decides each run, and the cut-off of 4 windows, which decides which runs count as long-running. Both are classroom conventions. Clara's challenge in Lesson 26 landed on the evidence part because the 56% against 43% might depend on them. Today the class finds out.

**Definition taught today.** A result is **convention-dependent** when it changes when a classroom convention changes.

The Casebook (Lessons 12–13) under four settings (all computed; the class computes them today):

| Setting | Long-running (accurate / total) | Short-lived (accurate / total) | Which row is accurate more often? |
|---|---|---|---|
| θ = 5, cut-off 3 | 5 / 11 = 45% | 3 / 5 = 60% | short-lived |
| θ = 5, cut-off 4 (the class's usual setting) | 5 / 9 = 56% | 3 / 7 = 43% | long-running |
| θ = 5, cut-off 5 | 3 / 5 = 60% | 5 / 11 = 45% | long-running |
| θ = 6, cut-off 4 | 3 / 6 = 50% | 5 / 10 = 50% | neither |

What is convention-dependent: the row rates, the size of the gap, and even its direction. What is **not**: in every setting, all four boxes are used, so in no setting does a card's run tell us whether it was accurate; and the counter-result (every long-running card accurate, every short-lived card inaccurate) is not met in any setting. The reason part of the argument (Core 2.3, 2.5) uses no number at all, so no convention can change it.

**What sets the threshold? The manuscripts leave it open.** Core 2.5 says "A persistence threshold determines whether a simulation remains active into the next cycle." It names the threshold and gives no value, and its compact form "is offered only as a notational summary". Core 4.6 permits adaptations at the level of "parameter values". Core 5.3 says between-person variation "may be understood as differences in how readily simulations persist, how quickly they fade". None of these says what fixes the threshold, or that it is one number. Students should say exactly that: *the Core names a threshold; it gives no value and does not say what sets it.* They should not fill the gap ("E(t) sets it", "it is 5", "it depends on the person's mood"). This is the source tension the year has met since Lesson 2: the Core gives no numbers, so every number used is a classroom convention.

**The misunderstanding this lesson prevents.** "The course's numbers are the real ones, so the cut-off-4 table is *the* result." The opposite error is also live: "if the result changes with the convention, the whole argument is worthless." The honest position is in between: report the range, and say which part of the argument survives every setting.

## Opening Problem (6 minutes)

Three Casebook cards are on the board:

| Card | Run (θ = 5) | Accuracy |
|---|---|---|
| C10 | 3 | inaccurate |
| C1 | 4 | inaccurate |
| C3 | 5 | accurate |

For each card, which row (long-running or short-lived) is it in at cut-off 3, cut-off 4, and cut-off 5?

Answers: cut-off 3 — all three long-running. Cut-off 4 — C10 short-lived; C1 and C3 long-running. Cut-off 5 — C10 and C1 short-lived; C3 long-running.

Likely answers and what to do:
- *Cut-off 4: C1 is short-lived because 4 is not more than 4.* Read the convention aloud: "a run of 4 windows or more". 4 is long-running.
- *The cards' boxes never change, because the runs are on the cards.* Point out that the runs stayed the same; the rows changed because the line between rows moved. Ask: "C10 is inaccurate. Which row loses an inaccurate card when the cut-off goes from 3 to 4?" (Long-running loses one, short-lived gains one.) That is how row rates move.

Bridge: "Three cards moved rows when one number moved. Let's move all sixteen."

## Mini-Lesson (10 minutes)

Script: "Every table we have built rests on two choices that are ours, not the Core's. If a result holds only for one choice, we must say so. Changing the cut-off moves cards between rows; the runs stay the same. Changing the threshold changes the runs themselves, so we must recompute them before we sort. Then we compare the tables and ask: what changed, and what did not?"

Write the two procedures on the board:
- **New cut-off:** keep every run; re-sort; recount; recompute the row rates.
- **New threshold:** recompute every run from E(1) and the fading rate with the new θ (same run-counting rule); then sort at the usual cut-off; recount; recompute.

Conventions on the printout (read aloud): The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ. A simulation is active in the window where it forms; it is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it; the persistence run is the number of windows in which it is active. With no reinforcement, E(t) in the next window = E(t) in this window − the fading rate (never below 0). Long-running: a run of 4 windows or more; short-lived: a run of 3 windows or fewer. Row rate = accurate in the row ÷ episodes in the row, as a fraction and a whole percent. (All classroom conventions, not manuscript values.)

### Worked example

**Cut-off 3, θ = 5.** Runs stay as printed. Long-running now means 3 windows or more.

- Long-running (run ≥ 3): C1 (4, I), C3 (5, A), C4 (4, I), C7 (4, A), C9 (6, I), C10 (3, I), C11 (5, A), C12 (7, I), C14 (4, A), C15 (3, I), C16 (5, A) → 11 cards, 5 accurate.
- Short-lived (run ≤ 2): C2 (1, A), C5 (1, A), C6 (2, I), C8 (2, A), C13 (1, I) → 5 cards, 3 accurate.
- Row rates: long-running 5/11 = 45%; short-lived 3/5 = 60%.

| | Accurate | Inaccurate | Row rate |
|---|---|---|---|
| Long-running (3 or more) | 5 | 6 | 5/11 = 45% |
| Short-lived (2 or fewer) | 3 | 2 | 3/5 = 60% |

Compared with cut-off 4 (56% against 43%), the direction has flipped. The two cards that moved (C10 and C15) were both inaccurate, and they moved into the long-running row. All four boxes are still used.

### Non-example

> *Jonah: Under θ = 6 the Casebook table is the same as under θ = 5, because the runs are printed on the cards.*

The runs on the cards were found with θ = 5. A run is not a fixed fact about a card; it comes from E(t), the fading rate *and* θ through the run-counting rule. Change θ and the runs must be recomputed before anything is sorted. (C1, for example: E(t) 9, 7, 5 — at θ = 6, E(3) = 5 is below 6, so the run is 3, not 4.)

## Workshop (18 minutes)

### Guided practice

**Cut-off 5, θ = 5** (partly completed on the printout: the long-running row is filled in; pairs complete the rest).

- Long-running (run ≥ 5): C3 (5, A), C9 (6, I), C11 (5, A), C12 (7, I), C16 (5, A) → 5 cards, 3 accurate → 3/5 = 60%.
- Short-lived (run ≤ 4): the other 11 cards → C1 I, C2 A, C4 I, C5 A, C6 I, C7 A, C8 A, C10 I, C13 I, C14 A, C15 I → 5 accurate → 5/11 = 45%.

| | Accurate | Inaccurate | Row rate |
|---|---|---|---|
| Long-running (5 or more) | 3 | 2 | 3/5 = 60% |
| Short-lived (4 or fewer) | 5 | 6 | 5/11 = 45% |

Support: the printout lists the 16 runs in a column with a ruler line to draw at the cut-off. Check aloud that C1, C4, C7 and C14 (run 4) have moved to short-lived.

### Independent application

**θ = 6, cut-off 4.** Students recompute every run with θ = 6 (E(1) and the fading rate are on the printout; no card in the Casebook is reinforced or replaced), then sort and compute row rates. Pairs may split the cards (C1–C8 and C9–C16) and then check each other's.

| Card | E(1) | Rate | E(t) while active at θ = 6 | Run at θ = 6 | Accuracy |
|---|---|---|---|---|---|
| C1 | 9 | 2 | 9, 7, 5 | 3 | I |
| C2 | 3 | 1 | 3 | 1 | A |
| C3 | 8 | 1 | 8, 7, 6, 5 | 4 | A |
| C4 | 10 | 2 | 10, 8, 6, 4 | 4 | I |
| C5 | 4 | 1 | 4 | 1 | A |
| C6 | 6 | 2 | 6, 4 | 2 | I |
| C7 | 7 | 1 | 7, 6, 5 | 3 | A |
| C8 | 5 | 3 | 5 | 1 | A |
| C9 | 9 | 1 | 9, 8, 7, 6, 5 | 5 | I |
| C10 | 6 | 1 | 6, 5 | 2 | I |
| C11 | 8 | 1 | 8, 7, 6, 5 | 4 | A |
| C12 | 10 | 1 | 10, 9, 8, 7, 6, 5 | 6 | I |
| C13 | 2 | 1 | 2 | 1 | I |
| C14 | 9 | 2 | 9, 7, 5 | 3 | A |
| C15 | 7 | 2 | 7, 5 | 2 | I |
| C16 | 8 | 1 | 8, 7, 6, 5 | 4 | A |

Long-running (run ≥ 4): C3 A, C4 I, C9 I, C11 A, C12 I, C16 A → 6 cards, 3 accurate → 3/6 = 50%.
Short-lived: C1 I, C2 A, C5 A, C6 I, C7 A, C8 A, C10 I, C13 I, C14 A, C15 I → 10 cards, 5 accurate → 5/10 = 50%.

Then each student writes two sentences on the printout:
1. *Convention-dependent:* which Casebook results changed across the four settings? (Expected: the row rates, the gap, and its direction: short-lived ahead at cut-off 3, long-running ahead at cut-offs 4 and 5, equal at θ = 6.)
2. *Not convention-dependent:* which did not? (Expected: all four boxes are used in every setting; the counter-result is not met in any; the reason part uses no number.)

Common errors to watch: recomputing C8 as run 2 at θ = 6 (E(1) = 5 is below 6, so it is formed and never carried: run 1); stopping a run one window early (C3: E(3) = 6 is at θ, so it carries; E(4) = 5 does not, but window 4 is still active: run 4). Every run is shorter or the same as at θ = 5 — a quick check from Lesson 3.

## Discussion (7 minutes)

1. "The direction flips between cut-off 3 and cut-off 4. Which table is the real result?"
   *Expected reasoning:* None of them on its own. Each is the result under one pair of conventions. The honest report gives all four and says the direction is convention-dependent in this deck, while all four boxes are used in every setting, so the argument's claim survives each one.
   *Common wrong answer:* "Cut-off 4, because that is the course's number."
   *Response:* Ask where the number 4 came from. It is a classroom convention (Lesson 12), not a manuscript value. A result we would only report under our own favourite setting is a result we chose. Ask for the sentence the class would add to Jonah's evidence part (the range, with the settings named).
2. 'What does the Core say sets the persistence threshold?'
   *Expected reasoning:* Nothing. Core 2.5 names "A persistence threshold" and gives no value; Core 4.6 permits adapting "parameter values"; Core 5.3 allows differences "in how readily simulations persist". None says what fixes it. The honest answer is that it is open in the manuscripts.
   *Common wrong answer:* "E(t) sets it", or "the Core says 5", or 'it depends on how anxious the person is'.
   *Response:* Hand out the three passages and ask students to find a sentence that says what sets it. When they cannot, write on the board: *The Core names a threshold; it gives no value and does not say what sets it.* E(t) is what is compared *with* the threshold, not what sets it. Saying more than the source says is the same overclaim the class has removed from conclusions all year.
3. "At θ = 6 the rows came out equal. So is 6 the right threshold for the argument?"
   *Expected reasoning:* No. Choosing the convention that gives the result we like is a selection problem (Lesson 19), just moved to the conventions. Conventions are chosen before the records are examined and reported whatever they show.
   *Common wrong answer:* "Yes, because 50–50 fits the claim best."
   *Response:* Turn it round: "Would it be fair for someone to choose cut-off 3 because it makes short-lived cards look better?" The same rule applies to us.

## Exit and Close (4 minutes)

**Exit ticket**
1. Define *convention-dependent*.
2. Card C5 has E(1) = 4, fading rate 1. What is its run at θ = 3, and in which row at cut-off 4? (Use the run-counting rule.)
3. Finish the sentence using the sources: *The Core names a persistence threshold, but …*

**Answers**
1. Said of a result that changes when a classroom convention changes.
2. E(t) 4, 3, 2: carried after window 1 (4 ≥ 3) and window 2 (3 ≥ 3), not after window 3 (2 < 3) → run 3 → short-lived at cut-off 4. (At θ = 5 its run was 1: lowering θ lengthens or keeps runs.)
3. … it gives no value and does not say what sets it (Core 2.5); Core 4.6 permits changing "parameter values". Any number we use is a classroom convention.

Close: "Our argument's evidence now carries a range, and our reason carries no numbers at all. Next lesson we leave TFL behind and ask whether 'how long it stays' tells us 'whether it is true' anywhere else."

## Support and extension

- **Support.** For the θ = 6 recomputation, give a strip for each card with the windows numbered and a box under each: write E(t), then tick if it is at or above 6; the run is the windows up to and including the first unticked one. Students who struggle do C1–C8 only and take C9–C16 from a partner.
- **Extension.** Find the smallest change to the Casebook conventions that makes the long-running row accurate *more* often by at least 20 percentage points, if any exists among cut-offs 2–7 at θ = 5. (Cut-off 6: long-running C9 I, C12 I → 0/2; cut-off 7: C12 I → 0/1; cut-off 2: long 13 cards, 6 accurate (46%) against short 3 cards, 2 accurate (67%). None gives the long row a 20-point lead.) Then write one sentence on why searching for a convention that gives a wanted result is not honest even when, as here, the search fails.

## Homework notes

A new invented deck: Lulu Okafor's seven cards from one inspection round of her colonies at Fernmouth Allotments, with runs (θ = 5) and accuracy given: B1 5 A · B2 4 I · B3 3 I · B4 3 A · B5 2 A · B6 6 A · B7 4 A.

- **Task 1 (3 points).** One point per cut-off, for both row rates correct as fraction and percent:
  - cut-off 3: long-running 4/6 = 67%, short-lived 1/1 = 100%;
  - cut-off 4: long-running 3/4 = 75%, short-lived 2/3 = 67%;
  - cut-off 5: long-running 2/2 = 100%, short-lived 3/5 = 60%.
- **Task 2 (1 point).** The direction **is** convention-dependent in this deck: long-running cards are ahead at cut-offs 4 and 5, but at cut-off 3 the short-lived row (one card, accurate) is ahead, 100% against 67%. The point needs the flip at cut-off 3 named. A strong answer adds that the flip rests on a single card.
- **Task 3 (1 point).** A bounded sentence that names a limit of the deck: e.g. "In these seven invented cards long-running cards were accurate more often at cut-offs 4 and 5, but not at cut-off 3, where the short-lived row has one card; the deck says nothing about real bees or real people, or about any single card." No point for "long runs make hive simulations accurate".
