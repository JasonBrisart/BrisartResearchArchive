# Lesson 4 — Bias Through Persistence
**Grade 10** · The Gate and the Commitments · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | Core 4.1 says affect produces stronger bias under ambiguity. Does that contradict the gate? |
| **By the end** | Students run a two-cycle trace in two conditions, show that E(t) changes F(t+1) only through the carried Sim, compute the size of that change, and explain why this resolves the apparent clash between Core 2.3 and Core 4.1. |
| **Source** | Core 2.5 Core Integration and Persistence Structure; Core 4.1 Affective Salience and Persistent Thought; Exploratory 2.3 Affective Salience as Gain Control on Persistence |
| **Before** | [Lesson 3 — What the Gate Denies](Lesson_03_What_The_Gate_Denies.md) |
| **After** | [Lesson 5 — Within or Across?](Lesson_05_Within_Or_Across.md) |
| **Student material** | [Printout](Printouts/Lesson_04_Printout.md) · [Homework](Homework/Lesson_04_Homework.md) |
| **Materials** | Printout (the two Core 4.1 sentences beside Core 2.3, the two-column trace template, the worked trace, guided and independent trace tables, exit ticket); calculators; two colours of pen for circling |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Core 4.1 says "stronger affective support produces greater continuity of active content and stronger bias under ambiguity", and predicts that "As simulation persistence increases, interpretation and behavioral selection are expected to drift more strongly toward outcomes that remain congruent with the active simulation." Students who have just learned the two denials often conclude that Core 4.1 contradicts Core 2.3: if E cannot add content or change weights, how can it bias anything?

The answer is in the order of the words in the bias prediction: bias follows *persistence*. E(t) decides whether Sim(t) is carried; the carried Sim then enters the next cycle's integration as an ordinary argument, with its ordinary weight. Nothing in cycle t+1's integration involves E.

- **persistence route** — the path by which E(t) can affect a later integrated state: E(t) decides whether Sim(t) is carried forward, and the carried Sim then enters the next cycle's integration.

The Exploratory Edition states the same limit: "what recurs is content that was already fixed by integration, not content that affect itself invented." (Exploratory 2.3).

**Why ambiguity matters.** When input and memory sit in the middle of the scale, the Sim term is what tips the state. In the classroom model the size of the shift is 0.2 × (carried Sim − fresh Sim): it depends on the *content* carried, not on how large E is. E only has to be on the right side of the threshold. (The 0.2 weight and the threshold of 4 are classroom conventions, not manuscript values.)

**The misunderstanding this lesson prevents:** "If affect only gates persistence, it cannot bias interpretation — so Core 4.1 contradicts Core 2.3" (misconception 2). Students look only inside one cycle; the effect is across two.

## Opening Problem (7 minutes)

Board: Core 2.3's second sentence beside Core 4.1's "stronger affective support produces greater continuity of active content and stronger bias under ambiguity". Ask: *Can both be true? Write yes or no and one sentence.*

Likely answers. "No — bias means E is changing the state" (the misconception; record it, it is today's target). "Yes — bias might come from somewhere else" (ask: from where?). "Yes — through persistence" (rare now; ask them to hold the idea until the numbers are on the board).

## Mini-Lesson (11 minutes)

*Script.* "We will not argue; we will calculate. Two versions of Harrow Quay, identical in everything except E at cycle 1. Watch which line of each cycle E appears in." Draw the two-column template: Cycle 1 | gate | Cycle 2. "E lives in the gate column. Integration happens in the cycle columns."

### Worked example

Harrow Quay. Cycle 1 is Lesson 1's: Input(1) = 4, Minfo(1) = 6, Sim(1) = 8, so F(1) = 5.4 in both versions. Cycle 2 is ambiguous: the board and the fog report give Input(2) = 5, memory gives Minfo(2) = 5. If no simulation is carried, the fresh simulation in cycle 2 is 5.

| Step | High version: E(1) = 8 | Low version: E(1) = 2 |
|---|---|---|
| Cycle 1 integration | F(1) = 2.0 + 1.8 + 1.6 = 5.4 | F(1) = 5.4 |
| Gate (threshold 4, convention) | 8 ≥ 4 → Sim(1) = 8 carried | 2 < 4 → not carried; fresh Sim(2) = 5 |
| Sim used in cycle 2 | 8 | 5 |
| Cycle 2 integration | F(2) = 2.5 + 1.5 + 1.6 = **5.6** | F(2) = 2.5 + 1.5 + 1.0 = **5.0** |

Difference in F(2): 0.6 = 0.2 × (8 − 5). Circle E(1) in the gate column (where E acts) and circle the Sim term in cycle 2 (where F moves). They are in different columns. E never appears in either integration line. The high version's state has drifted toward the carried expectation of lateness — bias under ambiguity — by the persistence route.

### Non-example

Same cycle 2, but compare E(1) = 8 with E(1) = 5. A student finds F(2) = 5.6 in both and concludes "so E makes no difference to later states either". The calculation is right; the conclusion is not. Both values are at or above the threshold, so both versions carry Sim(1) = 8. In the classroom model E matters to F(t+1) only where it decides the gate — here, across the value 4. The non-example shows the threshold at work, not the absence of an effect.

## Workshop (20 minutes)

### Guided practice

New Harrow Quay morning. Fill the two-column template together.

| | Cycle 1 | Cycle 2 |
|---|---|---|
| Input | 3 | 6 |
| Minfo | 5 | 4 |
| Sim (fresh, if not carried) | 7 | 3 |
| E(1) | Version H: 7 · Version L: 3 | |

Prompts written on the printout: "F(1) = ___ in both versions because ___." "In Version H, 7 ___ 4, so Sim(2) = ___." "In Version L, 3 ___ 4, so Sim(2) = ___."

*Expected.* F(1) = 1.5 + 1.5 + 1.4 = 4.4 in both. H: carried, Sim(2) = 7, F(2) = 3.0 + 1.2 + 1.4 = **5.6**. L: not carried, Sim(2) = 3, F(2) = 3.0 + 1.2 + 0.6 = **4.8**. Difference 0.8 = 0.2 × (7 − 3).

### Independent application

Cycle 2: Input(2) = 8, Minfo(2) = 2. The simulation carried from cycle 1 is 2 (Ines had expected the ferry roughly on time). The fresh simulation if nothing is carried is 7. Compare E(1) = 9 with E(1) = 0.

1. Decide the gate in each version.
2. Compute F(2) in each version.
3. In which direction has high E(1) moved F(2) — toward more lateness or less? What decided the direction?

*Expected answers.* (1) 9 ≥ 4 carried; 0 < 4 not carried. (2) High: 4.0 + 0.6 + 0.4 = **5.0**; low: 4.0 + 0.6 + 1.4 = **6.0**. (3) Toward *less* lateness, by 1.0. The direction is set by the carried content (an expectation of 2), not by E. High E does not push states "up"; it keeps whatever was formed.

## Discussion (8 minutes)

1. *In the independent case, high E lowered F(2). Does that contradict Core 4.1's bias prediction?*

   *Expected reasoning:* No. The prediction is drift "toward outcomes that remain congruent with the active simulation", and the active simulation expected little lateness.

   *Common wrong answer:* Strong affect should always push toward the worrying outcome.

   *Response:* Reread the prediction; it names the simulation, not a direction.

2. *Is the persistence route a genuine resolution of the clash, or a way of explaining anything away?*

   *Expected reasoning:* It is a genuine reading only if it forbids something: a difference in F before any carry-over is possible would still count against Core 2.3. Lesson 5 tests that.

   *Common wrong answer:* It can explain any result.

   *Response:* Name a result it cannot explain (a difference at cycle 1).

3. *Why does the shift equal 0.2 × (carried − fresh)?*

   *Expected reasoning:* Input and Minfo are the same in both versions, so only the Sim term differs, and it has weight 0.2 in the classroom model.

   *Common wrong answer:* It depends on how big E was.

   *Response:* Rerun with E(1) = 5 instead of 8; the shift is unchanged.

## Exit and Close (4 minutes)

**Exit ticket**
Cycle 2: Input 4, Minfo 6. Carried Sim 10; fresh Sim 5. Compare E(1) = 4 with E(1) = 3.
1. Which version carries Sim?
2. F(2) in each version.
3. In one sentence, name where E acted and where F moved.

**Answers**
1. E(1) = 4 carries (4 ≥ 4 — the threshold is inclusive by convention); E(1) = 3 does not.
2. Carried: 2.0 + 1.8 + 2.0 = 5.8. Fresh: 2.0 + 1.8 + 1.0 = 4.8.
3. E acted at the gate between cycles; F moved through the Sim term in cycle 2's integration.

Close: "We have a route that lets affect bias interpretation without entering integration. Next lesson: what observation would tell that route apart from affect acting inside the cycle?" The quiz follows this lesson in its own period.

## Support and extension

- **Support.** Students who lose track of which Sim is used: give them a strip with two boxes, "carried value" and "fresh value", and a gate arrow between cycle columns that they physically point to one box after reading E. Then they copy that one number into the Sim slot of cycle 2.
- **Extension.** Write a three-cycle version in which high E keeps an old simulation running while input moves away from it, and show that the bias in F grows across cycles even though E is constant. State which classroom conventions the result depends on.

## Homework notes

Alder Row bus depot (invented): Nadia, the controller, expects whether the 7:15 bus will run full (0–10).
- Task 1 (2 points): cycle 2 Input 7, Minfo 3; carried Sim 9; fresh Sim 4. E(1) = 6 → carried → F(2) = 3.5 + 0.9 + 1.8 = **6.2** (1). E(1) = 3 → fresh → 3.5 + 0.9 + 0.8 = **5.2** (1).
- Task 2 (1 point): E acts at the gate (deciding which Sim enters cycle 2); F moves through the Sim term (difference 1.0 = 0.2 × (9 − 4)). Both parts needed.
- Task 3 (2 points): E(1) = 5 against E(1) = 9 — no difference in F(2) (both carry Sim 9; F(2) = 6.2 in both) (1); because both are at or above the threshold of 4, a classroom convention (1). "E does not matter" earns the first point only if the student then names the threshold.
