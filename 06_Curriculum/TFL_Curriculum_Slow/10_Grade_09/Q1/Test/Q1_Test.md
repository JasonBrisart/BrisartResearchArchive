# Q1 Test — The Relation and Its Classroom Model

**Grade 9** · The Formal System · **Quarter 1** · **50 minutes** · **46 points**

Name: ______________________  Date: ______________

Answer every item; show working for calculations; a calculator is allowed; all cases are invented and every number in them is a classroom convention, not a manuscript value.

---

**1.** The Sandwick coastguard lookout (invented), on the dunes above the bay. Elspeth, an invented coastguard volunteer, is judging whether a squall is about to hit. Scale: 0 = "the squall is certainly not hitting now", 10 = "the squall is certainly hitting now". A study group sorted two cards wrongly. For each card, give the correct variable (symbol) or "belief prior" with its Core 2.1 role, and explain why the group's choice is wrong. *(4 points)*

| Card | Text | Group's choice |
|---|---|---|
| X | the forecast board read "gales by noon" when Elspeth walked past it this morning | belief prior |
| Y | Elspeth feels certain the first gust is about to hit the lookout | `E(t)` |

______________________________________________________________________

______________________________________________________________________

______________________________________________________________________

---

**2.** Two study notes make opposite mistakes about affect. For each, say what is wrong and give the Core sentence, with its section, that shows it. *(4 points)*

(a) *"Because `E(t)` is not inside `Integration[…]`, affect makes no difference to anything that happens in later cycles."*

(b) *"Because affect governs persistence, a high `E(t)` makes the weight on `Sim(t)` larger in that cycle."*

______________________________________________________________________

______________________________________________________________________

______________________________________________________________________

---

**3.** A classmate argues: *The second Core 2.1 table lists affect among the things the current state integrates. So the course should use `F(t) = Integration[Input(t), Minfo(t), Sim(t), E(t)]`.* *(4 points)*

(a) What does the classmate report accurately? (b) Which passage or passages point the other way? Give their sections. (c) State the relation the course uses and one reason from the Core for preferring it.

______________________________________________________________________

______________________________________________________________________

______________________________________________________________________

---

**4.** The Harbour Town funicular, lower station (invented). Scale: 0 = "the car is certainly not leaving now", 10 = "the car is certainly leaving now". A cycle is coded `Input(t)` = 7, `Minfo(t)` = 3, `Sim(t)` = 4. *(6 points)*

(a) Compute `F(t)` in the classroom model with weights (0.5, 0.3, 0.2), showing each product.

(b) Compute `F(t)` with weights (0.2, 0.2, 0.6), showing each product.

(c) Write one label sentence separating what comes from Core 2.5 from what is a classroom convention.

(d) Why do (a) and (b) give different answers?

______________________________________________________________________

______________________________________________________________________

______________________________________________________________________

---

**5.** A cycle is coded `Input(t)` = 2, `Minfo(t)` = 9, `Sim(t)` = 3. *(5 points)*

(a) With classroom weights (0.5, 0.25, 0.25), give the three contributions and `F(t)`.

(b) A classmate says: *"`Input(t)` is coded only 2, so it can never be the dominant contribution in this cycle."* Test the claim: find a weight set (each weight at least 0, the three adding to 1, as in convention C2) under which `Input(t)` gives the dominant contribution, and show the three contributions. If you think no such set exists, explain why.

(c) In one sentence, say what (a) and (b) together show about judging dominance.

______________________________________________________________________

______________________________________________________________________

---

**6.** Put each statement in one column: **The Core says**, **The classroom model adds**, or **Neither says**. *(6 points)*

| Statement | Column |
|---|---|
| T1. `Sim(t)` is one of the arguments of integration. | |
| T2. Each window lasts exactly one tick of the funicular station's clock (one second). | |
| T3. On the funicular scale in item 4, 10 means "the car is certainly leaving now". | |
| T4. Affective intensity does not change how strongly the integration inputs count. | |
| T5. The weights w1, w2 and w3 are each at least 0. | |
| T6. A higher `F(t)` means the funicular car really is about to leave. | |

---

**7.** At the pilot jetty on Harbour Town's north breakwater, Elin, an invented harbour assistant, watches for the pilot boat (0 = "certainly not arriving now", 10 = "certainly arriving now"). The reference run is: codes (`Input(t)`, `Minfo(t)`, `Sim(t)`) = (3, 7, 5), scale 0–10, weights (0.4, 0.4, 0.2), working 1.2 + 2.8 + 1.0, `F(t)` = 5.0. For each second run, name the source of the difference. Then name the Core 4.6 item it is closest to on the course's reading, or say that it is an error, or that it fits no item, with a reason. *(6 points)*

| Pair | Second run | Source | Core 4.6 item, error, or no item (with reason) |
|---|---|---|---|
| A | codes (5, 7, 5), scale 0–10, weights (0.4, 0.4, 0.2), working 2.0 + 2.8 + 1.0, `F(t)` = 5.8 | | |
| B | codes (3, 7, 5), scale 0–10, weights (0.2, 0.5, 0.3), working 0.6 + 3.5 + 1.5, `F(t)` = 5.6 | | |
| C | codes (30, 70, 50), scale 0–100, weights (0.4, 0.4, 0.2), working 12 + 28 + 10, `F(t)` = 50 | | |

---

**8.** Two invented objections are made to the classroom model. For each, name its target (the Core, the classroom model, or something neither addresses) and say whether it lands or misses, with a reason. *(5 points)*

(a) *"The Core says affect governs persistence. So a model in which the same `Input(t)`, `Minfo(t)` and `Sim(t)` give the same `F(t)` whatever `E(t)` is must contradict the Core."*

(b) *"The course runs every case, at every stop and pier, with one weight set at a time and treats a run's weights as suitable for any case coded the same way. The Core gives no weights at all, so nothing guarantees that one weight set suits different cases."*

______________________________________________________________________

______________________________________________________________________

______________________________________________________________________

---

**9.** An invented record from the Harbour Town fuel dock, where a launch skipper waits for the pump to start (0 = "the pump is certainly not starting now", 10 = "the pump is certainly starting now"): `Input(t)` = 2, `Minfo(t)` = 6, `Sim(t)` = 4, `F(t)` = 4.0. *(6 points)*

(a) Test each weight set against the record, showing the products: (0.5, 0.25, 0.25); (0.25, 0.25, 0.5); (0.5, 0.5, 0).

(b) What do your results show about whether this record can tell us the weights? Use the correct term.

(c) Write one sentence that states what this record shows and what it does not show.

______________________________________________________________________

______________________________________________________________________

______________________________________________________________________
