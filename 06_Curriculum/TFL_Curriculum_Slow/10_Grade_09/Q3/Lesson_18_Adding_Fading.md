# Lesson 18 — Adding Fading
**Grade 9** · The Formal System · **Quarter 3** · **50 minutes**

| | |
|---|---|
| **Question** | What changes when affective support fades between cycles? |
| **By the end** | Students apply a labelled fading convention to an unreinforced E(t) series, find the cycle after which the simulation is released for given d and θ, show that the fading rate changes *when* F(t) changes but not how F(t) is computed, and say what the convention leaves out of Core 2.5's sentence on fading. |
| **Source** | Core 2.5 Core Integration and Persistence Structure; Core 3.3 Conditions of Discernibility; Core 2.3 Affective Salience as Gain Control; Core 5.3 Generalizability and Individual Differences |
| **Before** | [Lesson 17 — Five Dimensions, One Model](Lesson_17_Five_Dimensions_One_Model.md) |
| **After** | [Lesson 19 — What Would Make It Visible](Lesson_19_What_Would_Make_It_Visible.md) |
| **Student material** | [Printout](Printouts/Lesson_18_Printout.md) · [Homework](Homework/Lesson_18_Homework.md) |
| **Materials** | Printout (rules card with C5 added, Corin fading tables, Corin trace table, independent case, exit ticket); calculators optional |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Lesson 17 found that our classroom model has no conditions of fading: in every Quarter 2 trace E(t) was typed into each row. Core 2.5 says "Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced". Core 3.3 calls the same dimension "the pace at which unsupported continuity diminishes across windows". Neither gives a rate.

We add one rule, labelled like the others:

| Code | Rule (classroom convention, not a manuscript value) |
|---|---|
| C5 | With no reinforcement, E(t+1) = E(t) − d |

- **fading rate** — In the classroom model, the amount E(t) falls in each cycle without reinforcement (classroom convention modelling Core 2.5 "conditions of fading").

With C3 (θ = 5) the simulation persists while E(t) ≥ θ and is released after the first cycle in which E(t) < θ. So the fading rate and the threshold together decide **when** the release happens.

Three limits of C5, all worth saying aloud:
1. **It fades only E(t).** Core 2.5's sentence names "affective support and simulation strength". C5 models the first; it says nothing about simulation strength, which the Core describes only through persistence and influence on ambiguity-sensitive behaviour (Core 5.1, Lesson 20).
2. **It covers unreinforced stretches only.** What reinforcement does to E(t) is not set by any convention; our cases state that no reinforcement occurs.
3. **d is not a fact about a character.** Core 5.3 says "Between-person variation may be understood as differences in how readily simulations persist, how quickly they fade, and how strongly contradiction redirects them." That allows such differences; it does not give anyone's rate, and our d values are chosen for the case.

**The misunderstanding this lesson prevents:** ‘Fading means the expected content shrinks’ — that is, lowering Sim(t) or F(t) by d each cycle. Sim(t) codes *what* is expected (boat arriving now, on a 0–10 scale); lowering it changes the content. Fading acts on E(t), and E(t) never enters F(t) (T1; Core 2.3: affect "does not contribute representational content to the integrated state").

## Opening Problem (7 minutes)

Board: *The invented lighthouse keeper Corin expects the supply boat (0 = ‘the boat is certainly not arriving now’, 10 = ‘certainly arriving now’). E(1) = 8. Nothing new happens for several cycles: no boat, no radio call. In Quarter 2 we would be handed E(2), E(3)… Now we are not. What would we need to decide in order to fill them in?*

Pairs write one answer (2 minutes), then share (5 minutes).

Likely answers and what to do with each:
- **‘How much E drops each cycle.’** Exactly the gap. Name it: the fading rate.
- **‘Whether E drops at all.’** Good: Core 2.5 says fading applies "when the loop is not reinforced"; our case states no reinforcement.
- **‘How much Corin cares about the boat.’** Redirect: we never explain by a character's feelings. The number is a convention we choose and label.
- **‘The Core will tell us.’** Ask them to find a rate in Core 2.5 or 3.3. There is none (tension 2).

## Mini-Lesson (11 minutes)

*Script.* ‘Core 2.5 names conditions of fading but gives no rate. So we add C5 — a classroom convention, not a manuscript value: each unreinforced cycle, E falls by d, the **fading rate**. With θ = 5, still a convention, the simulation is carried while E(t) is 5 or more, and released after the first cycle where E(t) is below 5. Watch the word *or more*: 5 itself persists.’

### Worked example

Corin, E(1) = 8, θ = 5, no reinforcement.

**d = 1** (classroom convention):

| Cycle t | E(t) | E(t) ≥ 5? | Decision |
|---|---|---|---|
| 1 | 8 | yes | persist |
| 2 | 7 | yes | persist |
| 3 | 6 | yes | persist |
| 4 | 5 | yes (5 ≥ 5) | persist |
| 5 | 4 | no | **released after cycle 5** |

**d = 2**: E = 8, 6, 4 → cycle 3 is the first with E < 5 → **released after cycle 3**.

Now connect fading to the trace. Corin's other values stay fixed in this stretch: Input(t) = 3, Minfo(t) = 6, Sim(1) = 8; weights (0.5, 0.3, 0.2) (classroom convention).
- While Sim persists: F(t) = 0.5·3 + 0.3·6 + 0.2·8 = 1.5 + 1.8 + 1.6 = **4.9** in every persisting cycle.
- At release (C4): the next simulation is F rounded = 5. The first cycle after release: F = 1.5 + 1.8 + 0.2·5 = 1.5 + 1.8 + 1.0 = **4.3**.
- With d = 1 the 4.3 appears in cycle 6; with d = 2 it appears in cycle 4.

Stated answer: changing d moved the change in F(t) from cycle 6 to cycle 4. It did not change any F value, because E(t) is not in the integration (T1). We stop at the first cycle after release: our conventions do not say what E(t) a new simulation carries.

### Non-example

An invented study sheet ‘adds fading’ like this: *F(t+1) = F(t) − 1 each cycle*, giving Corin F = 4.9, 3.9, 2.9, 1.9. It looks like fading — numbers go down steadily. It is not: it lowers the integrated state's content (from ‘fairly likely arriving’ towards ‘certainly not arriving’) with no change in Input, Minfo or Sim. That makes fading a fourth influence on F(t), which breaks T1 and Core 2.3 ("does not contribute representational content to the integrated state"). Fading belongs on E(t), which decides persistence.

## Workshop (20 minutes)

### Guided practice

Same Corin stretch, E(1) = 8, d = 1, but θ = 6 (classroom convention). Complete together, using the printout table (headings: cycle · E(t) · E(t) ≥ 6? · decision).

| Cycle t | E(t) | E(t) ≥ 6? | Decision |
|---|---|---|---|
| 1 | 8 | yes | persist |
| 2 | 7 | yes | persist |
| 3 | 6 | yes | persist |
| 4 | 5 | no | released after cycle 4 |

Then fill the comparison row on the printout:

| Setting | Released after cycle |
|---|---|
| d = 1, θ = 5 | 5 |
| d = 2, θ = 5 | 3 |
| d = 1, θ = 6 | 4 |

Prompt: *Raising θ by 1 brought release one cycle earlier; doubling d brought it two cycles earlier. Why?* Support line on the printout: ‘With d = 1, E passes through every whole number, so θ = 6 is reached ___ cycle sooner. With d = 2, E skips from 6 to ___.’

### Independent application

A second Corin stretch: E(1) = 7, no reinforcement.
- (a) d = 2, θ = 5 (classroom conventions): list E(t) and give the release cycle.
- (b) d = 2, θ = 6: release cycle.
- (c) With θ = 5, what is the smallest whole-number d that makes the release happen after cycle 2?

Expected answers: (a) 7, 5, 3 → E(2) = 5 persists (≥ 5), E(3) = 3 → **released after cycle 3**. (b) 7, 5 → **released after cycle 2**. (c) Release after cycle 2 needs E(2) = 7 − d < 5, so d > 2; smallest whole number **d = 3** (d = 2 gives E(2) = 5, which persists).

## Discussion (8 minutes)

1. *‘With d = 2 the simulation was released sooner. So with d = 2 Corin's expectation was less accurate.’*
   *Expected reasoning:* No. The fading rate decides how long the simulation is carried, not whether the boat comes; nothing in the case says when it arrived. Persistence is not accuracy. Common wrong answer: ‘shorter persistence = better judgement’. Respond: ask what record would be needed to judge accuracy (the boat's arrival time), and note that the model never uses one.
2. *‘Core 2.5 says fading governs 'affective support and simulation strength'. Which part does C5 model, and what is left out?’*
   *Expected reasoning:* C5 models the fading of affective support (E(t)). Simulation strength is left out; the Core describes it only through persistence and ambiguity-sensitive influence (Core 5.1), and our model has no separate number for it. Common wrong answer: ‘both, because Sim(t) is the simulation’. Respond: Sim(t) codes content, not strength — lowering it is the non-example.
3. *‘Is d = 2 a fact about Corin?’*
   *Expected reasoning:* No. It is a classroom convention chosen for the case. Core 5.3 allows that systems may differ in "how quickly they fade", but gives no values; nobody has measured Corin, who is invented. Common wrong answer: ‘Corin is someone who lets go quickly’. Respond: we never describe a character by a parameter value.

## Exit and Close (4 minutes)

**Exit ticket**
1. E(1) = 9, d = 2, θ = 5 (classroom conventions), no reinforcement. After which cycle is the simulation released?
2. True or false: with a bigger fading rate, F(t) is smaller in each cycle. One reason.

**Answers**
1. 9, 7, 5, 3 → **after cycle 4** (E(3) = 5 persists).
2. False. E(t) is not an argument of integration (T1, Core 2.5); d changes only *when* release happens, so it changes when F(t) changes, not the formula that computes it.

Close: ‘We can now ask our model questions about how long a simulation lasts. Next lesson asks a harder question: if this were a real study, what would anyone have to record to see any of this?’

## Support and extension

- **Support.** Students who mis-handle the ≥ give a ‘threshold line’ on the printout: draw a horizontal line at θ across the E column; shade every value on or above the line "persist". The first unshaded row is the release cycle.
- **Extension.** Write a general rule: with starting value E(1), fading rate d and threshold θ, after which cycle is the simulation released? (Answer: after the first cycle t with E(1) − (t − 1)·d < θ; for Corin, E(1) = 8, d = 1, θ = 5 gives 8 − (t − 1) < 5, so t > 4, t = 5.) Then: what does the rule need that Core 2.5 does not supply? (Values for E(1), d and θ; the claim that fading is linear.)

## Homework notes

Invented fog-bell keeper **Fenn** expecting the relief boat (5 points). All values are classroom conventions.
- **Task 1 (2 points)** — E(1) = 7, d = 1.5, θ = 5: 7, 5.5, 4 → released after cycle 3. 1 point for the series, 1 point for the release cycle (error carried forward from a wrong series).
- **Task 2 (2 points)** — E(1) = 7, d = 0.5, θ = 5: 7, 6.5, 6, 5.5, 5, 4.5 → released after cycle 6 (E(5) = 5 persists). 1 point series, 1 point cycle.
- **Task 3 (1 point)** — smallest whole-number d for release after cycle 2 with θ = 5: d = 3 (d = 2 gives E(2) = 5, which persists). Accept a correct reason with the answer; no point for "2".
