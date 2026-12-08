# 09 Assignment 3: get started with the quiz

Assignment 3 asks you to take a piece of poorly written code, put it under test, refactor it and measure it before and
after. This exercise gives you that code, a quiz game for the terminal, and takes you through the first steps: you play
it, read it, measure it and mark where you start, and write your first characterisation test. The rest is the
assignment, and your own work.

## Background

The quiz was written over a weekend, for a quiz night at the student pub. It works, mostly. It has no tests, it
reads from the keyboard and prints as it goes, it shuffles the questions with `random`, it times your answers with
the clock, and it keeps a highscore list in a file. Everything that makes code hard to test is in it, along with most
of the smells from 07. That is on purpose: you have seen each problem before, one at a time, and now you meet them
together, as you would in real code.

You have the tools for every part of it:

| What you do in Assignment 3 | Where you practised it |
|---|---|
| Characterisation tests from the outside, with `monkeypatch` and `capsys` | [06 Testing hard-to-test code](06-hard-to-test-code.md), steps 3 to 5 |
| Seams: pass in input, output, the random generator and the clock | 06, steps 7 to 9 |
| Refactor in small, named steps, one commit each | [07 Refactoring in small steps](07-refactoring.md) |
| Measure before and after, at two tags, and read the numbers | [08 Measure the code](08-measure.md) |

The order is the one from 06: tests first, from the outside, so that you dare to change the code; then seams, then
the refactorings.

## Before you start

You have done 08, and your work is committed. Pull the new material, which includes the code:

```bash
git pull --no-edit upstream main
uv sync
```

The code is a new package, `src/quiz/`, with no tests. Like the receipt in 07 it is yours from now on: the template
never changes it again.

## 1. Play it

```bash
uv run python -m quiz
```

Play a few games: one in a category, one in all of them (press Enter), one where you use the 50/50 joker. Look at
`highscores.json`, which the game writes in the directory you run it from. It is in `.gitignore`, so it stays out of
your commits.

Then play like a tester rather than a player. Try the inputs a player should not give, or might: an empty answer, two
letters, a lowercase letter, a category written as the game shows it. The code has at least two bugs. Write down
what you find, but **do not fix anything yet**. A refactoring keeps the behaviour as it is, bugs included; fixing a
bug changes the behaviour, so it is a step of its own, with a test that shows the bug first. Kent Beck's two hats,
from 07.

## 2. Read it

Read `src/quiz/quiz.py` from top to bottom, and `src/quiz/questions.json`. Make two lists, as in 06 and 07:

- **What makes it hard to test?** For each thing, write down how a test could get around it today, from the
  outside, and which seam would make it easier later. Think of the keyboard and the screen, the random order, the
  clock, the file, the date, and the variables at the top of the module.
- **Which smells does it have?** Name each one with the names from 07, with the line. Look for every kind from the table
  in 07 (not every kind is there), and one more: a function that does several unrelated things (*mixed
  responsibilities*).

These lists are the start of *9 My own refactoring* in your report, and your plan for the refactoring. Keep them,
for example as notes in `report.md`.

Run the check:

```bash
uv run poe check
```

It passes: the linter does not see what you just found.

## 3. Measure, and mark where you start

Measure the code as it is, with the same function as in 08, now for the quiz:

```bash
measure() {
    uv run radon cc --show-complexity --average src/quiz
    uv run radon mi --show src/quiz
    uv run radon raw --summary src/quiz
    uv run complexipy --ignore-complexity src/quiz
    uv run ruff check src/quiz
    uv run pytest tests --cov=quiz --cov-branch --cov-report=term
}
mkdir -p metrics
measure > metrics/a3-before.txt 2>&1
```

There are no tests of the quiz yet, so pytest runs the other tests, and coverage warns that *Module quiz was never
imported* and reports no data: there is no line for `quiz.py`, which means its coverage is 0 %, the first number in
your table. Which functions have the highest cyclomatic and
cognitive complexity? Does that match what you found when you read the code?

Commit the measurements, and tag the commit. It has the code exactly as you got it, so the tag marks where your work
starts, and anyone can repeat the measurement there:

```bash
git add metrics/a3-before.txt
git commit -m "Quiz: measurements before the refactoring"
git tag a3-before
git push
git push origin a3-before
```

The assignment asks for this tag, `a3-before`, and its pair `a3-after` when you are done.

## 4. A first characterisation test

Create `tests/quiz/test_characterisation.py` with a harness like the one in 06. The quiz needs more stand-ins
than Pig did:

```python
"""Characterisation tests for the quiz: they pin down what the game does today, bugs and all."""

import contextlib
import io

import pytest

from quiz.quiz import main


@pytest.fixture
def play(monkeypatch, capsys, tmp_path):
    """Return a function that plays the quiz with the answers, and returns the output."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("random.shuffle", lambda items: None)
    monkeypatch.setattr("random.sample", lambda items, k: items[:k])
    ticks = iter(range(0, 10_000, 2))
    monkeypatch.setattr("time.time", lambda: next(ticks))

    def run(*answers: str) -> str:
        monkeypatch.setattr("sys.stdin", io.StringIO("".join(f"{a}\n" for a in answers)))
        with contextlib.suppress(EOFError):
            main()
        return capsys.readouterr().out

    return run
```

What each stand-in does, and the rest of the harness:

- `monkeypatch.chdir(tmp_path)` runs the test in a new, empty directory that pytest makes for it, so the game writes
  its `highscores.json` there, and each test starts with no highscores.
- `random.shuffle` does nothing, so the questions and their options come in the order of `questions.json`, and the
  test knows which letter is right. `random.sample`, which the joker uses, takes the first ones.
- `time.time` is a clock that moves two seconds each time the code looks at it, so every answer is fast. A test of a
  slow answer needs a clock of its own, with bigger steps. A side effect you will see:
  `date.today()` also asks `time.time()`, so the date in the highscores is 1970-01-01 in the tests.
- When the answers run out, `input()` raises `EOFError`, and `contextlib.suppress` stops the game there without
  failing the test. So end a whole game with the answer to *Play again?*, `"n"`: without it the test still passes,
  but the game was cut off before its end.

Now write one test that plays a whole game, in one category, and answers every question right. Read `questions.json` to
find the right letters: with no shuffling, a game is the first five questions of the category, with the options in the
order of the file. Start by printing the output: put `print(out)` in the test, and run it with `-s`, which lets the
print through:

```bash
uv run pytest tests/quiz -s
```

See what the game does, then turn what you see into asserts: the number of right answers, the points for one of them,
the final score, the line with the verdict. Check the highscore file too.

When it passes, check that it tests something: change a number in `quiz.py`, the bonus for a fast answer for example,
and see the test go red. Then undo the change:

```bash
git restore src/quiz/
```

(If the test stays red after the restore,
which can happen when the change and the restore come within the same second, delete `src/quiz/__pycache__` and run it
again.)

Run it with coverage, and look at what it leaves out:

```bash
uv run pytest tests/quiz --cov=quiz --cov-branch --cov-report=term-missing
```

Each line in the *Missing* column is a path through the game that no test pins down yet: a wrong answer, the joker,
a slow answer, the other verdicts, a second game, the highscore list when it is full. That list is where the
assignment goes on. When you write a second test file, move the fixture to `tests/quiz/conftest.py`, as in 05.

## 5. From here: the assignment

This exercise stops here; the rest is Assignment 3. Read the assignment in Canvas, *Assignment 3: Sustainable
Programming*, and [Writing the report for Assignment 3](../doc/writing-the-report.md), which explains each part of the
report and the criteria it is graded against. For grade 3, a part of the quiz is enough, one function or one path
through the game; the whole quiz is for grade 4 and 5, in *10 The whole quiz*. In short, the work goes on in the order
you know:

1. **More characterisation tests,** until every path you are going to change is pinned down. When a test pins down a
   bug, say so in its name or a comment: the test describes what the code does, not what it should do.
2. **Seams,** so that the logic can be tested without `monkeypatch`: break the rules out of the input and output, and
   give the random generator and the clock from outside, as in 06.
3. **Refactorings in small steps,** named, one commit each, with the tests green, as in 07.
4. **The bugs,** each as its own change: a test that shows the bug, then the fix.
5. **Measure again,** with the same function, into `metrics/a3-after.txt`, and tag `a3-after`, as in 08.

Write in `report.md` as you go: what you saw, what you tried, what surprised you. *9 My own refactoring* is much
easier to write from notes than from memory.

## 6. Your findings on the code you start from

Write a few lines in your `report.md`, under *9 My own refactoring*, on what you saw in this exercise: what you did,
with a commit or a line as evidence, and a question you are not sure of the answer to. Bullets are fine for now. Some
questions to start from:

- Which bugs did you find by playing, and which by reading the code?
- Which of the stand-ins in the harness would not be needed if the code had been written with tests from the start?
- Which smell will you start with, and why that one?

## Check and commit

```bash
uv run poe check
git add tests/quiz/ report.md
git commit -m "Quiz: a first characterisation test"
git push
```

### Verify

- [ ] You have played the quiz and noted at least one bug, without fixing it.
- [ ] You have a list of what makes the quiz hard to test, and of its smells, by name.
- [ ] `metrics/a3-before.txt` has the measurements of the code as you got it, and the tag `a3-before` is on that
  commit and pushed.
- [ ] `tests/quiz/test_characterisation.py` plays a whole game through `main()` and checks the result, and it passes
  on the code as you got it.
- [ ] You have read the assignment in Canvas and `doc/writing-the-report.md`.
- [ ] `uv run poe check` passes, and your commits are pushed.

## Read more

- Assignment 3 in Canvas, and [Writing the report for Assignment 3](../doc/writing-the-report.md)
- Michael Feathers, *Working Effectively with Legacy Code* (Prentice Hall, 2004): characterisation tests and seams,
  chapters 4 and 13
- Martin Fowler, *Refactoring* (2nd ed., Addison-Wesley, 2018), chapter 3, the code smells
- pytest, monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
- pytest, temporary directories, `tmp_path`: https://docs.pytest.org/en/stable/how-to/tmp_path.html
