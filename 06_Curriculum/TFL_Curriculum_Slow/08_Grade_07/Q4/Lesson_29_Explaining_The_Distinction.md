# Lesson 29 — Explaining The Distinction
**Grade 7** · Persistence Is Not Accuracy · **Quarter 4** · **45 minutes**

| | |
|---|---|
| **Question** | Can you correct a wrong explanation and write a right one for a younger reader? |
| **By the end** | Students find and correct four errors in a newcomer's paragraph, each with the section or lesson rule that corrects it, and write an explanation of at most 120 words for a Grade 5 reader that uses a worked case as an example and includes a non-example. |
| **Source** | Core 2.1 Core Variables (E(t) bullet); Core 2.3 Affective Salience as Gain Control; Core 2.5 Core Integration and Persistence Structure; Core 5.2 Limits of Introspective Report; Core 5.4 Scope and Interpretive Limits |
| **Before** | [Lesson 28 — Persistence And Accuracy Elsewhere](Lesson_28_Persistence_And_Accuracy_Elsewhere.md) |
| **After** | [Lesson 30 — The Whole Case](Lesson_30_The_Whole_Case.md) |
| **Student material** | [Printout](Printouts/Lesson_29_Printout.md) · [Homework](Homework/Lesson_29_Homework.md) |
| **Materials** | Printout (Saskia's paragraph; the correction frame; Felix's draw-offer record; the explanation checklist with a word-count box); the source sentences printed on the printout |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Saskia is a fictional newcomer to the class. Her first attempt at explaining the year is four sentences long, and every sentence contains one of the year's predicted mistakes:

> *A higher threshold keeps simulations going longer. E(t) shows how sure someone is. Simulations that last are the correct ones. You can test this by timing your own thoughts with an app.*

| Sentence | The mistake | What corrects it |
|---|---|---|
| 1 | a higher threshold gives longer runs (M2) | Core 2.5 names "A persistence threshold"; a simulation carries only when E(t) is at or above it, so raising it can only shorten a run or leave it the same (Lesson 3); its value is a classroom convention (Lesson 2) |
| 2 | E(t) is confidence (M3) | Core 2.1: E(t) is "the felt intensity attached to the current cycle"; confidence (how sure a character says they are) is not one of TFL's declared variables (Lesson 16) |
| 3 | lasting means right (M1) | Core 2.3: "Affective intensity functions exclusively as a persistence condition." and it "does not contribute representational content"; accuracy is judged from the outcome record (Lesson 9); long-and-wrong cards exist (Lesson 14) |
| 4 | the idea can be checked on your own thoughts | the course uses invented records only and studies no one; introspective report "cannot bear the full interpretive weight of the model on its own" (Core 5.2); TFL is "a local mechanistic framework describing short-timescale recursive integration" (Core 5.4); and even a timing would say nothing about accuracy |

Correcting is half the lesson. The other half is explaining: writing the idea so a Grade 5 reader gets it right first time. A good explanation for a younger reader keeps the two questions apart in plain words (*what keeps it going?* / *what makes it right?*), uses one worked case, and includes a non-example, because a reader who has just learned "lasting does not mean right" tends to jump to "lasting means wrong" (M4's mirror image). That jump is the misunderstanding this lesson exists to prevent: correcting an error by swapping it for its opposite.

Felix's new record, used as the example in the explanation:

> Felix Moreau (Junior Chess Club). Sim(t): *my opponent will offer a draw before move 30.* E(1) = 9, fading rate 1, no reinforcement, θ = 5. E(t) while active: 9, 8, 7, 6, 5, 4. Run: 6 windows (carried after windows 1–5; E(6) = 4 is below θ). Outcome record: no draw was offered; the game ended on move 41. Accuracy: inaccurate.

## Opening Problem (6 minutes)

Saskia's paragraph is on the board. Students read it alone and underline every word that is wrong. Then, in pairs, they agree how many errors there are (2 minutes).

Likely answers and what to do:
- *Three errors (1, 2, 3); sentence 4 is just advice.* Leave it open: "Hold on to sentence 4. We'll come back to whether there is anything wrong with it."
- *Sentence 1 is right — 'higher' means more.* Write θ = 5 and θ = 7 beside E(t) 9, 8, 7, 6, 5, 4 and ask which windows carry under each. (Answer in the Mini-Lesson.)
- *Everything is wrong.* Ask the student to keep one word from each sentence that is fine. "Threshold", "E(t)", "simulations" and "test" are all real words of the course; the errors are in what is said about them.

Bridge: "Finding the error is the easy part. Today the correction must have a source, and must not swap one error for another."

## Mini-Lesson (10 minutes)

Script: "A correction has four parts: what the sentence says; what the source or rule says instead, with its section; the corrected sentence; and a check that the corrected sentence has not made a new error."

Frame (on the printout): *Saskia says ___. But ___ (section or lesson rule). So the sentence should read: ___. Check: does my sentence say anything the source does not?*

### Worked example

**Sentence 1:** *A higher threshold keeps simulations going longer.*

- *Saskia says* raising the threshold makes runs longer.
- *But* Core 2.5 names "A persistence threshold" that "determines whether a simulation remains active into the next cycle". Under our convention, a simulation is carried only when E(t) is at or above θ. Raise θ and fewer windows clear it. Felix's E(t) 9, 8, 7, 6, 5, 4: at θ = 5, windows 1–5 carry → run 6; at θ = 7, only windows 1–3 carry → run 4.
- *So the sentence should read:* "A higher threshold makes a simulation stop sooner or at the same time, never later, because E(t) has to reach the threshold for the simulation to carry into the next window. The Core names a threshold but gives it no number; the numbers we use are classroom conventions."
- *Check:* the corrected sentence gives no number as the Core's, and does not say what sets the threshold (the Core leaves that open — Lesson 27).

### Non-example

> *Correction of sentence 1: A higher threshold keeps simulations going shorter, because E(t) falls faster when the threshold is higher.*

The direction is now right, but the reason is a new error. The threshold does not change how fast E(t) falls; the fading rate does (Lesson 4). The run is shorter because E(t) must reach a higher line, not because it drops faster. A correction that brings in a new error has not finished the job.

## Workshop (18 minutes)

### Guided practice

Pairs correct sentences 2, 3 and 4 with the frame (6 minutes). Sentence 2 is partly done on the printout:

> *Saskia says* E(t) shows how sure someone is. *But* Core 2.1 describes E(t) as "___" and confidence is ___. *So the sentence should read:* ___.

Expected corrections:
- **Sentence 2.** E(t) is "the felt intensity attached to the current cycle" (Core 2.1). Confidence — how sure a character says they are that a Sim(t) will come true — is not one of TFL's declared variables. A character can have high E(t) and say "I have no idea" (Lesson 16). Corrected: "E(t) is how intense the current window feels; it is not how sure someone is."
- **Sentence 3.** Core 2.3: "Affective intensity functions exclusively as a persistence condition." It "does not contribute representational content to the integrated state". A simulation is accurate if the outcome record shows that everything it said happened. Felix's draw-offer simulation lasted 6 windows and was inaccurate. Corrected: "How long a simulation persisted is not, by itself, evidence that it was accurate." Check: not "simulations that last are wrong".
- **Sentence 4.** The course checks its claim on invented records, never on anyone's own thoughts. Core 5.2 says introspective report "cannot bear the full interpretive weight of the model on its own"; Core 5.4 describes "short-timescale recursive integration", not something an app could time by asking about thoughts; and a timing would only be about staying, which says nothing about whether a thought was right. Corrected: "We test the idea on invented records in which each simulation's run and outcome are written down separately."

Accept for sentence 4 any correction that (i) says the course uses invented records and does not study anyone's own thoughts, and (ii) gives one source-based reason (Core 5.2 or Core 5.4) or the year's distinction (timing is about staying, not being right). Do not accept "TFL can't be tested", which is a new overclaim.

### Independent application

Students write, alone, an explanation of at most 120 words for a Grade 5 reader (12 minutes). Checklist on the printout:

| # | The explanation… |
|---|---|
| 1 | says in plain words what keeps a simulation going (how intense the moment feels, E(t)) |
| 2 | says in plain words what makes it right (what actually happens) |
| 3 | uses Felix's draw-offer record as the example (6 windows, no draw offered) |
| 4 | gives a non-example: a sentence that sounds right but is wrong, and says why |
| 5 | says nothing about real people's minds and uses no number as if the Core gave it |

Model explanation (115 words), for the teacher:

> An expectation can keep going for a while, or stop quickly. What keeps it going is how intense the moment feels. What makes it right is what actually happens next. These are two different things. Felix, a chess player in a made-up story, expected his opponent to offer a draw. The moment felt very intense, so his expectation kept going for six steps — a long time. But no draw was offered. It lasted long and it was wrong. So lasting long does not show an expectation was right. Careful: that does not mean lasting expectations are always wrong. Some long ones are right and some short ones are right. To know, you check what happened.

Marking the explanation in class: one tick per checklist line; a strong explanation has all five. The most frequent gap is line 4 (no non-example) or a non-example that is itself the overcorrection ("long expectations are wrong").

## Discussion (7 minutes)

1. "Someone says sentence 3 isn't wrong, because in the Quayside Deck long-running cards were right 90% of the time."
   *Expected reasoning:* Sentence 3 says simulations that last *are* the correct ones — a claim about every lasting simulation. The Quayside Deck had a long-running inaccurate card, so even that deck does not support it; and its difference lined up with event type. A row rate is about a pattern in one deck, not a rule for every simulation.
   *Common wrong answer:* "Then sentence 3 is mostly right."
   *Response:* Ask the student to rewrite sentence 3 so it says only what the Quayside Deck shows ("In one invented deck, long-running cards were accurate more often, which lined up with event type"). Then compare with Saskia's sentence: the two are different claims.
2. "Why is 'TFL can't be tested, so don't try' the wrong correction of sentence 4?"
   *Expected reasoning:* The course does test its claim — on invented records where runs and outcomes are written down separately. What is wrong with sentence 4 is studying one's own thoughts: the course studies no one, introspective report "cannot bear the full interpretive weight of the model on its own" (Core 5.2), and a timing would only measure staying.
   *Common wrong answer:* "TFL is just a theory, so nothing can test it."
   *Response:* Point to the year's work: four-box tables, row rates and counter-results on invented decks are tests of what the records show. Replacing one overclaim with the opposite overclaim is the error the non-example showed.
3. "Why should an explanation for a younger reader include a non-example?"
   *Expected reasoning:* Without one, a reader who learns "lasting doesn't mean right" often jumps to "lasting means wrong". The non-example blocks that jump by naming it.
   *Common wrong answer:* "Non-examples confuse young readers; just tell them the right idea."
   *Response:* Read the model explanation without its last three sentences, and ask what a Grade 5 reader might conclude from Felix alone ("long ones are wrong"). Then read the last three sentences.

## Exit and Close (4 minutes)

**Exit ticket**
Correct each sentence and give the section or lesson rule.
1. *E(t) decides what Felix expects his opponent to do.*
2. *Felix's run of 6 windows lasted 6 seconds.*

**Answers**
1. E(t) "does not contribute representational content" (Core 2.3); what Felix expects comes from what he sees and remembers. E(t) only affects whether the expectation is carried into the next window.
2. Neither edition gives a window length. Under the 200 ms classroom convention (classroom convention, not a manuscript value) 6 windows is 6 × 0.2 = 1.2 seconds.

Close: "You have corrected and explained the year's idea. Next lesson you do the whole method on a new deck, start to finish, with almost no help."

The Quarter 4 project is due after Lesson 30: remind students that Steps 1–3 should be done; Step 4 (the final version) is written after Lesson 30.

## Support and extension

- **Support.** Give the four source sentences on separate strips (Core 2.5 threshold sentence; Core 2.1 E(t) phrase; Core 2.3 first sentence; Core 5.2 phrase). Students match a strip to each of Saskia's sentences before writing. For the explanation, give the first sentence ("An expectation can keep going for a while, or stop quickly.") and the non-example frame ("Careful: that does not mean ___.").
- **Extension.** Write a second explanation of at most 120 words for the same reader using a *short-lived accurate* case instead of Felix's (invent the record: Sim(t), E(1), fading rate, run, outcome, and check the run with the run-counting rule). Then say which of the two explanations better prevents the "lasting means wrong" jump, and why.

## Homework notes

A new case: Iris Cole's allotment record. Sim(t): *the rhubarb will be ready to pull by Saturday.* E(1) = 9, fading rate 3, θ = 5. Outcome record: on Saturday the rhubarb was ready.

- **Task 1 (2 points).** Two sentences from an allotment newsletter, each corrected with a source (1 point each):
  - *"Iris's expectation stopped quickly, so it was probably wrong."* → a run is not, by itself, evidence of accuracy (Core 2.3: E(t) "functions exclusively as a persistence condition"); the outcome record shows it was accurate.
  - *"Iris's E(t) shows she wasn't sure about the rhubarb."* → E(t) is "the felt intensity attached to the current cycle" (Core 2.1), not how sure she was; the record says nothing about her sureness.
- **Task 2 (1 point).** E(t) 9, 6, 3 → carried after windows 1 and 2, not after window 3 → run 3 (short-lived), with θ labelled a classroom convention.
- **Task 3 (2 points).** An explanation of at most 60 words for a Grade 5 reader using Iris's case: 1 point for keeping "what keeps it going" and "what makes it right" apart, using her short-and-right record; 1 point for a non-example that blocks the jump to "short means right" or "short means wrong". No point for an explanation that says short expectations are usually right.
