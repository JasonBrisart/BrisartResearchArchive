# Lesson 23 — Confirmed, Revised or Rejected
**Grade 10** · Affective Weight and Persistence · **Quarter 3** · **50 minutes**

| | |
|---|---|
| **Question** | Can B.2 produce the three outcomes the Abstract names? |
| **By the end** | Students classify rounds as confirmed or revised under a declared confirm band, show that the outcome depends on the error and not on valence, show how the classification shifts when the band changes, and explain why B.2 cannot express "rejected" and what a model would need in order to express it. |
| **Source** | SST Abstract; SST Appendix B.2 Loop Dynamics |
| **Before** | [Lesson 22 — Same State, Different History](Lesson_22_Same_State_Different_History.md) |
| **After** | [Lesson 24 — Revising Overclaims about Persistence](Lesson_24_Revising_Overclaims_About_Persistence.md) |
| **Student material** | [Printout](Printouts/Lesson_23_Printout.md) · [Homework](Homework/Lesson_23_Homework.md) |
| **Materials** | Printout (Tavi's three rounds and the stepping-down entry, the five-round classification table, the "what rejection needs" frame); a number line from −5 to 5 drawn on the board with the band −0.5 to 0.5 shaded |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

The second half of the Abstract sentence studied all quarter reads: "feedback valence modulates whether projected roles are confirmed, revised, or rejected." That names three outcomes, as categories. B.2 is continuous: it moves S by α·ε, a little or a lot, up or down.

To compare them, the course needs a line between "confirmed" and "revised". The manuscript draws none. Convention C10 (classroom convention, not a manuscript value): a round counts as confirmed when |ε_t| ≤ 0.5. The declared error size within which a round counts as "confirmed" is the **confirm band**. Outside the band, the round is revised. Change the band and the same round can change category; that is a property of our convention, not of SST.

Three findings follow.

1. **Confirmed and revised can be expressed**, once a band is declared. A confirmed round still moves S slightly (ε = 0.3 with α = 0.5 moves it by 0.15); "confirmed" here means "within the band", not "no change".
2. **Under B.2 with a confirm band, the outcome depends on the error, not on valence.** The Abstract ties the outcome to "feedback valence". In B.2, cold feedback that was expected (F̂ 2, F 2) confirms; warm feedback below a warmer prediction (F̂ 9, F 7) revises. This is Lesson 8's sign-versus-valence distinction applied to outcomes.
3. **Rejected cannot be expressed.** B.2 keeps one S and can only move it. However large the error, S_{t+1} is still a value of the same simulation. Nothing in the rule discards a role, switches it off, or replaces it with a different one. A record that says a role was dropped describes an outcome B.2 has no way to produce.

What would a model need to express rejection? At least: a variable saying whether a role is held at all (on or off), and a declared rule for when it switches (for example, a run of large errors). None of that is in B.2, and any version we write is ours.

**The misunderstanding this lesson prevents:** assuming that every word in the Abstract has a matching piece of the formal rule, so that "rejected" must be what B.2 does with a very large negative error.

## Opening Problem (7 minutes)

Invented record, Tavi, α = 0.5, f(S) = S (C3, classroom convention, not a manuscript value), warmth scale (C1, classroom convention). Three separate rehearsals from the season (on the printout):

| Round | S_t | F_t |
|---|---|---|
| a | 6 | 6.3 |
| b | 6 | 4 |
| c | 5 | 9 |

And a line from the orchestra's (invented) log, written two seasons after this year's record ends:

> *After the winter concert Tavi stepped down as section leader and no longer saw that role as his.*

Ask: "Label each round confirmed, revised or rejected. Which number in B.2 would show the log entry?"

Likely answers and what to do:
- a confirmed, b and c revised, the log "rejected". Ask: "What did you use to decide a was confirmed? Where is that line in the manuscript?" Nowhere: introduce C10.
- *b is rejected, because the feedback was cold and S went down.* Hold this for the Non-example.
- "The log is S = 0." Ask: is S = 0 "no role", or "a role expected to get the coldest response"? On the warmth scale it is the second. The rule has no number for "no role".

## Mini-Lesson (11 minutes)

> The Abstract gives three boxes. B.2 gives a slider. To put slider positions into boxes we need cut lines. The manuscript draws none, so we declare one: the confirm band, |ε| ≤ 0.5. That gives us two boxes. Now look for the third.

Shade −0.5 to 0.5 on the board's number line. Mark ε = 0.3 inside, −2 and 4 outside.

### Worked example

| Round | S_t | F_t | ε_t | Outcome under C10 | ΔS_t (α = 0.5) | S_{t+1} |
|---|---|---|---|---|---|---|
| a | 6 | 6.3 | 0.3 | confirmed | 0.15 | 6.15 |
| b | 6 | 4 | −2 | revised | −1 | 5 |
| c | 5 | 9 | 4 | revised | 2 | 7 |

1. Round a: inside the band, confirmed, and S still moves by 0.15.
2. Rounds b and c: outside the band, revised, in opposite directions.
3. The later log entry: Tavi no longer holds the role. B.2 can only move S; no value of S means "the role is gone". The outcome "rejected" cannot be expressed.

Answer: with C10, B.2 expresses confirmed and revised; it cannot express rejected.

### Non-example

> *Round b is a rejection: the feedback was cold (4 is below 5) and the error was negative.*

Two mistakes. First, valence and sign are not the outcome: F = 4 is unfavorable and ε = −2, but B.2 simply lowers S by 1 to 5; the role is still there, held with a lower expectation. Second, by the same reasoning a round with F̂ 2 and F 2 (cold and expected) would be a "rejection", yet its error is 0, which is a confirmation by any band.

## Workshop (20 minutes)

### Guided practice

Five invented rounds from different orchestra members (on the printout). For each, fill valence (C1: above 5 favorable, below 5 unfavorable, 5 neutral), ε, and outcome under C10.

| Round | F̂_t | F_t | Valence | ε_t | Outcome (band 0.5) |
|---|---|---|---|---|---|
| 1 | 9 | 9 | favorable | 0 | confirmed |
| 2 | 2 | 2 | unfavorable | 0 | confirmed |
| 3 | 7 | 7.5 | favorable | 0.5 | confirmed (on the boundary; ≤ includes it) |
| 4 | 5 | 4.4 | unfavorable | −0.6 | revised |
| 5 | 3 | 8 | favorable | 5 | revised |

Discuss rows 1 and 2 together: opposite valence, same outcome. Rows 3 and 5: same valence, different outcomes. Valence does not decide the outcome; the error does.

Then: "Re-classify with a band of 1.0 (another classroom choice)." Row 4 becomes confirmed; nothing else changes. One round's category depends on a number we chose.

### Independent application

Students write, using the frame on the printout:

(a) A one-sentence rewrite of the Abstract's outcome claim that says only what B.2 plus C10 can express.
(b) Three things a model would need in order to express "rejected", and why B.2 lacks each.

Expected answer: (a) For example: "Under B.2 with a declared confirm band, a round's error, not its valence, decides whether the simulation is confirmed (small error) or revised (larger error); the rule has no outcome corresponding to rejection." (b) Any three of: a variable for whether the role is held (B.2 has only a level, S); a declared switching rule for when the role is dropped (B.2 has only the update); a threshold or count that triggers it (B.2 has no thresholds; C10 is ours and only separates confirmed from revised); a way to start or adopt a different role after rejection (B.2 has one S). Each must be named as an addition, not a manuscript feature.

## Discussion (8 minutes)

1. Is it fair to say B.2 "fails" the Abstract?

   *Expected reasoning:* B.2 and the Abstract do different jobs: one is a single update rule, the other a summary of the theory. The fair statement is that the rule, on its own, cannot express one of the three outcomes the Abstract names, and expresses the other two only with a band we add.

   *Common wrong answer:* "SST contradicts itself."

   *Response:* An incomplete formalism is not a contradiction; name exactly what is missing.

2. The Abstract says valence "modulates" the outcome. Can valence matter at all in B.2?

   *Expected reasoning:* Not as written: on the warmth scale, valence is where F sits relative to 5, and B.2 never uses 5. The error uses F and F̂ only, so B.2 never uses valence; the sign of ε is guaranteed to match the valence only in the special case F̂ = 5; for any other prediction the two can come apart (Lesson 8). A model in which valence mattered would need a term that uses it.

   *Common wrong answer:* "Negative error is the valence."

   *Response:* Point to row 2, which is unfavorable with error 0.

3. Our band was 0.5. What would make a band choice defensible?

   *Expected reasoning:* Deciding it before seeing the data, and tying it to something independent, such as how precisely the feedback can be recorded (if two coders' warmth ratings typically differ by about 0.5, smaller errors cannot be told from noise).

   *Common wrong answer:* "Whatever gives the right answer."

   *Response:* Then the categories measure our wishes.

## Exit and Close (4 minutes)

**Exit ticket**
1. Under C10, is ε = −0.5 confirmed or revised?
2. F̂ = 8, F = 2. Give the valence, ε, and the outcome under C10.
3. In one sentence: why can B.2 not express "rejected"?

**Answers**
1. Confirmed (|−0.5| ≤ 0.5).
2. Unfavorable; ε = −6; revised.
3. B.2 has one state and can only move it by α·ε; it has no variable or rule for dropping a role.

Close: "We now have a list of things B.2 does not say: no persistence term, no history beyond S, no rejection. Next lesson we use that list, and the manuscript's statements about its own status, to repair claims that go too far."

## Support and extension

- **Support:** three cards per round: a valence card (warm or cold), an error card (number), an outcome card. Students must place the outcome card next to the error card, never next to the valence card.
- **Extension:** write a classroom model with a role-held variable H_t (1 or 0) and a declared rule (for example, H drops to 0 after three consecutive revised rounds with ε below −3). Run it on an invented six-round record of your own design and report what it adds that B.2 lacks, and the number of new choices you had to make.

## Homework notes

Signe, stroke of the invented Harbour Juniors rowing crew. Rounds (F̂, F): 1 (6, 6.2), 2 (6, 3), 3 (2, 2.4); then a coach's log entry: Signe handed the stroke seat to a crewmate and stopped treating the role as hers.

- **Task 1 (3 points, 1 per round).** Round 1: favorable, ε 0.2, confirmed. Round 2: unfavorable, ε −3, revised. Round 3: unfavorable, ε 0.4, confirmed. Each round needs all three parts for its point.
- **Task 2 (1 point).** Round 3 (unfavorable but confirmed) or round 1 against round 2 (both predicted 6; outcome decided by ε). Any pair showing that the outcome follows ε, not valence.
- **Task 3 (1 point).** No: B.2 can only move S; there is no variable or rule for dropping the role.
