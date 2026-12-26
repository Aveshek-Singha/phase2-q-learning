# Phase 3 design and verification plan

Four couriers carry items from A to B on a 5 × 5 grid and go back for more. They share one Deep Q-Network (DQN), a neural network that estimates the value of each move. They must learn to avoid head-on collisions although no courier sees the others.

[Assignment](https://freezing-mask-af3.notion.site/Practical-Assignment-37cd52f73f1a80dd9cfde4396ab2d31f#37cd52f73f1a8167ae15dbc2c635acd6)

**Status:** the environment is built and tested. The network, the training and the final test are still to come.

## Rules of the environment

| Topic | Rule |
| --- | --- |
| Locations | A and B are two different random cells. |
| Start | Each courier starts at A with an item or at B without one, with equal chance. |
| Moves | North, south, east or west. There is no wait. A step into a wall is allowed, keeps the cell and costs a normal step. |
| Turn order | The couriers act one after another. Every round gives each courier one turn, in a new random order. |
| Pickup and delivery | Both happen automatically on arrival at A or B. The run continues after a delivery. |
| Observation | A courier sees its own cell, the cells of A and B and whether it carries an item. |

A courier with an item heads for B. One without an item heads for A. A head-on collision happens when a courier ends its turn in a cell with one that heads the other way. A and B are exempt.

Each opponent in the cell counts as one collision. A courier that steps into a wall stays in its cell, so an opponent there counts again. This is the stricter way to count against the budget of 4,000.

## Rewards

| Event | Reward |
| --- | ---: |
| Every move | −1 |
| Pickup | +10 |
| Delivery | +10 |
| Collision, for both couriers | −10 |

The rewards name only what the assignment asks for: deliver, be quick and do not collide. They contain no route, no distance to the target and no extra cost for walls. The values are in `phase_3/config.json`.

The assignment advises rewards between −50 and +50. One turn stays in that range even if it hits all three other couriers. The learner adds up what a courier receives until its next own turn, and the others can hit it again before that. In the worst case the sum is −91, so the learner will cut it off at −50 and count how often that happens.

## How the couriers can coordinate

The assignment sells extra sensors, a fixed turn order and easier training setups. This design buys none of them, so its cost C is 0. The only way left to avoid collisions is a shared habit: the way to B must use other cells than the way back. All couriers share one network, so each of them can learn the same habit from the penalties.

## Decisions where the assignment leaves room

| Question | Decision |
| --- | --- |
| Whose steps count for the limit of 25? | The moves of the measured courier. The longest shortest round trip takes 16 of them. If the moves of all four couriers counted, only 340 of the 600 possible layouts would leave enough time even with perfect routes. That is 57%, below the required 75%. The report will show both counts. |
| Does the measured trip start at A or at B? | The assignment names both: a delivery "starting at B", with steps counted from A to B and back to A. The main result uses starts at B: fetch an item from A and deliver it at B. The report also shows starts at A. |
| Is the training budget per run or in total? | Per training run. The report will list the steps, collisions and time of every recorded run, including those for choosing settings. |
| Does a random start at A or B count as a paid training condition? | No, because no start is chosen in advance. If a reviewer disagrees, C is 2. |
| Do the pictures or the text decide? | The text. One picture shows a courier that waits and sees the others. The text forbids waiting and lists what a courier sees. |

## Training and test

- Train from random weights with replay memory and a target network. Stop before 1,500,000 steps, 4,000 collisions or 10 minutes.
- Freeze the network and test every start: 600 layouts times 16 ways to place four couriers at A or B, which is 9,600 runs for each seed of the turn order.
- Measure the round trip of one courier. It passes with a delivery and the return to its start within 25 of its own moves and no collision of any courier until then.
- Report starts at A and at B separately. The target is at least 75% of the starts at B.
- Measure the performance points too. They need fewer than 25 moves, so a trip of exactly 25 counts for the target but not for the points. More than 85% or 95% gives one or two points. Fewer than 1,000 or 500 collisions during training gives one or two more.

## Components

```mermaid
flowchart LR
    C[configuration] --> L[Training]
    M[movement] --> T[turns]
    H[collisions] --> T
    S[starts] --> L
    T --> L
    N[Network and replay] --> L
    L --> F[Frozen network]
    F --> E[Test of all starts]
    T --> E
    S --> E
    E --> P[Notebook and charts]
```

An arrow points from a part to one that uses it. The lower-case names are modules that exist. The other parts follow.

`movement` moves one courier and changes its load. `collisions` finds the couriers it hits. `turns` joins both, pays all four couriers and returns the new world. `starts` creates the first world and the turn order. The data types live in `shuttle`, and the fixed facts of the task in `rules`.

Phase 3 has its own folder and settings. It uses the style checker and the coverage settings of Phase 2 and changes no Phase 2 code. A few small functions, such as `require` and the JSON reader, therefore exist in both phases. Sharing them would mean moving finished Phase 2 modules and changing its commands and notebooks. PyTorch is allowed only in this phase, so it has its own requirements and virtual environment.
