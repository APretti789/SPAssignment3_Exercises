# Tools: the commands you need

A reference for the tools in your repo: uv, poe, pytest, ruff, the metrics and Git, ordered by what you want to do.
Keep it open while you work. *Why* we use these tools is in
[A Python project in 2026](python-project.md); how to write tests is in [Unit testing with pytest](unit-testing.md).

Every command is run in a bash terminal (Git Bash on Windows), in the root of your repo, the directory with
`pyproject.toml`.

## The daily loop

```bash
git pull --no-edit upstream main   # new exercises and articles (commit your own work first)
uv sync                            # only needed after a pull that changed pyproject.toml or uv.lock
uv run poe test                    # while you work, often
uv run poe check                   # before every commit: lint, format check, tests
git add <files>
git commit -m "What changed and why"
git push
```

## uv: Python, the environment and the packages

### Run things

| Command | What it does |
|---|---|
| `uv sync` | Install Python (if needed), create `.venv/` and install the packages at the versions in `uv.lock` |
| `uv run <command>` | Run a command inside the project's environment, for example `uv run pytest` |
| `uv run python -m dice` | Run a package that has a `__main__.py` |
| `uv run python` | A Python prompt where the project's packages can be imported |

`uv run` syncs the environment first if it is out of date, so after a pull it usually just works. You never need to
activate `.venv/` by hand.

### Which Python and which environment?

Inside the repo, `uv run` always uses the project's own `.venv/`, with the Python version in `.python-version`
(3.13). Outside a project, `uv run python` gives a plain Python without the project's packages. Check what you get:

```bash
uv run python -c "import sys; print(sys.version); print(sys.prefix)"
```

The second line should end in `.venv` inside your repo. `uv python list` shows the Python versions uv knows about,
and `uv python install 3.13` installs one.

**Activating the environment is optional.** The classic way is to activate `.venv/` (`source .venv/bin/activate`,
or `source .venv/Scripts/activate` in Git Bash on Windows) and then type `pytest` or `python` directly. VS Code may
do it for you in its terminal: the prompt then starts with `(clean-code-exercise)`. It is the same environment, so
both ways work. This course writes `uv run` everywhere, since it works the same in every terminal, whether you
remembered to activate or not, and keeps the environment in step with `uv.lock`.

### Add and remove packages

```bash
uv add requests             # a package the program needs: [project] dependencies
uv add --dev hypothesis     # a package only the developers need: [dependency-groups] dev
uv remove requests          # remove it again
```

Each of these updates `pyproject.toml` and `uv.lock` and installs the change. Commit both files, so that everyone
gets the same versions. Never use `pip install` in the project: uv does not know about what pip installs, and the
next `uv sync` removes it.

### Update the versions

```bash
uv lock --upgrade-package ruff   # one package to its newest allowed version
uv lock --upgrade                # every package
uv sync
```

Run `uv run poe check` afterwards: a new version of a tool may find new things.

## poe: the tasks

`uv run poe` lists the tasks. They are defined in `[tool.poe.tasks]` in `pyproject.toml`:

| Task | What it runs | When |
|---|---|---|
| `test` | `pytest` | While you work |
| `coverage` | `pytest --cov --cov-report=term-missing` | To see what the tests do not run |
| `lint` | `ruff check` | Part of `check` |
| `format` | `ruff format` | Format all the code |
| `format-check` | `ruff format --check` | Part of `check` |
| `fix` | `ruff check --fix`, then `ruff format` | When `check` complains about style |
| `check` | `lint`, `format-check`, `test` | Before every commit |
| `metrics` | `radon cc`, `radon mi`, `complexipy` | To measure the code, before and after a change |

Arguments after the task name are passed on to the command: `uv run poe test -x -k total`.

To add a task of your own, add a line to `[tool.poe.tasks]`, for example:

```toml
dead-code = { cmd = "vulture src", help = "Find code that is never used" }
```

(after `uv add --dev vulture`). Then `uv run poe dead-code`.

## pytest: the tests

```bash
uv run pytest                                # all tests
uv run pytest tests/dice                     # one directory
uv run pytest tests/dice/test_dice.py        # one file
uv run pytest tests/dice/test_dice.py::test_die_has_six_sides_by_default   # one test
uv run pytest -k total                       # tests whose name contains "total"
uv run pytest -x                             # stop at the first failure
uv run pytest -v                             # one line per test
uv run pytest --lf                           # only the tests that failed last time
uv run pytest -s                             # show what the code prints
uv run pytest --pdb                          # stop in the debugger where a test fails
```

## Coverage

```bash
uv run poe coverage                          # per file, with the lines that never ran
uv run pytest --cov --cov-report=html        # a report in htmlcov/index.html, line by line
```

Open `htmlcov/index.html` in a browser: red lines never ran, yellow lines are branches where only one side ran. The
`htmlcov/` directory is ignored by Git.

## ruff: lint and format

```bash
uv run ruff check                  # find problems
uv run ruff check --fix            # fix those that can be fixed safely
uv run ruff format                 # format the code
uv run ruff rule B006              # explain a rule, by its code
```

Each problem has a code, such as `F401` (unused import) or `C901` (too complex). `uv run ruff rule <code>` or the
[list of rules](https://docs.astral.sh/ruff/rules/) explains it.

When a rule is wrong for one line, and only then, silence it on that line with the code and a reason:

```python
from .dice import Die  # noqa: F401 - re-exported for the users of the package
```

If you find yourself silencing a rule often, discuss it with your group and change `[tool.ruff.lint]` instead, so
the decision is visible in one place.

With the Ruff extension in VS Code, problems are underlined as you type and the file is formatted when you save.

## The metrics

```bash
uv run poe metrics                         # everything in src/
uv run radon cc --show-complexity src/dice # cyclomatic complexity per function, A to F
uv run radon mi --show src/dice            # maintainability index per file, 0 to 100
uv run complexipy src/dice                 # cognitive complexity per function
```

complexipy marks a function whose cognitive complexity is above 15, its default limit, as `FAILED`. In
`uv run poe metrics` that is a finding to read, not an error: the task measures the code, it does not stop you.

Measure before you change the code, save the output, and measure again afterwards; that is how you show an
improvement in Assignment 3. For example: `uv run poe metrics > metrics-before.txt`.

## Git: the remotes

| Command | What it does |
|---|---|
| `git remote -v` | Show the remotes: `upstream` (the template) and `origin` (your repo) |
| `git pull --no-edit upstream main` | New exercises and articles from the template |
| `git push` | Your commits to your own repo |
| `git status` | What is changed, staged or new |
| `git log --oneline -10` | The last ten commits |
| `git diff` | What you changed and not yet staged |

Commit your own work before you pull from `upstream`, and never edit `doc/` or `exercise/`. See
[02 Get ready](../exercise/02-get-ready.md) for why. More, also on branches and merge requests in a group:
[Git: the commands we use, and working in a group](git.md).

## When something goes wrong

<details>
<summary><code>ModuleNotFoundError: No module named 'dice'</code> (or another of your packages)</summary>

You run Python outside the project's environment, or the project is not installed in it. Run `uv sync` in the root
of the repo, and run the code with `uv run`, for example `uv run python -m dice`. Running a file by its path,
`python src/dice/__main__.py`, does not work in the src layout.

</details>

<details>
<summary>A new package in <code>src/</code> cannot be imported</summary>

Check that the directory has an `__init__.py` (it may be empty) and run `uv sync` once, so the new package is
installed.

</details>

<details>
<summary><code>ModuleNotFoundError</code> for a tool or a library, such as <code>pytest</code></summary>

It was installed with `pip`, or the environment is out of date. Add it with `uv add --dev <package>` (or `uv add` if
the program needs it) and run `uv sync`.

</details>

<details>
<summary>The environment is broken, or strange errors after changing Python version</summary>

`.venv/` can always be thrown away and created again; nothing of yours is in it:

```bash
rm -rf .venv
uv sync
```

</details>

<details>
<summary>VS Code underlines imports as missing, but <code>uv run</code> works</summary>

VS Code uses another Python. Press Ctrl+Shift+P (Cmd+Shift+P on macOS), choose *Python: Select Interpreter* and pick
the one in `.venv`. Run `uv sync` first if it is not in the list.

</details>

<details>
<summary><code>uv run poe check</code> fails on format, but the code looks fine</summary>

The formatter has its own opinion on line breaks and spaces. Run `uv run poe fix`, look at what changed with
`git diff`, and commit.

</details>

<details>
<summary><code>uv: command not found</code></summary>

uv is installed but not on your `PATH` in this terminal. Close the terminal and open a new one. If that does not
help, see [01 Lab environment](../exercise/01-lab-environment.md).

</details>

<details>
<summary><code>git pull upstream main</code> stops with a merge conflict</summary>

You have changed a file in `doc/` or `exercise/` that the teacher also changed. Take the teacher's version and finish
the merge, see [02 Get ready](../exercise/02-get-ready.md).

</details>

## Read more

- uv, working on projects: https://docs.astral.sh/uv/guides/projects/
- uv, managing dependencies: https://docs.astral.sh/uv/concepts/projects/dependencies/
- Poe the Poet, defining tasks: https://poethepoet.natn.io/tasks/index.html
- pytest, how to invoke it: https://docs.pytest.org/en/stable/how-to/usage.html
- ruff, the rules: https://docs.astral.sh/ruff/rules/
- ruff, error suppression: https://docs.astral.sh/ruff/linter/#error-suppression
- radon, its commands: https://radon.readthedocs.io/en/latest/commandline.html
- complexipy: https://github.com/rohaquinlop/complexipy
