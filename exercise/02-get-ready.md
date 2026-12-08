# 02 Get ready: your own exercise repo

You set up the repo you work in for both modules. You clone the course template, push it to a remote of your own,
install the tools, and run the tests, the linter and the code metrics on a small example. You also learn how to pull
new exercises from the template. At the end you write a test of your own and commit it.

## Background

The template is a small Python project that is already set up. It is split in two parts:

| The teacher updates (do not edit) | You write |
|---|---|
| `doc/`, `exercise/` | everything else: `src/`, `tests/`, your report, `README.md`, `CLAUDE.md`, `pyproject.toml` and the other config files |

The files you get in your part at the start are given once and never updated by the teacher, so they are yours to
change.

Your repo has two remotes:

- `upstream` is the template, where you pull new exercises and articles from. Since you never edit the teacher's
  files, a pull from `upstream` does not give you conflicts.
- `origin` is your own repo on GitHub, GitLab or a similar service. You push your work there. It is where the teacher
  looks at your work, and in the end where you hand in Assignment 3.

```mermaid
flowchart LR
  T[template<br>upstream] -- git pull upstream main --> L[your repo<br>on your computer]
  L -- git push --> O[your own remote<br>origin]
```

## Before you start

You need the tools from [01 Lab environment](01-lab-environment.md): a bash terminal (Git Bash on Windows), Git, uv,
and an account with an SSH key on GitHub or GitLab.

## 1. Clone the template

You are in the terminal, in the directory where you keep your course work. Clone the template into a directory named
`clean-code`, then rename its remote from `origin` to `upstream`, since it is where new material comes from:

```bash
git clone https://gitlab.com/mikael-roos/clean-code/exercise.git clean-code
cd clean-code
git remote rename origin upstream
git remote -v
```

`git remote -v` shows `upstream` and the address of the template.

## 2. Push to your own remote

1. Create a new, **empty** repo on GitHub, GitLab or a similar service. Do not add a README, `.gitignore` or licence;
   the template already has them.
2. Make sure the teacher can read it. A **public** repo is simplest. If you want it private, give the teacher read
   access; the user names are in Canvas.
3. Add it as `origin` and push. You are still in the root of your repo:

   ```bash
   git remote add origin <url-of-your-repo>
   git push -u origin main
   ```

4. Reload your repo in the browser: the template's files are now in it.

## 3. Install

You are in the root of your repo. Let uv install Python and the tools the project uses:

```bash
uv sync
```

This reads `pyproject.toml`, installs the Python version in `.python-version` if needed, creates the virtual
environment `.venv/` and installs the packages in it, at the exact versions in `uv.lock`. The `.venv/` directory is not
committed (see `.gitignore`); anyone who clones the repo runs `uv sync` instead.

## 4. Run the program and find its files

Start with what the code does: run the example program a few times.

```bash
uv run python -m dice
```

```text
You rolled: 6 5 4 4 4 = 23
```

It rolls a hand of five dice and prints them and their sum, and the result is different each time. Keep that in
mind: how do you write a test for code whose result you cannot know in advance? The tests in this repo show one
way.

Open the repo in your editor (`code .`) and accept the suggested extensions, Python and Ruff. Then find these:

- `src/dice/dice.py`: the example, two small classes `Die` and `Hand`. Note how the random generator is given to
  them from outside (`rng`): that is what makes random code testable.
- `src/dice/__main__.py`: the tiny program you just ran. Find the line that creates the `Hand`, and the line
  that prints.
- `tests/dice/test_dice.py`: the tests. `FixedRandom` is a stand-in for the random generator that returns the values
  the test asks for.
- `exercise/` and `doc/`: the exercises and articles. New ones arrive during the course.
- `CLAUDE.md` and `AGENTS.md`: context for an AI assistant (Claude Code, Codex, Copilot and others), so it helps you
  learn instead of writing your code. Read `CLAUDE.md` once; it is yours to change.

`-m dice` tells Python to run the package `dice` as a program, and a package runs its `__main__.py`. The file ends
with two lines you will see in many Python programs:

```python
if __name__ == "__main__":
    main()
```

A file that Python runs as a program gets the name `"__main__"`, so `main()` is called. A file that is imported, as
when a test imports it, gets its module name instead, here `dice.__main__`, and nothing runs until someone calls
`main()`.

Read `dice.py` and the test file through: they are short. The later exercises follow the same pattern: the code in a
package in `src/`, its tests in a directory in `tests/`, like `dice`. Several exercises in a row may work on the same
package. Every package in `src/` is installed in the virtual environment, so the tests and `python -m` find it.

## 5. Run the tests and the quality tools

Open `pyproject.toml` and look around:

- `[dependency-groups]` lists the tools: pytest, coverage, ruff, radon, complexipy and poe.
- `[tool.poe.tasks]` gives each tool a short name, a *task*.
- `[tool.pytest.ini_options]`, `[tool.ruff]` and the others are the settings of each tool.

List the tasks, then run the check:

```bash
uv run poe
uv run poe check
```

`uv run` runs a command inside the project's virtual environment, so you never need to activate it. `check` runs
three tasks, all of which should pass:

| Task | Tool | What it does |
|---|---|---|
| `uv run poe lint` | ruff | Finds errors and code smells: unused imports, bad names, too complex functions |
| `uv run poe format-check` | ruff | Checks that the code follows one format |
| `uv run poe test` | pytest | Runs every test in `tests/` |

Two more tasks measure the code:

```bash
uv run poe coverage   # the tests, and which lines and branches in src/ they run
uv run poe metrics    # complexity and maintainability of each function and file in src/
```

Look at the output for the package `dice`, the one you ran. Which of its files has no coverage at all, and why is
that acceptable? Which of its functions is the most complex? The other packages in `src/` belong to later exercises:
some have no tests yet, and a few functions are marked `FAILED` by complexipy, on purpose. That is code you will
improve, not an error in your setup. You learn what the numbers mean later in the course; for now, just see that they
are there.

When the checks find something, ruff can fix and format what it can:

```bash
uv run poe fix
```

The commands you need day to day are collected in [Tools](../doc/tools.md). Why these tools and not others, and why
the code is organised as it is, is explained in
[A Python project in 2026](../doc/python-project.md). Read it once you have the repo running.

## 6. Write a test of your own

You saw five dice each time you ran the program. A `Hand` has five dice by default, but no test says so. Add
one to `tests/dice/test_dice.py`:

```python
def test_hand_has_five_dice_by_default():
    assert len(Hand().dice) == 5
```

Run the tests of `dice`:

```bash
uv run pytest tests/dice -v
```

They pass. Now check that the test can fail: change the default `count` in `Hand.__init__` to `6` and run the tests
again, with the same command. The new test fails and pytest shows you why. Change it back and run them once more. A
test you have never seen fail might not test anything.

Then run the full check before you commit:

```bash
uv run poe check
```

## 7. Pull new material from the template

The teacher adds exercises and articles during the course. They arrive in `doc/` and `exercise/`, so leave those
alone:

- **Do not edit, move or delete** anything in `doc/` or `exercise/`. If you change a file there and the teacher
  changes it too, the pull stops with a merge conflict.
- **Want to take notes on an exercise?** Write them in a file of your own outside those directories, for example
  `notes.md` in the root.
- **Commit your own work before you pull**, so your changes and the teacher's come in as separate commits.

Pull from the root of your repo:

```bash
git pull upstream main
```

You get "Already up to date" if nothing is new. Later in the course you have commits of your own when you pull. Then
Git merges the new material with your work and makes a *merge commit*. It may open an editor with a message for it;
the message is fine as it is, so save and close the editor. In Vim, the default editor of Git Bash, type `:wq` and
press Enter. To skip the editor, pull like this:

```bash
git pull --no-edit upstream main
```

Push afterwards, so your remote has the new material too.

## Check and commit

Put your name in `README.md`, as a line `Name: ...` under the first heading, and commit it together with your
test:

```bash
git add README.md tests/dice/test_dice.py
git commit -m "Get ready: my own exercise repo and a first test"
git push
```

### Verify

- [ ] `git log` shows your commit on top of the template's history, and your remote in the browser shows it too.
- [ ] `git remote -v` shows `upstream` (the template) and `origin` (your own repo).
- [ ] `uv run poe check` passes, and `uv run poe coverage` and `uv run poe metrics` print their reports.
- [ ] You have seen your new test fail and pass.
- [ ] You can say which files you may edit, and why that keeps `git pull upstream main` free of conflicts.

<details>
<summary><code>git push</code> says "Permission denied (publickey)"</summary>

Your repo address is an SSH address, but your SSH key is not added to GitHub or GitLab. Add your key (see 01 Lab
environment), or switch to the HTTPS address:

```bash
git remote set-url origin <https-url-of-your-repo>
```

</details>

<details>
<summary><code>uv sync</code> fails to download Python or the packages</summary>

uv needs the internet the first time. Check your connection and run it again. Behind a proxy, set `HTTPS_PROXY`
before you run it.

</details>

<details>
<summary><code>ModuleNotFoundError: No module named 'dice'</code></summary>

The project is not installed in the virtual environment, or you run Python outside it. In the root of the repo,
install it, and run the code with `uv run`:

```bash
uv sync
uv run python -m dice
```

</details>

<details>
<summary><code>git pull upstream main</code> gives a merge conflict</summary>

You have edited a file the teacher also changed, one in `doc/` or `exercise/`. Take the teacher's version of that
file and finish the merge:

```bash
git checkout --theirs <file>
git add <file>
git commit
```

</details>

## Read more

- [A Python project in 2026: the tools and the structure we use, and why](../doc/python-project.md)
- uv, working on projects: https://docs.astral.sh/uv/guides/projects/
- pytest, get started: https://docs.pytest.org/en/stable/getting-started.html
- ruff, the linter and the formatter: https://docs.astral.sh/ruff/
- Poe the Poet, tasks in `pyproject.toml`: https://poethepoet.natn.io/
- Git remotes: https://git-scm.com/book/en/v2/Git-Basics-Working-with-Remotes
