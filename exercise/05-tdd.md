# 05 TDD: a computer player, test first

You add a new feature to your game of Pig: a computer player that decides when to roll and when to hold. You build it
test first, in the cycle red, green, refactor, from a test list you are given, and you commit each step so that your
history shows how you worked. That is how the new feature in Assignment 2 is built.

## Background

In test-driven development (TDD) you never write code without a failing test that asks for it. The work goes in a
cycle of a few minutes:

1. **Red.** Write one small test for the next behaviour on your list. Run it and see it fail.
2. **Green.** Write the simplest code that makes it pass, even if it looks naive.
3. **Refactor.** With all tests green, improve the names and the structure of the code and the tests. Run the tests
   after each change.

The test list keeps you to one small step at a time, and the failing test proves that the test can fail and that it
checks what you think. [Test-driven development](../doc/test-driven-development.md) explains the cycle, why it
works, and what it costs, with a worked example; read it first.

**Your commits show the cycle.** In this exercise you commit each step, with a message that starts with the step:

```text
Red: HoldAt rolls below its limit
Green: HoldAt rolls below its limit
Refactor: name the two reasons to hold
```

A red commit has a test that fails, but every commit should still pass `uv run poe check`, so that you can push after
each step, and the others in a group never pull broken code. pytest has a mark for that, `xfail`, *expected to fail*:

```python
@pytest.mark.xfail(strict=True, reason="HoldAt does not hold yet")
def test_hold_at_20_holds_when_the_turn_total_is_20(game):
    ...
```

pytest still runs the test. It fails, as expected, and is reported as `XFAIL` instead of `FAILED`, so the run stays
green. `strict=True` makes the opposite an error: when your code makes the test pass, pytest reports
`XPASS(strict)` and fails, until you remove the mark. A cycle then goes:

1. **Red.** Write the test and run it: `FAILED`. Read the message, and check that it fails for the reason you expect.
   Then add the mark, run again, `XFAIL`, and commit.
2. **Green.** Write the code and remove the mark. Run: the test passes. Commit.
3. **Refactor.** With every test green, as usual. Commit.

You run the tests many times in each cycle. The commands, to come back to:

```bash
uv run pytest tests/pig -v                # the tests of pig, one line per test
uv run pytest tests/pig -v -k hold_at     # only the tests whose name contains hold_at
uv run pytest tests/pig -v --runxfail     # as if no test were marked xfail
uv run poe check                          # lint, format and all the tests: before each commit
```

The mark hides why a test fails, and a typo in the test makes it fail too: that is why you run it without the mark
first. To see the real failure again later, run with `--runxfail`, which ignores the mark. In Assignment 2,
your group's history should show the new feature built the same way: a commit that adds the mark, then a commit that
removes it with the code.

## Before you start

You have done [04 Unit tests and coverage](04-unit-tests.md): `tests/pig/test_game.py` tests the rules, the bug at
the goal is fixed, and your work is committed. Pull the latest material:

```bash
git pull --no-edit upstream main
```

The code of this exercise is your own: you write it in `src/pig/` and `tests/pig/`, next to the game and its tests.

## 1. Refactor first: share the fake die

The tests of the computer player need `FakeDie` too, but it is in `test_game.py`. Rather than a copy, make it a fixture
that every test in `tests/pig/` can use. That is a refactoring of the tests: the structure changes, the behaviour does
not, and the tests are green before and after.

Create `tests/pig/conftest.py`, and move the `FakeDie` class there from `test_game.py`, with a fixture that hands it
out:

```python
"""Shared test helpers for the pig package."""

import pytest


class FakeDie: ...  # moved here from test_game.py, unchanged


@pytest.fixture
def fake_die():
    """Make a die that rolls the given values: fake_die(6, 6, 1)."""
    return FakeDie
```

pytest reads `conftest.py` by itself and gives its fixtures to every test in the directory. The `...` in the class above
stands for the whole class, moved as it is; it is no longer in `test_game.py`. A test that used `FakeDie(5, 1)` now asks
for the fixture as a parameter and calls it, for example (your test names may differ):

```python
def test_a_one_loses_the_turn_total(game, fake_die):
    game.die = fake_die(5, 1)
```

Run the tests:

```bash
uv run pytest tests/pig -v
```

They pass, as before. Commit:

```bash
uv run poe check
git add tests/pig/
git commit -m "Refactor: share the fake die through conftest.py"
```

## 2. The feature and the test list

### The feature

The computer player is a *strategy*: an object that looks at the game and decides whether the current player rolls
again. A well-known one for Pig is *hold at 20*: roll until the turn total is 20 or more, then hold. You build two
things:

- `HoldAt(limit)`, the strategy. Its method `wants_to_roll(game)` returns `True` when the player should roll again,
  and `False` when the player should hold.
- `play_turn(game, strategy)`, a function that plays the current player's turn: it rolls as long as the strategy
  wants to, and then holds.

When you are done, two computer players, each with a strategy of its own, can play a whole game:

```python
from pig.computer import HoldAt, play_turn
from pig.game import PigGame

game = PigGame(["Ada", "Bo"])
players = {"Ada": HoldAt(20), "Bo": HoldAt(25)}

while not game.is_over():
    play_turn(game, players[game.player])
```

`play_turn` plays the turn of the current player, Ada first, then Bo, with that player's strategy deciding when to
hold.

### The test list

Each item on the test list is a behaviour, and becomes a test. The items go from the simplest case to the hardest, and
each asks for a little more code than the one before, so take them in order. In the list, *rolls* means that
`wants_to_roll` returns `True`, and *holds* that it returns `False`:

```text
HoldAt
  1. HoldAt(20) rolls when the turn total is 0
  2. HoldAt(20) holds when the turn total is 20
  3. HoldAt(20) rolls when the turn total is 19, and holds at 25
  4. the limit is 20 by default
  5. the limit can be chosen: HoldAt(10) holds at 10
  6. holds below the limit when holding wins the game: score 95, turn total 5, goal 100
  7. rolls when holding is one short of winning: score 95, turn total 4

play_turn
  8. rolls until the strategy holds, then holds: dice 6, 6, 6, 4 give 22, and it is Bo's turn
  9. stops on a 1: dice 5, 1 give a score of 0, and it is Bo's turn
 10. returns the values it rolled: dice 6, 6, 6, 4 return [6, 6, 6, 4]
 11. can win the game: score 95, a 6, and Ada has won
 12. two computer players play a whole game to the end
```

## 3. The first cycle

### Red: write the test

Create `tests/pig/test_computer.py` with the test list as a comment, a fixture for a game and the first test:

```python
"""Tests for pig.computer: a computer player for Pig, built test first."""

# The test list. Tick off each item as it turns green, [ ] to [x]:
#
# [ ] 1. HoldAt(20) rolls when the turn total is 0
# [ ] 2. HoldAt(20) holds when the turn total is 20
# ... the rest of the list, one line per item

import pytest

from pig.computer import HoldAt
from pig.game import PigGame


@pytest.fixture
def game():
    """A two-player game with the default goal of 100."""
    return PigGame(["Ada", "Bo"])


def test_hold_at_20_rolls_when_the_turn_total_is_0(game):
    strategy = HoldAt(20)

    assert strategy.wants_to_roll(game)
```

Add an item to the list when you think of a case it does not have. Then run the test:

```bash
uv run pytest tests/pig -v
```

It fails before the test even runs: pytest cannot import the file, since there is no `pig.computer`.

```text
E   ModuleNotFoundError: No module named 'pig.computer'
```

That is a fine first red, and the message says exactly what is missing.

### Red: a skeleton, then the mark

An `xfail` mark cannot help here: the mark is on the test, and pytest never gets that far. Give the test something to
call, a *skeleton*. Create `src/pig/computer.py` with the class and the method that the test asks for, and no logic at
all:

```python
"""Computer players for Pig."""


class HoldAt:
    def __init__(self, limit):
        self.limit = limit

    def wants_to_roll(self, game):
        raise NotImplementedError
```

Run the test again:

```bash
uv run pytest tests/pig -v
```

Now it fails inside the test, on `NotImplementedError`: the decision is missing, and that is what the test asks for.
Mark the test as expected to fail:

```python
@pytest.mark.xfail(strict=True, reason="HoldAt does not decide yet")
def test_hold_at_20_rolls_when_the_turn_total_is_0(game):
    strategy = HoldAt(20)

    assert strategy.wants_to_roll(game)
```

Run it again, with the same command: the test is `XFAIL`, and the run is green. Commit the red step, the test and the
skeleton together:

```bash
uv run poe check
git add tests/pig/test_computer.py src/pig/computer.py
git commit -m "Red: HoldAt rolls when the turn total is 0"
```

### Green: fake it

Make the test pass with the simplest code. In `wants_to_roll`, replace `raise NotImplementedError` with:

```python
        return True
```

`return True` looks like cheating, and it is on purpose (*fake it*): the test passes, and the next test will force
real code. Remove the mark from the test, and run the tests:

```bash
uv run pytest tests/pig -v
```

They pass. Had you left the mark, pytest would say so:

```text
[XPASS(strict)] HoldAt does not decide yet
FAILED tests/pig/test_computer.py::test_hold_at_20_rolls_when_the_turn_total_is_0
```

Commit the green step, the code and the test without its mark. Every commit passes `check`, so you can push:

```bash
uv run poe check
git add src/pig/computer.py tests/pig/test_computer.py
git commit -m "Green: HoldAt rolls when the turn total is 0"
git push
```

### Refactor

Look at the code and the test: is there a name to improve, something duplicated? Not yet. Go on to the next item.

## 4. Red, green, through the list

Take items 2 to 7 one at a time, each in its own cycle: write the test, see it fail and read why, mark it and commit
red; make it pass, remove the mark and commit green; refactor if there is something to improve, and commit that too.
Some hints:

- **Item 2** makes `return True` wrong, so you need a real comparison. Set the situation in the arrange part of the
  test, `game.turn_total = 20`. The module and the method exist now, so the test fails on its `assert`, and the mark
  works at once.
- **Item 3** may pass at once, and so may items 5 and 7. A test that passes at once is not red, and if you mark it,
  `XPASS(strict)` tells you so. It is still fine, it confirms the design rather than drives it, but check that it can
  fail: break the code for a moment in the way the new test is meant to catch, and see that test go red, not only an
  older one. For item 3, turn the comparison around, `<` to `>`; for item 5, write `20` in place of `self.limit`; for
  item 7, add 1 to the sum you compare with the goal. Undo the change, and commit the test without a mark, as a green
  step. It is a good place for `parametrize`.
- **Item 4** is a default value for `limit`.
- **Item 6** needs the player's score: `game.scores[game.player]` and `game.goal`. Item 7 checks the edge next to it.
  The condition may get longer than the 100 characters ruff allows in this repo: break it over lines inside
  parentheses, or leave it to the refactoring, which splits it.

Keep the steps small. If a test needs more than a few lines of new code, the step is too big: write a smaller test
first.

## 5. Refactor, with the tests green

After item 7 all the tests are green, and it is time to clean up. A *refactoring* changes how the code is written, its
names and its parts, but not what it does. Read your code as someone who has not seen it. Below are three things to look
at, one at a time. Change what your code needs, and commit each change. Run the tests after each change; they stay green
all the way:

```bash
uv run pytest tests/pig -v
```

A refactoring that turns a test red was not a refactoring: undo it and take a smaller step.

### Name the two reasons to hold

The player holds for one of two reasons: the turn total has reached the limit, or holding would win the game. Can a
reader of `wants_to_roll` see the two reasons, or do they have to work them out from the comparisons? Give each
reason a name, so that `wants_to_roll` reads as the rule. A small method per reason is one way:

```python
def wants_to_roll(self, game):
    return not (self._reached_the_limit(game) or self._holding_wins(game))
```

A local variable per reason is another:

```python
def wants_to_roll(self, game):
    reached_the_limit = game.turn_total >= self.limit
    holding_wins = game.scores[game.player] + game.turn_total >= game.goal
    return not (reached_the_limit or holding_wins)
```

Whether your code has one long condition or an `if` per reason, the change is the same: the comparisons get names.
If your code already reads that way, leave it.

```bash
uv run poe check
git add src/pig/computer.py
git commit -m "Refactor: name the two reasons to hold"
```

### Tidy the tests

Read `tests/pig/test_computer.py` through. Are there tests that are the same but for a value, which `parametrize`
could make one? Do the names say what should happen? Change what needs it, or go on if nothing does.

```bash
uv run poe check
git add tests/pig/test_computer.py
git commit -m "Refactor: one parametrized test for the turn totals around the limit"
```

The message says what you did; yours may differ.

### Type hints and docstrings

Add type hints and docstrings to `computer.py`, the way `game.py` has them.

```bash
uv run poe check
git add src/pig/computer.py
git commit -m "Refactor: type hints and docstrings in computer.py"
```

## 6. Play a turn

Now `play_turn`, items 8 to 11, in the same cycle. The tests go at the end of `tests/pig/test_computer.py`, after the
tests of `HoldAt`, and the code at the end of `src/pig/computer.py`, after the class.

### Red: write the test

Import `play_turn` at the top of `tests/pig/test_computer.py`, next to `HoldAt`:

```python
from pig.computer import HoldAt, play_turn
```

Add the first test at the end of the file. It uses the fake die:

```python
def test_play_turn_rolls_until_the_limit_then_holds(game, fake_die):
    game.die = fake_die(6, 6, 6, 4)

    play_turn(game, HoldAt(20))

    assert game.scores["Ada"] == 22
    assert game.player == "Bo"
```

The fake die gives the values 6, 6, 6 and 4, in that order, so the turn is the same every time. After three sixes
the turn total is 18, under the limit, so the player rolls again. The 4 makes it 22, and the player holds.

The fake die has only those four values. If your `play_turn` asks for a fifth roll, for example because it does not
stop at the limit, the fake die has no value left to give, and the test fails with
`IndexError: pop from empty list`. That error means that `play_turn` rolled too many times.

Run the tests:

```bash
uv run pytest tests/pig -v
```

pytest cannot import the file, since there is no `play_turn`, so every test in it errors, the tests of `HoldAt` too:

```text
E   ImportError: cannot import name 'play_turn' from 'pig.computer' (.../src/pig/computer.py)
```

### Red: a skeleton, then the mark

Add a skeleton at the end of `src/pig/computer.py`:

```python
def play_turn(game, strategy):
    raise NotImplementedError
```

Run the tests again, with the same command. The tests of `HoldAt` pass again, and the new test fails on
`NotImplementedError`. Mark it as expected to fail:

```python
@pytest.mark.xfail(strict=True, reason="play_turn does not play yet")
def test_play_turn_rolls_until_the_limit_then_holds(game, fake_die):
```

Run it again: the test is `XFAIL`, and the run is green. Commit the test and the skeleton together:

```bash
uv run poe check
git add tests/pig/test_computer.py src/pig/computer.py
git commit -m "Red: play_turn rolls until the limit, then holds"
```

### Green: make it pass

Write `play_turn` in `src/pig/computer.py`: roll as long as the strategy wants to roll, then hold. Remove the mark
from the test, and run the tests:

```bash
uv run pytest tests/pig -v
```

When they pass, commit:

```bash
uv run poe check
git add src/pig/computer.py tests/pig/test_computer.py
git commit -m "Green: play_turn rolls until the limit, then holds"
```

### Refactor

Look at the code and the tests: is there a name to improve, something duplicated? Change it, run the tests, and
commit with a message that starts with `Refactor:`. If nothing needs it, go on.

### The rest of the list

Take items 9 to 11 in the same way, a test at a time at the end of the file: red with the mark, green without it,
refactor, a commit each. Item 9 needs `play_turn` to stop on a 1 without holding, since the game has already passed
the turn to Bo.

## 7. A whole game

### The last test

Item 12 puts it together: two computer players play until someone wins. The die is real here, so the test cannot
know who wins, only that the game ends and that the winner reached the goal:

```python
def test_a_game_between_two_computer_players_ends():
    game = PigGame(["Ada", "Bo"])
    players = {"Ada": HoldAt(20), "Bo": HoldAt(25)}

    while not game.is_over():
        play_turn(game, players[game.player])

    assert game.scores[game.winner] >= 100
```

With `play_turn` done, the test probably passes at once. Then it is not red: commit it without a mark, as a green
step, and tick off the last item.

### Which strategy is best?

Then use your code for something: which is the better strategy, holding at 20 or at 25? Write a small program that
lets them play 1000 games and counts the wins. Create `src/pig/tournament.py`:

```python
"""Let two computer players play many games of Pig, and count the wins."""

from pig.computer import HoldAt, play_turn
from pig.game import PigGame

GAMES = 1000
LIMITS = (20, 25)


def main() -> None:
    wins = {limit: 0 for limit in LIMITS}
    for n in range(GAMES):
        limits = LIMITS if n % 2 == 0 else LIMITS[::-1]
        players = {f"hold at {limit}": HoldAt(limit) for limit in limits}
        game = PigGame(list(players))
        while not game.is_over():
            play_turn(game, players[game.player])
        wins[players[game.winner].limit] += 1
    print(wins)


if __name__ == "__main__":
    main()
```

The two take turns to start, since the first player has an advantage. Run the program:

```bash
uv run python -m pig.tournament
```

`-m` runs a single module too, not only a package: `pig.tournament` is the file `src/pig/tournament.py`. Python runs
it as a program, so `__name__` is `"__main__"` and the last two lines call `main()`. A test that imports the file
gets the function without starting a tournament.

It prints the wins for each limit, for example `{20: 521, 25: 479}`. Change `LIMITS` and run it again. Which limit
wins most? Commit the program when you are done:

```bash
uv run poe check
git add src/pig/tournament.py
git commit -m "A tournament between two computer players"
```

## 8. Look at the history

```bash
git log --oneline
```

Your history should read as the work went: a refactoring of the tests, then red, green and refactor for each item on
the list. The commits that add or remove an `xfail` mark show the cycles on their own:

```bash
git log --oneline -G xfail -- tests/pig
```

A red, then its green, item after item. That is what the teacher looks for in the history of Assignment 2.

## 9. Your findings on TDD

Write a few lines in your `report.md`, under *4 TDD*, on what you saw in this exercise: what you did, with a commit or a
line as evidence, and a question you are not sure of the answer to. Bullets are fine for now. Some questions to start
from:

- Where did the tests decide the design: the names, the parameters, the split into `HoldAt` and `play_turn`?
- Was any step too big, so that you were red for long? What did you do?
- How did it feel to write the test first, compared with 04, where the code came first?

## Check and commit

```bash
uv run poe check
uv run poe coverage
git add src/pig/computer.py tests/pig/ report.md
git commit -m "Pig: a computer player that holds at a limit, built test first"
git push
```

`uv run poe coverage` should show 100 % for `src/pig/computer.py`: in TDD, no line was written without a test.

### Verify

- [ ] `FakeDie` is in `tests/pig/conftest.py`, and both test files use it through the `fake_die` fixture.
- [ ] `tests/pig/test_computer.py` has a test for each item on the list, and they pass.
- [ ] `src/pig/computer.py` has `HoldAt` and `play_turn`, with names that say why the player holds.
- [ ] `git log --oneline` shows red, green and refactor commits, one cycle after another. Each red commit adds an
      `xfail(strict=True)` mark, and the green commit after it removes it.
- [ ] `uv run poe coverage` shows 100 % for `src/pig/computer.py`.
- [ ] You know which of your strategies wins most, and how you found out.
- [ ] `uv run poe check` passes, and your commits are pushed.

## Read more

- [Test-driven development](../doc/test-driven-development.md), the cycle, an example, and the research
- [Unit testing with pytest](../doc/unit-testing.md), fixtures and `conftest.py`
- pytest, `xfail` and `--runxfail`: https://docs.pytest.org/en/stable/how-to/skipping.html
- Kent Beck, *Test-Driven Development: By Example* (Addison-Wesley, 2002)
- Kent Beck, Canon TDD: https://tidyfirst.substack.com/p/canon-tdd
- Martin Fowler, Test Driven Development: https://martinfowler.com/bliki/TestDrivenDevelopment.html
- pytest, sharing fixtures with `conftest.py`: https://docs.pytest.org/en/stable/reference/fixtures.html
