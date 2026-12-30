# Band D - Day 4: The Update Rule's Assumptions

**Grades:** 9-12
**Duration:** 50 minutes
**Materials:** Assumption audit sheet

---

## Objective

Students will list the assumptions built into the update rule and identify conditions under which it would fail.

## Success Looks Like

Each student lists at least five assumptions and one failure condition.

---

## 1. Hook - What Did We Just Assume? (5 min)

Show yesterday's spreadsheet. **Ask:** "Name everything we decided that the source didn't."

---

## 2. Name - The Audit (15 min)

Common list:

1. S is a single number (scalar), though the source does not rule out a vector.
2. f is the identity function.
3. α is fixed.
4. Every F_t is sampled.
5. Trials are independent.
6. Scales stay constant.

**Say:**
> "A vector state needs a defined mapping or another justified update rule. The scalar version is a simplification."

---

## 3. Work - Break It (15 min)

Groups choose one assumption and design invented data where violating it makes the model mislead (e.g. half the feedback unsampled).


### Instructor activity resources

Use these resources within the existing activity block. Complete the required task stated above; use optional variants only if time permits. Keep teacher solutions separate from learner copies. Do not add these notes as another mandatory lesson stage.

### Assumption-breaking case and response guide

**Case:** delivered feedback is 2,2,5,2; the narrator says the character sees only the third item. A spreadsheet that updates on all four delivered values is not modelling the character's sampled information.

**Minimal repair:** add a sampled indicator m_t. A teaching extension is S_next=S+alpha*m_t*(F-predicted). State that m=0 means no update from that unobserved item, not a negative response. This is an explicit extension, not an equation attributed to Appendix B.

**Rival issue:** if sampling is inferred from whether an update occurred, the explanation is circular. Require an independent record of which items were seen.

**Exit:** distinguish an assumption violation from a failed arithmetic calculation. Both can produce a bad forecast, but they require different repairs.

---

## 4. Compare - Which Assumptions Matter Most? (10 min)

Rank assumptions by how much breaking them changes results.

---

## 5. Carry - Exit Ticket (5 min)

One assumption, one failure condition.

---

## Instructor Notes

- This is a critique lesson. Reward precise critique.

## Variations

**Extension:** Rewrite the update so only sampled feedback counts. Define the sampling indicator.
