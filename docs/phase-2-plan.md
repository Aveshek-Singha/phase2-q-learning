# Phase 2 design and verification plan

## Part 1 — Single courier

Use a 5 × 5 grid with a fixed destination and a variable pickup location. The courier can move in eight directions. Track its location and the pickup location until collection. Once it carries the item, only its location and carrying status matter.

Train a Q-table from scratch. A move costs one point, pickup adds five and delivery adds twenty. Test edges and overlapping locations, including a start on the item. End a training attempt after 50 moves or delivery.

Every 500 episodes, turn off exploration and check all 625 start and pickup pairs. The target is 625 deliveries within 10 moves each before 20,000 training episodes. Record failures, route lengths and learning progress in `01_transport.ipynb`.

## Part 2 — Shared lake

Add `02_rovers.ipynb` later and keep the transport notebook runnable. Each rover sees its position, load and lake condition. All active rovers choose a move or wait before any positions change. Resolve collisions and water exposure before the lake can flip.

One Q-table serves both types. The rover type is part of the state, so each type learns its own values. The table has 200 states: two types, two loads, two lake conditions and 25 cells. Rovers in the same state share what they learn.

Each update moves the old value toward a target. The target is the reward plus the discounted best value that can follow. Two methods are available:

- **Expected** weighs the values for both possible lake states by the flip chance `p`. It uses the known chance. The main run uses this method.
- **Sampled** uses only the value for the lake state that followed. This is the formula in the assignment. It learns the effect of the flips from experience.

```text
expected target = reward + gamma * ((1 - p) * best_if_same + p * best_if_flipped)
sampled target  = reward + gamma * best_in_the_state_that_followed
new value       = old value + alpha * (target - old value)
```

A delivery ends the trip, so it has no future value. All updates of one step read the table from before that step. Rovers that share a state and an action make one update, because their results are equal.

Training runs in windows of 50 steps. A window sets the exploration rate and is not an episode. Rovers keep their places between windows. Exploration falls in a straight line from 100% to 2% over the first 70% of training. The assignment does not say what happens to a damaged rover. Here it pays the penalty and continues.

The lake, the launches and the exploration use separate random streams from one seed. What the rovers choose therefore never changes the sequence of lake flips.

## Test of the frozen rovers

Check that Type A enters only when dry and Type B only when flooded. Count entries in both directions, deliveries, detours, collisions and water exposure. Zero collisions alone could mean one group never entered the lake.

Two tests decide together. The first follows the frozen policy from both pads through every situation it can reach. A situation is the type, cell, load and lake state of one rover. After each step both lake states are possible, so the check does not depend on the flip chance. It looks for two faults:

- **Wrong** means that a move ends in the lake while the lake is in the state of the other type. Staying counts as well as entering.
- **Stuck** means that no delivery can follow, whatever the lake does.

One rover at a time is enough. All rovers of a step share one lake state, so without a wrong situation the types never end a step in the lake together.

The second test runs the policy for 10,000 steps with three new seeds and both starting states. It needs no fault, at least two full crossings by each type and the shortest route on every finished trip. A trip is a crossing if the rover passes straight through the lake on the way out and on the way back.

```mermaid
flowchart LR
    M[mission] --> T[train_rovers]
    M --> S[simulate]
    K[tracks] --> S
    T --> E[rover_eval]
    S --> E
    V[verify_policy] --> E
    S --> D[verdict]
    V --> D
    D --> E
```

An arrow points from a module to one that uses it. `verify_policy` checks every reachable situation. `simulate` runs the frozen policy in the training environment from `mission`, and `tracks` follows each rover. `verdict` turns both results into one decision. The data types live in `survey`, `proof` and `exam`.

## Planned components

```mermaid
flowchart LR
    C[Configuration] --> T[Transport environment]
    C --> R[Rover environment]
    T --> Q[Tabular Q-learning]
    R --> Q
    Q --> F[Frozen policies]
    F --> E[Transport cases]
    E --> P[Saved results and plots]
    F --> S[Lake safety and delivery checks]
    P --> A[Transport notebook]
    S --> B[Rover notebook]
```

Keep settings in `phase_2/config.json`. Use Python 3.12, the standard library, NumPy and Matplotlib for experiments. Keep test tools separate. Verify both notebooks from a clean checkout.

[Assignment formulas and parameter guidance](https://freezing-mask-af3.notion.site/Practical-Assignment-37cd52f73f1a80dd9cfde4396ab2d31f#37cd52f73f1a81c9bf63f1c91597c967)
