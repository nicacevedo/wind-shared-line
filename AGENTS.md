# Wind Shared Line: one project, separate repositories

This folder holds a single research project: wind–storage operators sharing a constrained grid connection, and how a budget-constrained monitor detects reserve or compliance violations. The work is split across separate git repositories, which sit side by side here.

## Layout

| Path | What it is | Git |
|---|---|---|
| `wargame/` | Generator–monitor experiments: 61 numbered scripts, a manuscript and a presentation | Own repo. Remote `subhamsaha1997/wargame`. |
| `colocated-wind-storage-wargame/` | Five wind farms sharing one export limit, using ERCOT data. `unified/` holds the unified formulation (`FORMULATION_v1.md`) and experiments e1–e7. | Own repo. Remote `alcohol-freeWhisky/colocated-wind-storage-wargame`. |
| `docs/` | Papers, slides, the final report and images (formerly the `Wind Shared Line/` folder) | Tracked by this parent repo |
| `archive/toy-surveilance-simulations/` | Older snapshot of the wargame code. Reference only; do not edit. | Own repo. Remote on github.mit.edu. Ignored by the parent. |

## Rules

- **Commit and push from inside each sub-repo** (`cd wargame` or `cd colocated-wind-storage-wargame`). The parent repo ignores both and never tracks their files.
- The parent repo tracks `CLAUDE.md`, `AGENTS.md`, `.gitignore`, `docs/`, `WargameOverfitVersion/`, `final-documents/` and `extra_references.md`. Remote: `nicacevedo/wind-shared-line` (private). `class_references/` (course slides) stays local.
- Before committing in a sub-repo, fetch and rebase on upstream changes, because collaborators push there.
- When an analysis uses more than one repo, record each repo's commit hash (`git -C <repo> rev-parse HEAD`) next to the result.
- Each sub-repo has its own Python environment and requirements. Don't share a `.venv` between them.

## Environments

- `colocated-wind-storage-wargame/`: `.venv` uses Homebrew Python 3.15. It copies the original working venv package-for-package, **not** `requirements.txt`. `requirements.txt` pins pandas 2.3.3, which cannot be built on Python 3.15, and lists cvxpy, highspy and clarabel, which the venv lacks. Run `.venv/bin/python -m pytest -q`; `pytest.ini` sets `pythonpath = code`. Known issue: `tests/test_design_matrix.py` and `tests/test_solvers.py` fail because `cvxpy` is not installed.
- `wargame/`: `.venv` uses Homebrew Python 3.15, from `requirements.txt` (numpy, scipy). Run `.venv/bin/python -m unittest discover -s tests`. Known issue: 3 plotting tests in `test_makefile.py` fail at the `make` figure step.
