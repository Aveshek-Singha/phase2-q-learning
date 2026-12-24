# Phase 2 design and verification plan

## Part 1 — Single courier

Use a 5 × 5 grid with a fixed destination and a variable pickup location. The courier can move in eight directions. Track its location and the pickup location until collection. Once it carries the item, only its location and carrying status matter.

Train a Q-table from scratch. A move costs one point, pickup adds five and delivery adds twenty. Test edges and overlapping locations, including a start on the item. End a training attempt after 50 moves or delivery.

Every 500 episodes, turn off exploration and check all 625 start and pickup pairs. The target is 625 deliveries within 10 moves each before 20,000 training episodes. Record failures, route lengths and learning progress in `01_transport.ipynb`.

## Part 2 — Shared lake

Add `02_rovers.ipynb` later and keep the transport notebook runnable. Each rover sees its position, load and lake condition. All active rovers choose a move or wait before any positions change. Resolve collisions and water exposure before the lake can flip.

Check that Type A enters only when dry and Type B only when flooded. Count entries in both directions, deliveries, detours, collisions and water exposure. Zero collisions alone could mean one group never entered the lake.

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
