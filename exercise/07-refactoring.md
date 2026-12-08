# 07 Refactoring in small steps: the pizzeria receipt

You get a short piece of code that works and has good tests, but was written in a hurry: the receipt of a pizzeria. You
find its *code smells*, name them, and remove them one *refactoring* at a time, with the tests green after every step
and a commit for each. You learn the names that programmers use for smells and refactorings, the ones your report in
Assignment 3 asks for.

## Background

Martin Fowler defines a refactoring as *"a change made to the internal structure of software to make it easier to
understand and cheaper to modify without changing its observable behavior"*. Two things follow from that:

- **The behaviour does not change.** The tests that passed before pass after, without being changed. If you also want to
  change what the code does, that is a separate step, with a test of its own. Kent Beck calls it wearing *two
  hats*: you either add function or refactor, never both at once.
- **The steps are small.** Each refactoring is a small, named change that is easy to get right: rename a variable,
  extract a function. Many small steps add up to a big change, and when a step breaks a test you know exactly which
  change did it.

A **code smell** is a sign in the code that something could be better: not a bug, but a hint that the code will be
hard to read or change. Fowler and Beck gave the common smells names, and each smell points to the refactorings that
remove it. The ones in this exercise:

| Code smell | What it looks like | Refactorings that remove it |
|---|---|---|
| Mysterious name | `t`, `o`, `x`, `price(n, s)`: you must read the code to know what it is | Rename Variable, Change Function Declaration |
| Magic number | `0.1`, `49`, `300`, `1.12`: a number whose meaning you must guess | Replace Magic Literal (with a named constant) |
| Duplicated code | The same expression written several times | Extract Function |
| Long function | A function that does several things, and needs comments to be read | Extract Function, Split Loop, Split Phase |
| Comments | A comment that explains unclear code, is out of date, or is old code turned off | Rename, Extract Function, Remove Dead Code |
| Repeated conditionals | A chain of `if`/`elif` that maps a value to a value | Replace Conditional with Lookup Table (a `dict`) |
| Primitive obsession | Data in tuples and strings, read as `o[0]`, `o[2]` | Unpacking with names, Introduce Parameter Object, Replace Primitive with Object |

The names with capitals come from Fowler's catalogue of refactorings, except *Replace Conditional with Lookup
Table*, which is the Python way to do what the catalogue does with other means. Use the names in your commit messages
and in your report: "I extracted a function" says more, and faster, than a description of what you did.

## Before you start

You have done [06 Testing hard-to-test code](06-hard-to-test-code.md), and your work is committed. Pull the new
material, which includes the code of this exercise:

```bash
git pull --no-edit upstream main
uv sync
```

The code is a new package, `src/pizzeria/`, with its tests in `tests/pizzeria/`. From now on it is yours: you change
it in this exercise, the next exercise measures what you did, and the template never changes it again.

## 1. Run it, and run the tests

```bash
uv run python -m pizzeria
```

prints the receipt of an example order: three pizzas, some with extras, for a student who wants it delivered. Read
`src/pizzeria/__main__.py` to see the order. Then read the tests in `tests/pizzeria/test_receipt.py`; they are the
best description of the rules there is. Run them with coverage:

```bash
uv run pytest tests/pizzeria --cov=pizzeria.receipt --cov-branch --cov-report=term-missing
```

Every line and branch of `src/pizzeria/receipt.py` is covered. Unlike in 06, the safety net is already there: here
you can put all your attention on the code.

Mark where you start, with a *tag*, a name for a commit. The next exercise measures the code before and after, and
uses the tag to get back to this version:

```bash
git tag 07-before
git push origin 07-before
```

## 2. Smell the code

Read `src/pizzeria/receipt.py` from top to bottom, and write down each smell you find, with its line, and the
smell's name from the table in *Background*. Do it before you change anything: the list is your plan, and it is
easier to see what is wrong while it still is. You should find at least:

- six mysterious names,
- eight magic numbers (is `0` one? `2`? Decide, and say why),
- a format for a line of the receipt that is written seven times,
- two comments that are wrong, in different ways,
- an `if`/`elif` chain that is a menu in disguise,
- a function, `receipt`, that does five things.

Run the check:

```bash
uv run poe check
```

It passes. None of these smells breaks a rule that ruff checks with the settings of this repo, which is common: the
linter finds a certain kind of problem, and a person reading the code finds others.

## 3. The rhythm

Each step from now on goes the same way:

1. Make one refactoring, as small as you can.
2. Run the tests of the pizzeria:

   ```bash
   uv run pytest tests/pizzeria
   ```

3. Green: commit, with the name of the refactoring in the message. Red: undo the change, and take a smaller step:

   ```bash
   git restore src/pizzeria/
   ```

Undo rather than debug. A failing test after a small step means that the step was not what you thought, and it is
faster to do it again, smaller, than to find out why. The commit messages are of the form

```text
Refactor: Rename Variable, the one-letter names in receipt()
Refactor: Replace Magic Literal, the delivery fee and the free delivery limit
```

so that the history reads as a list of named refactorings. You do not change the tests in this exercise: they are
what tells you that the behaviour is the same. You may add one, when you find something they do not check.

## 4. Rename

Start with the names, since everything after is easier to read with good ones.

**Rename Variable.** Give each one-letter variable in `receipt` a name that says what it holds: `r` is the lines of
the receipt, `t` is a running total, and so on. Look at what `t` holds through the function: first the sum of the
pizzas, then the sum after the discount, then after the delivery. Is one name right for all three? Fowler calls
that *Split Variable*: one variable per meaning, for example `subtotal` and `total`.

**Unpack the tuples.** `o[0]`, `o[1]` and `o[2]` are an order line read by position. Python can give the parts
names where the loop starts:

```python
for pizza, size, extras in order:
```

**Change Function Declaration.** `price(n, s)` is not the price of the order, but of one pizza in one size, without
the extras. Rename the function and its parameters. An editor can do it safely: in VS Code, put the cursor on the
name and press F2 (*Rename Symbol*), which changes it where it is defined and where it is called.

Commit after each kind of rename, with the tests green.

## 5. Comments

Look at the three comments in the code:

- `# order is a list of (pizza, size, extras)` explains a name. With good names, the code says it, and the comment can
  go, or move into the docstring, where it describes what the caller passes in.
- `# 10 % off for students and seniors`: is that what the code does? Check the tests. A comment that lies is worse
  than none. Remove it, or make it true. Do not change the code to match the comment: that would change the
  behaviour, which is a decision for the owner of the pizzeria, with a test first.
- `# x = x * 1.25 ...` is old code, or future code, turned off. **Remove Dead Code**: Git remembers it, if anyone
  ever wants it back.

## 6. Name the numbers

**Replace Magic Literal** (in the first edition of Fowler's book: *Replace Magic Number with Symbolic Constant*).
Give each number with a meaning a name, as a constant at the top of the module, after the imports and before the
functions, and use the name in the code:

```python
DELIVERY_FEE = 49
FREE_DELIVERY_FROM = 300
```

In Python, a name in capitals says "a constant: do not change me". Take a group of numbers that belong together per
commit: the delivery, the discount, the extras, the VAT. Some numbers are better as a calculation than as a name:
`1.12` is `1 + VAT_RATE`, and `36` is the width of the text plus the width of the amount.

Not every number is magic. `0` as a starting sum and `2` in "twice as much" may be clearer as they are. What
matters is whether a reader understands the number without guessing, and whether it would have to be changed in
more places than one.

## 7. Remove the duplication

Seven lines of `receipt` build a line of the receipt the same way:

```python
"Subtotal".ljust(28) + f"{t:8.2f}"
```

**Extract Function**: write the format once, in a function with a name that says what it is, and call it from
each place:

```python
def line(text, amount):
    """Return a line of the receipt: the text, then the amount, right-aligned."""
    return text.ljust(28) + f"{amount:8.2f}"
```

Replace one call site first, run the tests, then the others; one commit for the whole step is enough. The two
widths, `28` and `8`, now live in one place, which is the point: a wider receipt is one change, not seven.

## 8. Replace the conditional with a lookup

The `if`/`elif` chain in the price function maps a name to a price: it is a menu. A `dict` says so directly:

```python
MENU = {
    "margherita": 85,
    ...
}
```

Replace the chain with a lookup in `MENU`, and do the same for the sizes. The tests protect you, but only as far as
they reach. What did the old code do with the size `"medium"`, or `"Small"`? What does your new code do? None of the
tests tries it, so they cannot tell you: you have to read the old code and make sure the new does the same. That is
the limit of a safety net; when you find such a gap, add a test for it in `tests/pizzeria/test_receipt.py`, and
commit it, before you refactor. (`dict.get` takes a default, which may help.)

An unknown pizza must still give `ValueError` with the same message, not a `KeyError`: there is a test for that.

## 9. Make the long function short

`receipt` still does five things: it prices each pizza, adds up, gives the discount, adds the delivery and formats
the lines. **Extract Function** for each thing that has a name, one per commit, for example:

- the price of the extras on a pizza, `extras_price(size, extras)`,
- the delivery fee for a total,
- the VAT included in a total,
- the lines of the receipt for one pizza.

Aim for a `receipt` that reads like a summary of what a receipt is, and functions that each do one thing and can be
understood without the others. A good extracted function takes what it needs as parameters and returns a value: it
does not reach out for variables of its caller. Fowler has more refactorings for a long function, if you want to go
further: *Split Loop* (one loop that adds up and one that formats), and *Split Phase* (first calculate everything,
then format it).

Stop when the next step does not make the code easier to read. Ten one-line functions can be as hard to follow as
one long function.

## 10. Look back

Read your `receipt.py` from top to bottom, as someone who has not seen it before. Is there a smell left on your list
of smells? You may choose to leave one, as long as you can say why. One that is often left: the order is still a
list of tuples (*primitive obsession*). Changing it into a class of its own (*Introduce Parameter Object*) would
change how every caller makes an order, the tests included: a bigger step, with its own trade-offs.

Mark where you ended, and look at the work as a whole:

```bash
git tag 07-after
git log --oneline 07-before..07-after
git diff --stat 07-before 07-after
```

The log should read as a list of named refactorings, each a small step. The diff should show changes in
`src/pizzeria/`, and in `tests/pizzeria/` only the tests you added: the tests you got are the same, and they still
pass.

## 11. Your findings on refactoring

Write a few lines in your `report.md`, under *6 Clean code*, on what you saw in this exercise: what you did, with a
commit or a line as evidence, and a question you are not sure of the answer to. Bullets are fine for now. Some
questions to start from:

- Which refactoring made the biggest difference to how easy the code is to read? Which made the smallest?
- Did a step ever go red? What had you missed, and did you undo or debug?
- Where did the tests not protect you, and how did you notice?

Use the names of the smells and the refactorings when you write. Practise them here, so that they come naturally
when you write about your own refactoring in *9 My own refactoring*.

## Check and commit

```bash
uv run poe check
git add report.md
git commit -m "Report: my findings on refactoring the receipt"
git push
git push origin 07-after
```

If you made the tag `07-after` before the last commit of your refactoring, move it to where you are now, and push it
again:

```bash
git tag -f 07-after
git push -f origin 07-after
```

### Verify

- [ ] The tags `07-before` and `07-after` are on the commits where you started and ended, and they are pushed.
- [ ] `git log --oneline 07-before..07-after` shows small refactorings, one per commit, each with its name.
- [ ] `tests/pizzeria/` is the same as at `07-before` (or has new tests only), and every test passes.
- [ ] `src/pizzeria/receipt.py` has no one-letter names, no magic numbers, no duplicated line format, no comment that
  lies, and a `receipt` that reads like a summary.
- [ ] You can name each smell you found, and the refactoring that removed it.
- [ ] `uv run poe check` passes, and your commits are pushed.

## Read more

- Martin Fowler, *Refactoring: Improving the Design of Existing Code* (2nd ed., Addison-Wesley, 2018): chapter 1 is
  a worked example much like this one, chapter 3 the code smells
- Martin Fowler, the catalogue of refactorings: https://refactoring.com/catalog/
- Refactoring Guru, code smells and refactorings with pictures: https://refactoring.guru/refactoring/smells
- Martin Fowler, Workflows of Refactoring, with the two hats: https://martinfowler.com/articles/workflowsOfRefactoring/
- VS Code, refactoring: https://code.visualstudio.com/docs/editing/refactoring
- [Tools: the commands you need](../doc/tools.md)
