# Software testing: why, what and how

This article gives an overview of software testing: why we test, what a test is, and the many kinds of testing you
will hear about. It is the background for the two that follow, [Unit testing with pytest](unit-testing.md) and
[Test-driven development](test-driven-development.md).

The recorded theme *Introduction to software testing* in Canvas covers the same ground.

## Why we test

A program is tested to find out whether it does what it should. That sounds obvious, but it has two sides:

- **Finding defects.** A test that fails shows that something is wrong. Edsger Dijkstra put the limit of this
  plainly: testing can show the presence of bugs, never their absence. No number of tests proves a program correct.
- **Building confidence to change the code.** This is the reason that matters most in this course. Code that is
  used gets changed: new features, fixed bugs, cleaner structure. Every change risks breaking something that worked.
  A suite of automated tests that runs in seconds tells you after each change whether the old behaviour is still
  there. Without it, every change is a gamble, and code that no one dares to change slowly rots.

That second side is why tests are part of *sustainable* programming. Refactoring, which you do in both assignments,
means changing the structure of code without changing what it does. You can only know that you did not change what
it does if tests tell you.

## What a test is

An automated test is a small program that runs a piece of your code and checks the result. Almost every test has the
same three parts, often called **Arrange, Act, Assert**:

```python
def test_hand_total_is_the_sum_of_the_dice():
    hand = Hand(count=3, rng=FixedRandom(1, 5, 6))  # Arrange: set up what the test needs
    hand.roll()  # Act: do the thing being tested
    assert hand.total() == 12  # Assert: check the result
```

A test checks an **expected result** that you decided on beforehand. It does not ask the code what the answer is;
it knows. Where the expected result comes from (a specification, a calculation by hand, the behaviour of the old
system) is called the *test oracle*, and it is often the hardest part of writing a test.

Some words you will meet:

- A **test case** is one test: one situation and its expected result.
- A **test suite** is a collection of tests run together; in your repo, everything in `tests/`.
- A **failure** is a test whose check did not hold. An **error** is a test that crashed before it got to check.
- A **regression** is a bug in something that used to work. *Regression testing* means running the old tests again
  after a change, which is what an automated suite does every time you run it.

## Levels: how much of the system a test covers

Tests are often sorted by how big a part of the system they exercise.

| Level | Tests | Example in a dice game | Speed |
|---|---|---|---|
| **Unit** | One unit, a function or a class, on its own | The score of a given set of dice | Milliseconds |
| **Integration** | Several units, or your code with a database, a file or a network service | The game saves a high score to a file and reads it back | Slower |
| **System** (end to end) | The whole program, from the outside, as a user would | Start the game, press keys, check what the screen shows | Slowest |
| **Acceptance** | Whether the system does what the customer asked for, often written with them | "A player can play a full game of 15 rounds and see the final score" | Varies |

There is no sharp line between unit and integration tests, and people disagree on what a "unit" is: a single
function, a class, or a small group of classes that work together. What matters more is the property the levels
trade off: **small tests are fast, precise and stable**; when one fails, you know exactly where to look. **Big tests
are slow and fragile, but realistic**: they find problems in how the parts fit together that no unit test can see.

### The test pyramid

Mike Cohn's *test pyramid* says to have many unit tests at the bottom, fewer integration tests in the middle, and a
few system tests at the top. The reasoning is the trade-off above: put most of your checks where they are cheap, and
use the expensive tests for what only they can find.

```text
          /\          few: system tests, through the user interface
         /  \
        /----\        some: integration tests
       /      \
      /--------\      many: unit tests
```

The pyramid is a rule of thumb, not a law. Some argue for more integration tests (the *testing trophy*), since they
test what the user actually sees with fewer test doubles. The point to keep is the trade-off itself: know what each
kind of test costs and what it can find.

## Other ways to sort tests

**By what is tested.**

- *Functional* tests check what the system does: given this input, that output.
- *Non-functional* tests check how well it does it: performance (is it fast enough under load?), security (can it be
  broken into?), usability (can people use it?), accessibility, reliability.

**By what the tester knows.**

- *Black-box* testing uses only the specification: what goes in and what should come out, without looking at the
  code. Techniques: *equivalence partitioning* (pick one value from each group of inputs that should behave the same)
  and *boundary value analysis* (test at the edges of each group, where the bugs live: 0, 1, the maximum, one past
  it).
- *White-box* testing uses the code: write tests so that every line, every branch, every path runs. Code coverage
  measures this.

**By how it is run.**

- *Manual* testing: a person follows steps, or explores. *Exploratory testing* is skilled, unscripted manual testing:
  you use the program, form ideas of what might break, and try them. It finds things no one thought to automate.
- *Automated* testing: the tests are code, run by a tool. They are cheap to run again, so they can run after every
  change.

**Static and dynamic.** Everything above is *dynamic*: the code runs. *Static* analysis reads the code without running
it: the linter (ruff), type checkers, and tools that measure complexity. It is not testing in the strict sense, but it
finds defects and smells early and cheaply, and it is part of the same safety net.

## Some kinds of testing you will meet in this course

- **Characterisation tests** (Michael Feathers) pin down what existing code *does*, not what it should do, so that you
  can change it safely. You meet them in Assignment 2, where the code comes without tests: first you write tests that
  describe its current behaviour, bugs included, then you refactor.
- **Smoke tests** are a few quick tests that check the program starts and the most basic things work.
- **Mutation testing** tests your tests. A tool (mutmut, for Python) makes small changes to your code, such as `<`
  into `<=`, and runs the tests. If no test fails, your tests did not notice the change: they are weaker than the
  coverage number suggests.
- **Property-based testing** (Hypothesis, for Python) checks a property for many generated inputs instead of one
  example: "for any five dice, the score of *chance* is their sum".

## Code coverage: useful, but not a goal

Code coverage is the share of the code that ran during the tests: lines, or better, branches (both sides of every
`if`). `uv run poe coverage` shows it, file by file, with the lines that never ran.

Coverage is good at one thing: showing **what is not tested at all**. A line the tests never run is a line no test
can protect. It is bad at showing that the tests are good: a test that runs a line but checks nothing still counts.
Use coverage to find gaps, and do not chase a number for its own sake. A common target for logic, such as the rules
of a game, is around 80 to 90 % branch coverage; code that only draws a user interface is often tested less, or in other
ways.

## Testing and the way you work

When are the tests written? There are three common answers:

- **Test-last**: write the code, then the tests. It is the most common way, and the tests are easy to skip when
  time is short.
- **Test-first**: write a test before the code it tests. *Test-driven development* (TDD) makes this a short cycle:
  one failing test, the code to make it pass, then clean up. See [Test-driven development](test-driven-development.md).
- **No automated tests**, only manual checking. Common in old code, which is part of why old code is hard to change.

Whichever way, the tests that end up in the repo are what protects the code the next time someone changes it.

## Read more

- The recorded themes *Introduction to software testing* and *Unit testing* in Canvas.
- Martin Fowler, *The Practical Test Pyramid* (Ham Vocke): https://martinfowler.com/articles/practical-test-pyramid.html
- Martin Fowler, *Test Coverage*: https://martinfowler.com/bliki/TestCoverage.html
- Michael Feathers, *Working Effectively with Legacy Code* (Prentice Hall, 2004): characterisation tests and seams.
- The ISTQB glossary, for the standard terms: https://glossary.istqb.org/
- Hypothesis, property-based testing for Python: https://hypothesis.readthedocs.io/
- mutmut, mutation testing for Python: https://mutmut.readthedocs.io/
