# Lesson 28 — Checking The Notation
**Grade 6** · Naming The System · **Quarter 4** · **45 minutes**

| | |
|---|---|
| **Question** | Is every symbol in this trace used the way the Core defines it? |
| **By the end** | Students audit a five-column trace for four kinds of notation fault (a mood in Sim(t); E(t) written into F(t); F(t) placed as Input(t); the belief prior given a momentary entry each window), name the Core definition each breaks, and write a repaired cell from the narration, while leaving correct but unusual entries alone. |
| **Source** | Core 2.1 Core Variables (bullet list and first table); Core 2.4 Belief as Structural Prior; Core 2.5 Core Integration and Persistence Structure |
| **Before** | [Lesson 27 — Same Content, Different Persistence](Lesson_27_Same_Content_Different_Persistence.md) |
| **After** | [Lesson 29 — What A Trace Cannot Show](Lesson_29_What_A_Trace_Cannot_Show.md) |
| **Student material** | [Printout](Printouts/Lesson_28_Printout.md) · [Homework](Homework/Lesson_28_Homework.md) |
| **Materials** | Printout (Lio narration; Rory's trace of Lio; Anya's trace of Femi with its narration; the audit table); the Core 2.1 first table printed on the printout; red pens |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Lesson 23 audited a trace for recording faults (invented memories, vague Sim(t) entries). This lesson audits for **notation** faults: a symbol used with a meaning the Core does not give it. An **audit** (Lesson 23) checks a record entry by entry against stated rules and writes a specific fix for each fault. Today the rules are the Core's own definitions:

| Symbol | What the Core says it is | Fault it rules out |
|---|---|---|
| `Sim(t)` | "the internally generated expectation of what may happen next" (Core 2.1) | a mood or feeling in the Sim(t) column ("excited", "nervous") |
| `F(t)` | made by `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`; "Affective state is deliberately absent from this relation." (Core 2.5) | F(t) written as a sum that includes a feeling |
| `Input(t)` | "the information available from the environment during the current cycle" (Core 2.1) | the previous window's F(t) copied into Input(t) |
| belief prior | "Cross-cycle constraint, not a momentary variable" (Core 2.1 table); it "does not function as an independent stage within each cycle" (Core 2.4) | a "Belief" column with a new entry every window |

The third fault needs care. F(t) *does* shape the next window: Core 2.2 says the resulting state "is then propagated forward as a prior that conditions subsequent simulation and updating". But a prior is not sensory evidence. Putting F(2) into the Input(3) cell says the world showed the character his own previous state. The prior's influence shows up in how Sim(3) and F(3) are formed, not as a new input.

The fourth fault is the one most worth slowing down for. A "Belief" column is tempting because every other declared element has a column. But a column invites a new entry every window, and a belief prior that changes every 200 ms is no longer a steady constraint built across many cycles. The repair is to delete the column and write one line above the table.

**The misunderstanding this lesson prevents.** "The belief prior is a sixth variable with a new value every window" (and its cousin, "a feeling is a kind of expectation"). A second aim: students who have just learned to hunt for faults over-correct and "fix" entries that are fine, such as a Sim(t) that changes between windows or a "not given" cell. The non-example trains them to leave correct entries alone.

## Opening Problem (6 minutes)

Board:

> Lio crews a dinghy in the Harbourtown sailing-club race. Here is one cell from a trace of him: **F(1) = what he saw + remembered + expected + steadiness**
> Which word should not be there? Which Core sentence says so?

Students answer on mini-whiteboards.

Likely answers:
- "Steadiness. Core 2.5 says affective state is absent from integration." Correct. Ask where the steadiness belongs instead (E(t), last column, here "low").
- "Expected, because F(t) is what happened, not what he expected." This is the old Sim/F confusion (Lesson 3). Respond: F(t) is integrated from Input(t), Minfo(t) and Sim(t), so the expectation is one of the three things in it.
- "Nothing; it's a good summary." Read Core 2.5's sentence aloud and ask them to find the four things in the cell and the three in the relation.

## Mini-Lesson (10 minutes)

Script: "An audit is slow on purpose. Take one column at a time. For each cell ask: is this the kind of thing the Core says belongs here? If not, name the fault, give the Core definition it breaks, and write a repair using only the narration. If a cell looks odd but fits the definition, leave it alone and say why."

Hand out the Lio narration and Rory's trace of it (both on the printout).

> Lio has long held that a dark patch on the water always means a gust is coming.
> **Window 1.** A dark patch of ripples spreads across the water about 40 m upwind. Lio remembers that at the start, an hour ago, a patch like this hit the boat as a hard gust. He expects a gust to heel the boat over. He feels steady. He leans out over the side.
> **Window 2.** The patch is closer, but it is hard to tell whether it is ripples from the wind or the shadow of a cloud. He still expects a gust to heel the boat over. His excitement rises. He hooks his feet under the toe strap.
> **Window 3.** The ripples reach the bow and the sail fills hard. He now expects the boat to tip until the rail touches the water. His excitement is at its peak. He leans fully out.
> **Window 4.** The rail is about 10 cm above the water. He expects the rail to touch the water in the next moment. His excitement stays at its peak. He eases the sail rope.

Rory used 200 ms windows (classroom convention, not a manuscript value) and the low / medium / high E(t) scale (classroom convention, not a manuscript value).

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) | Belief |
|---|---|---|---|---|---|---|
| 1 | dark patch of ripples about 40 m upwind | at the start a patch like this hit the boat as a hard gust | a gust will heel the boat over | what he saw + remembered + expected + steadiness | low | wind is unpredictable |
| 2 | patch closer; ripples or a cloud shadow, hard to tell | not given | excited | patch closer, unclear, read as a gust to heel us over: feet under the strap | medium | a gust will heel the boat over |
| 3 | patch closer, unclear, read as a gust to heel us over: feet under the strap | not given | the boat will tip until the rail touches the water | sail filling hard at the bow, tipping to the rail: lean fully out | high | Lio is a strong sailor |
| 4 | rail about 10 cm above the water | not given | the rail will touch the water in the next moment | rail 10 cm up, touching the water next: ease the sail rope | high | racing is easy in a breeze |

### Worked example

Fault 1, done aloud and written into the audit table:

1. **Where:** Sim(2).
2. **What is wrong:** "excited" is a feeling. It says nothing about what may happen next, so a second reader could not decide whether it came true.
3. **Definition broken:** Core 2.1 defines Sim(t) as "the internally generated expectation of what may happen next".
4. **Repair from the narration:** Window 2 says "He still expects a gust to heel the boat over." → Sim(2) = "a gust will heel the boat over".
5. **Where the feeling goes:** "His excitement rises" is the evidence for E(2) = medium, which Rory already has. Nothing else changes.

| Fault | Where | Definition broken (section) | Repair |
|---|---|---|---|
| a feeling written as a simulation | Sim(2) | Sim(t) is an expectation of what may happen next (Core 2.1) | a gust will heel the boat over |

### Non-example

Anya wants to add two more faults: "Sim(3) should be 'a gust will heel the boat over' like windows 1–2, because a Sim(t) can't just change", and "Minfo(2), Minfo(3), Minfo(4) are blank, so they're faults."

Both are wrong:
- A Sim(t) may change between windows. The narration says, in window 3, "He now expects the boat to tip until the rail touches the water." Rory recorded exactly that. Changing content is something a trace is supposed to show (Lesson 26 ends runs at such changes).
- "Not given" is not a blank. It is the correct entry when the narration supplies no memory (Lesson 7). Rory followed the rule.

An auditor who "fixes" correct cells damages the record. Each fault claimed must name a definition the cell breaks.

## Workshop (18 minutes)

### Guided practice

Faults 2 and 3 in Rory's trace, with this frame on the printout: "In ___ (cell), Rory wrote ___. The Core defines ___ as ___ (section). The repair from the narration is ___."

Teacher answers:

| Fault | Where | Definition broken (section) | Repair |
|---|---|---|---|
| E(t) written into the integrated state | F(1) | `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`; "Affective state is deliberately absent from this relation." (Core 2.5) | dark patch 40 m upwind, one like it hit hard at the start, gust coming to heel us over: lean out |
| the previous F(t) placed as sensory input | Input(3) | Input(t) is "the information available from the environment during the current cycle" (Core 2.1); F(2) is a prior carried forward (Core 2.2), not something in the environment | ripples reach the bow; the sail fills hard |

The repaired F(1) must still pass the F test (Lesson 7): it holds the input (the patch 40 m upwind), the memory (the gust at the start) and the expectation (a gust to heel the boat over). A repair that only deletes "+ steadiness" and leaves "what he saw + remembered + expected" is better but still not an integrated state: it names the kinds of thing without their content.

For fault 3, ask: "Is the influence of F(2) lost if we take it out of Input(3)?" No: it is the prior that shapes how Sim(3) and F(3) are formed. Students should see that the fix removes a *placement* error, not the carry-forward itself.

### Independent application

Two parts.

**Part A.** Fault 4 in Rory's trace. Expected: the "Belief" column, with a different entry in each window, treats the belief prior as a momentary variable. Core 2.1's table calls it "Cross-cycle constraint, not a momentary variable", and Core 2.4 says it "does not function as an independent stage within each cycle". Repair: delete the column; above the table write `Belief prior: a dark patch on the water always means a gust is coming` (the narration's long-held view). Note that Rory's entries are of mixed kinds anyway: "a gust will heel the boat over" is a Sim(t), "Lio is a strong sailor" is a judgement the narration never makes. Window 2 is where the belief prior does its work: the patch could be wind or a cloud shadow, and Lio reads it as a gust (Core 2.4, "under ambiguity").

**Part B.** Anya's trace of Femi, who referees the Harbourtown junior basketball final (narration and trace on the printout, windows 5–6). Three faults; find all three, leave the rest.

> **Window 5.** The shot clock shows 4.0 seconds; the attacking team passes the ball back to half-court. Femi remembers that this team has let the clock run down to zero twice already this game. She expects the clock to reach zero before anyone shoots. Her unease jumps to a moderate level. She lifts the whistle toward her mouth.
> **Window 6.** The clock shows 3.8 seconds; the ball is passed sideways. She still remembers that the team has run the clock down twice. She still expects the clock to reach zero before anyone shoots. Her unease stays at the same moderate level. She holds the whistle at her lips.

| Window | Input(t) | E(t) | Minfo(t) | Sim(t) | F(t) |
|---|---|---|---|---|---|
| 5 | shot clock at 4.0 s; ball passed back to half-court | medium | the team has run the clock down to zero twice this game | the clock will reach zero before anyone shoots | 4.0 s + ran it down twice + zero coming + unease: whistle up |
| 6 | clock at 3.8 s; ball passed sideways | medium | the clock will reach zero before anyone shoots | the clock will reach zero before anyone shoots | 3.8 s, sideways pass, ran it down twice, zero before a shot: whistle at her lips |

Expected answers:

| Fault | Where | Definition broken (section) | Repair |
|---|---|---|---|
| E(t) placed among the integration inputs | the E(t) column, second from left | E(t) is "Persistence control only — not an integration input" (Core 2.1 table); our layout puts it last, labelled persistence only | move E(t) to the last column, headed E(t) (persistence only) |
| an expectation written as memory | Minfo(6) | Minfo(t) is "previously stored context that becomes relevant again in the present cycle" (Core 2.1); "zero before anyone shoots" is what she expects next | the team has run the clock down to zero twice this game (narration window 6) |
| unease written into F(t) | F(5) | Core 2.5 relation; affective state absent | 4.0 s, ball back to half-court, ran it down twice, zero before a shot: whistle up |

Not a fault: Sim(5) and Sim(6) are identical; that is a persistence run, not a copying error, because the narration says "She still expects the clock to reach zero before anyone shoots." F(6) is also correct: it carries the input (3.8 s, sideways pass), the memory (run down twice) and the expectation (zero before a shot), so it passes the F test.

## Discussion (7 minutes)

1. "Rory's Belief column had four different entries. Suppose instead he had written the *same* sentence in all four rows. Is that still a fault?"
   *Expected reasoning:* Yes, though smaller: the column format still suggests a value that belongs to each window, and Core 2.4 says the belief prior is not a stage within each cycle. One line above the table says the same thing without that suggestion.
   *Common wrong answer:* "No, because it doesn't change."
   *Response:* The trouble is the column itself, which invites change and presents the prior as a momentary variable; the Core 2.1 table calls it a "Cross-cycle constraint, not a momentary variable".
2. "Why is putting F(2) into Input(3) a problem, if F(2) really does affect window 3?"
   *Expected reasoning:* Because it affects window 3 as a prior, not as evidence from the surroundings; Input(t) records only what the environment supplies (Core 2.1). If the prior sits in Input(t), the trace can no longer show what Lio actually saw (the ripples reaching the bow, the sail filling).
   *Common wrong answer:* "It doesn't matter: the columns are just labels."
   *Response:* The labels are the definitions being audited. Cover the Input(3) cell and ask what Lio saw in window 3; with F(2) in the cell, the trace cannot answer.
3. "Which of today's four faults would change a conclusion about persistence, and which would not?"
   *Expected reasoning:* Fault 1 (a mood in Sim(2)) breaks the run: "excited" is not the same content as "a gust will heel the boat over", so a reader would wrongly end the run at window 1. The others distort the record but do not change the Sim(t) column. This links auditing to the run-finding of Lesson 26.
   *Common wrong answer:* "All of them change the run, because every fault makes the trace wrong."
   *Response:* Ask where runs are read from (the Sim(t) column only, Lesson 26). Then check each fault: only fault 1 sits in Sim(t).

## Exit and Close (4 minutes)

**Exit ticket**
1. A trace of Hana rowing into the Harbourtown slipway has Sim(3) = "nervous". Name the fault and the section.
2. A trace has F(2) = "kettle rattling, boil coming: reach for the handle", and Input(3) = "kettle rattling, boil coming: reach for the handle". What is wrong with Input(3)?
3. True or false, with a reason: "A trace in which Sim(t) changes between window 2 and window 3 has a notation fault."

**Answers**
1. A feeling in the Sim(t) column; Core 2.1 defines Sim(t) as an expectation of what may happen next.
2. It copies the previous F(t) into Input(t); Input(t) is what the environment supplies now (Core 2.1); F(2) is carried forward as a prior (Core 2.2), not as input.
3. False: Sim(t) may change between windows; a change is recorded when the narration gives one.

Close: "The trace is now clean. Next lesson asks the hardest question about a clean trace: what are we allowed to conclude from it?" The quiz follows this lesson in its own short period.

## Support and extension

- **Support.** Give each student four column cards, each with the Core definition printed on it (Sim(t), F(t), Input(t), belief prior). They hold a card against the matching column and test each cell against it before writing anything. For Part B, tell students there are exactly three faults and one tempting non-fault.
- **Extension.** Core 2.1's bullet list says Sim(t) is produced "from current input, memory, and prior state". Ask: Rory's fault 3 put F(2) into Input(3). Write a short note explaining where, in a five-column trace, the influence of F(2) on window 3 can be *seen* without breaking the notation (answer: in Sim(3) or F(3) content that follows from F(2), e.g. the expectation narrowing from "a gust will heel the boat over" to "the boat will tip until the rail touches the water" once he is already braced under the strap).

## Homework notes

The homework gives a fictional classmate's three-window trace of Bo, a potter watching the test cone through the spyhole of the Harbourtown pottery kiln, with three faults and one tempting non-fault.

1. *(3 points)* One point per fault, each with its definition and repair: (a) Sim(2) = "worried" → "the cone tip will touch the shelf before I count to sixty" (Core 2.1 Sim); (b) F(3) = "halfway bend + last month's firing + shelf before sixty + worry" → remove "worry" and write one combined state, e.g. "cone bent halfway, went too far past halfway last month, tip on the shelf before sixty: pull the damper half out" (Core 2.5); (c) a "Belief" column with entries "kilns run hot", "glazes always run", "I'm a careful potter" → delete; write "Belief prior: not given" above (the narration gives none) (Core 2.1 table or Core 2.4). Half credit is not given; a fault named without a repair earns nothing for that fault.
2. *(1 point)* The non-fault: Minfo(2) = "not given" is correct because the narration gives no memory in window 2.
3. *(1 point)* One sentence on which fault would mislead a reader looking for persistence runs: fault (a), because "worried" would break the run of "the cone tip will touch the shelf before I count to sixty" between windows 1 and 3.
