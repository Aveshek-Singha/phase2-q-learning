# Phases 2–6 — Grid agents, technical report and backend design

How can a courier learn to deliver an item, how can two groups of rovers learn to share a lake safely, how can four couriers avoid each other without seeing each other, and how can Pac-Man find a safe way without a player?

[Assignment](https://freezing-mask-af3.notion.site/Practical-Assignment-37cd52f73f1a80dd9cfde4396ab2d31f#37cd52f73f1a813f9d78e55113a2d377) · [Phase 2 design](docs/phase-2-plan.md) · [Phase 3 design](docs/phase-3-plan.md) · [Phase 4 design](docs/phase-4-plan.md) · [Preparation and AI use](docs/ai-use.md)

## Report and backend design

- Phase 5 covers the grid experiments in the [technical report (PDF)](phase_5/technical-report.pdf) and [editable report (DOCX)](phase_5/technical-report.docx).
- Phase 6 includes a [reusable backend design prompt](phase_6/backend-design-prompt.md) and a [worked example for a tool library](phase_6/worked-example.md). Copy the full prompt into a fresh chat, replace PRODUCT_IDEA and fill in any known constraints. The example is a design proposal.

## Phase 8 — CLI self-update design

The design uses a stable launcher to activate a verified GitHub release with its own settings and recover if a new release fails.

- Mind map — [XMind](phase_8/cli-self-update.xmind) · [PDF](phase_8/cli-self-update.pdf) · [PNG](phase_8/cli-self-update.png) · [Markdown outline](phase_8/cli-self-update-map.md)
- [Numbered runbook](phase_8/cli-self-update-steps.md) · [Verification log](phase_8/verification-log.md) · [Reflection](phase_8/reflection.md)

## Phase 9 — Leafmark Chrome extension

Leafmark saves selected text or the page title to SQLite through FastAPI and retries delivery to Supabase when the service is unavailable.

- [Phase 9 overview](phase_9/README.md) · [Backend setup and Load unpacked instructions](phase_9/backend/README.md)
- [Failure and recovery evidence](phase_9/docs/failure-test-log.md) · [Verification log](phase_9/docs/verification-log.md)

## Results

Phases 2, 3 and 4 are complete. For Phases 2 and 3 the table shows the frozen policies, which no longer explore or learn, after training with seed 17 and the settings in `config.json`. Phase 4 learns nothing. There a search plans every move.

| Task | Target | Result |
| --- | --- | --- |
| Phase 2, Part 1, courier | Deliver from every start and pickup cell within 10 moves, after fewer than 20,000 training episodes | 625 of 625 pairs delivered after 1,500 episodes. The longest route took 9 moves. |
| Phase 2, Part 2, rovers | Type A crosses the lake only when it is dry and Type B only when it is flooded, so they never collide there | No wrong crossing, no collision and no water damage in 30 test runs of 10,000 steps. In each of the six runs that decide, each type made at least 5,887 trips through the lake. |
| Phase 3, four couriers | At least 75% of all starts at B lead to a delivery and back within 25 steps without a collision, after at most 1,500,000 steps, 4,000 collisions and 10 minutes of training | 4,800/4,800 passed per order seed using the tested courier’s own moves. Training took 64,000 actions, 795 collisions and 341 seconds. |
| Phase 4, Pac-Man | Collect all food and avoid the four ghosts, without a player | All 209 dots eaten in 324 moves. No ghost touched Pac-Man. |

The courier learned to deliver every pair in three blocks of 500 episodes.

![Pairs delivered, training reward and the result for each pickup cell](phase_2/results/courier/learning.png)

The rovers learned to wait beside the lake until it suits them. This map comes from the shorter training of 2,500 windows that the rover notebook uses.

![Learned moves of both rover types while the lake is dry and flooded](phase_2/results/rovers/learned_moves.png)

The four couriers share one neural network. In most layouts they learned to use one way to B and another one back, so they rarely meet head-on. This is one of the 600 layouts.

![Learned moves with and without an item, and both ways of a courier](phase_3/results/notebook/routes.png)

Pac-Man plays without a keyboard. The green line is the way to the next food that A* has just planned.

![Pac-Man eats all dots of the maze and avoids four ghosts](phase_4/results/pac_man.gif)

These results have limits.

- Phase 2 covers the one board of each part that its `config.json` describes. Phase 3 covers every position of A and B.
- The courier result uses one training seed. The rover settings also passed with [three new seeds](#compare-the-settings).
- The rovers are safe only with the frozen policy. During training they still take random actions and collide.
- Phase 3 reports both the first return and a separate test that requires all four couriers to return. Each courier has 25 own moves. A collision before the last return fails the joint test. The earlier 2,304/4,800 (48%) figure counts 25 actions across the team and measures only the first courier. See the [timing assumptions](docs/phase-3-plan.md#current-run).
- Phase 4 covers one maze. Its ghosts repeat fixed routes that the search knows in advance. Ghosts that react to Pac-Man would need another plan.

The files behind these results are in [phase_2/results](phase_2/results), [phase_3/results](phase_3/results) and [phase_4/results](phase_4/results). The sections below explain them. The video walkthroughs are still to come. A private practice version informed this work.

## Open the notebooks

- [01_transport.ipynb](01_transport.ipynb) covers Part 1, the courier.
- [02_rovers.ipynb](02_rovers.ipynb) covers Part 2, the two rover types and the lake.
- [03_dqn.ipynb](03_dqn.ipynb) covers Phase 3, the four couriers with one neural network. It needs the environment of [Phase 3](#phase-3--four-couriers).

Each notebook explains the task, the learning rule, the settings and the test, and shows the main code with the saved results of a full run. To run one yourself, finish the setup below, start JupyterLab from the repository root, open the notebook and choose **Restart Kernel and Run All Cells**. The rover notebook took about three minutes on the development computer and the Phase 3 notebook seven to eight.

```powershell
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python -m jupyterlab
```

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
    if ($LASTEXITCODE) { throw "Courier notebook checks failed" }
    & $python -m tests.style ../02_rovers.ipynb
    if ($LASTEXITCODE) { throw "Rover notebook checks failed" }
    & $python -m pytest -q --cov --cov-config=coverage.ini --cov-report=term-missing
    if ($LASTEXITCODE) { throw "Tests or coverage failed" }
    & $python -m mypy --strict .
    if ($LASTEXITCODE) { throw "Type checks failed" }
} finally {
    Pop-Location
}
```

The two runners exercise the same tests. Coverage must reach 80%. It includes the style checker and source readers. Test cases and command-line entry points are excluded. The source checker flags function length, parameter count, missing annotations and selected style violations. Use typed functions for callbacks because Python lambdas cannot declare parameter or return types. Two tests run the code of the notebooks again and compare its text with the saved output. Others compare the recorded courier tables and rover curves with new runs, and check the recorded settings. For the full rover log they train the first 500 windows again, compare the six deciding runs with the rover notebook and look for faults in the other runs. They do not repeat the counts of the later windows. The rover notebook trains again, so each runner took about four minutes on the development computer. After a change to the code or settings, run the notebooks from a fresh kernel and save them. Charts are not compared. Review behavior and naming manually too.

## Train the courier

After the setup above, run this from the repository root. It trains from an empty Q-table and prints a summary.

```powershell
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python phase_2/train_transport.py
```

Each episode draws a random start and pickup cell. It ends on delivery or after 50 moves. Every 500 episodes the policy is frozen and tested on all 625 pairs without exploration or learning. Training stops at the first test with no failures, or at 19,500 episodes. Exploration decays slowly over 12,000 episodes, so it was still high when this run stopped. The test uses only the best learned action in each state.

The test covers every pair the courier can meet on this board, and it also decides when to stop. It is a complete check of the task, not an estimate on unseen boards.

With the settings in `config.json` and seed 17, training stopped after 1,500 episodes. The frozen policy then delivered the item in all 625 start and pickup pairs. The longest route took 9 moves against a limit of 10. Across all pairs, the routes used 58 more moves in total than the shortest possible routes.

| Training episodes | Pairs delivered within 10 moves |
| ---: | ---: |
| 0 | 1 of 625 |
| 500 | 526 of 625 |
| 1,000 | 615 of 625 |
| 1,500 | 625 of 625 |

The one delivery before training is the pair where the start, pickup and goal share a cell.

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

With the settings in `config.json` and seed 17, the [log](phase_2/results/rover_test.txt) showed these counts. Each row covers the 500 windows before it, which is 25,000 steps.

| Window | Exploration | Deliveries, Type A | Deliveries, Type B | Steps with a collision |
| ---: | ---: | ---: | ---: | ---: |
| 500 | 98% | 1,256 | 1,262 | 1,971 |
| 10,000 | 53% | 7,301 | 7,962 | 3,465 |
| 20,000 | 7% | 13,821 | 13,890 | 1,394 |
| 30,000 | 2% | 14,520 | 14,536 | 365 |

These are training counts, not a safety test. Rovers still take 2% random actions at the end, and collisions still happen. The table also does not show when each type entered the lake. The next section tests the frozen policy for that. The full run used one seed.

A window is a block of 50 steps, not an episode. Rovers keep their places when the next window starts. The assignment suggests 30,000 to 100,000 episodes. This run completed about 1.2 million deliveries in 30,000 windows, so it is much longer if one delivery counts as one episode. The [comparison](#compare-the-settings) found that 2,500 windows, about 100,000 deliveries, are enough. The setting stays at 30,000 because the results in this section and the next come from that run.

The lake may change after every step, so the Q update must consider both possible lake states. The main run weighs both by the flip chance in the settings. This means the learning rule knows that chance, although the rovers never see it. A second method uses only the lake state that followed the step and does not need the chance. [The plan](docs/phase-2-plan.md#part-2--shared-lake) gives both formulas.

The command saves no files. [Save the rover charts](#save-the-rover-charts) describes a shorter run that does.

## Test the trained rovers

Run this from the repository root. It trains the rovers again as above, freezes the last policy and tests it without exploration or learning. After training, the test runs for one to two minutes without a message. Then it logs all results together and ends with an error if the policy fails. Full runs took 13 to 20 minutes on the development computer.

```powershell
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python phase_2/rover_eval.py
```

The policy must pass two tests.

1. **Every reachable situation.** The check starts at both pads and follows the policy through every cell, load and lake state it can lead to. After each step it considers a dry and a flooded lake. It fails if Type A ends a move in a flooded lake, if Type B ends a move in a dry lake, or if a rover can reach a situation from which it never delivers.
2. **Six long runs.** Three seeds that training did not use each start with a dry and with a flooded lake and run for 10,000 steps. Every run needs zero lake entries or stays in the wrong state, zero collisions and zero water damage. Each type must cross the lake both ways on at least two trips. Every finished trip must take the shortest route of eight cells.

All rovers see the same lake state in one step. If Type A is in the lake only when it is dry and Type B only when it is flooded, they cannot meet there. The long runs confirm this and show that the rovers do cross. Without them, a policy that always goes around the lake would look safe.

With the settings in `config.json` and training seed 17, the policy passed. The [recorded log](phase_2/results/rover_test.txt) holds the training and every test run. Each type can reach 16 situations and none of them is faulty. The table shows the lowest and highest number of trips through the lake in one run.

| Flip chance | Runs | Trips, Type A | Trips, Type B | Steps in the wrong state | Collisions | Water damage | Extra cells |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5 | 6 | 5,887 to 5,927 | 5,890 to 5,931 | 0 | 0 | 0 | 0 |
| 0.25 | 6 | 5,105 to 5,256 | 5,118 to 5,265 | 0 | 0 | 0 | 0 |
| 0.75 | 6 | 6,233 to 6,271 | 6,229 to 6,267 | 0 | 0 | 0 | 0 |
| 0, always dry | 3 | 6,943 to 6,961 | 0 | 0 | 0 | 0 | 0 |
| 0, always flooded | 3 | 0 | 6,943 to 6,962 | 0 | 0 | 0 | 0 |
| 1 | 6 | 6,647 to 6,678 | 6,646 to 6,676 | 0 | 0 | 0 | 0 |

Only the first row decides the verdict, because training used the same flip chance. The other rows use the same seeds and show how the policy behaves when the lake changes at another pace. When the lake never changes, one type waits at the shore for the whole run.

The sampled method did not pass with the same seed and settings. Its final policy sends a loaded Type B rover into the lake when it is dry, and Type A always walks around the lake on the way to its site. The six deciding runs had 697 to 737 steps with a collision each. The command above does not repeat this result, because it trains only with the expected method.

These results have limits.

- They cover one training seed for each method. The next section adds more seeds.
- The long runs use the same environment code as training, so an error in the rules could affect both. The tests check those rules against steps worked out by hand.
- The verdict covers this map, with its fixed pads, sites and lake.

## Compare the settings

The assignment warns that results are very sensitive to the discount. This experiment trains both update methods with five discounts and three seeds each, for 2,500 windows. Then it trains the best combination again with three new seeds. It took about 25 minutes on the development computer with three runs at a time.

```powershell
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python phase_2/experiment.py
```

The rule for choosing was written before the runs. The combination that passes with the most seeds wins. More trips through the lake decide a tie, then more passing policies during training. If all are equal, the first in the list wins. The winner must pass with every seed.

During the comparison, each of the six saved policies of a run, the first of them before training, takes the exact check and two short runs of 1,000 steps with a seed used only for this. The table counts the seeds whose last policy passed.

| Discount | Sampled updates | Expected updates |
| ---: | ---: | ---: |
| 0.90 | 0 of 3 | 3 of 3 |
| 0.92 | 0 of 3 | 2 of 3 |
| 0.94 | 0 of 3 | 3 of 3 |
| 0.96 | 0 of 3 | 2 of 3 |
| 0.99 | 0 of 3 | 0 of 3 |

The rule chose expected updates with a discount of 0.90. Trained with seeds 29, 53 and 97, this combination passed the full test of six long runs every time, both after 2,500 and after 30,000 windows. The type that crossed less often still made at least 5,887 trips in every run, without a collision or detour.

These results have limits.

- 0.90 and 0.94 are exactly equal in every number the rule uses. 0.90 won only because it comes first in the list. It was also the setting before the comparison, so the result supports it but does not single it out.
- Three seeds are few. One failure at 0.92 or 0.96 can be chance.
- The sampled method failed with every discount after this short training. It might learn with other settings or more time.

The recorded results are three files in [phase_2/results](phase_2/results). A new run saves the same files in a new folder under `outputs/phase_2/` and leaves the recorded ones alone.

| File | Contents |
| --- | --- |
| `settings.json` | All settings of the run |
| `comparison.csv` | The 30 runs of the comparison |
| `confirmation.csv` | The six runs with new seeds |

## Save the rover charts

This trains both types with expected updates for 2,500 windows, as in the rover notebook, and saves the run in a new folder under `outputs/phase_2/`. It took about two minutes on the development computer. One such run is kept in [phase_2/results/rovers](phase_2/results/rovers).

```powershell
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python phase_2/rover_evidence.py
```

| File | Contents |
| --- | --- |
| `settings.json` | All settings of the run. The method is not a setting, because this command always uses expected updates. |
| `rover_curves.csv` | The numbers behind the training and lake charts, one row for every 50 windows |
| `rover_training.png` | Reward, collisions and exploration during training |
| `lake_entries.png` | How often each type entered a dry and a flooded lake, for every saved policy |
| `learned_moves.png` | The moves of the last policy in every situation it can reach |
| `discounts.png` | The recorded comparison. This chart needs no training. |

Reward and collisions are means per window since the row before. The first row describes the policy before training, so it has no means. The other columns count the entries of all rovers of one type in two test runs of 1,000 steps.

## Save the courier results and plots

This trains the courier again and saves the run in a new folder under `outputs/phase_2/`. Git ignores that folder, and an existing run is never replaced. One run is kept in [phase_2/results/courier](phase_2/results/courier), without `episodes.csv` and `q_table.npy`.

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

[config.json](phase_2/config.json) contains four required objects. The transport and rover sections define the grid, rewards and learning settings. The evaluation section sets the seeds, length, flip chances and minimum trips of the rover test. Its two progress settings define the shorter test of the comparison. The experiment section lists the discounts, seeds and training length to compare. The loader checks all four together. Invalid files and malformed settings raise `ConfigurationError`.

The training configuration requires a positive learning rate up to 1 and a discount below 1. Transport allows a zero discount. Rover training and its experiment grid use positive discounts. The courier test limit is 10 moves and training must stay below 20,000 episodes.

The shared grid keeps an agent in place when a move crosses a boundary. Transport supports eight directions. Rovers have four directions plus wait. The Q update uses the best future score supplied by the caller, which must be zero on delivery. Training can explore or break ties randomly. A frozen policy chooses the first highest-scoring action.

## Phase 3 — Four couriers

Four couriers share one neural network and learn to carry items from A to B without head-on collisions. No courier sees the others. [phase_3](phase_3) holds the environment, the network, the training, the test of all starts, the recorded results and the charts. [03_dqn.ipynb](03_dqn.ipynb) explains and shows all of it. [The Phase 3 design](docs/phase-3-plan.md) lists the rules and the decisions.

Phase 3 needs PyTorch, so it uses a second virtual environment. Create it once from the repository root.

```powershell
py -3.12 -m venv .venv-phase3
$python = (Resolve-Path .venv-phase3/Scripts/python.exe).Path
& $python -m pip install -r phase_3/requirements.txt -r phase_3/requirements-dev.txt
& $python -m pip check
```

Train the couriers from random weights and test every possible start. This takes about seven minutes. The training stops by itself before it reaches 1,500,000 steps, 4,000 collisions or 10 minutes. The test then plays 9,600 starts with three random turn orders each. The command fails unless at least 75% of the starts at B pass. The log shows the training totals and every score. The settings, the totals after every run, the scores and the verdict go into a new folder under `outputs/phase_3`. To train without the test, run `train_couriers.py` instead.

```powershell
$python = (Resolve-Path .venv-phase3/Scripts/python.exe).Path
Push-Location phase_3
try {
    & $python evaluate_couriers.py
    if ($LASTEXITCODE) { throw "Training or test failed" }
} finally {
    Pop-Location
}
```

**[All four couriers](phase_3/results/final/team_scores.csv)**. For each turn-order seed, all four couriers returned without a collision in 9,600 of 9,600 cases (100%). The slowest first return took 16 own moves. The 600 all-B and 600 all-A starts are subsets of these cases. Both passed in full. Run the joint evaluation near the end of the notebook to reproduce this table.

The [recorded run](phase_3/results/final) passed all 4,800 B starts in fewer than 25 own moves for each turn-order seed (501–503). The same held for A. These are three evaluations of one network trained from scratch with seed 17. Training used 64,000 actions, 795 collisions and 340.9 seconds. The limits here apply separately to each training run.

![Collisions, reward, deliveries and loss during the training](phase_3/results/notebook/training.png)

Both Phase 3 pictures on this page are charts of the saved notebook.

The [earlier comparison](phase_3/results/comparison) motivated keeping the discount at 0.8. It used the previous inputs and rewards. Running compare_discounts.py now tests the revised setup. The original six trials together exceeded the time and collision limits of a single run.

Open the notebook from the repository root. Do not run anything heavy next to it, because the training stops after nine minutes.

```powershell
$python = (Resolve-Path .venv-phase3/Scripts/python.exe).Path
& $python -m jupyterlab 03_dqn.ipynb
```

Run the checks from the repository root. The style checker is the one from Phase 2. One test runs the notebook again with a very short training. The full numbers in the saved notebook must equal the recorded run.

```powershell
$python = (Resolve-Path .venv-phase3/Scripts/python.exe).Path
$files = (Get-ChildItem phase_3 -Recurse -Filter *.py).FullName
Push-Location phase_2
try {
    & $python -m tests.style $files
    if ($LASTEXITCODE) { throw "Code checks failed" }
    & $python -m tests.style ../03_dqn.ipynb
    if ($LASTEXITCODE) { throw "Notebook checks failed" }
    Set-Location ../phase_3
    & $python -m pytest -q --cov --cov-config=../phase_2/coverage.ini --cov-report=term-missing
    if ($LASTEXITCODE) { throw "Tests or coverage failed" }
    & $python -m mypy --strict .
    if ($LASTEXITCODE) { throw "Type checks failed" }
} finally {
    Pop-Location
}
```

## Phase 4 — Pac-Man

Pac-Man collects all food in the maze of [the linked skeleton](https://github.com/hbokmann/Pacman/blob/e7a32a598e069e46fe200fe074a332a5d6f3ab33/pacman.py) while four ghosts walk on fixed routes. An A* search written for this task plans every move. It searches through cells and ticks, so it knows where each ghost will be. Nothing is learned here.

With the settings in [config.json](phase_4/config.json), Pac-Man eats all 209 dots in 324 moves and touches no ghost. The unit tests play this game again and check every move. The search always goes to the nearest safe food, so 324 moves are not proven to be the fewest.

[phase_4](phase_4) holds the maze, the ghosts, the search, the game and the demo. [The Phase 4 design](docs/phase-4-plan.md) explains them, with the 3 × 3 example that came first.

Phase 4 uses the environment from [Run the checks](#run-the-checks). Watch the whole game from the repository root. The window needs no key and closes by itself after about 40 seconds.

```powershell
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python phase_4/demo.py
```

To save the game as a GIF instead, add `--save`. No window opens then. The file goes into a new folder under `outputs/phase_4`. The picture [above](#results) was made this way.

```powershell
$python = (Resolve-Path .venv/Scripts/python.exe).Path
& $python phase_4/demo.py --save
```

Run the Phase 4 checks from the repository root. The style checker is the one from Phase 2.

```powershell
$python = (Resolve-Path .venv/Scripts/python.exe).Path
$files = (Get-ChildItem phase_4 -Recurse -Filter *.py).FullName
Push-Location phase_2
try {
    & $python -m tests.style $files
    if ($LASTEXITCODE) { throw "Code checks failed" }
    Set-Location ../phase_4
    & $python -m pytest -q --cov --cov-config=../phase_2/coverage.ini --cov-report=term-missing
    if ($LASTEXITCODE) { throw "Tests or coverage failed" }
    & $python -m mypy --strict .
    if ($LASTEXITCODE) { throw "Type checks failed" }
} finally {
    Pop-Location
}
```

## Milestones

1. Foundation — configuration, movement rules and tested Q-learning updates. [Pull request 1](https://github.com/Aveshek-Singha/phase2-q-learning/pull/1)
2. Transport — training, the test of all pairs, saved results, plots and the notebook. [Pull request 2](https://github.com/Aveshek-Singha/phase2-q-learning/pull/2)
3. Rover training — simultaneous movement, the shared lake and training of both types. [Pull request 3](https://github.com/Aveshek-Singha/phase2-q-learning/pull/3)
4. Rover test — a check of every reachable situation and long runs with the frozen policy. [Pull request 4](https://github.com/Aveshek-Singha/phase2-q-learning/pull/4)
5. Comparison and rover notebook — two update methods, five discounts, saved results and charts. [Pull request 5](https://github.com/Aveshek-Singha/phase2-q-learning/pull/5)
6. Evidence — recorded runs of both parts and this summary. The video walkthroughs are still to come. [Pull request 6](https://github.com/Aveshek-Singha/phase2-q-learning/pull/6)
7. Phase 3 training — the environment, the shared network and a training that stops before the limits. [Pull request 7](https://github.com/Aveshek-Singha/phase2-q-learning/pull/7)
8. Phase 3 test — all 9,600 starts, the comparison of two discounts and the recorded final run. [Pull request 8](https://github.com/Aveshek-Singha/phase2-q-learning/pull/8)
9. Phase 3 notebook — the charts, the learned routes, the layouts that fail and this summary. [Pull request 9](https://github.com/Aveshek-Singha/phase2-q-learning/pull/9)
10. Phase 4 search — the maze, the ghosts, A* through space and time and the whole game. [Pull request 10](https://github.com/Aveshek-Singha/phase2-q-learning/pull/10)
11. Phase 4 demo — the whole game in a window or as a GIF without a keyboard, and this summary. [Pull request 11](https://github.com/Aveshek-Singha/phase2-q-learning/pull/11)
