# 06 Testing hard-to-test code: Pig in the terminal

You get a small program that works but was written without a thought for tests: Pig in the terminal, you against the
computer, with `input()` and `print()` mixed into the rules, and dice from `random` called directly. You first put it
under test as it is, with *characterisation tests* that pin down what it does today. Then you open *seams* in small
steps, so that the logic can be unit tested without tricks, and the first tests stay green all the way. That is the work
your group does on the code in Assignment 2.

## Background

Code is hard to test for a few reasons that come back again and again: it is **random**, it **talks to the outside
world** (the keyboard, the screen, the clock), or it **keeps its state in globals** and returns nothing that a test
could check. [Unit testing with pytest](../doc/unit-testing.md) has a short section on it; read it first. The words
used in this exercise:

- A **characterisation test** (Michael Feathers) pins down what existing code *does*, not what it should do. You do
  not decide what is right; you run the code and record the result, bugs included. It is a safety net for changing
  code you did not write and do not fully understand yet.
- A **seam** is a place where you can change what the code does without editing it there: a parameter, an object
  passed in, a function the code looks up when it runs. You have used one already: `PigGame` takes its die from
  outside, so a test can give it a `FakeDie`, and the rules run with the dice the test decides. Code that calls
  `random` directly has no such place, and opening a seam is the small refactoring that makes one:

  ```python
  def roll():  # no seam: a test cannot choose the value
      return random.randint(1, 6)


  def roll(rng=random):  # a seam: a test can pass its own rng
      return rng.randint(1, 6)
  ```

  The program does the same as before, since it still gets `random` by default. Only a test passes something else.
- A **test double** stands in for a real thing in a test (see the table in
  [Unit testing with pytest](../doc/unit-testing.md)). Here a *stub* gives the dice and the answers, and a *spy*
  collects what the game says. The `FakeDie` in the tests of `pig` is, despite its name, a stub too: it gives dice
  values decided in advance.
- **`monkeypatch`** replaces something from the outside, for one test, without changing the code: a function in a
  module, `sys.stdin`. **Dependency injection** changes the code so that it gets what it depends on as a parameter,
  and the test passes its own. The first works on any code, today. The second needs a refactoring, and gives simpler
  tests that do not know how the code is written inside.

## Before you start

You have done [05 TDD](05-tdd.md), and your work is committed. Pull the new material, which includes the code of this
exercise:

```bash
git pull --no-edit upstream main
uv sync
```

The code is the game you played at the start of [04](04-unit-tests.md), the package `src/pig_cli/`. It does not use
your `pig` package; it has its own copy of the rules, as code written in a hurry often has. From now on it is yours:
you change it in this exercise, and the template never changes it again.

## 1. Play the game

```bash
uv run python -m pig_cli
```

Play a game against the computer. Answer `r` to roll and `h` to hold, and try a few other answers too. Quit in the
middle with `Ctrl-C`, or play to the end and answer the last question. The computer pauses half a second before each
roll, so that you can follow it.

<details>
<summary>Nothing happens in Git Bash when you start the game</summary>

Some versions of Git Bash cannot run an interactive program directly. Start it through `winpty`, which comes with
Git Bash:

```bash
winpty uv run python -m pig_cli
```

Or use the terminal in VS Code.

</details>

## 2. Why is it hard to test?

Read `src/pig_cli/play.py`. It is short, and it works. Now try to test it: create `tests/pig_cli/test_play.py` with a
first, naive test of your turn:

```python
"""Tests for pig_cli.play."""

from pig_cli import play


def test_holding_at_once_gives_a_score_of_0():
    play.human_turn()

    assert play.scores["you"] == 0
```

Run it:

```bash
uv run pytest tests/pig_cli
```

It fails with `reading from stdin while output is captured`: the function
waits for someone to type an answer, and in a test there is no one. Look through the code and write down each thing
that makes it hard to test. You should find at least these:

| In the code | Why a test cannot control or check it |
|---|---|
| `input(...)` | Waits for the keyboard |
| `print(...)` | The result goes to the screen, not back to the caller |
| `random.randint(1, 6)` | Different dice each time |
| `time.sleep(0.5)` | Each roll of the computer makes the tests half a second slower |
| `scores`, a global | The functions return nothing; the result is in a global that one test leaves behind for the next |

Delete the naive test; you start over in a file of its own.

## 3. A harness for the whole game

The safest place to start is from the outside: run the whole program, as a player would, and look only at what it
prints. pytest has two built-in fixtures for that. `monkeypatch` replaces something for one test and puts it back
afterwards, and `capsys` captures what the code printed. Here they are on their own, on a function much smaller than
the game:

```python
import random


def roll_and_print():
    print("You rolled a", random.randint(1, 6))


def test_roll_and_print(monkeypatch, capsys):
    monkeypatch.setattr("random.randint", lambda a, b: 4)

    roll_and_print()

    assert capsys.readouterr().out == "You rolled a 4\n"
```

The test asks for the fixtures by naming them as parameters. `monkeypatch.setattr` takes the name of what to replace
and what to put there, here a function that always returns 4; when the test is over, `random.randint` is the real one
again. `capsys.readouterr().out` is everything printed so far.

The harness for the game does the same, with three things replaced instead of one. Create
`tests/pig_cli/test_characterisation.py`:

```python
"""Characterisation tests for pig_cli: they pin down what the game does today, bugs and all."""

import contextlib
import io

import pytest

from pig_cli.play import main


@pytest.fixture
def run(monkeypatch, capsys):
    """Run the game with the answers and dice until the answers run out; return the output."""

    def run_game(answers: list[str], dice: list[int]) -> str:
        monkeypatch.setattr("sys.stdin", io.StringIO("".join(f"{a}\n" for a in answers)))
        rolls = iter(dice)
        monkeypatch.setattr("random.randint", lambda a, b: next(rolls))
        monkeypatch.setattr("time.sleep", lambda seconds: None)
        with contextlib.suppress(EOFError):
            main()
        return capsys.readouterr().out

    return run_game
```

Line by line:

- `sys.stdin` is where `input()` reads. A `StringIO` with one answer per line is a keyboard that types for you, and
  `input()` then also prints its question, so the questions end up in the output too.
- `random.randint` is replaced by a function that hands out the dice the test gives, in order. That is a *stub*.
- `time.sleep` is replaced by a function that does nothing, so the tests run at full speed.
- When the answers run out, `input()` raises `EOFError`. The fixture stops the game there, so a test can play just
  the part of a game it is about, and then look at the output.

The fixture returns a function, so each test can call it with its own answers and dice.

## 4. Let the code tell you what it does

A characterisation test does not start from what the code should do. Write the test with an expected output you know
is wrong, and let pytest show you what the code really does:

```python
def test_you_roll_and_hold_then_the_computer_rolls_to_its_limit(run):
    output = run(["r", "r", "h"], [4, 5, 6, 6, 6, 4])

    assert output == ""
```

Run it with `-vv`, which shows the whole difference:

```bash
uv run pytest tests/pig_cli -vv
```

Read the output that pytest shows, check that it is what you expect from the answers and the dice (you roll 4 and 5
and hold; the computer rolls 6, 6, 6 and 4 and holds at 22), and paste it into the test as the expected value. Python
joins strings that stand next to each other, so a long output can be written one line at a time:

```python
    assert output == (
        "Pig: the first to 100 wins. A 1 loses your turn total.\n"
        "Your turn total is 0. Roll or hold? [r/h] You rolled a 4.\n"
        ...
    )
```

The answers you type are not in the output, since they came from `StringIO` and not from a keyboard that echoes them.
The output also ends in the middle of a line: the game asked its question, found no more answers and stopped. So the
last string is the question with the space after it, and no `\n`:

```python
        "Your turn total is 0. Roll or hold? [r/h] "
```

Run the test again: it passes. You have pinned down one path through the game.

## 5. Pin down every path

Write a test for each of these, in the same way. When the output is long and the test is about its end, check only
that part, with `assert output.endswith(...)` or `assert "..." in output`. ruff allows 100 characters per line, and
`uv run poe format` does not split a long string: split it yourself into several strings inside parentheses, one
line each.

- A 1 loses the turn total, for you and for the computer.
- An answer that is neither `r` nor `h`. What does the game do with `x`, an empty answer, `H`, ` h `? Use
  `parametrize`.
- You win: roll 17 sixes and hold, and answer `n` to *Play again?*.
- The computer wins, by holding below its limit when that wins: hold at once in each of your turns, and give the
  computer four sixes per turn for four turns, and then one more six. Answer `y` to play again, and see a new game
  start.
- Which answers to *Play again?* quit the game?

Some of what you find may look like a bug: any answer but `h` rolls, and `Y` quits although the question offers `y`.
A characterisation test pins it down anyway, with a name that says what happens, such as
`test_any_answer_but_h_rolls`. Whether it is a bug is a decision for later, with a test that shows it first.
Changing behaviour and changing structure are different steps.

Run the coverage, and look at the line for `src/pig_cli/play.py`:

```bash
uv run poe coverage
```

The goal is 100 %, lines and branches, before you change the code: a path no test runs is a path a refactoring can
break without anyone noticing. Add scenarios until you are there, then commit:

```bash
uv run poe check
git add tests/pig_cli/
git commit -m "Characterisation tests of the terminal game, through main()"
```

## 6. Feel how brittle they are

The tests protect you, but at a price. Try this: in `play.py`, change `"You rolled a {value}."` to
`"You rolled {value}."`. Run the tests. How many fail? The game is as good as before, but the tests check every
character of the output.

Undo the change:

```bash
git restore src/pig_cli/play.py
```

Think about what else would break them:

- They know the code calls `random.randint` and `time.sleep` by name: that is how the code is written, not what it
  does. Change the die to `random.choice(range(1, 7))` and most tests fail, although the game is the same;
  the rest pass by luck, or because they never roll.
- They know the order in which the dice are used, and how many questions are asked.
- They say nothing about whether the game is right, only that it does what it did.

That is acceptable for characterisation tests: their job is to hold the behaviour still while you change the
structure. Most of them can be deleted, or cut down, once better tests exist.

## 7. Seam 1: take the decisions out

The two decisions in the game are buried in the loops: whether an answer means hold, and whether the computer rolls
again. Extract each into a function of its own, with parameters and a return value and no input or output:

```python
def is_hold(answer: str) -> bool:
    """True if the answer means hold: h, in either case. Any other answer rolls."""
    return answer.strip().lower() == "h"
```

and `computer_wants_to_roll(score, turn_total)`, used in the `while` of `computer_turn`. Call them from where the
code was. Run the characterisation tests after each change: they stay green, or the refactoring was wrong.

Now write the unit tests of the two functions in `tests/pig_cli/test_play.py`. They need no fixture, no stand-in and
no `monkeypatch`: a value in, a value out.

```python
from pig_cli.play import computer_wants_to_roll, is_hold


def test_the_computer_holds_below_its_limit_when_holding_wins():
    assert not computer_wants_to_roll(95, 5)
```

Test both functions fully: the answers that hold and those that roll, the limit and the edges next to it, the goal.
Commit:

```bash
uv run poe check
git add src/pig_cli/play.py tests/pig_cli/test_play.py
git commit -m "Refactor: take the decisions out of the loops, with unit tests"
```

## 8. Seam 2: pass in the die and the pause

Extract the two calls of `random.randint(1, 6)` into a function `roll_die()`. Then give `computer_turn` and
`human_turn` a parameter for the die, with `roll_die` as default, and use it in place of the call:

```python
def computer_turn(roll=roll_die, pause=0.5):
    ...
        time.sleep(pause)
        value = roll()
```

Do the same for the pause, which only `computer_turn` has, and pass both on from `play`, with the same defaults,
so that a test of a whole game can set them too. The characterisation tests still pass: `roll_die` calls
`random.randint` when it runs, so the stub there still reaches the game.

This is dependency injection, the same as in `dice` and `pig`, with a function in place of an object: a test can
pass any function that returns a number. You could pass a `random.Random` instead, as `dice` does. Then the game no
longer calls `random.randint`, the characterisation tests stop reaching it, and you would have to move them to the
new seam in the same step. Choose the seam that keeps the old tests working, and take the smaller step.

Commit when the tests are green:

```bash
uv run poe check
git add src/pig_cli/play.py
git commit -m "Refactor: pass in the die and the pause"
```

## 9. Seam 3: input, output and the global score

The last seam is the biggest. Change the two turns so that they:

- take the player's score as a parameter and **return the new score**, instead of changing the global `scores`;
- get the input and the output as parameters, `ask=input` and `say=print`, and use them in place of `input(...)`
  and `print(...)`.

`play` then keeps the two scores in local variables, and the global `scores` can go. Take it in small steps: first
the score of `computer_turn`, then of `human_turn`, then `say`, then `ask`, and run the characterisation tests after
each one.

The default `ask=input` is the real `input`, picked when Python reads the `def` line. A test that replaced
`builtins.input` afterwards would not reach the function any more; feeding `sys.stdin`, as your fixture does, still
works, since the real `input` reads from it. That is why the fixture feeds standard input.

Now a turn can be tested with stand-ins, as plain function calls, without `monkeypatch` or `capsys`. A list's
`append` is a *spy* that collects what the game says:

```python
def answers(*replies):
    """A stand-in for input that gives the replies, in order, whatever it is asked."""
    queue = list(replies)
    return lambda prompt: queue.pop(0)


def test_your_rolls_add_up_and_a_hold_adds_them_to_your_score():
    said = []

    score = human_turn(10, roll=dice(4, 5), ask=answers("r", "r", "h"), say=said.append)

    assert score == 19
    assert said == ["You rolled a 4.", "You rolled a 5.", "You hold. Your score is 19."]
```

Write `dice(*values)` in the same way, for the die. Write unit tests of both turns: rolls that add up, a hold, a 1,
the computer at its limit and at the goal. Let `play` return the winner, `"you"` or `"computer"`, and test a whole
game with stand-ins too.
Add type hints and docstrings to the functions you have changed.

```bash
uv run poe check
uv run poe coverage
git add src/pig_cli/play.py tests/pig_cli/test_play.py
git commit -m "Refactor: pass in input and output, and return the scores instead of a global"
```

## 10. Which tests, and which tool

Look at your two test files side by side. Run only the unit tests with coverage:

```bash
uv run pytest tests/pig_cli/test_play.py --cov=pig_cli.play --cov-report=term-missing
```

Or see it line by line in the browser: make the report in HTML, open `htmlcov/index.html` and click `play.py`.

```bash
uv run pytest tests/pig_cli/test_play.py --cov=pig_cli.play --cov-report=html
```

What do they not reach? Probably `main()` and the defaults that connect the game to the real keyboard, screen and
dice. That is the thin layer at the edge, and it is what the characterisation tests are still good for.

When is which tool the right one?

| Situation | Tool |
|---|---|
| Code without tests that you need to change | Characterisation tests from the outside, with `monkeypatch` and `capsys` if needed |
| Code you can change, with tests that protect it | Open a seam: pass in what it depends on (dependency injection) |
| A decision or a calculation | Take it out into a function without input or output, and test it with values |
| The thin layer that connects the program to the world | A few tests from the outside, or none: keep the layer so thin that it hardly can be wrong |

`monkeypatch` is a fine tool to get started, and the only one when you may not change the code yet. When you need
many patches to test a function, the code is telling you that it does too much: that is the signal to open a seam.

In Assignment 2 your group meets the same problem on a bigger scale: the Yatzy game's scoring and logic are tangled
with a Textual user interface and random dice. The order is the same: characterisation tests first, then seams and
unit tests, small steps with green tests. In Assignment 3 you do the same on your own, and measure the result.

## 11. Your findings on testable code

Write a few lines in your `report.md`, under *5 Code that is hard to test*, on what you saw in this exercise: what you
did, with a commit or a line as evidence, and a question you are not sure of the answer to. Bullets are fine for now.
Some questions to start from:

- Which of the things that made the code hard to test was the hardest to get around, and which seam solved it?
- Which characterisation tests would you keep now that the unit tests exist, and which would you delete? Why?
- When is `monkeypatch` the right tool, and when is it a sign that the code should change?

## Check and commit

```bash
uv run poe check
git add src/pig_cli/ tests/pig_cli/ report.md
git commit -m "Pig in the terminal: under test, with seams for the die, input and output"
git push
```

### Verify

- [ ] `tests/pig_cli/test_characterisation.py` runs the whole game through `main()`, with `monkeypatch` and `capsys`,
  and covers every line and branch of the code as it was given.
- [ ] The characterisation tests were committed before the first refactoring, and passed after every commit.
- [ ] `src/pig_cli/play.py` has the decisions as functions without input or output, and the turns get the die, the
  input and the output as parameters, and return the score. The global `scores` is gone.
- [ ] `tests/pig_cli/test_play.py` tests the decisions and the turns with stand-ins, without `monkeypatch` or
  `capsys`.
- [ ] You can explain characterisation test, seam, test double, and `monkeypatch` versus dependency injection, and
  when each is the right tool.
- [ ] `uv run poe check` passes, and your commits are pushed.

## Read more

- [Unit testing with pytest](../doc/unit-testing.md), code that is hard to test, and test doubles
- [Software testing](../doc/software-testing.md), characterisation tests among the other kinds
- Michael Feathers, *Working Effectively with Legacy Code* (Prentice Hall, 2004): seams and characterisation tests
- Michael Feathers, Characterization Testing: https://michaelfeathers.silvrback.com/characterization-testing
- Martin Fowler, Test Double: https://martinfowler.com/bliki/TestDouble.html
- pytest, monkeypatching: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
- pytest, capturing the output: https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html
- [Tools: the commands you need](../doc/tools.md)
