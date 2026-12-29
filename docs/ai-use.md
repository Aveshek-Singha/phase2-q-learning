# Preparation and AI assistance

Private practice versions of both Phase 2 tasks, of Phase 3 and of Phase 4 predate this repository. ChatGPT and Codex helped plan the design, write and revise Python modules and notebooks, run experiments, debug failures, check results and draft explanations.

## Foundation work

| Area | Assistance and verification |
| --- | --- |
| Planning | Codex reviewed the brief and practice notebook, drafted the design, README and disclosure, and prepared Git settings. |
| Runtime | Codex adapted the existing settings, configuration loader, validation rules and dependency lists. Tests covered grid dimensions, the episode cap and parameter types. |
| Shared functions | Codex adapted movement and Q-learning operations. Tests checked grid boundaries, terminal rewards, exploration, ties and frozen policies. |
| Checks | Codex adapted the test runner and source checker, added tests for their failure paths and shortened a docstring. |
| Corrections | Codex reproduced invalid input failures, added regression tests, improved error handling and learning parameter checks, and updated these documents. |

Codex ran the standard-library test suite, pytest with coverage, the source audit and strict type checks locally. These checks cover the foundation. No training or notebook execution took place during the foundation work. Private practice scores are excluded.

## Transport work

| Area | Assistance and verification |
| --- | --- |
| Foundation review | Claude reviewed the foundation before it was merged, reran its checks and found two style issues. |
| Style fixes | Claude corrected the spacing in the configuration loader, simplified the annotation check and added a test for it. It later renamed several helper functions to start with a verb. |
| Environment | Claude adapted the private practice environment and wrote its tests. They cover walls, automatic pickup and delivery, overlapping locations, state numbers and invalid layouts. A finished path now stays unchanged, which the practice version did not guarantee. |
| Review fixes | Claude reviewed the environment and then made it reject unknown actions, renamed the reward function and replaced single-letter names in the rules and tests. A second review inserted deliberate faults to find weak tests. Claude then added tests for the move limit, seed, logged rewards and tie-breaking, and moved the rewards into the board that each layout carries. |
| Learning | Claude adapted the private practice training loop and policy test, simplified the training record and wrote new tests. They cover hand-worked Q updates, delivery, the training cap, the stopping rule and all 625 pairs. |
| Result check | Claude trained from an empty table and measured the results in the README. A separate script with its own environment and learning loop reproduced the same Q-table and routes. That script is not part of the repository. |
| Evidence | Claude adapted the private practice export and plotting code into smaller modules, redesigned the charts and wrote the tests. It inserted deliberate faults to check those tests and compared the files from two runs. |
| Notebook | Claude wrote the explanations and code cells of `01_transport.ipynb`, ran it from start to finish in a new kernel and added tests for the saved file. After a review it added the environment and training code to the notebook and a test that compares the saved text with a new run. The practice notebook was not reused. |

Claude ran both test runners, coverage, the source audit and strict type checks locally for this work.

## Rover training work

| Area | Assistance and verification |
| --- | --- |
| Environment | Claude adapted the private practice environment into smaller modules and wrote its tests. They cover simultaneous moves, collisions, water damage, launches and the order of rewards and lake flips. |
| Learning | Claude adapted the two update methods and the training loop, and wrote tests with values worked out by hand. |
| Review fixes | Repeated reviews by Claude found weak tests, repeated code, unnamed values and a long run without progress messages. Claude fixed them after approval and inserted deliberate faults to check the tests again. |
| Result check | Claude ran the full training with seed 17 for both methods and measured the counts in the README. Separate scripts with their own environment and learning rule reproduced the rover moves and, in short runs, the same Q-tables. Those scripts are not part of the repository. |
| Documents | Claude drafted the rover sections of the README, the plan and this disclosure. |

Claude ran both test runners, coverage, the source audit and strict type checks locally for this work. The author approved each step and made the commits.

## Rover evaluation work

| Area | Assistance and verification |
| --- | --- |
| Design | Claude proposed the two tests and the rules for passing after studying the private practice evaluation. The author approved the plan. |
| Test runs | Claude wrote the frozen simulation and the counts of lake entries, stays, crossings, detours and distance. The tests use short trips worked out by hand and scripted policies that cross safely, cross carelessly, go around, wait or take a needless loop. |
| Exact check | Claude wrote the search through every reachable situation and tests with good, wrong and stuck policies. |
| Review fixes | Repeated reviews by Claude found that a rover staying in the lake was not counted, that longer routes could pass and that some tests were too weak. Claude fixed them after approval and inserted deliberate faults to check the tests again. |
| Result check | Claude ran the training and test with seed 17 and measured the results in the README. Separate scripts with their own environment, route counts, search and verdict gave the same results. Those scripts are not part of the repository. |
| Documents | Claude drafted the evaluation sections of the README, the plan and this disclosure. |

Claude ran both test runners, coverage, the source audit and strict type checks locally for this work. The author approved each step and made the commits.

## Rover comparison and notebook work

| Area | Assistance and verification |
| --- | --- |
| Design | Claude proposed the comparison, the rule for choosing and the seeds. The author approved the plan before any run. |
| Comparison | Claude wrote the schedule, the ranking, the parallel runs and the saved tables, with tests that use very short training runs. |
| Results | Claude ran the experiment twice. All 36 runs gave the same results. A separate learner reproduced 13 of them. That script is not part of the repository. |
| Charts | Claude wrote the rover charts and checked their colors for color blindness. A separate script recomputed every plotted reward, collision and lake entry. |
| Notebook | Claude wrote the explanations and code cells of `02_rovers.ipynb`, ran it in a new kernel and extended the notebook tests to both files. The practice notebook was not reused. |
| Review fixes | Repeated reviews by Claude found definitions in the wrong files, missing settings beside the charts, repeated color meanings and weak tests. Claude fixed them after approval and inserted deliberate faults to check the tests again. |
| Documents | Claude drafted the new sections of the README, the plan and this disclosure. |

Claude ran both test runners, coverage, the source audit and strict type checks locally for this work. The author approved each step and made the commits.

## Submission evidence work

| Area | Assistance and verification |
| --- | --- |
| Recorded runs | Claude ran both parts again from a new clone of the main branch, chose the files to keep and wrote tests that tie them to the current code. The author approved the plan first. |
| Result check | Separate scripts checked all 625 courier cases against the movement and reward rules and recomputed the rover curves. Claude also compared the rover log with the tables in the README. Those scripts are not part of the repository. |
| Review fixes | Repeated reviews by Claude found an overlong test, weak checks of the rover log and curves, an outdated comment and negative conditions that the source checker missed. Claude fixed them after approval, extended the checker and inserted deliberate faults to check the tests again. |
| Documents | Claude drafted the results summary of the README and updated the plan and this disclosure. |

Claude ran both test runners, coverage, the source audit and strict type checks locally for this work. The author approved each step and made the commits.

## Phase 3 environment work

| Area | Assistance and verification |
| --- | --- |
| Design | Claude studied the assignment and the private practice version, proposed the rules, the rewards and the reading of unclear points and drafted the design. The author approved the plan. |
| Environment | Claude wrote the modules and tests again instead of copying the practice code. The rewards differ from the practice version, which charged extra for steps into a wall. |
| Review fixes | A review by Claude found a weak test, unclear errors for wrong requests, a missing test file and gaps in the design. Claude fixed them after approval. |
| Check | Claude wrote separate simulators and compared 144,000 random turns and 115,200 systematic moves with them. It also inserted 81 deliberate faults, and the tests found all of them. The simulators are not part of the repository. |

Claude ran pytest with coverage, the source audit and strict type checks locally for this work.

## Phase 3 network work

| Area | Assistance and verification |
| --- | --- |
| Trials | Claude compared four ways to describe the observation, and later a fifth, with a separate script. The plan lists all nine trials with their steps and collisions. |
| Learning | Claude wrote the encoding, the pending rewards, the replay memory, the network and the DQN update, with tests that use values worked out by hand. The practice code was not copied. It only suggested trying square roots and a discount of 0.8. |
| Check | A separate NumPy version of the network, the gradients and the optimizer gave the same weights after 200 updates, apart from rounding. Claude also inserted deliberate faults and strengthened the tests that missed some. That script is not part of the repository. |

Claude ran pytest with coverage, the source audit and strict type checks locally for this work.

## Phase 3 training work

| Area | Assistance and verification |
| --- | --- |
| Training | Claude wrote the random moves, the limits, the counts, the training loop and the tests. The tests use a clock that they control, so none of them waits for a real time limit. |
| Check | Claude wrote a second training loop with its own grid rules. After 4,000 steps the counts of every run, the loss and all weights were equal. Claude also inserted deliberate faults and strengthened the tests that missed some. |
| Review fixes | A review of the pull request by Claude found variables that changed inside loops, a type name with two meanings, an outdated comment and a missing explanation. Claude fixed them after approval. |
| Runs | Claude ran the full training five times. The plan lists the steps, the collisions and the time of each run. A separate script tested two of the networks. The scripts are not part of the repository. |

Claude ran pytest with coverage, the source audit and strict type checks locally for this work.

## Phase 3 test work

| Area | Assistance and verification |
| --- | --- |
| Test | Claude wrote the list of all starts, the frozen policy, the round trips, the scores and the verdict, with unit tests that use policies written by hand. |
| Check | A separate simulator with its own grid rules gave the same counts for two trained networks. Claude also inserted 82 deliberate faults. The unit tests missed four of them at first, so Claude added tests that find them. The simulator is not part of the repository. |
| Run | Claude ran the full training and test once with seed 17 and a discount of 0.9. The plan lists the result. |
| Comparison | Claude proposed the two discounts and the rule for the choice, and wrote the comparison and the saving of the results. It ran the six trainings and the final run. Claude inserted 45 deliberate faults into this part. The unit tests missed five of them at first, so Claude added tests that find them. |
| Review fixes | A review by Claude found repeated code, misplaced constants, an incomplete diagram and two cases that the rule for the choice did not cover. Claude fixed them after approval and repeated the final run. All 46 new deliberate faults were found. |
| Repetition | Claude trained the final run and three runs of the comparison again. All totals were equal, and the separate simulator gave the same counts as the saved tables. |

Claude ran pytest with coverage, the source audit and strict type checks locally for this work.

## Phase 3 notebook work

| Area | Assistance and verification |
| --- | --- |
| Notebook and charts | Claude wrote the charts, the notebook and its explanations, with tests of the plotted values. Claude ran the whole notebook from a fresh kernel. Its totals and scores equal the recorded run. |
| Failures | Claude found that the late trips come from 60 layouts in which the frozen policy gets stuck. A separate script with its own grid rules gave the same count. The script is not part of the repository. |
| Check | Claude inserted 46 deliberate faults into this part. The unit tests missed three of them at first, so Claude added tests that find them. |
| Summary | Claude wrote the Phase 3 summary in the README and speaking notes for the video. A test ties the two pictures to the saved notebook. |
| Review fixes | Reviews by Claude found a wrong sentence about the learned routes, a misplaced paragraph, a constant in the wrong module, an unnamed number and unclear names. Claude fixed them after approval. |
| Repetition | Claude repeated the final run after these fixes with the same totals and scores. A separate training loop and a separate simulator with their own grid rules also gave the same results. |
| Reward chart | Claude added the total reward to the training log and a chart of the reward per run. Claude trained the final run and ran the notebook again. All other totals and the scores stayed the same, and a separate count of the rewards agreed. |

Claude ran pytest with coverage, the source audit and strict type checks locally for this work.

## Phase 3 performance revision

OpenAI Codex reviewed the earlier failures, changed the input representation, action mapping, rewards and training schedule, updated tests and documentation, trained the network locally and evaluated all starting cases. The earlier Phase 3 notes above describe the baseline.

## Phase 3 joint evaluation

OpenAI Codex added the four-courier test, notebook section, result export and tests. This evaluation uses the same frozen policy and random turn orders as the first-courier test. It adds no training rewards, observations or action rules.

## Phase 3 review corrections

OpenAI Codex moved joint evaluation records into a dedicated module, removed mutable updates in the evaluator and rotation code, and added checks for every recorded seed and start group. The regression tests reject a quick-return share of exactly 95%.

## Phase 4 maze work

| Area | Assistance and verification |
| --- | --- |
| Design | Claude studied the assignment, the linked skeleton and the private practice version and drafted the design. A short trial script outside the repository showed that the plan can clear the maze. The author approved the plan. |
| Maze and ghosts | Claude wrote the modules and tests again instead of copying the practice code. A script copied the walls and routes from the skeleton into `maze.json`. |
| Check | Claude ran the unchanged skeleton with a stand-in for Pygame. The ghosts, the food and the steps of the player were equal. Claude also inserted 73 deliberate faults. The tests missed three at first. One of them changes nothing that Pac-Man or a ghost can notice, and a new test finds the other two. The scripts are not part of the repository. |
| Review fixes | A review by Claude changed the ghost routes in 188 ways and found that the tests missed 29 of them. It also found a test that proved nothing, a wrong method name and a missing reason in the design, a type that allowed changes and unclear names. Claude fixed them after approval. |

Claude ran pytest with coverage, the source audit and strict type checks locally for this work.

## Phase 4 search work

| Area | Assistance and verification |
| --- | --- |
| Search | Claude wrote A* and its tests on the 3 × 3 grid first. It then added the ticks, the contacts between moving actors, the check for traps and the limits. The practice code was not copied. |
| Check | Claude compared the contacts and the plans of a whole game with separate code and found no difference. It also inserted 65 deliberate faults. The tests missed eight at first. Three of them do not change any result, and new or stricter tests find the other five. One old test had proved nothing. The review also found numbers in the plan that came from an early trial. They were measured again with the final code and corrected. The scripts are not part of the repository. |
| Review fixes | A second review by Claude found that the described rule for the estimate was not enough for a search that never opens a closed node again. The estimate of this project meets the full rule, which a new test now checks. The review also found limits without an upper bound, a missing arrow in the diagram, repeated test code and a constant in the wrong module. Claude fixed them after approval and inserted five more deliberate faults, which the tests all found. |

Claude ran pytest with coverage, the source audit and strict type checks locally for this work.

## Phase 4 game work

| Area | Assistance and verification |
| --- | --- |
| Game | Claude wrote the module that plans and moves until no food is left, its tests and the short Phase 4 section in the README. |
| Check | Claude sent the moves of the whole game as key presses to the unchanged skeleton with a stand-in for Pygame. The skeleton counted all dots and reported a win. Claude also inserted 24 deliberate faults into the game and its settings. The tests missed three at first. One showed that the longest game could run one tick too long, which Claude fixed with a test. One led to simpler code. The third changes nothing, because all ghosts are known for the same number of ticks. The scripts are not part of the repository. |

Claude ran pytest with coverage, the source audit and strict type checks locally for this work.

## Phase 4 demo work

| Area | Assistance and verification |
| --- | --- |
| Demo | Claude wrote the demo script, its modules and tests. The shapes were drawn again and do not come from the skeleton. |
| Check | Claude compared the pictures of the saved file with the played game. Every dot that no actor covers was right at all 325 ticks. Claude also opened the real window, pressed keys in it and closed it early. Of 71 deliberate faults, the tests missed eight at first. One of them changes nothing, and stricter tests find the other seven. The scripts are not part of the repository. |
| Review fixes | A review by Claude found a type in the module of constants, unnamed numbers, an import that hid type errors, a different log format, a log line with the full folder path, an unclear name, a window with buttons and keys that could close it, a long wait without a message and outdated comments. Claude fixed them after approval and inserted 18 more faults. The tests missed two at first and now find all of them. |
| Summary | Claude wrote the demo part of the README and speaking notes for the video. |

Claude ran pytest with coverage, the source audit and strict type checks locally for this work.

## Phase 4 review and corrections

OpenAI Codex reviewed the Phase 4 implementation against the assignment. It replaced mutable A* search state and the game loop with immutable snapshots, made maze exits and window settings read-only, and isolated the demo's import path in a child process. Matplotlib still updates its own display objects. The game state stays separate from those updates.

Codex added a bounded cache for exact contact calculations, simplified the food, wall and ghost checks, updated the tests and revised the design notes. Local verification included the source audit, strict type checks, pytest with coverage and a comparison of all 325 game states against the earlier run. The comparison checks the position and remaining food at each tick.

## Phase 6 — Backend design prompt

OpenAI Codex drafted the plan, prompt and README entry. GPT-6.3-Astra generated the tool library blueprint from the six inputs shown in the example. After removing the prompt's line limit, Codex repeated all six trials in independent chats and condensed the new library response for the worked example. It clarified checkout retries, return locking and permissions.

The trials covered a tool library, a personal journal, a missing idea, conflicting hosting constraints, a public catalogue and an attempt to override the requested format. Codex checked Markdown rendering, links and sample data. The example describes a proposed backend. No service was deployed or tested.

## Phase 8 — CLI self-update design

OpenAI Codex helped prepare the private design, draft the mind map and runbook, and revise the installation, recovery and reflection documents. The outline and XMind map were opened for the candidate to inspect.

Codex ran Windows checks with disposable Python wheels to exercise installation, activation, rollback and repair. It also checked a public GitHub release download and its SHA-256 digest. The [verification log](../phase_8/verification-log.md) records those results and their limits. The candidate has yet to report independent test results, as recorded in the [reflection](../phase_8/reflection.md).

## Phase 9 — Leafmark Chrome extension

OpenAI Codex assisted with the implementation, documentation and testing. See the [Phase 9 AI declaration](../phase_9/docs/ai-use.md) for the scope of assistance and the distinction between simulated and live checks.
