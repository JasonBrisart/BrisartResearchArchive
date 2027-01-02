# Seminar 11 Homework — The Inglemoor Host Sketch
**Doctoral Year 1** · Specification Audit · **Quarter 3** · **about 2 hours** · **10 points**

Name: ______  Date: ______

The Inglemoor 'planning stack' is invented for this course. It is not a summary of any published theory. Use Card 11 and the Constraint Sheet statements on your Seminar 11 printout, and give sections for every manuscript claim you rely on.

> **The Inglemoor planning stack.** A walking robot's control stack. It runs one TFL-like task: at each junction it calls whether the next gate on its route is open (X).
> - **Noise filter:** cleans the raw camera and sound stream and outputs, once per cycle, a short list of features (gate outline, light through the gap, sound of a latch), each on a 0–1 scale.
> - **Archive:** stores every past junction episode with its features and its outcome (gate open or shut). It returns the episodes whose features best match the current ones.
> - **Value ledger:** keeps a running total of the rewards the stack has received for each outcome of each task (for example, the points earned so far for correct 'gate open' calls). It is updated at the end of each episode.
> - **Route planner:** holds the current goal (a destination) and chooses routes toward it.
> - **Motor planner:** turns a chosen option (walk on; turn back) into movements.

## Task 1 (4 points)

Write the interface map for four TFL elements: Input(t), Minfo(t), the readout, and the belief prior. For each, name the Inglemoor construct it corresponds to, say how it enters (or leaves) the loop, and give the permission or sheet statement that allows it.

## Task 2 (3 points)

Give two closure consequences of nesting TFL in the stack: what must be true, or what would break, for particular Inglemoor constructs. Then state the closure check for your map as a whole.

## Task 3 (3 points)

State the nesting direction each edition implies for this host, with sections, and say how a positioning statement should report the two directions together.

*Optional, not scored:* write the scope and level paragraph for your project, keeping the two editions apart sentence by sentence.
