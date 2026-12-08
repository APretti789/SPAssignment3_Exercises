# 04 Unit tests and coverage: test the game of Pig

You get the rules of a small dice game, Pig, as code without any tests. You play it by hand to learn the rules, then
write the unit tests for it with pytest: one rule per test, the start of a game, the errors, and the edge cases. You use
the coverage report to find what no test runs yet, and then find out why full coverage does not mean that the code is
right. The exercises after this one build on the same game.

## Background

A *unit test* checks a small part of the code, a function or a class, on its own and fast. Each test sets up a
situation, does one thing, and checks the result:

```python
def test_hold_adds_the_turn_total_to_the_score():
    game = PigGame(["Ada", "Bo"])  # arrange: the situation
    game.turn_total = 7

    game.hold()  # act: the one thing the test is about

    assert game.scores["Ada"] == 7  # assert: what should be true now
```

This is *arrange, act, assert*. An empty line between the three parts makes a test easy to read. The name of the
test says what should happen, as a sentence, so that a failing test tells you which rule is broken before you read
its code.

*Coverage* measures which lines, and which branches of each `if`, the tests run. It finds the code no test has
touched. It cannot tell you whether the tests check the right things.

## Before you start

You have done [03 Markdown](03-markdown.md), so `report.md` is in your repo, and your work is committed. Pull the
new material, which includes the code of this exercise:

```bash
git pull --no-edit upstream main
uv sync
```

## 1. Play the game

Start with the game as a program:

```bash
uv run python -m pig_cli
```

Play a game against the computer: `r` to roll, `h` to hold, `Ctrl-C` to quit in the middle. This is a quick version
of Pig in the terminal, with its own copy of the rules.

## 2. Play the rules by hand

The code you test in this exercise is the rules alone, without a user interface: `src/pig/game.py`. Read the
docstring of `PigGame`. It is the specification: where the game and the docstring disagree, the docstring is right.
Then play a few turns in the Python interpreter, which runs each line you type:

```bash
uv run python
```

```python
>>> from pig.game import PigGame
>>> game = PigGame(["Ada", "Bo"], goal=20)
>>> game.player
'Ada'
>>> game.roll()
4
>>> game.turn_total
4
>>> game.hold()
>>> game.scores
{'Ada': 4, 'Bo': 0}
>>> game.player
'Bo'
```

Your rolls are different, since the die is random. Go on until someone wins, and try what happens when you roll a 1,
when you roll or hold after the game is over, and when you create a game with one player. Quit with `exit()`.

<details>
<summary>Nothing happens in Git Bash when you start <code>uv run python</code></summary>

Some versions of Git Bash cannot run an interactive program directly. Start it through `winpty`, which comes with
Git Bash:

```bash
winpty uv run python              # the interpreter
winpty uv run python -m pig_cli    # the game
```

Or use the terminal in VS Code.

</details>

## 3. Make a test list

Read `game.py` through, and write down what to test, one line per behaviour, before you write any test. Start
from the rules in the docstring, then add what the code does beyond them, for example:

- A new game: who starts, the scores, the goal.
- A roll from 2 to 6 adds to the turn total; a 1 loses it and ends the turn.
- Holding adds the turn total to the score and ends the turn; the turn goes round to the first player again.
- Reaching the goal wins, and then nothing more can be done.
- The games that cannot be created.

Keep the list in a comment at the top of the test file, or in a note of your own, and tick off each line as you go.

## 4. The first test, and a fixture

Create the directory `tests/pig/` and the file `tests/pig/test_game.py`. Start with a fixture and one test:

```python
"""Tests for pig.game."""

import pytest

from pig.game import PigGame


@pytest.fixture
def game():
    """A two-player game with a low goal, so that a few rolls can win it."""
    return PigGame(["Ada", "Bo"], goal=20)


def test_the_first_player_starts(game):
    assert game.player == "Ada"
```

A *fixture* is a function that sets up what the tests need. pytest calls it for each test that has a parameter with
its name, so every test gets a new game of its own.

Run the test:

```bash
uv run pytest tests/pig -v
```

`-v` lists each test by name, with `PASSED` or `FAILED`. Two more ways to run them:

```bash
uv run pytest tests/pig -v -k goal   # only the tests whose names contain goal
uv run poe test                      # all the tests in the repo
```

When you choose what to run, call pytest directly, since `poe test` is pytest with a name.

## 5. Write the tests of a new game

Now write three tests of a new game yourself. Add this to the file, below the first test, as a start:

```python
def test_the_scores_start_at_zero(game):
    pytest.fail("write this test")


def test_a_new_game_is_not_over(game):
    pytest.fail("write this test")


def test_the_goal_is_100_when_none_is_given():
    pytest.fail("write this test")
```

Run the tests:

```bash
uv run pytest tests/pig -v
```

The three new ones fail, with your message. `pytest.fail` marks a test that is not written yet, so it cannot pass by
mistake. Replace it, one test at a time, with what the test checks, and run the tests after each:

- **The scores start at zero.** What does `game.scores` hold for a new game?
- **A new game is not over.** Which method of `PigGame` tells you?
- **The goal is 100 when none is given.** The fixture gives a goal, so this test creates a game of its own, without
  one, and does not take `game` as a parameter.

Try each on your own first. If you are stuck, compare with a solution:

<details>
<summary>The scores start at zero</summary>

```python
def test_the_scores_start_at_zero(game):
    assert game.scores == {"Ada": 0, "Bo": 0}
```

Comparing the whole dict checks both players, and that there are no others.

</details>

<details>
<summary>A new game is not over</summary>

```python
def test_a_new_game_is_not_over(game):
    assert not game.is_over()
```

</details>

<details>
<summary>The goal is 100 when none is given</summary>

```python
def test_the_goal_is_100_when_none_is_given():
    game = PigGame(["Ada", "Bo"])

    assert game.goal == 100
```

The test sets up its own game, and has an empty line between arrange and assert.

</details>

## 6. Control the die

A test of `roll()` needs to know what the die shows. As in the `dice` example, the game takes the die from outside,
so a test can give it a stand-in that rolls what the test asks for.

Add this class to `tests/pig/test_game.py`, between the imports and the fixture:

```python
class FakeDie:
    """A stand-in for dice.Die whose rolls are given in advance."""

    def __init__(self, *values: int) -> None:
        self.values = list(values)

    def roll(self) -> int:
        return self.values.pop(0)
```

The game only calls `roll()` on its die, so anything with that method will do. A test gives the game a `FakeDie`
with the rolls it wants, in one of two ways:

```python
game.die = FakeDie(5, 1)                         # in a test that uses the fixture
game = PigGame(["Ada", "Bo"], die=FakeDie(5, 1))  # when the test creates its own game
```

The first roll is then a 5, the second a 1.

Here is the first test of a rule, with a `FakeDie`. Add it to your file:

```python
def test_a_roll_adds_to_the_turn_total(game):
    game.die = FakeDie(5)

    game.roll()

    assert game.turn_total == 5
```

Run the tests:

```bash
uv run pytest tests/pig -v
```

The test has three parts, each separated by an empty line:

- **Arrange**: set up what the test needs. The fixture gives the game, and the `FakeDie` decides that the roll is
  a 5.
- **Act**: do the one thing the test is about, here a roll.
- **Assert**: check the result. The die showed a 5, so the turn total is 5.

## 7. Write the tests of the rules

Write the rest of the tests of the rules on your list in the same way. Add this as a start:

```python
def test_rolls_add_up_during_a_turn(game):
    pytest.fail("write this test")


def test_a_1_loses_the_turn_total_and_passes_the_turn(game):
    pytest.fail("write this test")


def test_a_hold_adds_the_turn_total_to_the_score(game):
    pytest.fail("write this test")


def test_a_hold_without_any_roll_passes_the_turn(game):
    pytest.fail("write this test")
```

Use arrange, act, assert, and one behaviour per test: the name says what the test checks, and the test checks
that and nothing more. For each test, decide first what the die shows, then what the game should look like after.

- **Rolls add up during a turn.** Two rolls, and the turn total is their sum.
- **A 1 loses the turn total and passes the turn.** A roll first, so there is something to lose. Two asserts are
  fine here: they check the two halves of one rule.
- **A hold adds the turn total to the score.** A roll, then a hold.
- **A hold without any roll passes the turn.** No `FakeDie` needed.

Replace `pytest.fail` one test at a time, and run the tests after each:

```bash
uv run pytest tests/pig -v
```

Try each on your own first. If you are stuck, compare with a solution:

<details>
<summary>Rolls add up during a turn</summary>

```python
def test_rolls_add_up_during_a_turn(game):
    game.die = FakeDie(5, 3)

    game.roll()
    game.roll()

    assert game.turn_total == 8
```

</details>

<details>
<summary>A 1 loses the turn total and passes the turn</summary>

```python
def test_a_1_loses_the_turn_total_and_passes_the_turn(game):
    game.die = FakeDie(5, 1)
    game.roll()

    game.roll()

    assert game.turn_total == 0
    assert game.player == "Bo"
```

The first roll is part of the arrange: it sets up a turn total to lose. The act is the roll of the 1.

</details>

<details>
<summary>A hold adds the turn total to the score</summary>

```python
def test_a_hold_adds_the_turn_total_to_the_score(game):
    game.die = FakeDie(5)
    game.roll()

    game.hold()

    assert game.scores["Ada"] == 5
```

</details>

<details>
<summary>A hold without any roll passes the turn</summary>

```python
def test_a_hold_without_any_roll_passes_the_turn(game):
    game.hold()

    assert game.scores["Ada"] == 0
    assert game.player == "Bo"
```

Nothing to arrange beyond the fixture, so the test starts with the act.

</details>

## 8. Many cases with `parametrize`

A roll of 2, 3, 4, 5 or 6 should all behave the same. Rather than five copies of one test, give pytest the values:

```python
@pytest.mark.parametrize("value", [2, 3, 4, 5, 6])
def test_a_roll_from_2_to_6_adds_to_the_turn_total(game, value):
    game.die = FakeDie(value)

    game.roll()

    assert game.turn_total == value
```

pytest runs it once per value: the parameter `value` gets 2 the first time, then 3, and so on. The test covers
what `test_a_roll_adds_to_the_turn_total` did, which only tried a 5.

In `tests/pig/test_game.py`, replace `test_a_roll_adds_to_the_turn_total` with this test. Then run the tests:

```bash
uv run pytest tests/pig -v -k roll_from
```

`-v` shows each value as a test of its own, such as `test_a_roll_from_2_to_6_adds_to_the_turn_total[2]`.

### Several values per case

When each case needs more than one value, such as the rolls and the turn total they give, name the parameters in a
tuple and give each case as a tuple, one row per case. The list reads as a table:

```python
@pytest.mark.parametrize(
    ("rolls", "turn_total"),
    [
        ([4], 4),
        ([5, 3], 8),
        ([6, 6, 6], 18),
        ([2, 2, 2, 2, 2, 2], 12),  # many small rolls
    ],
)
def test_rolls_add_up_to_the_turn_total(game, rolls, turn_total):
    game.die = FakeDie(*rolls)

    for _ in rolls:
        game.roll()

    assert game.turn_total == turn_total
```

`FakeDie(*rolls)` gives the values of the list one by one, as if you had written `FakeDie(5, 3)`. A comment at the
end of a row says why the case is there, when it is not obvious.

In `tests/pig/test_game.py`, replace `test_rolls_add_up_during_a_turn` with this test, which tries more cases. Run it:

```bash
uv run pytest tests/pig -v -k add_up
```

## 9. Write a parametrized test

Write one parametrized test yourself: the turn goes round to the first player again, with 2, 3 and 4 players. Add
this as a start:

```python
@pytest.mark.parametrize("count", [2, 3, 4])
def test_the_turn_goes_round_to_the_first_player_again(count):
    pytest.fail("write this test")
```

- The fixture has two players, so the test creates a game of its own, with `count` players.
- A hold without any roll passes the turn. How many holds bring the turn back to the first
  player?

Try it on your own first. If you are stuck, compare with a solution:

<details>
<summary>The turn goes round to the first player again</summary>

```python
@pytest.mark.parametrize("count", [2, 3, 4])
def test_the_turn_goes_round_to_the_first_player_again(count):
    players = [f"Player {n}" for n in range(1, count + 1)]
    game = PigGame(players)

    for _ in range(count):
        game.hold()

    assert game.player == "Player 1"
```

The names are made from `count`, so that one test works for any number of players.

</details>

## 10. The errors

Some games cannot be created, and nothing can be done once the game is over. The code raises an exception, and a
test checks that it does with `pytest.raises`:

```python
def test_pig_needs_at_least_two_players():
    with pytest.raises(ValueError, match="at least 2 players"):
        PigGame(["Ada"])
```

The test passes only if the code inside the `with` raises a `ValueError` whose message matches. Add it to your file
and run the tests:

```bash
uv run pytest tests/pig -v
```

## 11. Write the tests of the errors

Read `game.py` and find every `raise`: each one needs a test. Add this as a start:

```python
def test_pig_needs_at_least_two_players_also_with_none():
    pytest.fail("write this test")


def test_the_players_need_different_names():
    pytest.fail("write this test")


def test_the_goal_must_be_at_least_1():
    pytest.fail("write this test")


def test_a_goal_of_1_is_allowed():
    pytest.fail("write this test")


def test_no_roll_after_the_game_is_over(game):
    pytest.fail("write this test")


def test_no_hold_after_the_game_is_over(game):
    pytest.fail("write this test")
```

- **The limits.** A test of a limit tries both sides of it: zero players as well as one, a goal of 0 that is refused
  and a goal of 1 that is allowed.
- **The message.** `match` checks part of the message, so that the test knows it is this error and not another
  `ValueError`. Copy a few words from the `raise` in `game.py`.
- **After the game is over.** Play a game to its end first, in the arrange: with the goal 20 in the fixture, a few
  rolls of 6 and a hold. Which exception does `game.py` raise then?
- **A table of errors.** The three tests of `ValueError` differ only in the players or the goal, and the message.
  When they work, try to make them one test with a table of cases.

Try each on your own first. If you are stuck, compare with a solution:

<details>
<summary>At least two players, also with none</summary>

```python
def test_pig_needs_at_least_two_players_also_with_none():
    with pytest.raises(ValueError, match="at least 2 players"):
        PigGame([])
```

</details>

<details>
<summary>The players need different names</summary>

```python
def test_the_players_need_different_names():
    with pytest.raises(ValueError, match="different names"):
        PigGame(["Ada", "Ada"])
```

</details>

<details>
<summary>The goal must be at least 1, and 1 is allowed</summary>

```python
def test_the_goal_must_be_at_least_1():
    with pytest.raises(ValueError, match="at least 1"):
        PigGame(["Ada", "Bo"], goal=0)


def test_a_goal_of_1_is_allowed():
    game = PigGame(["Ada", "Bo"], goal=1)

    assert game.goal == 1
```

</details>

<details>
<summary>The errors of a new game, as one table</summary>

```python
@pytest.mark.parametrize(
    ("players", "goal", "message"),
    [
        (["Ada"], 100, "at least 2 players"),
        ([], 100, "at least 2 players"),  # none at all, the other side of the limit
        (["Ada", "Ada"], 100, "different names"),
        (["Ada", "Bo"], 0, "at least 1"),
    ],
)
def test_a_new_game_that_cannot_be_created(players, goal, message):
    with pytest.raises(ValueError, match=message):
        PigGame(players, goal=goal)
```

One test, four rows: a new error is one more row. Which do you find easier to read, the table or the separate tests?
Either is fine to keep.

</details>

<details>
<summary>No roll or hold after the game is over</summary>

```python
def test_no_roll_after_the_game_is_over(game):
    game.die = FakeDie(6, 6, 6, 6)
    for _ in range(4):
        game.roll()
    game.hold()

    with pytest.raises(RuntimeError, match="the game is over"):
        game.roll()


def test_no_hold_after_the_game_is_over(game):
    game.die = FakeDie(6, 6, 6, 6)
    for _ in range(4):
        game.roll()
    game.hold()

    with pytest.raises(RuntimeError, match="the game is over"):
        game.hold()
```

Four sixes are 24, over the goal of 20, so Ada wins on the hold. The two tests share their arrange: a second
fixture, `won_game`, could hold it.

</details>

## 12. Find what no test runs

Make the coverage report in HTML:

```bash
uv run pytest --cov --cov-report=html
```

Open `htmlcov/index.html` and click the row `src/pig/game.py` (the report lists every package; the others are for
later). Green lines are run by a test, red lines are not, and a yellow line is an `if` where the tests only took one
of the two ways. This shows the same in the terminal:

```bash
uv run poe coverage
```

In the row for `src/pig/game.py`, the `Missing` column has the lines no test ran, and an arrow such as `55->56` a
jump from one line to another that no test made.

Check that `src/pig/game.py` has 100 % coverage, lines and branches. If it has not, find the red and yellow lines,
and write the tests that are missing until it has.

## 13. Full coverage, and still a bug

You have 100 % coverage. Every line has run, and every `if` has gone both ways. Is the code right?

Look at your list again, and at the edges of each rule. The docstring says that the first player whose score
*reaches* the goal wins. Do your tests say what happens when a hold gives a score exactly at the goal, 20 in your
fixture? None of the tests so far does: the games they play to the end stop at 24.

Add this test to `tests/pig/test_game.py`. Four rolls of 6, 6, 4 and 4 make 20, and the hold should win the game:

```python
def test_a_score_exactly_at_the_goal_wins(game):
    game.die = FakeDie(6, 6, 4, 4)
    for _ in range(4):
        game.roll()

    game.hold()

    assert game.winner == "Ada"
```

Run it:

```bash
uv run pytest tests/pig -v -k exactly
```

It fails: you have found a bug. Read what pytest says: which value did the test expect, and which did it get?

## 14. Fix the bug

Open `src/pig/game.py`, and find the line in `hold` that decides whether the player has won. Why does a score of 20
not win when the goal is 20? Fix the line, and run all the tests of `pig`:

```bash
uv run pytest tests/pig -v
```

They should all pass: the new test, which shows that the bug is gone, and the old ones, which show that the fix broke
nothing else.

<details>
<summary>The fix</summary>

The game compares with `>`, so the score has to pass the goal, not reach it. It should be `>=`:

```python
        if self.scores[self.player] >= self.goal:
```

</details>

You wrote the test before you fixed the code, so you have seen it fail for the right reason: that is the idea
behind test-driven development.

## 15. Your findings on unit tests

Write a few lines in your `report.md`, under *3 Unit tests*, on what you saw in this exercise: what you did, with a
commit or a line as evidence, and a question you are not sure of the answer to. Bullets are fine for now. Some questions
to start from:

- Coverage ran the line with the bug, and both of its branches. Why did that not find it?
- What does 100 % coverage tell you, and what does it not? Is a low coverage more or less informative than a high?
- Which other edges of the rules would you test: a hold with a turn total of zero, a goal of 1?

## Check and commit

```bash
uv run poe check
git add tests/pig/test_game.py src/pig/game.py report.md
git commit -m "Pig: unit tests of the rules, and the bug at the goal fixed"
git push
```

### Verify

- [ ] `tests/pig/test_game.py` tests every rule in the docstring, uses a fixture, `parametrize` and `pytest.raises`.
- [ ] Each test has one behaviour, a name that says what should happen, and arrange, act, assert.
- [ ] `uv run poe coverage` shows 100 % for `src/pig/game.py`, lines and branches.
- [ ] The test of a score exactly at the goal passes, after it failed on the code you were given.
- [ ] You can explain why full coverage did not find the bug.
- [ ] `uv run poe check` passes, and your commit is pushed.

## Read more

- pytest, how to write and report assertions: https://docs.pytest.org/en/stable/how-to/assert.html
- pytest, fixtures: https://docs.pytest.org/en/stable/how-to/fixtures.html
- pytest, parametrizing tests: https://docs.pytest.org/en/stable/how-to/parametrize.html
- Coverage.py, branch coverage: https://coverage.readthedocs.io/en/latest/branch.html
- Martin Fowler, Test coverage: https://martinfowler.com/bliki/TestCoverage.html
- [Tools: the commands you need](../doc/tools.md)
