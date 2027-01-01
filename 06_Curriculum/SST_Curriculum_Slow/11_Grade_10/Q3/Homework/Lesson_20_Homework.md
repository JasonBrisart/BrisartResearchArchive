# Lesson 20 Homework — Adding a Decay Term
**Grade 10** · Affective Weight and Persistence · **Quarter 3** · **25 minutes** · **5 points**

Name: ______________________  Date: ______________

Ines is the cox of the invented Harbour Juniors rowing crew. Warmth scale 0–10 (C1, classroom convention, not a manuscript value). After an update her state is 8. The next two training sessions are cancelled, so nothing is sampled. This case uses the decay term C9 (classroom convention): S_{t+1} = S_t − d·(S_t − B), with baseline B = 4.

| Session | after update | 1 (cancelled) | 2 (cancelled) |
|---|---|---|---|
| Record of state | 8 | 6.8 | 5.96 |

## Task 1 (2 points)

Compute the two-session path for d = 0.3 and for d = 0.6. Show the gap at each step.

## Task 2 (1 point)

Which d matches the record?

## Task 3 (2 points)

(a) Suppose the record had shown 8 and 8 instead. Which d fits, and which rule from SST Appendix B (with C5) gives the same path?
(b) Use your answer to (a) to explain why a model with the decay term can fit every record that B.2 with C5 can fit, and why that makes a good fit weaker evidence.
