# Quarter 2 Project — Ines and the Harbour Juniors: Which Rule Fits?
**Grade 10** · Affective Weight and Persistence · **Quarter 2** · **25 points**

Name: ______  Date: ______

**Set:** Lesson 9. **Due:** after Lesson 16. Start the calculations after Lesson 12; the comparison of rules needs Lessons 14 and 15.

## The task in plain words

Ines is the invented cox of the invented Harbour Juniors rowing crew. After each training outing her state S_t (the warmth she expects from the people around the boat) is updated from the feedback she receives. The record below gives, for eight outings, the error ε_t, the recorded change ΔS_t, the intensity code, and who gave the feedback (the coach or a crewmate).

Your job: find out what goes with the weight each outing received (intensity, source, both, or neither), find a rule that describes the whole record, and write a short bounded report. Be warned: the answer is not the same as in any record you met in the lessons, and an average can hide it. Every number is invented; nothing here describes a real person.

## The supplied record

Warmth is on the 0–10 scale with 5 neutral; f(S) = S; intensity is coded L or H from the description of the delivery (all classroom conventions, not manuscript values). The codes were fixed from the descriptions before the changes were looked at.

| Outing | Description of the feedback | intensity | source | ε_t | ΔS_t |
|---|---|---|---|---|---|
| 1 | The coach shouts 'best start of the season!' from the launch | H | coach | 4 | 2.4 |
| 2 | The coach calls out sharply, 'your calls were late all the way down' | H | coach | −2 | −1.2 |
| 3 | The stroke cheers loudly at Ines's steering through the bridge | H | crewmate | 3 | 0.6 |
| 4 | The bow pair groan loudly at a missed turn call | H | crewmate | −5 | −1.0 |
| 5 | Back on land, the coach says quietly, 'those were the best lines you've steered' | L | coach | 6 | 1.2 |
| 6 | The coach remarks calmly that one rhythm call came late | L | coach | −2 | −0.4 |
| 7 | A crewmate murmurs 'nice job' while carrying the boat | L | crewmate | 5 | 1.0 |
| 8 | A crewmate mentions briefly that the warm-up felt rushed | L | crewmate | −3 | −0.6 |

## Steps

1. **Ratios.** Compute the update ratio ΔS_t ÷ ε_t (classroom convention C8) for every outing.
2. **The 2×2.** Arrange the ratios in a 2×2 table of cells (H-coach, H-crewmate, L-coach, L-crewmate). Give each cell's mean, the row means (H, L) and the column means (coach, crewmate). Then, for each source separately, compare its H cell with its L cell.
3. **Three rules.** For every outing, compute the ΔS_t predicted by each rule below, each outing's miss (recorded − predicted), and each rule's total size of misses (add the misses ignoring their signs). Each rule takes its rates from your 2×2 table.
   - the fixed-α rule, with α equal to the mean of all eight ratios;
   - the intensity-weighted rule, with α_H equal to the H row mean and α_L equal to the L row mean (classroom convention C7 for the form of the rule; the values come from this record);
   - a source rule, with one α for the coach equal to the coach column mean and one for a crewmate equal to the crewmate column mean (a classroom model).
4. **Where the misses fall.** For each rule, list the outings it misses. Which outings do the intensity rule and the source rule *both* miss, and in which direction? Then write a rule of your own, in the form α = … for each kind of outing, that predicts every outing exactly, and say in one sentence what it says about intensity.
5. **Report.** Write two paragraphs (about 250–350 words in total):
   - *Paragraph 1, what the record shows:* the result, stated accurately, including what the row means alone would have led you to say and why that would be misleading.
   - *Paragraph 2, what it means and what next:* quote SST 3.2's weighting sentence and B.1's description of α exactly, with sections; state tension 8; say how far this record agrees with 3.2 and where it does not; give a bounded conclusion (what this record supports, what it does not, and how many outings the key result rests on); and name the next observation that would most help decide what is going on.

## What to hand in

- The calculation sheet: ratio table, 2×2 table with the comparison for each source, three prediction tables with misses and totals.
- Your own rule from Step 4, with the outings it was checked against.
- The two-paragraph report.

## What is never scored

- Whether your conclusion agrees or disagrees with SST.
- Whether a guess you made before calculating turned out right.
- Personal material of any kind: none is asked for, and none should be included.
