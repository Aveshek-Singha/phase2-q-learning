# Preparation and AI assistance

A private practice version of both Phase 2 tasks predates this repository. ChatGPT and Codex helped plan the design, write and revise Python modules and notebooks, run experiments, debug failures, check results and draft explanations.

## Foundation work

| Area | Assistance and verification |
| --- | --- |
| Planning | Codex reviewed the brief and practice notebook, drafted the design, README and disclosure, and prepared Git settings. |
| Runtime | Codex adapted the existing settings, configuration loader, validation rules and dependency lists. Tests covered grid dimensions, the episode cap and parameter types. |
| Shared functions | Codex adapted movement and Q-learning operations. Tests checked grid boundaries, terminal rewards, exploration, ties and frozen policies. |
| Checks | Codex adapted the test runner and source checker, added tests for their failure paths and shortened a docstring. |
| Corrections | Codex reproduced invalid input failures, added regression tests, improved error handling and learning parameter checks, and updated these documents. |

Codex ran the standard-library test suite, pytest with coverage, the source audit and strict type checks locally. These checks cover the foundation. No training or notebook execution took place in this branch. Private practice scores are excluded.

## Transport work

| Area | Assistance and verification |
| --- | --- |
| Foundation review | Claude reviewed the foundation before it was merged, reran its checks and found two style issues. |
| Style fixes | Claude corrected the spacing in the configuration loader, simplified the annotation check and added a test for it. |
| Environment | Claude adapted the private practice environment and wrote its tests. They cover walls, automatic pickup and delivery, overlapping locations, state numbers and invalid layouts. A finished path now stays unchanged, which the practice version did not guarantee. |

Claude ran both test runners, coverage, the source audit and strict type checks locally for this work.
