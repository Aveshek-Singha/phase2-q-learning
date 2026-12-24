# Phase 2 — Q-learning on a grid

How can a courier learn to deliver an item, and how can two groups of rovers learn to share a lake safely?

[Assignment](https://freezing-mask-af3.notion.site/Practical-Assignment-37cd52f73f1a80dd9cfde4396ab2d31f#37cd52f73f1a813f9d78e55113a2d377) · [Design](docs/phase-2-plan.md) · [Preparation and AI use](docs/ai-use.md)

## Current status

The foundation includes typed settings, input validation, grid movement, action selection, Q-value updates and automated checks. A private practice version informed this work. This branch has no training loop, notebook or measured delivery results.

## Run the foundation checks

Use Python 3.12. From the repository root in PowerShell, create a virtual environment once and install the runtime and test dependencies.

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
    & $python -m pytest -q --cov --cov-config=coverage.ini --cov-report=term-missing
    if ($LASTEXITCODE) { throw "Tests or coverage failed" }
    & $python -m mypy --strict .
    if ($LASTEXITCODE) { throw "Type checks failed" }
} finally {
    Pop-Location
}
```

The two runners exercise the same tests. Coverage must reach 80%. It includes the style checker and source readers. Test cases and command-line entry points are excluded. The source checker flags function length, parameter count, missing annotations and selected style violations. Use typed functions for callbacks because Python lambdas cannot declare parameter or return types. Review behavior and naming manually too.

## Settings and behavior

[config.json](phase_2/config.json) contains four required objects. The transport and rover sections define the grid, rewards and learning settings. The evaluation and experiment sections reserve settings for later comparisons. The loader checks all four together. Invalid files and malformed settings raise `ConfigurationError`.

The training configuration requires a positive learning rate up to 1 and a discount below 1. Transport allows a zero discount. Rover training and its experiment grid use positive discounts. The courier test limit is 10 moves and training must stay below 20,000 episodes.

The shared grid keeps an agent in place when a move crosses a boundary. Transport supports eight directions. Rovers have four directions plus wait. The Q update uses the best future score supplied by the caller, which must be zero on delivery. Training can explore or break ties randomly. A frozen policy chooses the first highest-scoring action.

## Planned milestones

1. Foundation complete in this branch — configuration, movement rules and tested Q-learning updates.
2. Build the transport notebook and evaluate all start and pickup pairs.
3. Add simultaneous rover movement and training.
4. Test crossing safety and deliveries independently.
5. Compare settings and integrate the rover notebook.
6. Publish reproducible results, limitations and walkthroughs.
