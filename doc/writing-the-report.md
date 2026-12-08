# Writing the report for Assignment 3

The report in Assignment 3 is *your view on clean code*: what you think makes code clean and sustainable, and why,
backed by what you did in the course. It is an argument, written in the first person, that rests on evidence only
you have: your commits, your tests, your numbers, your mistakes, and your group's work in Assignment 2. This article
explains what each part should contain, how to write it, and how it is graded. What you hand in and how is in the
assignment in Canvas.

## Get started

The template is [`doc/report-template.md`](report-template.md). You copy it to the root of your repo in
[03 Markdown](../exercise/03-markdown.md), and write in the copy:

```bash
cp doc/report-template.md report.md
```

Never write in `doc/report-template.md` itself: it belongs to the template and may be updated. Put the images of
your report in a directory `img/` in the root.

**Write the report as you go.** Most exercises end with a step *Your findings on ...*, that tells you which chapter
to add a few lines to. Bullets are fine while you work; you rewrite them into prose at the end. A few notes after
each exercise are worth far more than your memory of them weeks later, and a report that has grown in the history of
`report.md` over the weeks shows that the work is your own.

| Exercise | Chapter |
|---|---|
| 03 Markdown | 1 What I think clean code is, version 1, and 2 The project and its tools |
| 04 Unit tests | 3 Unit tests |
| 05 TDD | 4 TDD |
| 06 Hard-to-test code | 5 Code that is hard to test |
| 07 Refactoring | 6 Clean code |
| 08 Measure | 7 Metrics |
| 09 Assignment 3 | 9 My own refactoring |
| Assignment 2 | 8 Teamwork in Assignment 2, and evidence for every concept chapter |

## Evidence

Every claim about your own work needs evidence that only you have, and that the reader can check:

- **A commit**, as a link to it on GitLab or GitHub with its short SHA as the text: "the red test came first
  ([`3f2a9c1`](https://...))".
- **A line of code**, as a short excerpt or a link to the line on GitLab or GitHub.
- **A number you measured**, with the command and the version of the code (a commit or a tag).
- **A mistake you made**, and how you found it: a test that went red, a bug the coverage did not show.
- **Something your group discussed or decided**, with the merge request or the commit where it shows.

A general definition without an example of your own does not count. "Small functions are easier to test" is a
claim anyone can write; "`score_upper` went from 40 lines to 6, and its tests from none to twelve ([`a81c0d4`](...))"
is evidence. When you link to your group's repo from Assignment 2, make sure the teacher can read it; the link
also shows which repo a commit is in, so link every commit rather than giving a bare SHA.

Your group's commits count as evidence too, for example the red commits of the feature in *4 TDD*: say that they are
the group's, and whose. Your own commits weigh more, from the exercises or from your part of the group's work, and a
chapter with only the group's evidence is noted in the grading.

## How the report is graded

The grade is U, 3, 4 or 5.

| Grade | What you do | Where it shows |
|---|---|---|
| 3 | The exercises, and a part of the quiz refactored. Every chapter but *10 The whole quiz* has content, and the comments are gone. Each concept chapter (2 to 7) has at least one piece of evidence from your own work, an open question, and a position of your own on it. Version 1 and version 2 are there, the teamwork is described with evidence from the history, and your own refactoring is done and described. The text refers to at least two sources from the course, and every source is in *12 References*. The code passes `uv run poe check`. | Chapters 1 to 9, 11 and 12 |
| 4 | As for 3, and the whole quiz: every part of it under test and refactored, both bugs fixed test first, measured before and after. Each step has its reason: the smell it removes, and what the tests showed. | *10 The whole quiz* |
| 5 | As for 4, and the report argues in depth, as the four points below describe. | The whole report, most of all chapters 2 to 7, 10 and 11 |

For grade 5, the report shows all four of these:

- **Your evidence against the course's sources.** In at least two of the concept chapters, your position is set against
  what a source from the course says, most of all the recorded themes in Canvas: where your work agrees with it, where
  it does not, or what your evidence shows that the source does not say. Agreeing is as good as disagreeing when your
  evidence shows it; do not look for a disagreement for its own sake. For example in *5 Code that is hard to test*, what
  the characterisation tests cost you (they are brittle and tied to the output) against the unit tests, or in *7
  Metrics*, the numbers before and after against your own reading of the code.
- **The chapters hang together.** The text shows how one concept made another possible: how a seam you opened in
  *5 Code that is hard to test* made the unit tests possible, how those tests made the refactoring in *10 The whole
  quiz* safe, and how the metrics did, or did not, show it.
- **Version 2 answers version 1.** *11 What I think clean code is, version 2* says what changed from version 1, and
  which of your evidence changed it.
- **Full of your own material.** Every claim rests on something you did, and each chapter has evidence of its own,
  not only a pointer to another chapter.

What counts against the grade, at every level:

- **General claims.** A sentence anyone could write without taking the course, such as "clean code is easier to
  maintain" or "tests make the code better", says nothing about your view. A chapter made of such claims, without
  evidence of your own, does not meet the criteria for 3.
- **Sources instead of evidence.** Sources from outside the course are welcome when they help your argument, but
  they give no extra credit. The report is argued against the course's own material: the recorded themes, their
  reading lists, and the articles in `doc/`.

The language is not graded as such: write plainly and correctly enough to be understood; the argument is what
counts. The grade is U if something required for 3 is missing, or the work is not your own as the assignment in
Canvas describes. You then get feedback and can hand in again at a re-examination.

Grade 3 is within reach for everyone who does the exercises and writes the *Your findings* steps as they go: most of
the material is then already there.

## Who you write for

Write for a fellow student who knows Python and has taken a programming course, but has not seen your code or this
course. They should be able to follow what you did, check your evidence and judge your positions without asking you.
Explain the terms the course introduced (characterisation test, cyclomatic complexity, seam) the first time you use
them, show code rather than describe it, and give numbers rather than adjectives.

Write "I", since it is your view. Avoid filler such as "in today's society, code is everywhere", and avoid general
praise of good practice: the reader wants to know what *you* saw and what *you* think.

## The parts, one by one

The headings are fixed and numbered. The whole report is normally 6 to 10 pages when printed, figures and tables
included. The sizes below are a guide, not a target to reach in every chapter: a longer report is not a better one.

### The title, and name, email, program, group and video

At the top, where the reader looks first. Give the report a title of your own after the colon: a few words that say
what your view is, such as *Tests first, names second*. Make sure the links work for someone who is not logged in.

### 1 What I think clean code is, version 1 (one to three paragraphs)

Written at the end of exercise 03, before the course has said much about clean code, and committed then. The
text replaces the comment under the heading. You do not change it afterwards: there is no right answer, and its
point is to show where you started. The commit shows when it was written.

### 2 to 7: the concept chapters (about half a page each, more where your evidence is)

*2 The project and its tools*, *3 Unit tests*, *4 TDD*, *5 Code that is hard to test*, *6 Clean code* and *7 Metrics*
have the same three parts:

- **What I did.** What you did with the concept, in the exercises and in Assignment 2, with evidence. Choose the one
  or two examples that say the most, rather than all of them.
- **An open question.** A question about the concept that the textbook does not settle, and that your work gave you
  reason to think about: what in your work raised it, and why it is not obvious, what speaks for each answer. Leave
  your own answer to the next part. Choose one of the questions below, or ask your own.
- **What I think now.** Your position on the question, argued from your evidence, with a source from the course (a
  recorded theme, a slide deck, an article in `doc/`).

Keep the three subheadings: they are what the grading looks for.

Questions to start from:

| Chapter | Open questions |
|---|---|
| 2 The project and its tools | Which tool would you keep in your next project, and which would you swap for one of the alternatives we did not choose? Did a tool ever stop you from doing something you should have done, or let you get away with something you should not? |
| 3 Unit tests | How did you choose what to test, and which case did you find only when a test failed? What does 100 % coverage tell you, and what does it not? |
| 4 TDD | Is TDD a reasonable way to develop today, and does it give better code? Was your red commit real test-first, or did you know the code already? When did writing the test first slow you down, and would you work that way in a hackathon? |
| 5 Code that is hard to test | Which tests found the bugs: the tests through the user interface, or the unit tests? Which characterisation tests would you keep once the unit tests exist, and which had to change in the refactoring? When is `monkeypatch` the right tool, and when is it a sign that the code should change? |
| 6 Clean code | Show a place where you broke a rule on purpose, and defend it. Would a new member of your group read your code after the refactoring faster than before? |
| 7 Metrics | Which number improved without the code getting better? Which metric would you drop, and which would you keep in a real project? |

### 8 Teamwork in Assignment 2 (about a page)

Your own observations of your work and your group's work in Assignment 2. Not a log of who did what, but what you
saw:

- **Your part,** and how the group split the work and worked in one repo: the branches, the merge requests and the
  reviews.
- **What was hard or a challenge,** in the code or between you: a merge conflict, a test that would not go green, a
  decision you disagreed on, a part that took longer than planned. What you did about it.
- **A part of your own work you are pleased with,** and why: a test, a seam, a review comment, a fix.
- **What you would do differently** in the next group project.

Write it from your diary, and back it with the history of the group's repo, with links to commits and merge
requests:

```bash
git shortlog -sn --no-merges
git log --oneline --graph
```

### 9 My own refactoring (half a page or more)

A small refactoring of your own, in this repo: a piece of code you put under test and made cleaner, for example a
part of the quiz from [09 Assignment 3](../exercise/09-assignment-3.md), one function or one path through the game.
Not large, but complete:

- The code before, and what made it hard to read, test or change, named with the code smells from 07.
- The tests you put around it first, and how you checked that they test something.
- The refactorings, in small steps with the tests green, named, a commit each.
- The code after, and the numbers before and after, measured as in 08: at `a3-before`, and at the end of the part.

The end of the part is `a3-after` if this is all you refactor. If you go on to the whole quiz, it is the commit where
this part was done, or a tag of your own there (such as `a3-part`): measure at it, and name it. Link the commits and
the tags. The chapter can be evidence in *5 Code that is hard to test*, *6 Clean code* and *7
Metrics* too: point to it from there rather than telling it twice.

### 10 The whole quiz (for grade 4 and 5, half a page to a page)

For grade 4 and 5, you go on from *9 My own refactoring* to the whole quiz in
[09 Assignment 3](../exercise/09-assignment-3.md): every part of it under test, the seams opened, refactored in small
steps, and both bugs fixed test first, a red commit with the test before the commit with the fix. Measure it at
`a3-before` and `a3-after`, as in chapter 9; `a3-after` always marks the end of all your work on the quiz.

Do not tell the same steps twice: chapter 9 has the first part in detail, and this chapter what came after. Each
step has its reason, the smell it removes and what the tests showed; the bugs, how you found them and the commits
that show the test first; and the numbers for the whole quiz before and after, with what they show and what they do
not.

If you aim for grade 3, keep the heading and write "Not done." under it.

### 11 What I think clean code is, version 2 (half a page to a page)

Written last. What you think clean code is now, set next to version 1: what changed, what did not, and why. Point
to the chapters, and the evidence, that changed your mind. If nothing changed, say why your first view held up.

### 12 References

The sources you refer to in the text, in one consistent style. A simple author-year style works well:

```markdown
Refactoring is "a change made to the internal structure of software to make it easier to understand and cheaper
to modify without changing its observable behavior" (Fowler, 2018, ch. 2).

## 12 References

- Fowler, M. (2018). *Refactoring: Improving the Design of Existing Code* (2nd ed.). Addison-Wesley.
- Campbell, G. A. (2017). *Cognitive Complexity*. SonarSource.
  https://www.sonarsource.com/docs/CognitiveComplexity.pdf
```

Each source in the list is referred to in the text, and each reference in the text is in the list. A web page needs
its author or organisation, title, year and address. The course's lectures, slide decks and articles in `doc/`
count as sources, and so does tool documentation when you use what it says.

Use the course's own material first. The recorded themes in Canvas, and the *Read and study* list on each theme's
page, are the sources the report is argued against, and the ones to set your evidence next to for grade 5:

| Recorded theme | Fits chapters |
|---|---|
| Introduction to software testing | 3 Unit tests |
| Unit testing | 3 Unit tests, 5 Code that is hard to test |
| Test-driven development | 4 TDD |
| Good and clean code | 6 Clean code, 11 What I think clean code is, version 2 |
| Code quality metrics and static code analysis | 7 Metrics, 9 My own refactoring, 10 The whole quiz |
| Software development philosophies and principles | 6 Clean code, 11 What I think clean code is, version 2 |

A recorded theme is referred to like any other source. In the text, say where in the video it is said, so the
reader can find it, the way a page number does in a book:

```markdown
Coverage shows what no test runs, not what the tests check (Roos, *Unit testing*, at 14:20).

- Roos, M. *Good and clean code* [recorded theme]. DA214A, Kristianstad University.
  https://hkr.instructure.com/courses/9435/pages/theme-good-and-clean-code
```

A reference to "the lecture" as a whole, with no point in it, says little; the readings on a lecture's page and the
articles in `doc/` count as much as the video, cited with their own author and title.

## The video

The video is the oral part, 5 to 7 minutes. Follow this structure, so the teacher knows what each part is meant to
show:

| Part | Time | What you show |
|---|---|---|
| 1. Introduction | 0.5 min | Who you are, and the grade you aim for with your work. |
| 2. The requirements for grade 3 | 3-4 min, more if you aim for 3 | Start from your report: your view on clean code, your own refactoring, the code before and after, and the evidence behind it. Show code, tests and history on the screen. |
| 3. The requirements for grade 4 | 1 min | What you did for grade 4: the whole quiz, the bugs fixed test first, the numbers. Show it in the report, and talk about the code. |
| 4. The requirements for grade 5 | 1 min | What you did for grade 5: where your evidence agrees or disagrees with the course's sources, and how the chapters hang together. |
| 5. Summary | 0.5 min | Sum up: your main conclusions, and what you take with you. |

If you aim for grade 3, leave out parts 3 and 4; for grade 4, leave out part 4. Give the time to part 2 instead:
the whole video is 5 to 7 minutes.

Record your screen and your voice, with your face if you like (OBS Studio is free, and so is the screen recording
built into Windows and macOS). Show code and history rather than slides full of text, and keep to the time. Upload it
where the teacher can watch it through the link, for example YouTube as *unlisted*.

## Markdown

The report is a Markdown file, which GitLab and GitHub show as a formatted page. Everything you need for it, from
headings and code to tables, images, captions, links to commits and references, is in
[Markdown: what you need](markdown.md), and you practise it in [03 Markdown](../exercise/03-markdown.md). Check the
report on your remote as well as in the editor, since that is where the teacher reads it.

## Before you hand in

- [ ] Every chapter has content, under the template's headings, and the comments are gone.
- [ ] Version 1 is as you committed it in exercise 03.
- [ ] Each concept chapter has evidence from your own work, an open question and your position on it.
- [ ] The links to commits, lines and your group's repo work for someone who is not logged in.
- [ ] Your own refactoring is committed, the tags `a3-before` and `a3-after` are pushed, and `uv run poe check`
      passes.
- [ ] At least two sources from the course are referred to, every source is in References, and the other way
      round.
- [ ] No chapter rests on general claims: each has evidence of your own.
- [ ] *10 The whole quiz* is done, or says "Not done."
- [ ] Your name, email, program, group and a link to the video are at the top, and the video plays for
      someone who is not logged in.
- [ ] The report looks right on GitLab or GitHub: tables, code, images and diagrams.
- [ ] Everything is committed and pushed, and the repo can be read through the link you hand in.

## Read more

- [Markdown: what you need](markdown.md), with links to the Markdown and Mermaid documentation.
- [Git: the commands we use, and working in a group](git.md), for the history you use as evidence.
- OBS Studio, screen recording: https://obsproject.com/
