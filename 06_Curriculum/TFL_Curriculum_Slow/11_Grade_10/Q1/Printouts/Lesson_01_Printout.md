# Lesson 1 Printout — Two Relations, Not One
**Grade 10** · The Gate and the Commitments · **Quarter 1** · **50 minutes**

Name: ______  Date: ______

## Opening problem (entry check)

1. Write the Core 2.5 integration relation and name each argument.
2. With weights 0.5/0.3/0.2, compute F for Input 2, Minfo 4, Sim 6. Is the weighted sum a manuscript value?
3. State variable closure and say why adding a sixth variable costs testability.
4. A fixed-weight model gives the same F every time for the same inputs. Is that repeatability a manuscript claim?
5. Is the belief prior a momentary variable?

## Key idea

Core 2.5 states two relations:

```text
F(t) = Integration[Input(t), Minfo(t), Sim(t)]
Persistence of Sim(t) into the next cycle depends on E(t)
```

"Affective state is deliberately absent from this relation." (Core 2.5). E(t) appears only in the second line. Sim(t) appears in both.

**Conventions card** (classroom conventions, not manuscript values)

| Convention | Rule |
|---|---|
| Weighted-sum model of integration | `F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t)`, 0–10 scales |
| Affective intensity scale | E(t) on 0–10, always given in the table |
| Persistence threshold | Sim(t) is carried into cycle t+1 if and only if E(t) ≥ 4; otherwise cycle t+1 uses the fresh simulation given in the table |

**Harrow Quay** (invented): Ines, the dispatcher, expects whether the 9:40 ferry will be late. 0–10 "lateness expected" scale.

## Worked example

| Version | Input(1) | Minfo(1) | Sim(1) | E(1) | F(1) | Sim(1) carried into cycle 2? |
|---|---|---|---|---|---|---|
| P | 4 | 6 | 8 | 2 | 2.0 + 1.8 + 1.6 = 5.4 | No (2 < 4) |
| Q | 4 | 6 | 8 | 9 | 2.0 + 1.8 + 1.6 = 5.4 | Yes (9 ≥ 4) |

Changing E changed nothing in F(1). It changed what cycle 2 inherits.

## Practice — sorting grid

Tick every column that applies, then justify one placement per row.

| Item | Argument of the integration relation | Output of the integration relation | Appears in the persistence relation | In neither relation |
|---|---|---|---|---|
| Input(t) | | | | |
| Minfo(t) | | | | |
| Sim(t) | | | | |
| E(t) | | | | |
| F(t) | | | | |
| Belief prior | | | | |

Frame: "___ is placed here because Core ___ says '___'."

## On your own

Harrow Quay, another morning, cycle 1: Input(1) = 7, Minfo(1) = 3, Sim(1) = 5, E(1) = 5.

1. Compute F(1). ______
2. Is Sim(1) carried into cycle 2? Why? ______
3. F(1) equals the worked example's F(1). Does that mean the two mornings had the same inputs, or will lead to the same cycle 2? Explain. ______

## Exit ticket

1. Write the persistence relation exactly.
2. Input 2, Minfo 8, Sim 6. Compute F with E = 7 and with E = 1.
3. With E = 7, is Sim carried into the next cycle?
