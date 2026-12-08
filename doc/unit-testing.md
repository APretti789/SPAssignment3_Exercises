# Unit testing with pytest

A unit test checks one small piece of code, a function or a class, on its own and fast. This article shows how to
write good unit tests in Python with pytest, the tool your repo uses, and what makes code easy or hard to test. It
builds on [Software testing](software-testing.md); the examples use the dice in `src/dice/`.

The recorded theme *Unit testing* in Canvas covers the ideas; it uses Python's `unittest`, and pytest runs those
tests too.

## A test with pytest

A test is a function whose name starts with `test_`, in a file whose name starts with `test_`. You check with a plain
`assert`:

```python
from dice.dice import Die


def test_die_has_six_sides_by_default():
    assert Die().sides == 6
```

Run all the tests with `uv run poe test`, or pytest directly for more control:

```bash
uv run pytest                          # all tests
uv run pytest tests/dice               # one directory
uv run pytest -k total                 # tests whose name contains "total"
uv run pytest -x                       # stop at the first failure
uv run pytest -v                       # one line per test, with its name
```

When an `assert` fails, pytest shows both sides of the comparison, so you rarely need a message of your own:

```text
>       assert hand.total() == 12
E       assert 11 == 12
E        +  where 11 = <dice.dice.Hand object at 0x...>.total()
```

## What makes a good unit test

**One behaviour per test, and a name that says which.** `test_hand_total_is_zero_before_the_first_roll` tells you
what broke without opening the file. A test that checks five things fails for five reasons and tells you about the
first one only.

**Arrange, Act, Assert**, with a blank line or a comment between them if the test is longer than a few lines. The
reader sees at once what is set up, what is done and what is checked.

**Test behaviour, not implementation.** Check what the code does through its public interface, not how it does it.
A test that reaches into private attributes (`die._rng`) or checks which helper methods were called breaks when you
refactor, even though nothing is wrong. Tests that break on every refactoring are the main reason teams give up on
tests.

**FIRST.** Good unit tests are:

- **Fast**: milliseconds each, so you can run all of them after every change.
- **Independent**: no test depends on another having run first, or on the order.
- **Repeatable**: the same result every time, on every computer. No real randomness, no clock, no network.
- **Self-validating**: pass or fail, nothing to read through by hand.
- **Timely**: written together with the code, not months later.

## Expected exceptions

When the code should raise an exception, check that it does with `pytest.raises`:

```python
import pytest


def test_die_needs_at_least_two_sides():
    with pytest.raises(ValueError, match="at least 2 sides"):
        Die(sides=1)
```

The test fails if no exception is raised, or a different one. `match` also checks the message, with a regular
expression.

## Parametrised tests: one test, many cases

When several cases test the same thing with different data, write the test once and give it the data:

```python
@pytest.mark.parametrize("sides", [2, 6, 20])
def test_roll_stays_within_the_sides(sides):
    die = Die(sides=sides, rng=random.Random(1))
    rolls = {die.roll() for _ in range(500)}
    assert rolls == set(range(1, sides + 1))
```

pytest runs it once per value and reports each as its own test, `test_roll_stays_within_the_sides[20]`. This fits
boundary value analysis well: list the edge cases in one place.

## Fixtures: shared setup

A *fixture* is a function that prepares something a test needs. A test asks for it by naming it as a parameter, and
pytest calls the fixture and passes in the result:

```python
@pytest.fixture
def hand_of_three():
    return Hand(count=3, rng=FixedRandom(1, 5, 6))


def test_roll_gives_the_values(hand_of_three):
    assert hand_of_three.roll() == [1, 5, 6]


def test_total_after_roll(hand_of_three):
    hand_of_three.roll()
    assert hand_of_three.total() == 12
```

Each test gets a new object, so tests stay independent. Fixtures used in several test files go in a file named
`conftest.py` in the test directory; pytest finds them there. pytest also has built-in fixtures, such as `tmp_path`
(a new temporary directory), `capsys` (what the code printed) and `monkeypatch` (below).

## Code that is hard to test

Most code that is hard to test is hard for one of three reasons: it is **random**, it **talks to the outside world**
(the keyboard, the screen, files, the clock, the network), or it **does too much at once**. The cure is the same for
all three: separate the decisions from the effects.

### Randomness: give the code its random generator

A die that calls `random.randint` directly cannot be tested for a given value. The dice in `src/dice/` take their
random generator as a parameter instead, with a real one as default:

```python
class Die:
    def __init__(self, sides: int = 6, rng: random.Random | None = None) -> None:
        self._rng = rng or random.Random()
```

A test can then pass a generator with a fixed *seed*, which gives the same sequence every time, or a stand-in that
returns exactly the values the test needs:

```python
class FixedRandom(random.Random):
    def __init__(self, *values: int) -> None:
        super().__init__()
        self._values = list(values)

    def randint(self, a: int, b: int) -> int:
        return self._values.pop(0)
```

Giving an object what it depends on, instead of letting it create or fetch it itself, is called *dependency
injection*. It is the most useful single technique for testable code.

### Input and output: keep them at the edges

A function that both computes a score and prints it can only be tested by capturing what it printed. Split it: one
function computes and returns the score (easy to test), a thin layer prints it. The more of the program that is pure
logic with inputs and return values, the more of it you can test with plain unit tests.

When you cannot change the code yet, pytest can capture and replace things from the outside:

```python
def test_main_prints_the_roll(monkeypatch, capsys):
    monkeypatch.setattr("dice.__main__.Hand", lambda: Hand(count=2, rng=FixedRandom(3, 4)))
    main()
    assert capsys.readouterr().out == "You rolled: 3 4 = 7\n"
```

`monkeypatch` replaces `Hand` in the module under test for this test only and restores it afterwards; `capsys`
captures what was printed. This works, but it is a sign that the code is hard to test. In Assignment 2 you start with
tests like this, and then refactor so that you need fewer of them.

## Test doubles

An object that stands in for a real one in a test is a *test double* (Gerard Meszaros). There are a few kinds, and the
names are worth knowing:

| Kind | What it does | Example |
|---|---|---|
| **Dummy** | Is passed but never used | `None` for a parameter the test does not care about |
| **Stub** | Returns answers given in advance | `FixedRandom` returns the dice values the test needs |
| **Spy** | Records how it was called, to check afterwards | A list that collects every message the game would print |
| **Mock** | Expects certain calls, and the test checks them | `unittest.mock.Mock` with `assert_called_once_with(...)` |
| **Fake** | A working but simpler implementation | A dictionary instead of a database |

In everyday speech the names are used loosely: "mock" and "fake" often mean any test double. The `FakeDie` in the
tests of `pig` is, despite its name, a stub: it returns dice values given in advance, and nothing checks how it was
called.

Python's standard library has `unittest.mock` (`Mock`, `MagicMock`, `patch`), which can play any of these roles.
Use it with care: a test full of mocks checks how the code calls things, which is implementation, and breaks when you
refactor. Prefer stubs and fakes that you pass in, and check results rather than calls.

## Coverage

`uv run poe coverage` runs the tests and shows, for each file in `src/`, the share of lines and branches that ran,
and which lines did not:

```text
Name                   Stmts   Miss Branch BrPart  Cover   Missing
------------------------------------------------------------------
src/dice/__main__.py       7      7      2      0     0%   3-13
src/dice/dice.py          19      0      2      0   100%
```

Read the `Missing` column: those lines no test runs. Then decide whether they need a test. Here `__main__.py` is the
thin layer that prints; the logic it calls is fully tested, so the gap is acceptable. See
[Software testing](software-testing.md) on why the number itself is not the goal.

## Read more

- pytest, how to write and run tests: https://docs.pytest.org/en/stable/how-to/index.html
- pytest, how to invoke pytest: https://docs.pytest.org/en/stable/how-to/usage.html
- pytest, fixtures: https://docs.pytest.org/en/stable/how-to/fixtures.html
- pytest, parametrize: https://docs.pytest.org/en/stable/how-to/parametrize.html
- pytest, monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
- Coverage.py, the tool that measures the coverage: https://coverage.readthedocs.io/en/latest/
- pytest-cov, the plugin behind `--cov`: https://pytest-cov.readthedocs.io/en/latest/
- `unittest.mock` in the Python documentation: https://docs.python.org/3/library/unittest.mock.html
- Martin Fowler, *Mocks Aren't Stubs*: https://martinfowler.com/articles/mocksArentStubs.html
- Martin Fowler, *Unit Test*: https://martinfowler.com/bliki/UnitTest.html
- Gerard Meszaros, *xUnit Test Patterns* (Addison-Wesley, 2007): the test double vocabulary.
