# Methods for Sustainable Programming (DA214A): my exercise repo

My repo for the modules *Test-Driven Development* and *Sustainable Programming*. It started as a copy of the course
template; this README is mine to change.

Start with [01 Lab environment](exercise/01-lab-environment.md), then [02 Get ready](exercise/02-get-ready.md). The
week plan and the deadlines are in Canvas.

| Directory or file | Contents |
|---|---|
| [`exercise/`](exercise/README.md) | The exercises, updated from the template |
| [`doc/`](doc/README.md) | Articles and reading instructions, updated from the template |
| `src/` | The code, a package per topic that one or more exercises work on (`src/dice/` is the first example) |
| `tests/` | The tests, one directory per package (`tests/dice/`) |
| `report.md` | My report for Assignment 3, copied from [`doc/report-template.md`](doc/report-template.md) when I start on it |
| `pyproject.toml` | The project: Python version, tools and their settings, the tasks for `uv run poe` |

## Commands

```bash
uv sync               # install Python and the tools, once and when pyproject.toml changes
uv run poe            # list the tasks
uv run poe check      # lint, format check and tests: run before you commit
uv run poe coverage   # the tests with code coverage
uv run poe metrics    # complexity and maintainability of the code in src/
uv run poe fix        # let ruff fix and format what it can
uv run python -m dice # run the example
```

`CLAUDE.md` (and `AGENTS.md`, which points to it) tells an AI assistant about this repo and how to help me learn.
