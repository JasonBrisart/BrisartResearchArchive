# Band D - Day 5: Affective Weighting

**Grades:** 9-12
**Duration:** 50 minutes
**Materials:** Case packet, model reference card

---

## Objective

Students will propose where affective weight could enter the model and explain why the source's equations do not specify it.

## Success Looks Like

Each student writes one candidate weighted update and names what would have to be measured.

---

## 1. Hook - Two Comments, One Equation (5 min)

Same ε from a teammate and from a coach. **Ask:** "Should they move S equally?"

---

## 2. Name - Candidate Placements (15 min)

**Say:**
> "Appendix B gives α two descriptions: 'learning rate' and 'affective sensitivity or emotional weighting factor.' So the manuscript puts weight in α. But section 3.2 says *intense or unexpected* feedback carries more weight. A single fixed α can't make one piece of feedback count more than another with the same ε. To express that, α has to change from trial to trial, or we add a weight. Either way, that part is ours."

Candidates (all declared assumptions):

```
S_(t+1) = S_t + α_t · ε_t           α itself varies by trial
S_(t+1) = S_t + α · w_t · ε_t       weight scales the update
ε_t     = w_t · (F_t − F̂_t)         weight scales the error
```

**Ask:** "What is w? Intensity? Credibility? Relevance? A combination?"

---

## 3. Work - Defend a Placement (15 min)

Groups pick one placement, define w (range, how measured), and run it on invented data.


### Instructor activity resources

Use these resources within the existing activity block. Complete the required task stated above; use optional variants only if time permits. Keep teacher solutions separate from learner copies. Do not add these notes as another mandatory lesson stage.

### Equal-error intensity exercise

**Invented setup:** two trials have predicted=4 and observed=2, so both errors are -2. The narrator explicitly states low versus high intensity. With fixed alpha=.25, both updates are -.5.

**Teaching extension:** let alpha_low=.1 and alpha_high=.5. Updates become -.2 and -1.0. This illustrates what a trial-varying rule could express; it is not evidence that the rule describes people.

**Identifiability:** alpha=.25 and weight=2 has the same effective rate as alpha=.5 and weight=1. If only their product enters the update, these pairs make identical predictions.

**Exit:** name the extra measurement needed to separate sensitivity from weighting. Accept an independently measured or experimentally fixed weight with a stated model; reject "look at the size of the update" alone.

---

## 4. Compare - Identifiability (10 min)

**Ask:** "If α and w always multiply, can we tell them apart from data?" (Not without more structure.)

---

## 5. Carry - Exit Ticket (5 min)

Why does adding w create a measurement problem?

---

## Instructor Notes

- Students must label all trial-varying versions as "classroom extensions, not SST's stated model." Unexpectedness is already in |ε|; the extension is needed for *intensity*.

## Variations

**Extension:** Separate w into intensity × credibility. What new problem appears?
