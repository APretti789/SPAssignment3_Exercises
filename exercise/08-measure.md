# 08 Measure the code: the receipt before and after

You measure the pizzeria receipt from 07 as it was before your refactoring and as it is now, with the tools in your
repo, and put the numbers side by side in a table. Then you find out what the numbers say about the code, and, just as
important, what they do not say. Your report in Assignment 3 does the same, in *7 Metrics* and *9 My own refactoring*.

## Background

A *software metric* is a number computed from the code. The tools in this repo give you these:

| Measure | Tool | What it captures |
|---|---|---|
| Cyclomatic complexity | `radon cc` | The number of paths through a function: each `if`, loop, `and` and `or` adds one. Roughly how many tests it takes to run every path |
| Cognitive complexity | `complexipy` | How hard a function is for a person to follow: like cyclomatic complexity, but nesting costs more |
| Maintainability index | `radon mi` | One number per file, 0 to 100, computed from the lines, the cyclomatic complexity and the Halstead volume (the number of operators and operands), with a bonus for comments |
| Raw size | `radon raw` | Lines: all (LOC), lines of code (SLOC), logical lines (LLOC), comments, blank lines |
| Coverage | `pytest --cov` | The lines and branches the tests run |
| Lint warnings | `ruff check` | Breaks of the rules selected in `pyproject.toml` |

[A Python project in 2026](../doc/python-project.md) has more on each tool, and the recorded theme *Code quality
metrics and static code analysis* in Canvas on what the metrics are good for.

A metric is a *proxy*: it counts something that is easy to count, in the hope that it follows something that is
hard to count, such as how easy the code is to understand and to change. Most of the time it does. But the economist
Charles Goodhart noticed a pattern, often quoted as **Goodhart's law**: *"When a measure becomes a target, it ceases
to be a good measure."* Once people are rewarded for a number, they find ways to move the number that do nothing for
the thing it was meant to follow. You will try some of them on your receipt.

## Before you start

You have done [07 Refactoring in small steps](07-refactoring.md), and your work is committed. Pull the latest
material:

```bash
git pull --no-edit upstream main
```

Check that the two tags from 07 are there:

```bash
git tag
git log --oneline 07-before..07-after
```

<details>
<summary>A tag is missing</summary>

`07-before` is the commit where you pulled the receipt from the template, before your first refactoring. Find it in
the history of the package, and tag it:

```bash
git log --oneline -- src/pizzeria
git tag 07-before <commit>
```

The last commit in that list is where the package arrived. `07-after` is your last refactoring of the receipt:

```bash
git tag 07-after            # if it is the commit you are on now
git tag 07-after <commit>   # otherwise
```

</details>

## 1. Measure the code as it is now

You will run the same measurements twice, so put them in a shell function. Paste this into your terminal (Git Bash
on Windows); it lasts until you close the terminal:

```bash
measure() {
    uv run radon cc --show-complexity --average src/pizzeria
    uv run radon mi --show src/pizzeria
    uv run radon raw --summary src/pizzeria
    uv run complexipy --ignore-complexity src/pizzeria
    uv run ruff check src/pizzeria
    uv run pytest tests/pizzeria --cov=pizzeria --cov-branch --cov-report=term
}
```

Then measure, and save the output in a directory of its own:

```bash
mkdir -p metrics
measure > metrics/07-after.txt 2>&1
```

Open `metrics/07-after.txt` and find each number in it. `2>&1` sends the error output to the file too, so that
nothing is lost. `src/pizzeria/__main__.py` has no tests, before or after, so look at the line for `receipt.py`
(and any new files of yours) in the coverage table. Two numbers are easy to miss: the number of functions is in
radon's line *N blocks (classes, functions, methods) analyzed*, and the number of tests in pytest's *collected N
items*.

## 2. Measure the code as it was

Go back to the code as it was at the tag, measure it the same way, and come back:

```bash
git switch --detach 07-before
measure > metrics/07-before.txt 2>&1
git switch -
```

`git switch --detach` puts the files of `07-before` in your working directory, without a branch: a place to look,
not to work. `git switch -` takes you back to the branch you came from, with all your work. Your new files in
`metrics/` are not committed yet, so Git leaves them alone on the way. If Git refuses to switch because you have
uncommitted changes, commit them first, or put them aside with `git stash` and get them back with `git stash pop`.

That is the point of a tag: anyone with your repo can repeat the measurement of the same code, also months later.
`complexipy` remembers its last run and shows the change, as in `(last: 4, Δ = +14)`. You measured the after first,
so the change in `07-before.txt` compares with your refactored code. Ignore that part.

## 3. The table

Create `metrics/07.md`: a table of the numbers before and after, and a line on how to repeat them. Here is a
template to copy into the file. The before column is filled in; the after column is yours to fill:

```markdown
# The pizzeria receipt, before and after the refactoring in 07

Measured with the commands in metrics/07-before.txt and metrics/07-after.txt, at the tags 07-before and 07-after.

| Measure | 07-before | 07-after |
|---|---:|---:|
| Functions | 2 | |
| Highest cyclomatic complexity (function) | 11 (`receipt`) | |
| Average cyclomatic complexity | 9.5 | |
| Highest cognitive complexity (function) | 18 (`receipt`) | |
| Maintainability index, `receipt.py` | 58.05 | |
| Lines of code (SLOC), `receipt.py` | 49 | |
| Tests | 24 | |
| Branches, and coverage of lines and branches, `receipt.py` | 28, 100 % | |
| ruff warnings | 0 | |
```

The before column is the code as you got it; check it against `metrics/07-before.txt`. The after column comes from
`metrics/07-after.txt`: your refactoring was your own, so your numbers are too. Add a row if your output shows something
else worth comparing, such as the number of files. `---:` aligns a column to the right, which makes numbers easy to
compare.

## 4. What do the numbers say?

Write a short paragraph under the table on what changed, in numbers: "the most complex function went from 11 to 5".
Then look closer, and add a line or two on each question:

- **The complexity.** The highest and the average have probably gone down. Add up the cyclomatic complexity of all
  the functions, before and after: did the *total* go down as much? What does that tell you about where the average
  came from?
- **The size.** Did the number of lines go up or down? Is more lines worse?
- **The maintainability index.** Did it go up or down? Look at what it is computed from in the table in
  *Background*: what did your refactorings do to each part? Many find that it goes *down* after a refactoring that
  made the code clearer, since named constants and small functions add lines and names, and the comments that went
  out gave a bonus.
- **The two complexities.** ruff warns above a cyclomatic complexity of 10, and it did not warn about `receipt` before,
  although radon gave it 11. Both measure the same thing, but radon also counts `and` and `or`: two tools, two numbers.
  Which of cyclomatic and cognitive complexity agreed best with your own sense of which function was hard to read?

There is no right answer to each one: the point is to look at a number, and ask what produced it.

## 5. What the numbers do not say

Three experiments. Do each on your code as it is now, and undo it before the next:

```bash
git restore src/pizzeria/ tests/pizzeria/
```

**Rename back.** In `src/pizzeria/receipt.py`, rename one of your good names back to a one-letter name, everywhere it
is used: `total` to `t`, for example. Use the editor's rename (F2 in VS Code), which changes every use and nothing
else. Run `measure`, without saving it. Did any number change? The rename you did first in 07, and perhaps the one
that helped a reader most, is invisible to every tool here.

**Tests that test nothing.** Remove the word `assert` from every test, so that each test computes its result and
throws it away:

```bash
sed -i 's/^\( *\)assert /\1/' tests/pizzeria/test_receipt.py
uv run pytest tests/pizzeria --cov=pizzeria --cov-branch --cov-report=term
```

(On macOS, `sed -i ''`.) The tests pass, and the coverage is the same as before: coverage says which code the tests
*ran*, not what they *checked*. *Mutation testing* measures that instead: it changes the code on purpose, for
example `>=` to `>`, and counts the changes that no test notices. See *Read more*.

**More rules, more warnings.** The repo's ruff rules gave 0 warnings, before and after. Turn on every rule ruff has:

```bash
uv run ruff check --select ALL --statistics src/pizzeria
```

Most of the warnings are about missing type hints and docstrings, and they grow with the number of functions: by this
count your refactoring may have made the code worse. A count of warnings means nothing without the rules behind it.

When you are done, check that the code is back as it was: `git status` shows no changes in `src/` or `tests/`, and
the check passes:

```bash
git status
uv run poe check
```

Now think like someone who is paid by the number. How would you move each metric in your table the "right" way
without making the code any better? Write down one way for each of three metrics, under the table in `metrics/07.md`.
That is Goodhart's law; it is also why a report that only shows numbers convinces nobody.

## 6. Numbers and judgement

The metrics are still useful, when you use them the right way:

- **Compare the same code with itself,** before and after, measured the same way. The absolute values (is 58 a good
  maintainability index?) mean little; the change, and where it happened, means more.
- **Use them to find where to look,** not as a verdict. The function with the highest complexity is a good place to
  start reading. Whether it needs changing is for you to judge.
- **Put them next to what you saw,** when you read the code and changed it. When the numbers and your experience
  agree, that is evidence. When they disagree, find out why: that is often the most interesting thing to write about.

In Assignment 3, your report has tables like this one: *9 My own refactoring* measures your refactoring before and
after, and *7 Metrics* uses the numbers of your group's code too, with the commands and the tags that repeat them.
*7 Metrics* is also where you weigh the numbers against your experience and the literature.

## 7. Your findings on metrics

Write a few lines in your `report.md`, under *7 Metrics*, on what you saw in this exercise: what you did, with a commit
or a line as evidence, and a question you are not sure of the answer to. Bullets are fine for now. Some questions to
start from:

- Which number surprised you most, and what explained it?
- Which change in 07 made the code better without moving any number?
- Would you trust a colleague who said "I refactored the code, and the maintainability index went up by 10"? What
  would you ask?

## Check and commit

```bash
uv run poe check
git add metrics/ report.md
git commit -m "Metrics of the pizzeria receipt, before and after the refactoring"
git push
```

### Verify

- [ ] `metrics/07-before.txt` and `metrics/07-after.txt` have the output of the same measurements, at the tags
  `07-before` and `07-after`.
- [ ] `metrics/07.md` has the table with both columns, says how the numbers were measured, and has your notes on
  what they say and do not say.
- [ ] You can explain what cyclomatic complexity, cognitive complexity, the maintainability index and coverage
  capture, and give an example of what each misses.
- [ ] You can explain Goodhart's law with an example from your own table.
- [ ] `uv run poe check` passes, and your commits are pushed.

## Read more

- [A Python project in 2026](../doc/python-project.md), radon and complexipy, and the other tools
- [Tools: the commands you need](../doc/tools.md), the metrics
- radon, what the metrics mean: https://radon.readthedocs.io/en/latest/intro.html
- G. Ann Campbell, *Cognitive Complexity* (SonarSource, 2017): https://www.sonarsource.com/docs/CognitiveComplexity.pdf
- Goodhart's law: https://en.wikipedia.org/wiki/Goodhart%27s_law
- Martin Fowler, Test Coverage: https://martinfowler.com/bliki/TestCoverage.html
- mutmut, mutation testing for Python (on Windows it needs WSL): https://mutmut.readthedocs.io/
- bandit finds common security problems; try it without installing it, `uvx bandit -r src`:
  https://bandit.readthedocs.io/
- wily follows the metrics through the Git history: https://github.com/tonybaloney/wily
