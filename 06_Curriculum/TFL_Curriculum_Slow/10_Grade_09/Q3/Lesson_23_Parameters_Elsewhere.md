# Lesson 23 — Parameters Elsewhere
**Grade 9** · The Formal System · **Quarter 3** · **50 minutes**

| | |
|---|---|
| **Question** | How do other models get numbers for their parameters? |
| **By the end** | Students estimate a cooling constant from temperature records under a stated classroom model, use a further reading to check it, and say precisely what made estimation possible there that the Core does not supply for TFL. |
| **Source** | Core 2.5 Core Integration and Persistence Structure; Core 4.6 Scope of Empirical Specification; Core 5.3 Generalizability and Individual Differences. Outside model: Newton's law of cooling (published physics) |
| **Before** | [Lesson 22 — Denial, Exclusion, Silence](Lesson_22_Denial_Exclusion_Silence.md) |
| **After** | [Lesson 24 — Two Records Fix the Weights](Lesson_24_Two_Records_Fix_The_Weights.md) |
| **Student material** | [Printout](Printouts/Lesson_23_Printout.md) · [Homework](Homework/Lesson_23_Homework.md) |
| **Materials** | Printout (café mug records, C7 card, difference tables for mugs 1 and 2 and the soup tin, comparison table, exit ticket); calculators |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

TFL's Core names parameters and gives no values (Lessons 17, 21). That is not unusual: many published models state a *form* and leave a constant to be found for each case. This lesson steps outside TFL to watch that happen, then comes back with a sharper question.

**The outside model.** Newton's law of cooling, a published physics result: the rate at which a hot object cools is proportional to the difference between its temperature and the temperature of its surroundings. The constant of proportionality is not given by the law; it depends on the object and the setting and is found from measurements.

For calculation we use a stepwise version, labelled like our TFL conventions:

| Code | Rule (classroom convention, not part of TFL and not a manuscript value) |
|---|---|
| C7 | Each minute, the difference between the object's temperature and room temperature shrinks by the same fraction k: D(next) = (1 − k)·D(now) |

New term:
- **estimate** — A parameter value worked out from records under a stated model.

The words *under a stated model* matter: k = 0.1 is the right estimate only if C7 is the right model for that mug.

**Why the comparison is useful.** It is tempting to say the difference between cooling and TFL is that ‘physics gives the numbers’. It does not: Newton's law gives no k either. The real differences are two:
1. **A stated form.** The cooling law says *how* temperature changes (proportional to the difference). The Core says its relation "is offered only as a notational summary" (Core 2.5); the weighted sum is our classroom model, not the Core's.
2. **A measured quantity.** Temperature is read off a thermometer in °C. TFL's variables in our cases are coded on a 0–10 classroom scale, and the Core "does not fix a single observational scheme" (Core 4.6).

What the two share: a parameter named without a value, and a value that may differ from case to case (for TFL, Core 5.3: "Between-person variation may be understood as differences in how readily simulations persist, how quickly they fade, and how strongly contradiction redirects them").

**The misunderstanding this lesson prevents:** ‘Real science models come with their numbers; TFL is deficient because it doesn't.’ The honest contrast is about form and measurement, not about whether constants are supplied.

## Opening Problem (7 minutes)

Board: *The invented Harbour Town café serves tea in two different mugs. The cooling law says hot drinks cool at a rate proportional to the difference from room temperature. Does the law tell the café how many degrees mug 1 will lose in its first minute? What else would the café need?* (2 minutes pairs, 5 minutes sharing.)

Likely answers and what to do with each:
- **‘Yes — it's a law.’** Ask: what number would you plug in? There is none in the law. Hold on to ‘proportional to — times what?’
- **‘It needs the room temperature.’** Good, and needed. Not enough: two mugs in the same room cool differently.
- **‘You'd have to measure it once.’** Exactly the move: measure, then estimate the constant for *that* mug.

## Mini-Lesson (11 minutes)

*Script.* ‘The law gives the form: cooling is proportional to the difference from the room. Our classroom version, C7, says each minute the difference shrinks by the same fraction k. k is a parameter. The law doesn't give it. We estimate it from records — and the estimate only means something under the model we used.’ Write the definition of **estimate**.

‘Work in differences, not temperatures. The model is about D = temperature − room.’

### Worked example

Mug 1 (invented record). Room 20 °C. Readings at minutes 0, 1, 2, 3: 80, 74, 68.6, 63.74 °C.

| Minute | Temperature (°C) | D = temperature − 20 |
|---|---|---|
| 0 | 80 | 60 |
| 1 | 74 | 54 |
| 2 | 68.6 | 48.6 |
| 3 | 63.74 | 43.74 |

1. Estimate from minutes 0→1: D fell by 60 − 54 = 6, a fraction 6/60 = **k = 0.1**.
2. Check with the next readings: 54 × 0.9 = 48.6 ✓; 48.6 × 0.9 = 43.74 ✓.
3. Stated answer: under C7, mug 1's constant is k = 0.1; the later readings fit it exactly, which supports the estimate *and* the model for these four minutes.

### Non-example

Working from raw temperatures: (80 − 74)/80 = 0.075. It is a tidy number from the same readings, which is why it tempts. It is wrong because C7 is about the difference from room temperature, not the temperature itself; with k = 0.075 the next prediction would be 74 − 0.075·74 ≈ 68.45 °C, which misses the recorded 68.6. The estimate depends on the model being used correctly.

## Workshop (20 minutes)

### Guided practice

Mug 2 (invented record). Room 20 °C. Minute 0: 90 °C; minute 1: 80 °C. Complete the difference table together (printout, section 4).

1. D: 70 → 60. k = 10/70 = 1/7 ≈ **0.143** (three decimal places).
2. Prediction for minute 2 under C7: D = 60 × 6/7 ≈ 51.43, temperature ≈ **71.4 °C**.
3. Compare mugs: k = 0.1 for mug 1, ≈ 0.143 for mug 2. Same law, same room, different constants — the constant belongs to the mug and setting.

Support on the printout: ‘D(now) = ___ − room = ___. D fell by ___, which is ___ out of ___, so k = ___.’

### Independent application

Invented soup tin on the café counter. Room 21 °C. Minute 0: 81 °C; minute 1: 66 °C; minute 2 (recorded): 55.0 °C.

(a) Estimate k. (b) Predict minute 2 under C7. (c) Compare the prediction with the recorded 55.0 °C and say what the comparison tests.

Expected: (a) D: 60 → 45; k = 15/60 = **0.25**. (b) D = 45 × 0.75 = 33.75; temperature = **54.75 °C**. (c) The record is 0.25 °C higher. The check tests the estimate and C7 together; a small gap could come from the reading, from rounding, or from C7 being only approximately right for this tin — one check cannot say which.

Then the comparison table (printout, section 5), filled in pairs in the last 5 minutes:

| | Cooling (C7) | TFL (Core) |
|---|---|---|
| Does the source give the parameter's value? | No | No (Core 2.5 names weights, threshold, fading, revision, belief constraint; no values) |
| Is the form stated? | Yes: proportional to the difference | No numerical form: the compact form "is offered only as a notational summary" (Core 2.5); the weighted sum is a classroom model |
| Is the quantity measured directly? | Yes: thermometer, °C | No fixed scheme (Core 4.6); our values are coded on a classroom 0–10 scale |
| Can the value differ case to case? | Yes: per object | Core 5.3 allows between-person differences in persistence, fading, revision |

## Discussion (8 minutes)

1. *‘The cooling law gives no k and the Core gives no weights. So TFL is in exactly the same position.’*
   *Expected reasoning:* Partly. Both name a parameter and leave its value to be estimated. But cooling has a stated form and a directly measured quantity; TFL's Core has neither a numerical form nor a fixed scheme, so any TFL estimate is ‘under our classroom model and our coding’ — two layers of convention, not one. Common wrong answer: ‘TFL is just as good / just as bad’. Respond: list what each case supplies, line by line from the table.
2. *‘Mug 2 has a different k from mug 1. Does that show the cooling law is wrong?’*
   *Expected reasoning:* No: the law makes k a property of each object and setting. Transfer: if two invented TFL records gave different classroom weights, that would not contradict the Core either — the Core gives no weight values, and Core 5.3 allows variation. It might, however, show our classroom model or coding is a poor fit. Common wrong answer: ‘yes, a law should give one answer’. Respond: the law's claim is about the form, not the constant.
3. *‘Why bother with the third reading if two readings already give k?’*
   *Expected reasoning:* Two readings always give *some* k; the third tests whether the model with that k fits. Without a check, an estimate cannot fail. This is the move Lesson 24 makes with TFL records. Common wrong answer: ‘to get a more accurate k’. Respond: compute k from readings 2–3 and compare with readings 1–2 — the point is whether the two agree, which is a test, not extra precision.

## Exit and Close (4 minutes)

**Exit ticket**
1. Room 20 °C; a jug of cocoa reads 60 °C, then 56 °C one minute later. Estimate k under C7 and predict the next minute.
2. Name one thing the cooling case had that the Core does not supply for TFL.

**Answers**
1. D: 40 → 36, k = 4/40 = **0.1**; next D = 36 × 0.9 = 32.4, temperature **52.4 °C**.
2. Either: a stated form of change (proportional to the difference); or a directly measured quantity (temperature in °C). Not accepted: ‘the value of k’ — the law does not give it either.

Close: ‘Next lesson we do to the classroom weights what we did to k: estimate from records, then check — and meet a record no weights can fit.’

## Support and extension

- **Support.** Students who mix up temperatures and differences fill the D column first, in a different colour, before any division; the k calculation uses only that column.
- **Extension.** Using C7, after how many whole minutes will mug 1 first be below 40 °C? (D must fall below 20: 60·0.9ⁿ < 20 → n = 11, since 60·0.9¹⁰ ≈ 20.9 and 60·0.9¹¹ ≈ 18.8.) Then: what would the equivalent question about a TFL simulation need that the Core does not give? (A form for fading — our C5 is a convention — and values for E(1), d and θ.)

## Homework notes

Invented kettle at the Harbour Town ticket office (5 points).
- **Task 1 (2 points)** — room 16 °C, 86 → 72 °C: D 70 → 56, k = 14/70 = 0.2 (1 point for D values, 1 point for k).
- **Task 2 (1 point)** — prediction for minute 2: D = 56 × 0.8 = 44.8, temperature 60.8 °C; the recorded 61 °C is 0.2 °C higher — the check tests estimate and model together (accept any reasonable source of the small gap, e.g. reading precision). Error carried forward from a wrong k.
- **Task 3 (2 points)** — two things the cooling case had that the Core does not supply: a stated form of change; a directly measured quantity in units (1 point each). No point for ‘the constant's value’.
