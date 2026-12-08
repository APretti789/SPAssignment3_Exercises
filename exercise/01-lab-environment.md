# 01 Lab environment: terminal, Git, uv and an editor

You install the tools the course uses and check that they work. Everyone in the course works in a **bash terminal**,
whatever the operating system, so the commands in the exercises work the same for all of us. At the end you have
Git, uv (which gives you Python), an editor, and an account on GitHub or GitLab with an SSH key, so that you can push
your repo.

This is what you end up with:

| Tool | Used for | Check with |
|---|---|---|
| A bash terminal | Running every command in the course | `bash --version` |
| Git | Version control, your repo | `git --version` |
| uv | Installing Python, the project's packages and tools, running them | `uv --version` |
| Python 3.13, installed by uv | Running the code | `uv run --python 3.13 python --version` |
| An editor, for example VS Code | Writing code | |
| An account on GitHub or GitLab, with an SSH key | Pushing your repo, so that the teacher can reach it | `ssh -T git@github.com` |

## Background: why bash and why uv

The terminal is where you run tests, measure code and use Git. Terminals speak different languages: Windows has
PowerShell and `cmd`, macOS and Linux have bash or zsh. To keep the exercises the same for everyone, we use bash:

- **Windows**: Git Bash, which comes with Git for Windows.
- **macOS**: the Terminal app. It runs zsh, which runs the commands in this course just like bash.
- **Linux**: the terminal you already have.

If you already work in WSL on Windows, you may keep doing that; install the tools inside WSL by following the Linux
part.

**uv** is a tool that manages a Python project. It installs the Python version the project asks for, creates the
project's virtual environment (`.venv/`), installs the packages and runs the tools in it. One tool replaces `pip`,
`venv` and installing Python by hand, and it works the same on every operating system. You do not need to install
Python yourself; if you already have one, it does not matter.

Do the part for your operating system, then continue at "Configure Git".

## Install on Windows

1. **Git and Git Bash.** Download Git for Windows from https://git-scm.com/downloads/win and install it. The default
   choices are fine, with one exception: when asked about the default editor, pick one you know (for example Visual
   Studio Code or Nano) instead of Vim.
2. **uv.** Open PowerShell (from the Start menu) and run the command from
   https://docs.astral.sh/uv/getting-started/installation/:

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

   If you use winget, `winget install --id=astral-sh.uv -e` works as well.

3. **The editor.** Install VS Code from https://code.visualstudio.com/.
4. **Open Git Bash** from the Start menu. Open it after the installs, so it finds the new programs.

To use Git Bash inside VS Code: open the Command Palette (`Ctrl+Shift+P`), choose "Terminal: Select Default Profile"
and pick "Git Bash". A new terminal in VS Code (`` Ctrl+` ``) is then a Git Bash.

## Install on macOS

1. **Git.** Open the Terminal app and run:

   ```bash
   xcode-select --install
   ```

   This installs Apple's command line tools, Git among them. If it says they are already installed, you are done.

2. **uv.**

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

   If you use Homebrew, `brew install uv` works as well.

3. **The editor.** Install VS Code from https://code.visualstudio.com/.

Close the terminal and open a new one, so it finds `uv`.

## Install on Linux

1. **Git and curl.** On Ubuntu or Debian:

   ```bash
   sudo apt update
   sudo apt install git curl
   ```

2. **uv.**

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. **The editor.** Install VS Code from https://code.visualstudio.com/, or use the editor you prefer.

Close the terminal and open a new one, so it finds `uv`.

## Install Python with uv

You are in your bash terminal. Let uv install Python 3.13, the version the course uses:

```bash
uv python install 3.13
uv run --python 3.13 python --version
```

The second command prints `Python 3.13.x`. uv keeps its Python versions to itself, so this does not change any Python
you already have.

## Check the versions

Run each command and check the result:

```bash
bash --version   # any version
git --version    # any recent version
uv --version     # any recent version
uv python list --only-installed   # shows 3.13
```

If a command is "not found", the tool is not installed or the terminal was opened before the install. Open a new
terminal and try again.

## Configure Git

Git puts your name and email in every commit. Set them once, together with two settings the course needs:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
git config --global pull.rebase false
```

`pull.rebase false` tells `git pull` to merge the new material into your own commits. Without it, Git stops and asks
how to do it the first time you pull new exercises.

Use the email of your GitHub or GitLab account, so your commits are linked to you there.

## Create an SSH key and add it to GitHub or GitLab

You push your repo to GitHub, GitLab or a similar service, so that you have a backup and the teacher can look at your
work. An SSH key lets you push without typing a password. You create a key pair: the private key stays on your
computer, the public key goes to GitHub or GitLab.

1. Create an account on GitHub (https://github.com/) or GitLab (https://gitlab.com/) if you have none.
2. Check if you already have a key:

   ```bash
   ls ~/.ssh/id_ed25519.pub
   ```

   If the file exists, skip to step 4.

3. Create a key. Press Enter to accept the default file; a passphrase is optional:

   ```bash
   ssh-keygen -t ed25519 -C "you@example.com"
   ```

4. Print the public key and copy all of it, from `ssh-ed25519` to the email:

   ```bash
   cat ~/.ssh/id_ed25519.pub
   ```

5. Add it to your account:
   - GitHub: Settings, "SSH and GPG keys", "New SSH key".
   - GitLab: Preferences (your avatar), "SSH Keys", "Add new key".

6. Test the connection. Answer `yes` the first time it asks about the host:

   ```bash
   ssh -T git@github.com    # or: ssh -T git@gitlab.com
   ```

   It greets you with your user name. That means it works, even if GitHub adds that it does not provide shell access.

## Set up the editor

In VS Code, install two extensions (the Extensions view, `Ctrl+Shift+X`):

- **Python** (from Microsoft): runs and debugs Python, and finds the tests.
- **Ruff** (from Astral): shows lint errors as you type and formats the code when you save.

Your exercise repo suggests them when you open it, so you can also install them then.

## Try the tools

A short round to see that everything works together.

1. Run Python directly. Type `uv run --python 3.13 python`, try a line, and leave with `exit()`:

   ```bash
   uv run --python 3.13 python
   >>> 1 + 2
   >>> [n * 2 for n in range(5)]
   >>> exit()
   ```

2. Run a tool without installing it. `uvx` fetches a tool and runs it once, here the linter ruff on nothing in
   particular:

   ```bash
   uvx ruff --version
   ```

3. Open the current directory in VS Code from the terminal:

   ```bash
   code .
   ```

   If `code` is not found on macOS: in VS Code, open the Command Palette and run "Shell Command: Install 'code' command
   in PATH".

### Verify

- [ ] `git` and `uv` answer with a version, and `uv python list --only-installed` shows Python 3.13.
- [ ] `git config --global user.name` and `user.email` show your name and email, and `git config pull.rebase` shows
  `false`.
- [ ] `ssh -T git@github.com` (or `gitlab.com`) greets you with your user name.
- [ ] You work in a bash terminal (Git Bash on Windows), also inside your editor.

<details>
<summary><code>uv: command not found</code> in Git Bash after installing it</summary>

Git Bash was open during the install. Close all Git Bash windows and open a new one. If it still fails, restart the
computer, so Windows updates the `PATH`. The installer puts `uv` in `~/.local/bin`; `ls ~/.local/bin` shows it.

</details>

<details>
<summary>Nothing happens in Git Bash when you start <code>uv run --python 3.13 python</code></summary>

Some versions of Git Bash cannot run an interactive program directly. Start it through `winpty`, which comes with
Git Bash:

```bash
winpty uv run --python 3.13 python
```

Or use the terminal in VS Code.

</details>

<details>
<summary><code>Permission denied (publickey)</code> from <code>ssh -T</code></summary>

The public key is not added to your account, or you added another key than the one in `~/.ssh/id_ed25519.pub`. Print
the key again, compare it with the one in your account settings, and add it if it is missing.

</details>

## Read more

- uv, the getting started guide: https://docs.astral.sh/uv/getting-started/
- Git Bash and Git for Windows: https://gitforwindows.org/
- SSH keys on GitHub: https://docs.github.com/en/authentication/connecting-to-github-with-ssh
- SSH keys on GitLab: https://docs.gitlab.com/user/ssh/
