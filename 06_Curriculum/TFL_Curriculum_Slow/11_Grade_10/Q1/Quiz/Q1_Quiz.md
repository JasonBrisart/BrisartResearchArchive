# Quarter 1 Quiz — The Gate
**Grade 10** · The Gate and the Commitments · **Quarter 1** · **15 minutes** · **20 points**

Name: ______  Date: ______

Answer every item; show calculations. Classroom conventions (not manuscript values): `F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t)`; Sim(t) is carried into cycle t+1 if and only if E(t) ≥ 4, otherwise the fresh simulation given is used.

**1.** Fallowmere cider press (invented): Petra, the yard foreman, forms an expectation about whether the apple-cart queue will back up by noon. Cycle 1: Input 8, Minfo 5, Sim 2, E 2. (a) Compute F(1). (b) Petra's E in this cycle is 8 instead, with everything else unchanged. What is F(1) now? (c) Which Core 2.5 relation settles your answer to (b), and what is the one thing in the model that E = 8 does change? *(4 points)*

**2.** An invented club writes its own specification, the *Press Model*, using its own names. For each name, write the TFL variable it corresponds to, then tick every Core 2.5 relation it may appear in. *(3 points)*

| Press Model name | What the club says it is | TFL variable | Goes into integration | Produced by integration | Named in the persistence rule | Not in either Core 2.5 line |
|---|---|---|---|---|---|---|
| R(t) | what the yard radio reports about the queue right now | | | | | |
| H(t) | past autumns Petra recalls this morning | | | | | |
| X(t) | the backlog Petra anticipates at noon | | | | | |
| U(t) | how stirred up Petra is this cycle | | | | | |
| S(t) | Petra's overall reading of the yard this cycle | | | | | |
| "Wet autumns run slow" | a rule held across the whole season | | | | | |

**3.** An invented science-club poster draws the loop with four arrows into the box marked F(t): from Input(t), Minfo(t), Sim(t) and E(t). Its caption reads: *Arrows follow the variable table in Core 2.1, where E(t) is listed as an integration input.* (a) Is the caption accurate about that table? Say what the table gives as E(t)'s role. (b) Which Core 2.1 passage could the poster's makers have had in mind instead? (c) Where does the course draw the arrow from E(t), and what is one reason from the text? *(4 points)*

**4.** Sedgemoor apiary (invented): Halvard, the beekeeper, forms expectations about whether a hive will swarm. Put each card in a bin — D1 (violates denial 1), D2 (violates denial 2) or G (consistent with exclusive gating) — and give the deciding reason. *(3 points)*

| Card | Text |
|---|---|
| a | Halvard's unease makes the almanac's swarm dates count for less, and the hum at the hive entrance count for more, in his current state. |
| b | Halvard's unease turns the same hum and the same hive records into a "swarm brewing" reading in his current state, where calm would have given "swarm unlikely". |
| c | Halvard's unease is high, so the swarm expectation he formed at dawn is still in play at midday, although nothing since dawn has backed it up. |

**5.** Sedgemoor apiary, cycle 2: Input(2) = 4, Minfo(2) = 9. The cycle-1 simulation was 7; should the gate drop it, cycle 2 starts from a fresh simulation of 1. Version H has E(1) = 5; Version L has E(1) = 2. (a) Decide the gate in each version. (b) Compute F(2) in each version. (c) E is not an argument of integration, yet F(2) differs. Explain how: say at which step E(1) did its work and which term of F(2) carries the difference. *(6 points)*
