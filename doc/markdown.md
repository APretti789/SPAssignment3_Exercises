# Markdown: what you need

Markdown is plain text with a few marks for headings, lists, code and links. It is how developers write
documentation: `README.md` in every repo, the exercises and articles in this course, and your report in
Assignment 3. GitLab and GitHub show a Markdown file as a formatted page, and in the file itself it is still
readable text that Git can compare line by line.

This article is a reference; [03 Markdown](../exercise/03-markdown.md) is the exercise where you try it.

## See the result

- **VS Code:** Ctrl+Shift+V (Cmd+Shift+V on macOS) opens a preview, Ctrl+K V a preview beside the file that
  updates as you type. Diagrams need the extension *Markdown Preview Mermaid Support*.
- **GitLab and GitHub:** open the file in the browser after a push. This is where others read it, so check there
  too: the two services differ a little from each other and from the editor.

## Text

```markdown
# The title, once at the top

## A heading

### A sub-heading

A paragraph is lines of text with an empty line before and after. A single line break inside a paragraph is
ignored, so you can break long lines wherever you like.

*Italics* for terms, **bold** sparingly, `code` for names from the code such as `Hand.total()`.

- A bullet list
- with two items
  - and an indented one

1. A numbered list
2. with two items

> A quote.
```

## Links

```markdown
A [link to a page](https://docs.pytest.org/) and a [link to a file in the repo](src/dice/dice.py).
```

A link to a file in the repo is written relative to the file you write in, so it works both on your computer and
on your remote. From `doc/` to the code you go up one level first: `../src/dice/dice.py`.

### References to sources

When you build on what someone else wrote, refer to the source in the text and list it at the end of the document.
Markdown has no system for this, so write it by hand in a simple author-year style:

```markdown
Refactoring changes the structure of the code without changing what it does (Fowler, 2018).

## References

- Fowler, M. (2018). *Refactoring: Improving the Design of Existing Code* (2nd ed.). Addison-Wesley.
```

Each source in the list is referred to in the text, and each reference in the text is in the list. For a web page,
add the address, as a link. Markdown also has footnotes, `[^1]`, shown on GitLab and GitHub but not in the VS Code
preview without an extension: the author-year style works everywhere. How the report does it:
[References in the report](writing-the-report.md#11-references).

## Code

Code goes in a *fenced block*, three backticks before and after, with the language after the opening fence. That
gives it colours:

````markdown
```python
def total(self) -> int:
    return sum(die.value or 0 for die in self.dice)
```
````

Use `bash` for commands, `text` for output, `toml` for `pyproject.toml`. Show the part that matters, not whole
files, and link to the file for the rest.

### A diff

To show a change, before and after, use the language `diff`. Lines that start with `-` were removed and are shown in
red, lines with `+` were added and are shown in green, and lines with a space are unchanged context:

````markdown
```diff
 def total(self) -> int:
     """The sum of the dice, 0 before the first roll."""
-    return sum(die.value for die in self.dice)
+    return sum(die.value or 0 for die in self.dice)
```
````

Git makes one for you: `git diff` shows what you have changed but not committed, and `git show <commit>` what a
commit changed. Copy the lines that matter into the block; leave out the `diff --git` and `index` header lines. A diff
is the clearest way to show a refactoring or a bug fix in a report: the reader sees exactly what changed, and nothing
else.

## Tables

```markdown
| Function             | Cyclomatic before | Cyclomatic after |
|----------------------|------------------:|-----------------:|
| `play_round`         |                14 |                4 |
| `score`              |                11 |                3 |
```

which shows as:

| Function             | Cyclomatic before | Cyclomatic after |
|----------------------|------------------:|-----------------:|
| `play_round`         |                14 |                4 |
| `score`              |                11 |                3 |

The second row separates the header from the rows. A colon in `--:` aligns a column to the right, which suits
numbers. The columns need not line up in the file, but it makes the table easier to edit.

## Images

Save the image in a directory `img/` and refer to it with a path relative to the Markdown file:

```markdown
![Coverage report for the dice package: every line is run by a test](img/coverage.png)
```

The text in the brackets is shown if the image cannot be, and is read aloud by screen readers: describe what the
image shows. Keep images small and cropped to what matters. Prefer a table to a screenshot of numbers: a table can
be read, searched and copied.

### A caption

Markdown has no caption of its own. Write it as a line in italics directly under the image, with an empty line
between them, and number the figures so that the text can refer to them:

```markdown
![Coverage report for the dice package: every line is run by a test](img/coverage.png)

*Figure 1. The coverage report for `dice.py`. Every line is green: the tests run all of it, the error for a die
with too few sides too.*
```

It shows the same way in the VS Code preview, on GitLab and on GitHub. The alt text and the caption do different
jobs: the alt text replaces the image for someone who cannot see it, the caption is for every reader and says what
to notice. In the text, refer to the figure by its number: "as Figure 1 shows, ...".

## Diagrams with Mermaid

GitLab, GitHub and VS Code (with the extension) draw diagrams from text in a `mermaid` block. A diagram in text is
easy to change and its history is in Git, like the code. Try a diagram in the
[Mermaid Live Editor](https://mermaid.live/) when it does not come out as you meant.

### Flowchart

A flowchart shows steps and decisions. `LR` draws it from left to right, `TD` from top to bottom:

````markdown
```mermaid
flowchart LR
  A[Read the code] --> B[Characterisation tests]
  B --> C[Refactor in small steps]
  C --> D{Tests green?}
  D -- yes --> E[Commit, measure]
  D -- no --> C
  E --> C
```
````

```mermaid
flowchart LR
  A[Read the code] --> B[Characterisation tests]
  B --> C[Refactor in small steps]
  C --> D{Tests green?}
  D -- yes --> E[Commit, measure]
  D -- no --> C
  E --> C
```

`[text]` is a box, `{text}` a decision, `-->` an arrow and `-- text -->` an arrow with a label.

### Class diagram

A class diagram shows the classes, what they hold and do, and how they relate:

````markdown
```mermaid
classDiagram
  Game *-- ScoreCard
  Game --> Player
  class Game {
    +int round
    +play_round()
    +winner() Player
  }
```
````

```mermaid
classDiagram
  Game *-- ScoreCard
  Game --> Player
  class Game {
    +int round
    +play_round()
    +winner() Player
  }
```

`-->` means "uses", `*--` "is made of" (the part lives and dies with the whole). In a class, `+int round` is an
attribute and `+play_round()` a method; a type after the parentheses is what it returns. A before-and-after pair of
class diagrams often says more about a refactoring than a page of text.

## Comments and collapsed sections

Text between `<!--` and `-->` is not shown: the report template uses comments for its instructions.

A `<details>` block shows only its summary until the reader clicks it, useful for long output:

```markdown
<details>
<summary>The full output of uv run poe metrics</summary>

The text inside, with an empty line before and after.

</details>
```

## Flavours: what works where

The core of Markdown is a standard, *CommonMark*. GitHub and GitLab each extend it, as *GitHub Flavored Markdown* and
*GitLab Flavored Markdown*, and the two share most of their extensions. Everything earlier in this article works in
both, and the tables are one of those extensions. A few more that work in both:

```markdown
- [x] A task list: a list with boxes, ticked with an x
- [ ] Like the checklists at the end of the exercises

~~Struck out~~ text, and a bare address like https://docs.pytest.org/ becomes a link by itself.

Inline math $a^2 + b^2 = c^2$, and an emoji :tada: written as a short code.

> [!NOTE]
> An alert: a quote with a type, shown as a coloured box. NOTE, TIP, IMPORTANT, WARNING and CAUTION.
```

Where they differ:

- **Alerts** come from GitHub. Where they are not supported, as in older GitLab versions or the VS Code preview
  without an extension, they show as an ordinary quote with `[!NOTE]` in it: still readable, but not a box.
- **References to the service**: `#12` links to issue 12 in both, `!3` to merge request 3 on GitLab, and `@name`
  mentions a user, who gets a notification. They mean nothing outside the service, so avoid them in a report.
- **The VS Code preview** shows CommonMark with tables and some of the rest, not everything. What counts is how the
  file looks where others read it: check on your remote.

Keep to the part they share, and the file reads well everywhere, also as plain text.

## Read more

- CommonMark, the standard: https://commonmark.org/
- GitHub Flavored Markdown, the specification: https://github.github.com/gfm/
- The Markdown guide, basic syntax: https://www.markdownguide.org/basic-syntax/
- GitLab Flavored Markdown: https://docs.gitlab.com/user/markdown/
- GitHub, writing on GitHub: https://docs.github.com/en/get-started/writing-on-github
- VS Code, Markdown: https://code.visualstudio.com/docs/languages/markdown
- Mermaid, flowcharts: https://mermaid.js.org/syntax/flowchart.html
- Mermaid, class diagrams: https://mermaid.js.org/syntax/classDiagram.html
- Mermaid Live Editor: https://mermaid.live/
