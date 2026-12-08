# A Python project in 2026: the tools and the structure we use, and why

Your exercise repo and the repo for Assignment 2 are set up the same way. This article explains the choices: which
tools, how the code is organised, and the reasons. It also tells you what the alternatives are, since you will meet
them in other projects and in older tutorials.

Python has long been known for having many ways to set up a project and no clear answer to which is best. That has
changed a lot in the last few years. The packaging standards settled on one configuration file, `pyproject.toml`,
and a few tools became so much faster or simpler than the old ones that most new projects now pick them. What
follows is that common ground, plus a few choices we made for the course.

## The short version

| Need | We use | It replaces |
|---|---|---|
| Configuration of the project and every tool | `pyproject.toml` | `setup.py`, `setup.cfg`, `requirements.txt`, `.flake8`, `.pylintrc`, `.coveragerc` and more |
| Python version, virtual environment, packages | uv | installing Python by hand, `venv`, `pip`, `pip-tools`, Poetry, pyenv |
| Exact versions for everyone | `uv.lock` (committed) | `requirements.txt` with pinned versions |
| Tests | pytest | `unittest` (still works, pytest runs those tests too) |
| Code coverage | coverage.py, through pytest-cov | the same, run by hand |
| Lint and format | ruff | flake8, pylint (partly), isort, black, pyupgrade |
| Code metrics | radon, complexipy | SonarQube and similar services |
| Short commands for all of this | poethepoet (`uv run poe <task>`) | a `Makefile` |
| Code organisation | src layout: `src/<package>/` and `tests/<package>/` | the code directly in the root (flat layout) |

## One file: `pyproject.toml`

`pyproject.toml` is the standard configuration file for a Python project (PEP 518 and PEP 621). It holds:

- `[project]`: the name, the version, the Python versions it supports and the packages it needs to run.
- `[dependency-groups]`: packages only the developers need, such as pytest and ruff (PEP 735, 2024). They are
  installed in your environment but are not part of the program you would ship.
- `[build-system]`: how the project is built and installed (here setuptools).
- `[tool.<name>]`: the settings of each tool. pytest, coverage, ruff and poe all read their settings from here.

Before, each tool had its own file in the root. Now one file tells you how the project is set up, and a change to the
setup is a change to one file.

## uv: Python, the environment and the packages

A Python project needs three things on your computer: the right Python version, a *virtual environment* (a
directory, `.venv/`, with the project's own packages, separate from every other project), and the packages at the
right versions. The classic way is three tools: install Python yourself, `python -m venv .venv`, activate it, then
`pip install -r requirements.txt`. Each step differs a little between Windows, macOS and Linux, and it is easy to run
the wrong Python or forget to activate the environment.

uv does all three. `uv sync` reads `.python-version` and `pyproject.toml`, installs that Python if it is missing,
creates `.venv/` and installs the packages at the versions in `uv.lock`. `uv run <command>` runs a command inside the
environment, so you never activate it by hand. It is also very fast, which matters more than it sounds: a tool you do
not have to wait for is a tool you use.

**The lock file.** `pyproject.toml` says which packages you need and roughly which versions (`pytest>=8.4`).
`uv.lock` records the exact versions that were installed, for every package and every package they in turn depend
on. It is committed, so everyone in a group runs the same versions and "it works on my computer" is no longer an
excuse. `uv lock --upgrade` updates it when you want newer versions.

**Alternatives you will meet.** Plain `pip` with `venv` and a `requirements.txt` is still everywhere, and works.
Poetry, PDM and Hatch also manage projects with `pyproject.toml` and lock files; Poetry was the common choice for a
few years. Conda is common in data science, where packages with C and Fortran code are installed from its own
repository. uv is newer (2024) and has quickly become the default for new projects, mainly because it is one tool
that also installs Python, and because of its speed.

## The src layout

There are two common ways to place the code:

```text
flat layout                     src layout (we use this)
.                               .
├── dice/                       ├── src/
│   ├── __init__.py             │   └── dice/
│   └── dice.py                 │       ├── __init__.py
├── tests/                      │       └── dice.py
│   └── test_dice.py            ├── tests/
└── pyproject.toml              │   └── dice/
                                │       └── test_dice.py
                                └── pyproject.toml
```

In the flat layout, Python finds `dice` because it happens to be in the current directory. The tests then run against
whatever is in the directory, which may not be what an installed program would see: a file that is missing from the
package, or a package that only works when you start from the root. In the src layout, the code is not importable
until it is *installed* (here: by `uv sync`, as an editable install, so your changes take effect at once). The tests
then use the code the same way a user of it would. The Python Packaging User Guide and pytest's own guide both
describe the src layout as the safer choice, and it is the common choice for new projects.

**Tests outside the package.** The tests are in `tests/`, beside `src/`, not inside the package. They are not part of
the program, and keeping them apart makes that clear. `tests/` mirrors `src/`: the tests of `src/dice/` are in
`tests/dice/`. pytest runs with `--import-mode=importlib`, which pytest recommends for new projects, so two test
files with the same name in different directories do not clash.

**Many packages in one repo.** A real project usually has one package in `src/`. The exercise repo is a collection
of small exercises, so it has one package per exercise; setuptools finds and installs all of them
(`[tool.setuptools.packages.find]`). The repo for Assignment 2 has one package, the game.

**Running the code.** A package with a `__main__.py` runs with `uv run python -m dice`. Running a file by its path,
`python src/dice/__main__.py`, does not work in the src layout, since the file's own directory is then the start of
the search for imports. `-m` is the way to run code that lives in a package.

## pytest and coverage

pytest is the de facto standard for tests in Python. A test is a plain function whose name starts with `test_`, and
you check with a plain `assert`: when it fails, pytest shows the values on both sides. Fixtures (shared setup),
`pytest.raises`, `monkeypatch` and parametrised tests cover what you need in this course. The standard library's
`unittest` is the older alternative, in the style of JUnit, with test classes and `self.assertEqual`. It still works,
and pytest runs `unittest` tests too; some of the recorded themes use it.

coverage.py measures which lines and branches of `src/` the tests run. pytest-cov runs it as part of pytest
(`uv run poe coverage`). We measure *branch* coverage, which also tells you when only one side of an `if` was tested.
Coverage shows what is not tested; a high number does not show that the tests are good, only that the code ran.

## ruff: lint and format

A *linter* reads the code without running it and finds errors and code smells: an unused import, a variable that is
never used, a name that breaks the naming conventions, a function that is too complex. A *formatter* rewrites the
code to one consistent style, so that no one has to discuss where the spaces go and diffs only show real changes.

ruff does both, and implements the rules of many older tools: pycodestyle and pyflakes (which together were flake8),
isort (import order), pep8-naming, pyupgrade (modern syntax), flake8-bugbear (likely bugs), and more. The formatter is
compatible with black. Before ruff, a project typically ran four or five tools with as many configuration files;
ruff is one tool, configured in `pyproject.toml`, and fast enough to run on every save in the editor.

The rules we turn on are in `[tool.ruff.lint]`, each group with a letter code. `C90` is McCabe complexity: a function
with more than 10 paths through it is reported. **pylint** is still used and finds some things ruff does not, since it
analyses the code more deeply, but it is slower and noisier; we leave it out.

## radon and complexipy: measuring the code

Part of the course is to measure code before and after you change it. `uv run poe metrics` runs:

- **radon cc**: *cyclomatic complexity* per function, the number of independent paths through it (McCabe, 1976),
  graded A (simple) to F. It says roughly how many tests a function needs to cover every path.
- **radon mi**: the *maintainability index* per file, a number from 0 to 100 computed from complexity, size and the
  number of operators and operands (Halstead). It is an old and debated measure; use it to compare versions of the
  same code, not as a verdict.
- **complexipy**: *cognitive complexity* per function (SonarSource, 2017). Where cyclomatic complexity counts paths,
  cognitive complexity tries to measure how hard the code is for a person to read: nesting costs more, a flat
  sequence of cases costs less. It is the measure SonarQube uses, without needing a SonarQube server.

Services such as SonarQube and Code Climate give the same kinds of numbers in a web dashboard. They need a server or
an account; the tools here run on your computer in a second, which makes it easy to measure after every change.
Other tools you may try: **vulture** finds dead code, **bandit** finds common security problems, **mutmut** runs
*mutation testing* (it changes your code on purpose and checks that some test fails; on Windows it needs WSL), and
**wily** follows the metrics through your Git history.

## Poe: one short command per task

The tools have many options, and you do not want to remember them. The tasks in `[tool.poe.tasks]` give each command
a short name: `uv run poe check` runs ruff and pytest, `uv run poe metrics` runs the measurements, and `uv run poe`
lists them all. A new member of a group can see in one place how the project is tested and measured.

The classic tool for this is `make` with a `Makefile`, which you may have used before. It is not installed on Windows
(Git Bash does not have it), and its syntax is unforgiving. Poe the Poet reads its tasks from `pyproject.toml`, is
installed by `uv sync` like the other tools, and works the same everywhere. Other options are nox and tox (which can
also test several Python versions) or just a section of commands in the README.

## What we leave out, for now

A professional project often adds a few more things. They are good ideas, but not needed to learn what the course is
about:

- **Type checking** with mypy or pyright. The example code has type hints, and a type checker would check them.
- **pre-commit**, which runs the checks automatically before every commit.
- **Continuous integration** (GitLab CI, GitHub Actions), which runs `uv run poe check` on every push.
- **Documentation** generated from the docstrings, with Sphinx, MkDocs or pdoc.

## Read more

- Python Packaging User Guide, src layout vs flat layout:
  https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/
- Python Packaging User Guide, writing your `pyproject.toml`:
  https://packaging.python.org/en/latest/guides/writing-pyproject-toml/
- PEP 735, dependency groups: https://peps.python.org/pep-0735/
- pytest, good integration practices: https://docs.pytest.org/en/stable/explanation/goodpractices.html
- Scientific Python Development Guide, a thorough and current guide to project setup (not only for science):
  https://learn.scientific-python.org/development/
- uv: https://docs.astral.sh/uv/
- ruff, and the rules it implements: https://docs.astral.sh/ruff/rules/
- coverage.py: https://coverage.readthedocs.io/
- radon, its metrics explained: https://radon.readthedocs.io/en/latest/intro.html
- complexipy: https://github.com/rohaquinlop/complexipy
- G. Ann Campbell, *Cognitive Complexity* (SonarSource): https://www.sonarsource.com/docs/CognitiveComplexity.pdf
- Poe the Poet: https://poethepoet.natn.io/
