# Lesson 11 Homework — Mei's Robotics Team
**Grade 10** · Affective Weight and Persistence · **Quarter 2** · **25 minutes** · **5 points**

Name: ______  Date: ______

Mei is an invented member of a school robotics team. Her state S_t is the warmth she expects from the team at each build session (0–10 warmth scale, classroom convention C1, not a manuscript value). Use f(S) = S (classroom convention C3), so F̂_t = S_t.

Record: S_1 = 1.
- Session 1: F = 9, coded H (the team cheers loudly when her arm design lifts the cube).
- Session 2: F = 5, coded L (a teammate says quietly, 'it works, I suppose').
- Session 3: F = 3, coded L (the captain remarks calmly that the code needs redoing).

## Task 1 — Fixed-α rule (2 points)

Run the record with α = 0.5 on every session (classroom convention C4). Show ε_t, ΔS_t and S_{t+1} for each session.

| t | S_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|
| 1 | 1 | 9 | | | |
| 2 | | 5 | | | |
| 3 | | 3 | | | |

## Task 2 — Intensity-weighted rule (1 point)

Run the same record with α_H = 0.75 and α_L = 0.25 (classroom convention C7, not a manuscript value). Carry this rule's own state.

| t | S_t | F_t | code | ε_t | α | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 9 | H | | | | |
| 2 | | 5 | L | | | | |
| 3 | | 3 | L | | | | |

## Task 3 — Compare (1 point)

What is the difference between the two final states? Explain in one sentence why the intensity-weighted rule ends where it does.

## Task 4 — Name the tension (1 point)

In two sentences, state the tension between SST 3.2 and SST Appendix B.1/B.2 that makes two rules possible. Name both sections.
