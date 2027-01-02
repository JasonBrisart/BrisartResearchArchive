# Seminar 8 — Ranking by What Rests on Them
**Doctoral Year 1** · Specification Audit · **Quarter 2** · **3 hours**

| | |
|---|---|
| **Question** | Which open and underdetermined points carry most of the Core's consequences, and how is a ranking made checkable? |
| **By the end** | Students fix a background rendering and a consequence list; decide each cell of a dependency matrix by changing one point's setting and checking the consequence's status with traces (counting a change to or from vacuous as a mark); count, rank and name the load-bearing and idle points; correct a published matrix cell by cell; and say what a ranking is relative to, including how the way a list item is checked can change a count. |
| **Source** | Core 3.2 Time-Displaced Reentry; Core 4.1 Affective Salience and Persistent Thought; Core 4.2 Belief-Congruent Perception; Core 4.5 Distinguishing Criteria; Core 2.5 Core Integration and Persistence Structure; Exploratory 3.3 Contradiction: Revision Versus Suppression; Exploratory 3.4 Stability, Escalation, and Resolution |
| **Before** | [Seminar 7 — Can These Passages All Be True?](Seminar_07_Can_These_Passages_All_Be_True.md) |
| **After** | [Seminar 9 — The Questions TFL Claims to Answer](../Q3/Seminar_09_The_Questions_TFL_Claims_To_Answer.md) |
| **Student material** | [Printout](Printouts/Seminar_08_Printout.md) · [Homework](Homework/Seminar_08_Homework.md) |
| **Materials** | Printout (the Treharne background rendering and its five alternative settings; the Treharne dependency matrix as drafted; trace tables; Card 6 with its check table; Card 8; the reading register; the challenge cards and the defence moves; exit ticket); clean copies of both editions; calculators |
| **Timing** | Reading Check 15 · Framing 20 · Workshop 60 · Break 10 · Critique 60 · Wrap-Up 15 = 180 minutes |

## The idea

By now the audit holds a list of points the Core leaves free: some open (named without a value, or listed among permitted adaptations), some underdetermined (needed, unacknowledged, and shown by a witness). Seminar 4 showed that each such point *can* make a difference. It did not show how *much* rests on it, and the Q1 discussion left that question to today. An auditor who reports twenty findings in the order the manuscript raises them leaves the reader to guess which matter. This seminar makes the guess a measurement.

The measurement needs two fixed things and one rule (Card 8). A **background rendering** is *the admissible rendering against which dependency is checked; every point not under test keeps its background setting.* The consequence list is stated too (here, a selection from the Consequence List). Then a **dependency mark** is *a mark on point P and consequence C when changing only P's setting changes C's status*, where the status is holds, fails or vacuous, judged as Card 6's check table says. A point's **dependency count** is *the number of dependency marks in a point's row, for a stated consequence list and background rendering.* The **load-bearing point** is *the point or points with the highest dependency count for the stated list and background*, and an **idle point** is *an open or underdetermined point whose dependency count is zero for the stated list and background.* 'Load-bearing' here is a count; it is not College 4's load-bearing tension, and the two must not be run together.

Three features of the rule carry most of the seminar.

**Vacuity counts.** A change from holds to vacuous is a change of status (Card 6). If one setting of a point makes a consequence's condition impossible, then under that setting no test of the consequence can even be run, which is exactly the kind of weight the count is meant to register.

**Only one point moves.** Each cell compares the background with the background-plus-one-change. A cell decided by a trace in which two things changed is not a dependency mark; it is a confound.

**Everything is relative.** A count belongs to a background and a list. Change the background and a count can move; change the list, or the way a list item is checked, and it can move again. So every ranking is stated with its background and list, equal counts share a rank, and any further ordering is labelled as a judgement. An idle point is idle *for this list and background*; it keeps its status (open or underdetermined) and stays in the audit.

The Treharne background printed today uses **graded** engagement of the prior: its pull on retrieval and on newly formed simulations grows with a(t) and never switches off on the task's inputs. That choice matters. With a prior that acted only when a(t) ≥ 0.6, the second clause of the background would not be the only place CL6 could fail: at a clear input that mildly contradicts a simulation, the prior would be idle, a stronger prior would preserve nothing, and CL6 would already fail in the background. A point that breaks CL6's other clause could then not change its status. The exit ticket asks students to work this out, because it is the clearest case of a count depending on the background.

The misunderstanding this seminar exists to prevent: **'every gap is a flaw', and its mirror, 'underdetermined means wrong, and open means fine.'** Today's matrix shows an underdetermined point that carries nothing on the stated list, and the Critique discussion shows an open point on which a Core prediction rests. Status and weight are different questions.

Card 8 is a classroom convention; the manuscripts give no way of ranking their own points.

## Reading Check (15 minutes)

**Assigned reading:** Core 3.2 Time-Displaced Reentry; Core 4.1 Affective Salience and Persistent Thought; Core 4.2 Belief-Congruent Perception; Core 4.5 Distinguishing Criteria; Exploratory 3.3 Contradiction: Revision Versus Suppression; Exploratory 3.4 Stability, Escalation, and Resolution; own notes from Seminars 4–6.

- **Why assigned:** the Core sections hold the consequences the matrix tests; the Exploratory sections state settings for two of its points (what closes a loop; what decides revision rather than suppression), which the Q2 project examines.
- **What to notice:** which list items could be touched by each point; that Exploratory 3.4's resolution conditions include "when it is externally confirmed through matched sensory input or an affectively recognized equivalent event", a closure route the Core never names.
- **Preparation question:** For each point in the Treharne matrix, write the background setting and the alternative in one line each (the Treharne sheet was handed out at the end of Seminar 7).
- **Effort:** about 45 minutes before the seminar.

**Check on the preparation question (4 minutes).** Round the room, one point per student. *Answer:*

| Point | Background setting | Alternative setting |
|---|---|---|
| P-i confirmation | confirmation plays no part | a simulation confirmed at t (m(t) ≤ 0.1) does not persist into t + 1, and is stored like a released one |
| P-ii formation clash | a persisting simulation replaces formation | a new simulation is formed every cycle and averaged with a persisting one |
| P-iii revision or release | if m(t) ≥ 0.5: revised when E(t) ≥ 4, otherwise released | if m(t) ≥ 0.5: always released |
| P-iv store | a released simulation is kept with its intensity tag and re-enters when cue overlap ≥ 0.6 and its tag ≥ 4 | nothing is stored |
| P-v what sets E(t) | the stake value attached to the simulated outcome (content-tied) | E(t) = 10 × a(t) (set by the input's ambiguity) |

The slip to catch is writing P-ii's alternative as 'the new simulation replaces the old one'; the alternative keeps both and averages them.

**Orientation (11 minutes).** Put up Dr Nadira Treharne's draft matrix (printed on the printout; invented). Ask only one question before any checking: *what would you need to know to decide a single cell?* Collect the answer on the board: the background's full rules, the alternative setting, the check-table row for the consequence, and a case. That list is the method.

## Framing (20 minutes)

**Script (about 5 minutes).** *A cell is a small experiment on paper. Take the background, change one point to its alternative, and ask whether the consequence's status changes. To decide a status you need the check table: what to vary, what to look at, which cases are covered. To show the change you need one case where the two settings part company, or an argument that no case can. Then count. The count is only as good as the cells, and the ranking only as good as the count, and all of it is relative to this background and this list. If you remember one thing today: a ranking with no stated background and list is not a ranking.*

Walk through the Treharne background's rules (printed) and confirm that all six consequences on the list hold in it. CL1: content-tied stakes set E(t), so support can vary at fixed ambiguity, and the threshold rule lengthens the run when support rises. CL2: the simulation's weight is 0.2, so a persisting simulation pulls F(t) toward its outcome. CL3 and CL6: a strong contradiction revises when E(t) ≥ 4 and releases otherwise; the graded prior pulls F(t) toward the belief at every input, so a stronger prior preserves interpretation against mild contradiction. CL7: reentry needs both a tag of at least 4 and overlap of at least 0.6. CL8: stakes can be varied with ambiguity fixed, generic arousal has no route into E(t), and contradiction changes continuity, so the rendering can be told apart from each of the three simpler systems Exploratory 3.7 describes.

### Worked example

**Cell P-v × CL1 (a mark by vacuity).** Case: a simulation at 0.8 (anticipating X) is formed at t = 1; Input(t) = 0.6 on cycles 1–4, so a(t) = 0.8, m(t) = 0.2 (neither confirmed nor contradicted), Minfo(t) = 0.5 + 0.8 × 0.2 = 0.66 and F(t) = 0.30 + 0.198 + 0.16 = 0.658, reported 0.66 (X). Two stake schedules: 6 on every cycle, and 2 on every cycle.

| Setting | Stakes | E(t) on cycles 1–4 | Run of the simulation | CL1 in this case |
|---|---|---|---|---|
| Background (content-tied) | 6, 6, 6, 6 | 6 | 4 (active on cycles 1–4) | passes: more support, longer run |
| Background | 2, 2, 2, 2 | 2 | 1 (released after cycle 1) | |
| P-v (E = 10 × a) | 6, 6, 6, 6 | 8 | 4 | the stakes no longer reach E(t) |
| P-v | 2, 2, 2, 2 | 8 | 4 | |

Under P-v, E(t) is fixed by a(t). CL1's condition is "affective support ... increases while ambiguity is held constant"; with ambiguity held constant, support cannot change at all, in this case or any other. So CL1's condition cannot occur: **vacuous**. The background status is *holds*, the P-v status is *vacuous*: a change of status, so the cell is **marked** (Card 6: 'any change of status, including to or from vacuous, is a mark'). Treharne's draft leaves this cell empty; that is one of its errors.

**Cell P-ii × CL2 (no mark).** The CL2 check (Card 6): one cycle, the simulation persisting against a no-lean simulation in its place. Input(t) = 0.5, so a(t) = 1.0 and Minfo(t) = 0.70; the persisting simulation is at 0.8.

| Setting | Sim(t), persisting version | F(t), persisting | F(t), no-lean (0.5) | Drift toward X | CL2 |
|---|---|---|---|---|---|
| Background | 0.8 | 0.25 + 0.21 + 0.16 = 0.62 | 0.25 + 0.21 + 0.10 = 0.56 | +0.06 | holds |
| P-ii | (0.8 + 0.5) ÷ 2 = 0.65 | 0.25 + 0.21 + 0.13 = 0.59 | 0.56 | +0.03 | holds |

Under averaging the drift is halved, but CL2 is checked by its direction, and the direction survives. Both statuses are *holds*: **no mark**. Treharne marks this cell; that is another error. Keep the two drifts (0.06 and 0.03): the independent application comes back to them.

### Non-example

**Treharne's ranking.** Her draft ends: 'Ranking by importance: P-iii first, since contradiction is discussed in Core 1.0, 2.5, 3.1, 3.3, 3.4, 4.1 and 4.2; P-i last, since the Core never discusses confirmation.' This looks like a careful ranking, with sections cited. It ranks the wrong thing. How often the manuscripts *discuss* a topic says nothing about how many consequences *rest on the point left undecided* about it. By that measure P-i would be last, yet P-i changes CL1's status (the independent application shows it), while a much-discussed topic can leave every consequence's status untouched. The count answers 'what rests on this point?'; frequency answers 'how much did the author write about this topic?'. Only the first is the audit's question.

## Workshop (60 minutes)

### Guided practice

**About 25 minutes; pairs, then whole group. Rows P-iii and P-iv.** Support: Card 6's check table, Card 8, and these trace tables (printed with blanks for the F(t) column).

**Row P-iii (what decides revision or release).** Case for CL3 and CL6: a simulation at 0.8 (X) formed at t = 1; Input(t) = 0.7, 0.2, 0.3. Two stake schedules: 6, 6, 6 (support stays high) and 6, 3, 3 (support falls at the contradiction).

| Setting | Stakes | Cycle 1 | Cycle 2 (m(t) = 0.6) | Cycle 3 |
|---|---|---|---|---|
| Background | 6, 6, 6 | a 0.6, Minfo 0.62, F 0.70 (X); persists | a 0.4, Minfo 0.58, F 0.43 (not-X); contradicted, E 6: revised to 0.2 | Sim 0.2, m 0.1, F 0.38 (not-X); persists |
| P-iii | 6, 6, 6 | as background | F 0.43 (not-X); contradicted: released | new simulation 0.5, F 0.44 (not-X) |
| Background | 6, 3, 3 | as above | F 0.43; contradicted, E 3: released | new simulation 0.5, F 0.44 |
| P-iii | 6, 3, 3 | as above | F 0.43; released | new simulation 0.5, F 0.44 |

(Cycle 3's new simulation: F(2) + a(3) × (0.7 − F(2)) ÷ 2 = 0.434 + 0.6 × 0.266 ÷ 2 = 0.514, rounded 0.5.)

*Expected reading of the row.*
- **CL3:** in the background, contradiction ends the original content, and with support high the loop shifts to a revised simulation ("revision rather than simple disappearance"): holds. Under P-iii, with support just as high, the simulation is released: simple disappearance, so the clause "in which case the loop shifts toward simulation revision" fails. **Marked.**
- **CL6:** clause (ii) says stronger contradiction "redirects the loop toward revision or suppression depending on the remaining affective support". In the background the outcome at cycle 2 depends on support (6: revised; 3: released): holds. Under P-iii it is release at both: fails. **Marked.** Treharne's draft omits this mark.
- **CL1:** its cases exclude contradiction (check table), and in non-contradicted cases P-iii changes nothing: unmarked. **CL2:** weights unchanged: unmarked. **CL7:** released simulations are stored with their tags under both settings; reentry still depends on tag and overlap: unmarked. **CL8:** stakes still act at fixed ambiguity and contradiction still changes continuity: unmarked.
- P-iii's count: **2**.

**Row P-iv (the store).** Case for CL7: a simulation at 0.8 (X) formed at t = 1; Input(t) = 0.7, 0.7, 0.7, 0.5, 0.5, 0.6; stakes 6, 6, 2, 2, 2, 2; cue overlap at cycle 6 is 0.7.

| Setting | Cycles 1–3 | Cycles 4–5 | Cycle 6 (overlap 0.7) |
|---|---|---|---|
| Background | active, F 0.70 (X) each cycle; released after cycle 3 (E 2) with tag 6 | new simulations formed, not carried (E 2) | the stored simulation re-enters (tag 6 ≥ 4, overlap ≥ 0.6): Sim 0.8, F 0.66 (X) |
| P-iv | as background | as background | nothing stored: a new simulation (0.6) is formed, F 0.62 (X) |

In the background, reentry depends on both quantities: with the same history but stakes of 2 from the start (tag 2), nothing re-enters at cycle 6; with tag 6 but overlap 0.4 at cycle 6, nothing re-enters. So CL7 holds. Under P-iv no case with a stored simulation can occur: CL7 is **vacuous**. Holds → vacuous: **marked.** The other five columns concern what happens within an episode, which P-iv leaves alone: unmarked. In particular **CL8 is unmarked**: without a store the rendering loses reentry, but stakes at fixed ambiguity and contradiction still tell it apart from the three simpler systems. Treharne's mark on P-iv × CL8 is an error. P-iv's count: **1**.

### Independent application

**About 30 minutes; alone.** Students (1) decide every cell of row P-i with at least one trace; (2) correct Treharne's matrix, naming each error; (3) give the counts and the ranking, with its background and list; (4) answer: *Would P-ii become load-bearing, or at least stop being idle, if CL2 were checked as the size of the drift rather than its direction?* These are the products defended in the Critique round.

*Expected answer for the teacher.*

1. **Row P-i.** Case for CL1: a simulation at 0.8 (X) formed at t = 1; Input(t) = 0.8 on cycles 1–4, so a(t) = 0.4 (a constant, low ambiguity), m(t) = 0 (confirmed every cycle), Minfo(t) = 0.58, F(t) = 0.40 + 0.174 + 0.16 = 0.734, reported 0.73 (X).

| Setting | Stakes 6 on every cycle: run | Stakes 2 on every cycle: run | CL1 in this case |
|---|---|---|---|
| Background (confirmation plays no part) | 4 | 1 | passes |
| P-i (confirmation closes) | 1 (confirmed at cycle 1, closed) | 1 | fails: no rise in support lengthens the run |

CL1: holds → fails: **marked**. CL2: unmarked (weights unchanged). CL3 and CL6: unmarked; confirmation (m(t) ≤ 0.1) and contradiction (m(t) ≥ 0.5) cannot occur together, so P-i leaves every contradiction case as it was. CL7: unmarked; closed simulations are stored like released ones, so reentry still depends on tag and overlap. CL8: unmarked; for simulations that are not confirmed, stakes still act at fixed ambiguity, and contradiction still changes continuity. P-i's count: **1**.

2. **The corrected matrix** (● marked, · unmarked):

| Point | CL1 | CL2 | CL3 | CL6 | CL7 | CL8 | Count |
|---|---|---|---|---|---|---|---|
| P-i confirmation | ● | · | · | · | · | · | 1 |
| P-ii formation clash | · | · | · | · | · | · | 0 |
| P-iii revision or release | · | · | ● | ● | · | · | 2 |
| P-iv store | · | · | · | · | ● | · | 1 |
| P-v what sets E(t) | ● | · | · | · | · | ● | 2 |

The five errors in the draft: it marks P-ii × CL2 (the drift survives averaging), P-i × CL3 (confirmation and contradiction never meet) and P-iv × CL8 (distinctness does not rest on reentry); it omits P-v × CL1 (vacuity is a change of status) and P-iii × CL6 (clause ii's dependence on support disappears). P-v × CL8 is marked because under E(t) = 10 × a(t) the rendering persists iff a(t) ≥ 0.4, a rule in ambiguity alone, so no design tells it from a system that carries only ambiguity forward.

3. **Counts and ranking**, for the Treharne background and the list CL1, CL2, CL3, CL6, CL7, CL8: P-iii and P-v share first place (2); P-i and P-iv share third (1); P-ii is idle (0). Any further ordering of the tied points is a labelled judgement; for example, 'P-v is placed first among equals because it touches CL8, the distinctness aim of Core 4.5 (judgement, not count)'. CL2's column is empty because CL2 rests on weight positivity, a point the background fixes (wS = 0.2) and the matrix does not test.

4. **P-ii and the size of the drift.** Yes. Under a size check, the background drift (0.06) and the P-ii drift (0.03) differ, so P-ii × CL2 is marked, P-ii's count becomes 1 and it is no longer idle. Nothing about the Core changed: only the way one list item is checked. That is why the check table is part of the stated list, and why 'idle' is always 'idle for this list and background'.

## Break (10 minutes)

## Critique (60 minutes)

### Critique round

**About 35 minutes; trios.** Each author presents their P-i row, corrected matrix and ranking (about 8 minutes each). Critics choose from the cards; authors answer with a named defence move. Formative and unscored. Stop any answer that defends a cell by changing the background mid-argument: a cell is decided against the stated background, and changing it is a new matrix.

| Challenge card | Target answer |
|---|---|
| 'Confirmation closure is an Exploratory idea, so it has no place in a Core matrix.' | Hold the position with a reason: the point is underdetermined in the Core (Seminar 4: no passage says whether confirmation ends a simulation), and the closing setting is admissible in a Core rendering (K5 still holds whenever the simulation is not confirmed). That the Exploratory Edition declares it (Exploratory 3.2, 3.4) makes it a natural alternative; it does not make it foreign to the Core's admissible set. |
| 'Vacuity is not a change of status.' | Cite evidence: Card 6 lists vacuous as a status and says any change, 'including to or from vacuous, is a mark'. Then give the reason behind the rule: under P-v no study could vary support at fixed ambiguity, so CL1 cannot even be tested, which is weight a ranking must register. |
| 'P-ii is underdetermined, so it must matter.' | Hold the position with a reason: underdetermined is a status (the text leaves it undecided, and a witness shows it can make a difference somewhere); the count is a separate measurement for a stated list and background. P-ii is idle here and load-bearing for no item on this list; under a size check of CL2 it gains a mark. |

### Discussion prompts

**About 25 minutes, whole group.**

**1. Is an idle point worth recording?**
*Expected reasoning:* Yes. Idle is relative to a list and a background, and another list may make the point load-bearing: P-ii gains a mark as soon as CL2 is checked by size. An audit that deleted idle points would hide findings that other purposes need, and the point's status (underdetermined) is unchanged by its count.
*Common wrong answer:* 'No: delete it, since nothing rests on it.'
*Response:* Ask the student to name a purpose for which the formation clash matters. Then point to the independent application's last question, where a change in how one item is checked gives P-ii a mark.

**2. Does a shared first place need breaking?**
*Expected reasoning:* Not by the count. P-iii and P-v each carry two consequences on this list. Any further ordering needs a stated reason, for example that P-v touches CL8, which bears on Core 4.5's distinctness aim, or that P-iii touches both contradiction items, and it is labelled as a judgement, not a result.
*Common wrong answer:* 'Rank by which is more interesting' or 'rank by which the manuscripts discuss more'.
*Response:* Return to the non-example: frequency of discussion and interest are not counts. Ask for the reason in one sentence and the label 'judgement' beside it.

**3. Can an open point be load-bearing?**
*Expected reasoning:* Yes. Whether the simulation's weight may be zero is open under RR3: Core 2.5 names "relative integration weights" without values, and Core 4.6 lists "parameter values" among permitted adaptations. Yet CL2 rests on it (Seminar 6's F1/F2 witness). Add a row for the weight (0.2 against 0) to a matrix whose list includes CL2, and it is marked; on a list where CL2 is the main item, it would be load-bearing. Open means acknowledged as free, not harmless.
*Common wrong answer:* 'Open points are harmless by definition.'
*Response:* Ask which of today's five points are open, and which are underdetermined (all five are underdetermined in the Core). Then ask where the open weight point would land if it were a sixth row. Status and weight are different questions, in both directions.

## Wrap-Up (15 minutes)

**Exit ticket** (alone, 6 minutes; on fresh details of the Treharne matrix)

1. Treharne's list has no CL4 column. If one were added, would P-iii's row get a mark there? Why or why not?
2. Suppose the background's prior acted only when a(t) ≥ 0.6 instead of in proportion to a(t). What would happen to the CL6 column, and to P-iii's count?
3. What is P-ii's status in the Core, and does its count of zero change that status?

**Answers**

1. No. P-iii changes what contradiction does; CL4 concerns how a stronger prior channels retrieval, which the contradiction rule never touches.
2. CL6 would already fail in the background: at a clear input that mildly contradicts a simulation (for example a simulation at 0.6 with Input(t) = 0.2, so a(t) = 0.4 and m(t) = 0.4), the prior is idle, F(t) is the same for every prior (0.10 + 0.15 + 0.12 = 0.37), and clause (i) fails. P-iii would then change nothing in CL6's status (fails either way), so P-iii × CL6 would be unmarked and P-iii's count would fall to 1, leaving P-v first alone. Counts depend on the background.
3. Underdetermined (Seminar 4's formation clash). Its count of zero makes it idle for this list and background; it does not change its status.

**Closing.** A ranking is checkable when its background, its list and the way each item is checked are all stated, and every cell can be re-run by another reader. Quarter 3 turns outward: with the audit's tools in hand, it positions TFL against the questions it claims to answer and the accounts it names.

**Test.** The Q2 test (120 minutes, 30 points) follows this seminar in its own period. It covers Seminars 5–8; the cards it needs are printed on the paper. The Q2 project is due after this seminar, on the date announced when it was set.

## Support and extension

**Support.**
- For students who decide cells by intuition, require the three-line cell record before any mark: *case (inputs, stakes, the one point changed) · status under the background · status under the alternative*. No record, no mark.
- For students who struggle with vacuity, ask: *under this setting, can the consequence's condition happen at all?* If the answer is no, the status is vacuous, whatever the consequence says.
- For students whose traces drift, fix F(t) to two decimals and compute only the quantities the check-table row names (a run, an outcome at the contradiction cycle, whether reentry occurs).

**Extension.** Add a sixth row to the Treharne matrix: the prior's engagement, with the background's graded setting against a gated alternative (the prior acts only when a(t) ≥ 0.6). Decide all six cells, recount and re-rank. Then say in three sentences why the Treharne background had to be graded for the draft's five rows to carry the counts they do, and what that implies for an auditor who reports a single ranking.

## Homework notes

The homework is the **Fernacre alarm specification**, an invented alarm that is not TFL (a transfer case). A reading r(t) between 0 and 1; an off alarm switches on when r(t) ≥ 0.7; an urgency value u(t) ≥ 0 at each check; an on alarm stays on into the next check 'depending on urgency'; a reset switches it off 'when readings contradict the alarm'; a reset overrides urgency. Points: **U**, staying on by current urgency (u(t) ≥ 3) or by accumulated urgency (the sum of u over the alarm's current run ≥ 6); **R**, a reset after one contradicting reading (r(t) < 0.3) or only after two in a row; **W**, an alarm that has been on before needs r(t) ≥ 0.7 again, or only r(t) ≥ 0.6. Consequences: **A1** 'higher urgency keeps the alarm on longer'; **A2** 'a single contradicting reading shortens the alarm'; **A3** 'an alarm that has been on before switches on again more readily'; **A4** 'an alarm never stays on through a reading below 0.3'. Background: U current, R one reading, W no change.

**Reference matrix** (checked by the designs below): R × A2 and R × A4 marked; W × A3 marked; U unmarked in all four columns (both U settings are monotone in urgency and neither touches contradiction). Counts: R 2, W 1, U 0 (idle).

**Task 1 (5 points; 1 per cell).** The supplied cells are U × A1 (marked), R × A2 (marked), W × A2 (marked), R × A4 (marked), W × A3 (marked). Two supplied marks are wrong.
- U × A1: **not a mark.** Under both settings more urgency keeps the alarm on at least as long, and longer in some case (current: u = 2 turns it off after one check, u = 4 keeps it on; accumulated: u = 3 gives a first-check sum of 3, off; u = 6 gives 6, on). A1 holds in both.
- R × A2: **mark.** One reading: a reading of 0.2 in a run otherwise at 0.5 switches the alarm off at once, so the run is shorter: holds. Two in a row: one reading of 0.2 changes nothing: fails.
- W × A2: **not a mark.** The re-arming threshold acts only on an alarm that is off; A2 concerns a running alarm and holds under both W settings.
- R × A4: **mark.** One reading: a reading below 0.3 resets at once: holds. Two in a row: the alarm stays on through a single reading of 0.2: fails.
- W × A3: **mark.** Readings 0.8, 0.5, 0.5, 0.65 with u = 2: the alarm is on at the first check, off after it, and at the fourth check 0.65 switches it on under the 0.6 setting only; with no earlier alarm, 0.65 switches nothing on. A3 fails under 'no change' and holds under 0.6.
Accept any correct design for a cell; the point is for the verdict with a reason from a case.

**Task 2 (3 points).** The seven cells not supplied are all unmarked: U changes neither resets nor switching on (U × A2, A3, A4); R changes neither urgency nor switching on (R × A1, A3); W acts only on an alarm that is off, so it changes neither how long a running alarm lasts nor whether it stays on through a low reading (W × A1, A4; an alarm reset by a low reading and switched on again at the next check under the 0.6 setting has not stayed on through the reading). Counts R 2, W 1, U 0 (1); ranking R first, W second, U idle (1); the statement that the ranking holds for this background and this list of four (1). Errors in the supplied cells carried into the counts are not penalised twice.

**Task 3 (2 points).** One change that moves a count, shown (1 for the change, 1 for showing it). Reference answers: *list change:* replace A2 by 'two contradicting readings in a row end the alarm'; both R settings then satisfy it, R × A2 loses its mark and R's count falls to 1, tied with W. *Background change:* make the background's contradicting reading r(t) < 0.2 instead of r(t) < 0.3; then a reading of 0.25 resets nothing under either R setting, A4 fails under both, R × A4 loses its mark and R's count falls to 1. An answer that swaps the background to the other setting of a point earns 0 for the change (the comparison is symmetric, so the marks stay), but 1 if the student shows that the marks stay and says why.
