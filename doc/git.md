# Git: the commands we use, and working in a group

Git keeps the history of your code: every commit is a saved version with a message that says what changed and why.
This article collects the Git you need in the course: how your repo is set up, the commands you use every day, and
how several people work in one repo, with branches and merge requests, as a group does in Assignment 2.

[Tools: the commands you need](tools.md) has the short table; this article explains it.

## Your repo and its two remotes

A *remote* is a copy of the repo somewhere else, that you pull from and push to. Your exercise repo has two:

```mermaid
flowchart LR
  T[the template<br>upstream] -- git pull --no-edit upstream main --> L[your repo<br>on your computer]
  L -- git push --> O[your own remote<br>origin]
```

- `upstream` is the course template. New exercises and articles come from there.
- `origin` is your own repo on GitLab or GitHub. You push your work there, and the teacher reads it there.

You never edit the teacher's files, `doc/` and `exercise/`. Then a pull from `upstream` only brings new files and
changes to files you have not touched, and gives no conflicts. Commit your own work before you pull.

`--no-edit` matters once you have commits of your own: Git then makes a *merge commit* to join the new material with
your work, and the flag lets Git write its message by itself instead of opening an editor.

## Every day

| Command | What it does |
|---|---|
| `git status` | What is changed, staged or new. Run it often |
| `git diff` | What you changed and have not staged yet |
| `git add <file>` | Stage a file: it goes into the next commit |
| `git add -p` | Stage part of a file, piece by piece, when a file has two changes that belong in two commits |
| `git commit -m "<message>"` | Save what is staged as a commit |
| `git log --oneline --graph -15` | The last commits, with the branches drawn as lines |
| `git show <commit>` | What one commit changed |
| `git push` | Your commits to `origin` |
| `git pull` | New commits from `origin`, for example the others' work in a group |

A good habit before each commit: `git status` to see what goes in, `git diff --staged` to read it, and
`uv run poe check` to see that it works.

## Good commits

Your history tells how the work was done, and the teacher reads it. Make it worth reading:

- **Small.** One change per commit: a test, a refactoring, a fix. A commit that does one thing is easy to read, to
  review and to undo.
- **A message that says what and why.** "Extract score_upper from calc, the six upper categories were copies" says
  more than "fix" or "update app.py". The first line short, a summary; more lines after an empty line if needed.
- **Working.** Each commit should pass `uv run poe check`. The exception is a red test in TDD, which you mark as
  expected to fail, so the check still passes.
- **Your own files.** Stage the files you mean, by name. `git commit -am` and `git add .` take everything, also
  files you did not mean to commit.

A *tag* is a name for one commit, such as `before` and `after` around a refactoring. Tags are not pushed with
`git push`; push each one by name:

```bash
git tag before
git push origin before
```

## Working several in one repo

In a group, one member creates the group's repo and the others clone it (the assignment says how). Everyone pushes
to the same `origin`. Give the others access: on GitLab, invite them to the project with the role *Maintainer*; on
GitHub, invite them as *collaborators*.

### Feature branches

When two of you change the code at the same time, work on a *branch* each. A branch is a line of commits of its
own, that does not disturb `main` until it is merged. A *feature branch* holds one piece of work: a part of the
code, a feature, a bug fix.

```mermaid
gitGraph
  commit id: "tests"
  branch scoring
  commit id: "test upper"
  commit id: "extract"
  checkout main
  branch game
  commit id: "test roll"
  checkout main
  merge scoring
  checkout game
  commit id: "hold"
  checkout main
  merge game
```

The flow, for each piece of work:

1. Start from an up-to-date `main`, and create the branch:

   ```bash
   git switch main
   git pull
   git switch -c scoring-tests
   ```

2. Commit on the branch as usual, small and often, and push it. The first push of a branch needs `-u`, which
   connects it to `origin`:

   ```bash
   git push -u origin scoring-tests
   ```

3. Open a *merge request* on GitLab, a *pull request* on GitHub: the same thing, a request to merge the branch into
   `main`. After the push, Git prints a link that creates one.
4. Another member *reviews* it: reads the changes on the web page, runs the code if needed, and comments. You fix
   what comes up with more commits on the same branch, and push.
5. When it looks good and `poe check` passes, merge it, and delete the branch. Then everyone pulls `main`.

You can also merge a branch yourself, in the terminal, without a merge request:

```bash
git switch main
git pull
git merge scoring-tests
uv run poe check
git push
git branch -d scoring-tests
```

It works, and it is what GitLab does when it merges. But `main` changes before anyone else has seen the code. That is
why a group works with merge requests:

- **Review before `main`**: another member reads the change while it can still be changed.
- **The talk is kept**: the comments and the fixes stay with the change, and are easy to find later.
- **Checks can run on it**: in a real project, a pipeline runs the tests on the branch before the merge.
- **`main` can be protected**: no one pushes to it directly, and every change goes through a merge request.

In Assignment 2, from phase 4, each member works on a branch, merged through a merge request.

Keep the branches short-lived: a few days, not weeks. The longer a branch lives, the further it drifts from `main`
and the harder it is to merge. If `main` has moved on while you work, bring it into your branch:

```bash
git switch scoring-tests
git pull --no-edit origin main
```

**Merge, do not squash.** Both GitLab and GitHub can *squash* a merge request: all its commits become one. That
throws away the history of how the work was done, the red tests before the code among them. Leave the checkbox
*Squash commits* unticked on GitLab, and choose *Create a merge commit* on GitHub.

**Keep `main` green.** Everyone starts from `main`, so a broken `main` stops the whole group. Merge only what passes
`uv run poe check`.

### A merge conflict

Two branches that change the same lines of the same file give a *conflict* when they meet. Git stops and marks the
place in the file:

```text
<<<<<<< HEAD
def score(category: str, dice: list[int]) -> int:
=======
def score(category: Category, dice: list[int]) -> int:
>>>>>>> 4b1d2e7
```

The part above `=======` is yours, the part below is theirs, with the name or commit it came from. Edit the file to what
it should be, which may be one of them or a mix, remove the three marker lines, and finish the merge:

```bash
git status                     # which files have conflicts
git add src/yatzy/scoring.py   # when the file is right
git commit --no-edit
uv run poe check               # does it still work?
```

`git merge --abort` takes you back to before the merge if you want to start over. Conflicts are fewest when you
pull often, keep branches short, and agree on who changes which file.

## When something goes wrong

| Situation | What to do |
|---|---|
| You changed a file and want it back as it was | `git restore <file>` |
| You staged a file you did not mean to | `git restore --staged <file>` |
| The last commit has a typo or lacks a file, and is not pushed | Fix it, `git add` it, then `git commit --amend` |
| A pushed commit was wrong | `git revert <commit>`: a new commit that undoes it. Do not rewrite pushed history |
| `git push` is rejected, "fetch first" | Someone pushed before you. `git pull --no-edit`, then `git push` |
| You committed on `main` instead of a branch, not pushed | `git switch -c <branch>` makes a branch with your commits; push it and open the merge request. Then `git switch main` and `git reset --hard origin/main` sets `main` back: the commits are safe on the branch |

More on the errors in [Tools: When something goes wrong](tools.md#when-something-goes-wrong).

## The choices we did not make

- **Trunk-based development**: everyone commits small changes straight to `main`, often several times a day, and
  relies on the tests. Works well with a strong test suite and a small team; feature branches give more room for
  review while learning.
- **GitFlow**: long-lived branches for development, releases and hotfixes. Made for software with versions in
  parallel; too heavy for a project like ours.
- **Rebase instead of merge**: `git pull --rebase` moves your commits to after the others', and gives a straight
  history without merge commits. It rewrites your commits, which is easy to get wrong in a shared branch, so the
  course merges (`pull.rebase false`).

## Read more

- Pro Git, the free book, chapters 2 (basics) and 3 (branching): https://git-scm.com/book/en/v2
- GitLab, merge requests: https://docs.gitlab.com/user/project/merge_requests/
- GitHub, about pull requests: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests
- Atlassian, comparing workflows: https://www.atlassian.com/git/tutorials/comparing-workflows
- Mermaid, git graphs: https://mermaid.js.org/syntax/gitgraph.html
