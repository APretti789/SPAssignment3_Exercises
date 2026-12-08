# Test-driven development

Test-driven development (TDD) is a way of writing code where you write a failing test first, then just enough code to
make it pass, then clean up, in a cycle of a few minutes. This article explains the cycle, shows it on an example,
and compares TDD with other ways of working. It builds on [Software testing](software-testing.md) and
[Unit testing with pytest](unit-testing.md).

The recorded theme *Test-driven development* in Canvas covers the same ground.

## Red, green, refactor

TDD was described by Kent Beck around 2000, as part of Extreme Programming. The work goes in a short cycle:

1. **Red.** Write one small test for the next piece of behaviour. Run it and see it fail. A test you have not seen
   fail might not test anything; and the failure message tells you that the test checks what you think.
2. **Green.** Write the simplest code that makes the test pass. Not the final design: the simplest thing that works,
   even if it looks naive.
3. **Refactor.** Now that all tests pass, improve the structure of both the code and the tests: remove duplication,
   choose better names, extract a function. Run the tests after each change. Then back to red.

Each turn takes minutes, not hours. The tests are never red for long, so when one fails, the cause is in the few lines
you just wrote.

Before you start, write a **test list**: the behaviours you can think of, as short notes. Pick one, make it pass, and
add to the list whenever you think of a new case. The list keeps you from trying to do everything at once.

## An example: Roman numerals

Write a function `to_roman(n)` that turns a number into Roman numerals. The test list, to begin with:

```text
1 -> I, 2 -> II, 3 -> III
5 -> V, 10 -> X
4 -> IV, 9 -> IX
larger numbers: 14, 1994
0 and negative numbers are an error
```

**Red.** The first test, for the simplest case:

```python
def test_one_is_i():
    assert to_roman(1) == "I"
```

It fails: `to_roman` does not exist. That is a fine first red.

**Green.** The simplest code that passes:

```python
def to_roman(n):
    return "I"
```

This looks like cheating, and it is on purpose (*fake it*). It proves the test runs and can pass, and the next test
will force real code.

**Red, green.** Add `2 -> II` and `3 -> III`. Faking no longer works; the obvious implementation does:

```python
def to_roman(n):
    return "I" * n
```

**Red, green.** `5 -> V` and `10 -> X` need more than one symbol. Handle the largest symbol first, then the rest:

```python
def to_roman(n):
    result = ""
    for value, symbol in [(10, "X"), (5, "V"), (1, "I")]:
        while n >= value:
            result += symbol
            n -= value
    return result
```

**Refactor.** The tests for 1, 2, 3, 5 and 10 are now five near-identical functions. Make them one parametrised test,
and move the table out of the function, where it is easy to see and extend:

```python
NUMERALS = [(10, "X"), (5, "V"), (1, "I")]


def to_roman(n):
    result = ""
    for value, symbol in NUMERALS:
        while n >= value:
            result += symbol
            n -= value
    return result


@pytest.mark.parametrize(
    ("number", "roman"), [(1, "I"), (2, "II"), (3, "III"), (5, "V"), (10, "X")]
)
def test_to_roman(number, roman):
    assert to_roman(number) == roman
```

The tests still pass: the refactoring changed the structure, not the behaviour.

**Red, green.** Add `(4, "IV")` and `(9, "IX")` to the test data: red, since 4 gives `IIII`. The green step is
smaller than you might expect. The subtractive forms are just more entries in the table, tried before the smaller
ones: `NUMERALS = [(10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]`.

**Red, green.** `14 -> XIV` passes at once; a test that passes at once is fine, it confirms the design. `1994 ->
MCMXCIV` fails until the rest of the table is there (`M`, `CM`, `D`, `CD`, `C`, `XC`, `L`, `XL`). The last item on
the list, `0` and negative numbers, gives a test with `pytest.raises(ValueError)` and a guard clause at the top of the
function.

The design, a table of values tried from the largest down, came from the tests, one case at a time. Notice also the
*triangulation*: the fake `return "I"` only gave way to a real implementation when a second example made it wrong.

## Why work this way

The claims made for TDD:

- **Every line of code is covered by a test,** because no code was written without a failing test asking for it. You
  get a regression suite as a side effect.
- **The design gets better.** Code written to be tested first is testable by construction: small functions, inputs
  and outputs, dependencies passed in. If a test is hard to write, the design is telling you something before you have
  built it.
- **Small steps and fast feedback.** You always know what you are doing (making this one test pass) and you are never
  far from working code. A mistake shows up within minutes, when it is cheap to find.
- **The tests document the behaviour,** with names like `test_zero_is_an_error`.

And the costs:

- It takes practice, and feels slow at first.
- It fits logic with clear inputs and outputs best. User interfaces, exploratory work where you do not yet know what
  to build, and code around external systems are harder to drive with tests.
- The tests are code too, and must be kept clean. Badly written tests that break on every refactoring cost more than
  they give.

**What the research says** is mixed. Industrial case studies at IBM and Microsoft (Nagappan et al., 2008) found
40 to 90 % fewer defects with TDD, at 15 to 35 % more initial development time. Controlled experiments give smaller and less
consistent effects. A study that took the process apart (Fucci et al., 2017) suggests that much of the benefit comes
from working in **small, steady steps with tests**, more than from writing the test *before* the code. That is a
useful lesson whatever you call your way of working.

## TDD and other ways of working

**Test-last.** Write the code, then the tests. It can give equally good tests, but in practice the tests are often
written less carefully, or not at all when time runs out, and the code was not designed to be tested.

**Test-first without the cycle.** Writing all the tests for a feature first and then all the code loses the small
steps: you are red for a long time and the design is not shaped by the tests one at a time.

**Behaviour-driven development (BDD)** grew out of TDD (Dan North, 2006). It keeps the cycle but phrases tests as
behaviour in the language of the domain, often as *Given ... When ... Then ...* scenarios that non-programmers can read.
Tools such as behave and pytest-bdd run such scenarios.

**Acceptance test-driven development (ATDD)** works one level up: the team and the customer write the acceptance
tests for a feature first, and the feature is done when they pass. Inside, the developers often use TDD.

**Traditional, plan-driven development**, such as the *waterfall* and the *V-model*, has a separate test phase after
the code is written, often by a separate team. Each level of the V (requirements, design, code) has its matching
level of tests (acceptance, integration, unit). TDD moves testing from a phase to a minute-by-minute habit, and from
testers to the developers.

**Continuous integration and DevOps** depend on fast, automated tests: every push runs the whole suite, and nothing
is merged unless it is green. TDD is one way to get that suite; it is not the only one.

## TDD in this course

- In the exercises, you practise the cycle on small problems where it fits well.
- In Assignment 2, the existing code comes without tests, so you cannot do TDD on it directly. You first write
  *characterisation tests* that pin down what it does, then refactor under their protection. The new feature you add
  is built with TDD, and your commit history shows it: a commit with a failing test, a commit that makes it pass, a
  commit that refactors.
- A useful habit for the history: commit each step, with a message that starts with it. The red commit marks the
  failing test `@pytest.mark.xfail(strict=True)`, so that `poe check` stays green, and the green commit removes the
  mark with the code. [05 TDD](../exercise/05-tdd.md) shows how.

## Read more

- The recorded theme *Test-driven development* in Canvas.
- Kent Beck, *Test-Driven Development: By Example* (Addison-Wesley, 2002), the book that defined it.
- Kent Beck, *Canon TDD* (2023), a short description of what TDD is and is not: https://tidyfirst.substack.com/p/canon-tdd
- Martin Fowler, *Test Driven Development*: https://martinfowler.com/bliki/TestDrivenDevelopment.html
- *Is TDD Dead?*, a recorded debate between Kent Beck, Martin Fowler and David Heinemeier Hansson (2014):
  https://martinfowler.com/articles/is-tdd-dead/
- Dan North, *Introducing BDD*: https://dannorth.net/introducing-bdd/
- N. Nagappan, E. M. Maximilien, T. Bhat, L. Williams, *Realizing quality improvement through test driven development:
  results and experiences of four industrial teams*, Empirical Software Engineering 13 (2008).
- D. Fucci, H. Erdogmus, B. Turhan, M. Oivo, N. Juristo, *A Dissection of the Test-Driven Development Process: Does It
  Really Matter to Test-First or to Test-Last?*, IEEE Transactions on Software Engineering 43 (2017).
