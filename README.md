# Phase 2 — Q-learning on a grid

How can a courier learn to deliver an item, and how can two groups of rovers learn to share a lake safely?

[Assignment](https://freezing-mask-af3.notion.site/Practical-Assignment-37cd52f73f1a80dd9cfde4396ab2d31f#37cd52f73f1a813f9d78e55113a2d377) · [Design](docs/phase-2-plan.md) · [Preparation and AI use](docs/ai-use.md)

## Open the notebook

[01_transport.ipynb](01_transport.ipynb) explains the task, the learning rule, the settings and the test, and shows the main code with the saved results of a full run. To run it yourself, finish the setup below, start JupyterLab from the repository root and choose **Restart Kernel and Run All Cells**.

```powershell
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python -m jupyterlab 01_transport.ipynb
```

## Current status

The courier environment, training loop, frozen policy test, saved results, plots and notebook are complete. The rover environment and training loop are complete. The independent test of the trained rovers, the comparison of settings and the rover notebook are still to come. A private practice version informed this work.

With the settings in `config.json` and seed 17, training stopped after 1,500 episodes. The frozen policy then delivered the item in all 625 start and pickup pairs. The longest route took 9 moves against a limit of 10. Across all pairs, the routes used 58 more moves in total than the shortest possible routes.

| Training episodes | Pairs delivered within 10 moves |
| ---: | ---: |
| 0 | 1 of 625 |
| 500 | 526 of 625 |
| 1,000 | 615 of 625 |
| 1,500 | 625 of 625 |

The one delivery before training is the pair where the start, pickup and goal share a cell.

## Run the checks

Use Python 3.12. From the repository root in PowerShell, create a virtual environment once and install the runtime and development dependencies.

```powershell
py -3.12 -m venv .venv
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python -m pip install -r phase_2/requirements.txt -r phase_2/requirements-dev.txt
& $python -m pip check
```

Run these checks from the repository root. Each command must succeed.

```powershell
$python = (Resolve-Path .venv/Scripts/python.exe).Path
Push-Location phase_2
try {
    & $python checks.py
    if ($LASTEXITCODE) { throw "Unit tests failed" }
    & $python -m tests.style
    if ($LASTEXITCODE) { throw "Code checks failed" }
    & $python -m tests.style ../01_transport.ipynb
    if ($LASTEXITCODE) { throw "Notebook code checks failed" }
    & $python -m pytest -q --cov --cov-config=coverage.ini --cov-report=term-missing
    if ($LASTEXITCODE) { throw "Tests or coverage failed" }
    & $python -m mypy --strict .
    if ($LASTEXITCODE) { throw "Type checks failed" }
} finally {
    Pop-Location
}
```

The two runners exercise the same tests. Coverage must reach 80%. It includes the style checker and source readers. Test cases and command-line entry points are excluded. The source checker flags function length, parameter count, missing annotations and selected style violations. Use typed functions for callbacks because Python lambdas cannot declare parameter or return types. One test runs the notebook code again and compares its text with the saved output. After a change to the code or settings, run the notebook from a fresh kernel and save it. Charts are not compared. Review behavior and naming manually too.

## Train the courier

After the setup above, run this from the repository root. It trains from an empty Q-table and prints a summary.

```powershell
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python phase_2/train_transport.py
```

Each episode draws a random start and pickup cell. It ends on delivery or after 50 moves. Every 500 episodes the policy is frozen and tested on all 625 pairs without exploration or learning. Training stops at the first test with no failures, or at 19,500 episodes. Exploration decays slowly over 12,000 episodes, so it was still high when this run stopped. The test uses only the best learned action in each state.

The test covers every pair the courier can meet on this board, and it also decides when to stop. It is a complete check of the task, not an estimate on unseen boards.

The board size, goal and rewards can change. On a 7 × 7 or larger board with the goal in a corner, some shortest routes need more than 10 moves. Training there runs to the episode limit because not every pair can pass.

## Train the rovers

Run this from the repository root. It trains both rover types from one empty Q-table and logs the progress every 500 windows. Full runs took 10 to 15 minutes on the development computer.

```powershell
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python phase_2/train_rovers.py
```

Type A lands west of the lake and samples to the east. Type B lands to the north and samples to the south. Each type has eight rovers. In every step, all launched rovers choose from what they see before the step, move together and receive their rewards. Only then may the lake flip. A rover sees its own type, cell and load and whether the lake is flooded. It does not see the other rovers. Every launch, including the first, has a random delay of up to seven steps.

The rewards contain only the costs, damage and bonuses from the assignment. No reward or rule tells a type when to cross.

Each log line gives the counts since the previous line.

| Count | Meaning |
| --- | --- |
| `reward` | Total reward of all rovers |
| `moves` | Actions taken by launched rovers, including waits |
| `deliveries_a`, `deliveries_b` | Samples delivered by each type |
| `collisions` | Steps in which rovers collided |
| `hits` | Rovers damaged in those collisions |
| `soaked` | Type A rovers damaged by water |

`hits` and `soaked` count a rover again in every step that damages it.

With the settings in `config.json` and seed 17, the log showed these counts. Each row covers the 500 windows before it, which is 25,000 steps.

| Window | Exploration | Deliveries, Type A | Deliveries, Type B | Steps with a collision |
| ---: | ---: | ---: | ---: | ---: |
| 500 | 98% | 1,256 | 1,262 | 1,971 |
| 10,000 | 53% | 7,301 | 7,962 | 3,465 |
| 20,000 | 7% | 13,821 | 13,890 | 1,394 |
| 30,000 | 2% | 14,520 | 14,536 | 365 |

These are training counts, not a safety test. Rovers still take 2% random actions at the end, and collisions still happen. The table also does not show when each type entered the lake. The next milestone tests the frozen policy for that. The full run used one seed.

A window is a block of 50 steps, not an episode. Rovers keep their places when the next window starts. The assignment suggests 30,000 to 100,000 episodes. This run completed about 1.2 million deliveries in 30,000 windows, so it is much longer if one delivery counts as one episode. The later comparison will check whether fewer windows are enough.

The lake may change after every step, so the Q update must consider both possible lake states. The main run weighs both by the flip chance in the settings. This means the learning rule knows that chance, although the rovers never see it. A second method uses only the lake state that followed the step and does not need the chance. [The plan](docs/phase-2-plan.md#part-2--shared-lake) gives both formulas.

The command saves no files. Saved rover results and plots come with the notebook.

## Save results and plots

This trains the courier again and saves the run in a new folder under `outputs/phase_2/`. Git ignores that folder, and an existing run is never replaced.

```powershell
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python phase_2/evidence.py
```

| File | Contents |
| --- | --- |
| `episodes.csv` | Every training episode with its start, pickup, reward and path |
| `cases.csv` | The final test of all 625 pairs |
| `checks.csv` | Results of the test every 500 episodes |
| `summary.json` | Settings and final results, for all pairs and for the 552 pairs without overlapping cells |
| `q_table.npy` | The learned values, one row per state and one column per action |
| `learning.png` | Deliveries, training reward and the result for each pickup cell |
| `routes.png` | One long trip before, during and after training |

Cells in the tables are numbered from 0, row by row. The plots number rows and columns from 1. A pickup cell stays blank and shows "failed" if any start could not deliver from it. The average training reward stays negative because the courier was still exploring often when training stopped.

## Settings and behavior

[config.json](phase_2/config.json) contains four required objects. The transport and rover sections define the grid, rewards and learning settings. The evaluation and experiment sections reserve settings for later comparisons. The loader checks all four together. Invalid files and malformed settings raise `ConfigurationError`.

The training configuration requires a positive learning rate up to 1 and a discount below 1. Transport allows a zero discount. Rover training and its experiment grid use positive discounts. The courier test limit is 10 moves and training must stay below 20,000 episodes.

The shared grid keeps an agent in place when a move crosses a boundary. Transport supports eight directions. Rovers have four directions plus wait. The Q update uses the best future score supplied by the caller, which must be zero on delivery. Training can explore or break ties randomly. A frozen policy chooses the first highest-scoring action.

## Planned milestones

1. Foundation complete — configuration, movement rules and tested Q-learning updates.
2. Transport complete — training, the test of all pairs, saved results, plots and the notebook.
3. Rover training complete — simultaneous movement, the shared lake and training of both types.
4. Test crossing safety and deliveries independently.
5. Compare settings and integrate the rover notebook.
6. Publish reproducible results, limitations and walkthroughs.
