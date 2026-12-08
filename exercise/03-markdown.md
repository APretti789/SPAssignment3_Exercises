# 03 Markdown: document the dice, and start the report

You write a short Markdown document about the `dice` example in your repo: what the code does, a piece of it, its
measurements in a table, a screenshot of its test coverage, and two diagrams. You learn the Markdown you need for
READMEs and for the report in Assignment 3, and you get to know the example code, the tests and the tools a little
better on the way. Last, you set up the report itself, so that you can write in it as the course goes.

## Background

Markdown is how developers write documentation: plain text with a few marks, shown as a formatted page on GitLab and
GitHub. [Markdown: what you need](../doc/markdown.md) has the syntax for everything in this exercise; keep it open
beside the file you write.

## Before you start

You have done [02 Get ready](02-get-ready.md): your repo has both remotes and `uv run poe check` passes. Pull the
latest material first:

```bash
git pull --no-edit upstream main
```

In VS Code, install the extension *Markdown Preview Mermaid Support*, so the preview draws diagrams too.

## 1. A file with a structure

Create `markdown-practice.md` in the root of your repo, outside `doc/` and `exercise/`. Give it a title and these
headings, each with a sentence or two for now:

```markdown
# The dice example

## What it does

## The code

## Measurements

## Test coverage

## Diagrams
```

Open the preview beside the file (Ctrl+K V, or Cmd+K V on macOS) and keep it open while you write.

## 2. What it does

Read `src/dice/dice.py` and `src/dice/__main__.py`, and run the program a few times:

```bash
uv run python -m dice
```

Under *What it does*, describe the example in your own words: a paragraph, then a bullet list with one item per
class and what it is responsible for. Write the class and method names as `code`. Link to the two files with
relative links: from a file in the root, the path to the code is `src/dice/dice.py`. Check in the preview that the
links open the files.

## 3. The code

Under *The code*, show one method you find interesting in a fenced `python` block, and write a few lines on what it
does and why. A good candidate: how `Die` gets its random generator, and why the tests need that. Look at
`tests/dice/test_dice.py` to find out how `FixedRandom` is used.

## 4. Measurements in a table

Measure the code:

```bash
uv run poe metrics
```

The output covers every package in `src/`; look only at the lines for `src/dice/dice.py`. `radon cc` lists the
classes too (`C Die`), skip those rows. complexipy writes a method as `Die::roll` where radon writes `Die.roll`, and
sorts by the number, not by the order in the file.

Under *Measurements*, make a table with one row per method in `dice.py` and three columns: the method, its
cyclomatic complexity (the number in parentheses from `radon cc`) and its cognitive complexity (the number from
`complexipy`). Right-align the number columns. Below the table, say in a sentence which command you ran, so that
someone else can repeat it, and what the numbers tell you about the code. You will make the same kind of table, with
before and after, in Assignment 3.

## 5. A screenshot of the coverage

Make an HTML coverage report:

```bash
uv run pytest --cov --cov-report=html
```

Open `htmlcov/index.html` in your browser, click the row `src/dice/dice.py` and take a screenshot of the part that
shows the lines and their colours (Win+Shift+S on Windows, Cmd+Shift+4 on macOS, lets you select an area). Make a
directory for the images in the root of your repo:

```bash
mkdir img
```

Save the image as `img/coverage.png`, and show it under *Test coverage* with an alt text that says what it shows, and
a caption under it, *Figure 1. ...* (see [A caption](../doc/markdown.md#a-caption)). Write a sentence on what the
report tells you: is there a line no test runs?

## 6. Two diagrams

Under *Diagrams*, draw two Mermaid diagrams of the example:

- **A class diagram** of `Die` and `Hand`: their attributes and methods, and how they relate. A `Hand` is made of
  `Die` objects.
- **A flowchart** of what `uv run python -m dice` does, from `main()` to the line it prints.

Check both in the preview. If a diagram does not show, paste it into the [Mermaid Live Editor](https://mermaid.live/)
to see the error.

<details>
<summary>One way to draw the class diagram, to compare with yours</summary>

```mermaid
classDiagram
  Hand *-- Die
  class Die {
    +int sides
    +int value
    +roll() int
  }
  class Hand {
    +list dice
    +roll() list
    +total() int
  }
```

</details>

## 7. Start your report

The report in Assignment 3 is written in Markdown too, in `report.md` in the root of your repo. Set it up now, and
write in it as you go: a few notes after each exercise are much easier than a whole report at the end.

1. Copy the template, and write in the copy, never in `doc/`:

   ```bash
   cp doc/report-template.md report.md
   ```

2. Open both side by side in the preview. The headings are fixed and the comments say what each part should
   contain. Keep the comments for now; you delete them when you are done. Most of the coming exercises end with a
   step *Your findings on ...* that says which chapter to add a few lines to, so the report grows as you go.
3. Fill in your name, email and education program at the top. The title, the group and the video come later.
4. Read [Writing the report for Assignment 3](../doc/writing-the-report.md): who the reader is, what each part
   contains, how you refer to sources, and the checklist before you hand in.
5. Under *2 The project and its tools*, write a few lines as bullets on what was new to you so far: uv, poe, ruff,
   the tests or Markdown. You rewrite them into prose later.

## 8. What I think clean code is, version 1

Under *1 What I think clean code is, version 1*, write one to three paragraphs in your own words: what makes code easy
or hard to read, test and change, from the code you have met so far. Do it before the course tells you: there is no
right answer, and no need to read up on it first.

You do not change this text later. The last chapter of the report, version 2, sets what you think at the end
next to it, and the commit below shows when version 1 was written.

## Check and commit

`uv run poe check` checks the Python in your Markdown files too, so a code block that is not formatted the way ruff
wants makes it fail. This formats it:

```bash
uv run poe fix
```

Then check and commit:

```bash
uv run poe check
git add markdown-practice.md img/coverage.png report.md
git commit -m "Markdown: document the dice example, and start the report with version 1"
git push
```

Then open `markdown-practice.md` on your remote in the browser, and check that the table, the image and the
diagrams show there too. `htmlcov/` is ignored by Git, so only your screenshot is committed.

### Verify

- [ ] `markdown-practice.md` has the headings, a list, inline `code`, links that work, a `python` block, a table, an
  image with a caption and two diagrams.
- [ ] Everything shows correctly both in the VS Code preview and on your remote.
- [ ] You can explain what `rng` is for in `Die`, and how the tests use it.
- [ ] You know which method of `dice.py` is the most complex, by both measures, and why.
- [ ] `report.md` is in the root, with your name, your first notes and version 1 of what you think clean code is,
  and shows on your remote.
- [ ] You know what each part of the report should contain, and where to read about it.
- [ ] `uv run poe check` passes, and your commit is pushed.

## Read more

- [Markdown: what you need](../doc/markdown.md)
- [Writing the report for Assignment 3](../doc/writing-the-report.md)
- [Tools: the commands you need](../doc/tools.md), coverage and the metrics
- The Markdown guide, basic syntax: https://www.markdownguide.org/basic-syntax/
- Mermaid, class diagrams: https://mermaid.js.org/syntax/classDiagram.html
