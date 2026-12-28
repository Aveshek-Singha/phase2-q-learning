# Phase 3 design and verification plan

## Current run

The [recorded scores](../phase_3/results/final/scores.csv) cover all 600 ordered endpoint pairs and eight starts of the other three couriers for each starting end of the first courier. For each order seed (501, 502 and 503), all 4,800 B cases and all 4,800 A cases finished in fewer than 25 moves by that courier. No opposing collision occurred before its return. This test ends at the first courier’s return. It does not measure all four completing their trips.

The separate [joint evaluation](../phase_3/results/final/team_scores.csv) continues until the last first return, the first collision or the end of round 25. Every round gives each courier one turn in random order. A blocked action counts. Couriers continue moving after finishing, but their first return times stay fixed. The passed column allows 25 own moves, while quick requires fewer than 25 for everyone. For each turn-order seed, all four couriers returned without a collision in 9,600 of 9,600 cases (100%). The slowest first return took 16 own moves. The 600 all-B and 600 all-A starts are subsets of these cases. Both passed in full. The first joint notebook run took 316 seconds. The post-review rerun took 264 seconds. Each used 64,000 training actions and recorded 795 training collisions. Both reproduced the same joint scores.

Counting 25 individual actions across the team gives 2,304/4,800 (48%) at either end. In 25 actions a courier gets at most seven turns. A round trip needs at least twice the distance, so only distances up to three can fit. Only 340/600 pairs qualify even before allowing for detours. The 75% target therefore depends on how steps are counted.

The previous policy stalled on 60 layouts. To help the DQN reuse experience, rotate each observation until the current trip points right and either level or down. Rotate the chosen action back before moving. Replay stores the action in the network’s coordinates. All four actions remain available. No path, action ranking or other courier’s position is supplied.

The seven inputs are the two offsets to the target, two from the trip origin to the target, two from the grid center to the courier and the load flag. Divide distances by four, apply signed square roots to the first four numbers, halve the center offsets and scale the flag to 0.05. This highlights small distances. A blocked move costs three extra reward units to discourage repeated wall hits.

Training starts from random weights with seed 17. Exploration drops from 1 to 0.02 over 12,000 actions, leaving 52,000 for mostly learned choices. The recorded run took 340.9 seconds with 795 collisions. The time and collision limits are enforced per training run. The historical experiments together exceed one run’s allowance. The archived comparison settings explicitly mark the former extra wall penalty as zero. The discount remains 0.8. Several changes were tested together, so these results cannot establish the effect of any one change.

## Historical design at 40c6d5b

Everything below describes the previous implementation and its results. For the current settings and measurements use the section above and the current notebook.

Four couriers carry items from A to B on a 5 × 5 grid and go back for more. They share one Deep Q-Network (DQN), a neural network that estimates the value of each move. They must learn to avoid head-on collisions although no courier sees the others.

[Assignment](https://freezing-mask-af3.notion.site/Practical-Assignment-37cd52f73f1a80dd9cfde4396ab2d31f#37cd52f73f1a8167ae15dbc2c635acd6)

**Status:** the environment, the network, the training, the test of all starts, the charts and the notebook are complete. The [README](../README.md#results) summarizes the result.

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

The assignment advises rewards between −50 and +50. One turn stays in that range even if it hits all three other couriers. The learner adds up what a courier receives until its next own turn, and the others can hit it again before that. In the worst case the sum is −91, so `pending` cuts it off at −50. The training counts how often that happens.

## How the couriers can coordinate

The assignment sells extra sensors, a fixed turn order and easier training setups. This design buys none of them, so its cost C is 0. The only way left to avoid collisions is a shared habit: the way to B must use other cells than the way back. All couriers share one network, so each of them can learn the same habit from the penalties.

## Network and learning

The network receives six numbers. Each pair gives a distance in rows and in columns, divided by 4:

1. from the courier to the location it heads for,
2. from the location it left to the one it heads for,
3. from the center of the grid to the courier.

They contain all four parts of the observation. The load decides which location is the target, so it needs no number of its own. A trip to A and a trip to B with swapped locations look the same, and both pay the same bonus. What the network learns on one trip therefore helps on the other. The network still picks among all four directions, and no rule tells it which one is right.

Two hidden layers of 64 units with ReLU lead to four values, one for each direction. The couriers share this online network. A second network, the target, is a copy that stays fixed between syncs.

A choice is stored when the same courier acts again. By then the collisions caused by the others are known too. The memory keeps the newest 20,000 of these transitions. An update draws 64 of them and moves the online network toward the target value by the assignment's formula:

```text
target value = reward + gamma * best_next_value_of_the_target_network
loss         = mean of (target value - online value of the chosen direction)²
```

Shuttling never ends, so a delivery does not stop the sum. The Adam optimizer uses a learning rate of 0.001, and a gradient longer than 10 is shortened to 10. Numbers that are no longer finite stop the training with an error.

### Trials before the design

Short trials compared ways to describe the observation. The script for them is not part of the repository. Every trial started from random weights. The share of random moves fell from 100% to 5% during the first half of the steps, and the target network was synced every 500 steps. The table shows the share of starts at B that passed the test at the end.

| Input | Discount | Seed | Steps | Collisions | Passed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cells of the courier, A and B, and the load | 0.9 | 17 | 60,000 | 1,331 | 3.6% |
| Cells of the courier, the start and the target of the trip | 0.9 | 17 | 60,000 | 2,417 | 28.1% |
| The same cells, with one input for each row and column | 0.9 | 17 | 60,000 | 2,430 | 17.3% |
| Distances | 0.9 | 17 | 60,000 | 1,919 | 75.0% |
| Distances | 0.9 | 41 | 100,000 | 3,273 | 79.2% |
| Distances | 0.8 | 17 | 100,000 | 2,839 | 93.0% |
| Square roots of the distances | 0.8 | 17 | 100,000 | 2,828 | 93.5% |
| Distances, with the modules of this repository | 0.9 | 17 | 60,000 | 2,320 | 78.7% |
| Distances, with the modules of this repository | 0.8 | 17 | 60,000 | 2,324 | 69.2% |

The distances learned much faster, and their square roots gave almost the same result, so the simpler form stays. The first trials with distances divided the third pair by 2 instead of 4. The last two rows use the final form. One or two seeds are too few to choose the discount. The [comparison](#comparison-of-two-discounts) with three seeds decided later. These trials are not the final result.

## Decisions where the assignment leaves room

| Question | Decision |
| --- | --- |
| Whose steps count for the limit of 25? | The moves of the measured courier. The longest shortest round trip takes 16 of them. If the moves of all four couriers counted, only 340 of the 600 possible layouts would leave enough time even with perfect routes. That is 57%, below the required 75%. The test reports both counts. |
| Does the measured trip start at A or at B? | The assignment names both: a delivery "starting at B", with steps counted from A to B and back to A. The main result uses starts at B: fetch an item from A and deliver it at B. The test also reports starts at A. |
| Is the training budget per run or in total? | Per training run. This page lists the steps and collisions of the trials, the comparison and the final run. |
| Does a random start at A or B count as a paid training condition? | No, because no start is chosen in advance. If a reviewer disagrees, C is 2. |
| Do the pictures or the text decide? | The text. One picture shows a courier that waits and sees the others. The text forbids waiting and lists what a courier sees. |

## Training and test

Training starts from random weights and plays one run after another. A run draws a new layout and new starts and gives every courier 16 turns. In each turn the training does five things:

1. Store what the last choice of this courier earned.
2. Pick a direction, either at random or with the network.
3. Move the courier and pay all four.
4. Copy the online network to the target network after every 500 steps.
5. Update the online network once, as soon as the memory holds 512 transitions.

At the end of a run the open choices are stored too, with the view at that moment as the next state. The chance of a random move falls in a straight line from 100% to 5% during the first half of the planned steps.

The assignment advises between 2 · n² and 4 · n² steps per episode, which is 50 to 100 on this grid. A run stays in that range with 64 steps, counted like the step budget over all couriers. Each courier has 16 of them, exactly the longest shortest round trip. A run is only a stretch of an endless task, so its end does not count as the end of the task. The last choices are stored with a next state like all others.

The assignment sets three limits. The training checks its own, lower values before every turn, so it cannot pass a limit in the middle of a run:

| Limit | Assignment | Training stops at |
| --- | ---: | ---: |
| Steps of all couriers | 1,500,000 | 100,000 |
| Collisions | 4,000 | 3,900 |
| Time | 10 minutes | 9 minutes |

One turn can add up to three collisions, so a training never ends with more than 3,902. The program refuses settings that could reach a limit of the assignment. The time covers everything from the creation of the network to the last update.

New starts, random moves and replay batches use separate random streams. The same seed repeats a training on the same computer, unless the time limit ends it.

### First full trainings

| Seed | Steps | Collisions | Time | Passed, starts at B |
| ---: | ---: | ---: | ---: | ---: |
| 17 | 100,000 | 3,166 | 345 s | not tested |
| 17 | 100,000 | 3,002 | 430 s | 90.2% |
| 41 | 100,000 | 2,952 | 448 s | 85.0% |
| 17 | 100,000 | 3,002 | 339 s | same training as the second run |
| 17 | 100,000 | 3,002 | 456 s | same training as the second run |

All five used a discount of 0.9 and otherwise the settings in `phase_3/config.json`. They ended at the planned number of steps. The first run used an earlier version that copied the target network after the update instead of before it. The second and the third ran at the same time, which made both slower. A separate script tested these two. The last two runs repeated the second with the command from the README, one before and one after the code review. Both gave the same totals, down to the sum of the losses. Another program slowed the last one down.

The main weakness is a courier that does not arrive in time. In 50 of the 600 layouts for seed 17 and in 64 for seed 41, the trip took more than 25 moves. The number of collisions is also far above the 1,000 that would earn a performance point.

### Test of all starts

`evaluate_couriers` trains from random weights and then tests the result:

1. Freeze the network into one direction for each of the 30,000 observations. Nothing is random or learned from here on, apart from the turn orders.
2. Play every start: 600 layouts times 16 ways to place four couriers at A or B, which is 9,600 runs. Three seeds that the training never uses give other turn orders, so the test plays 28,800 runs.
3. Measure the round trip of the first courier. It passes with a delivery and the return to its start within 25 of its own moves and no collision of any courier until then.
4. Count starts at A and at B separately. For every seed, at least 75% of the 4,800 starts at B must pass, and the training must have stayed below its three limits. Otherwise the command ends with an error.

The log also shows the performance points. More than 85% or 95% of the starts at B gives one or two points. Fewer than 1,000 or 500 collisions during training gives one or two more. A trip of exactly 25 moves would count for the target but not for the points.

The first run of this command used seed 17 and still the discount of 0.9. It repeated the training above with 3,002 collisions and passed in 312 seconds of training:

| Result of 4,800 starts at B | Starts | Share |
| --- | ---: | ---: |
| Passed | 4,330 | 90.2% |
| Ended by a collision | 182 | 3.8% |
| Not back in time | 288 | 6.0% |
| Passed even if the moves of all four couriers count | 2,298 | 47.9% |

The result earns one performance point for the share and none for the collisions. The starts at A gave the same counts, because the network sees both ways as the same task. The three turn orders gave the same counts too. The frozen couriers all move at the same pace, so the order within a round did not change how any start ended. Every passed trip took fewer than 25 moves.

### Comparison of two discounts

The assignment advises a discount between 0.9 and 0.99. Two of the early trials with 0.8 passed more starts, but with only one seed. `compare_discounts` therefore trains 0.9 and 0.8 with the seeds 101, 102 and 103, which no earlier run used. All other settings stay as in `phase_3/config.json`.

This rule was fixed before the first of these runs:

1. Each training gets the full test, and its weakest turn order counts.
2. The discount whose weakest seed passes more starts at B wins. The average does not decide, because a single training must be reliable.
3. If both are equal, the one with fewer collisions during training wins.

A review after the runs added two cases that did not occur. After a complete tie, the advised 0.9 stays. If the better discount misses 75% with any seed, the command fails.

The final run then uses the better discount and seed 17, the seed that `phase_3/config.json` has had from the start.

| Discount | Seed | Collisions in training | Passed, starts at B |
| ---: | ---: | ---: | ---: |
| 0.9 | 101 | 3,386 | 87.2% |
| 0.9 | 102 | 3,051 | 75.7% |
| 0.9 | 103 | 3,347 | 92.6% |
| 0.8 | 101 | 3,135 | 89.5% |
| 0.8 | 102 | 3,028 | 81.2% |
| 0.8 | 103 | 2,954 | 86.8% |

All six trainings used 100,000 steps, took between 340 and 368 seconds and reached the target. The weakest seed passed 81.2% with 0.8 and 75.7% with 0.9, so the rule chose 0.8. The averages are almost equal, 85.8% and 85.2%. Three seeds do not prove that 0.8 is better in general.

The value 0.8 lies outside the advised range. The reason is the length of a trip. The next bonus is at most eight good moves away, so the network does not need to look far ahead. The comparison supports the lower value for the weakest seed.

### Final run

The final run used seed 17 and the settings in `phase_3/config.json`. The training took 100,000 steps, 2,891 collisions and 376 seconds.

| Result of 4,800 starts at B | Starts | Share |
| --- | ---: | ---: |
| Passed | 4,264 to 4,266 | 88.8% to 88.9% |
| Ended by a collision | 54 to 56 | 1.1% to 1.2% |
| Not back in time | 480 | 10.0% |
| Passed even if the moves of all four couriers count | 2,358 | 49.1% |

The ranges cover the three turn orders. Starts at A gave results in the same ranges. The run reached the target of 75% and earns one performance point for the share and none for the collisions. With a discount of 0.9, the same seed had passed 90.2%. The choice still follows the rule that was fixed before the comparison.

The files are in `phase_3/results`. The `comparison` folder holds the settings before the choice and one row for each training. The `final` folder holds the settings, the totals after every run, the scores of every turn order and the verdict. The `notebook` folder holds two charts of the saved notebook for the README.

### Where the couriers fail

The [notebook](../03_dqn.ipynb) follows the frozen policy for a single courier in every layout. In 60 of the 600 layouts it never finds the way to B or the way back. It walks into a wall again and again or moves in a circle, and without random moves nothing frees it. Each layout has eight starts at B, so this explains all 480 late starts. In the other 540 layouts only collisions cost a start.

## Components

```mermaid
flowchart LR
    C[configuration] --> L[train_couriers]
    X[exploration] --> L
    B[budget] --> L
    M[movement] --> T[turns]
    H[collisions] --> T
    S[starts] --> L
    T --> L
    O[encoding] --> L
    D[pending] --> L
    R[replay] --> L
    N[network] --> U[learner]
    V[targets] --> U
    U --> L
```

The test and the comparison build on the training:

```mermaid
flowchart LR
    A[cases] --> F[policy]
    O[encoding] --> F
    N[network] --> F
    M[movement] --> R[trials]
    S[starts] --> R
    T[turns] --> R
    R --> E[scores]
    G[verdict] --> I[evidence]
    X[files] --> I
    A --> K[evaluate_couriers]
    F --> K
    E --> K
    G --> K
    I --> K
    L[train_couriers] --> K
    K --> J[jobs]
    J --> D[compare_discounts]
```

The charts and the notebook show the results:

```mermaid
flowchart LR
    X[files] --> P[Notebook]
    C[curves] --> TP[training_plots]
    Y[chart_axes of Phase 2] --> TP
    Y --> DP[discount_plots]
    V[verdict] --> DP
    Y --> LP[lane_plots]
    W[lanes] --> LP
    E[scores] --> D[distances]
    TP --> P
    DP --> P
    LP --> P
    D --> P
    K[evaluate_couriers and its parts] --> P
```

An arrow points from a part to one that uses it, directly or through a helper. The lower-case names are modules.

`movement` moves one courier and changes its load. `collisions` finds the couriers it hits. `turns` joins both and returns the new world. For the training it also pays all four couriers. `starts` creates the first world and the turn order. `encoding` turns an observation into the six numbers. `pending` collects the reward of a choice until the next own turn, and `replay` stores it and draws batches. `network` builds the network and finds the best direction. `targets` calculates the target values and the loss, and `learner` holds the online and target networks and updates them. `train_couriers` is the command that trains. `trainer` prepares its parts, `runs` plays one run, `coach` plays one turn, and `updates` learns from the memory after it. `exploration` mixes in random moves, `budget` checks the limits, and `tallies` counts steps, collisions, deliveries and updates. `evaluate_couriers` is the command that trains and tests. `cases` lists all starts, `policy` freezes the network, `trials` plays one start, `scores` counts the results, and `verdict` compares them with the target. `evidence` and `files` save the results, and `files` also reads the tables again. `compare_discounts` is the command for the comparison, and `jobs` trains and ranks its candidates. `curves` turns the totals of a training into points, and `training_plots` draws them. `discount_plots` draws the comparison. `lanes` follows the best moves for one layout, and `lane_plots` draws them as arrows. `distances` groups the results of the test by the distance between A and B. The data types live in `shuttle`, `brain`, `training`, `exam`, `study`, `artifacts` and `charts`, and the fixed facts of the task in `rules`.

Phase 3 has its own folder and settings. It uses the style checker, the coverage settings and the chart axes, colors and code listing of Phase 2. `mypy.ini`, `pytest.ini` and the first cell of the notebook name that folder. Modules of Phase 3 come first there, because some names exist in both phases. No Phase 2 module changes. Only its test of the saved notebooks also covers the new one. A few small functions, such as `require`, the JSON reader and the writers in `files`, therefore exist in both phases. Sharing them would mean moving finished Phase 2 modules and changing its commands and notebooks. PyTorch is allowed only in this phase, so it has its own requirements and virtual environment.
