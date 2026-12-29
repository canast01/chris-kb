---
tags:
  - git
  - operations
description: "The Git commands that you need most, in tables: look, change, share, search and clean up, with the dangerous ones marked."
---
# Git — CLI Reference

<div class="kb-summary">
The commands that you need most. The dangerous ones have a mark.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
l: "Look\nstatus, log, diff"
c: "Change\nadd, commit, switch"
s: "Share\nfetch, pull, push"
l -> c
c -> s
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** a clone of the repository
- **Changes:** ⚠️ marks a command that can delete work or change what others see
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## Look

| Command | What it shows |
|---|---|
| `git status -sb` | Branch, and changed files |
| `git log --oneline --graph --all -20` | The last commits of all branches |
| `git log -p -- <file>` | Every change to one file |
| `git log -S '<text>'` | Commits that added or removed this text |
| `git log origin/main..HEAD` | Commits that you have, and the server doesn't |
| `git diff` | Changes that aren't staged |
| `git diff --staged` | What the next commit will contain |
| `git diff origin/main...HEAD` | What your branch changed |
| `git show <commit>` | One commit |
| `git blame <file>` | Who changed each line last |
| `git branch -vv` | Branches, and what they follow |
| `git remote -v` | Addresses of the servers. **It shows a password if one is in the address** |
| `git config --list --show-origin` | All settings, and the file they come from |

## Change

| Command | What it does |
|---|---|
| `git switch <branch>` | Opens a branch |
| `git switch -c <branch>` | Makes a branch, and opens it |
| `git add -p` | Stages changes piece by piece |
| `git commit -m "<message>"` | Saves what is staged |
| `git stash push -u -m "<text>"` | Puts everything aside, with new files |
| `git cherry-pick <commit>` | Copies one commit to this branch |
| `git cherry-pick <old>^..<new>` | Copies a range, with `<old>` |
| `git revert <commit>` | Makes a commit that undoes another one |
| ⚠️ `git restore <file>` | Throws away your changes to a file |
| ⚠️ `git reset --hard <commit>` | Throws away all changes that aren't committed |
| ⚠️ `git clean -fd` | Deletes new files. Run `git clean -nd` first: it only shows them |
| ⚠️ `git rebase <branch>` | Makes your commits again on top of another branch |

Without the `^`, a range leaves out its first commit. This is a common mistake.

## Share

| Command | What it does |
|---|---|
| `git fetch --prune` | Gets news. Changes none of your files |
| `git pull --ff-only` | Gets news and moves your branch, but never makes a merge |
| `git push -u origin HEAD` | Sends this branch, and remembers the server |
| `git push origin <tag>` | Sends one tag |
| `git push --follow-tags` | Sends the branch and its *annotated* tags. Not the simple ones |
| ⚠️ `git push --force-with-lease --force-if-includes` | Replaces your own branch on the server |
| ⚠️ `git push origin --delete <branch>` | Deletes the branch on the server |
| ⚠️ `git push --mirror <address>` | **Deletes everything there that you don't have.** Only for a new, empty repository |

`git push --all --tags` gives an error: you can't use the two together. Run it twice.

## Find the Commit That Broke It

```bash
git bisect start
git bisect bad
git bisect good <commit_that_worked>
git bisect run <test_script>
git bisect reset
```

The script must end with 0 for good, and with 1 for bad. Code 125 means: skip this commit. Git halves the list each time, so 1,000 commits need about 10 tests.

## Work on Two Branches at Once

```bash
git worktree add ../<folder> <branch>
git worktree list
git worktree remove ../<folder>
```

You get a second folder with the same history. It's good for an urgent fix, because you don't have to stash anything.

## Large Repositories

| Command | Good for |
|---|---|
| `git clone --filter=blob:none <address>` | People. All commits, and it gets file contents when needed |
| `git clone --depth 1 <address>` | Pipelines that need only the newest files |
| `git sparse-checkout set <folder>` | Only some folders |
| `git maintenance start` | Cleans up in the background |

A copy made with `--depth` or `--filter` **isn't a backup**. It isn't complete.

## Submodules

```bash
git clone --recurse-submodules <address>
git submodule update --init --recursive
git submodule status
```

Only do this with a repository that you trust, and with an [updated Git](../../release-notes.md#git). `git submodule update` leaves each submodule on a commit, not on a branch. So make a branch there before you change something.

## Useful Short Names

```bash
git config --global alias.lg "log --oneline --graph --all --decorate"
git config --global alias.unstage "restore --staged"
git config --global alias.last "log -1 --stat"
```

## See also

- [Tasks](../procedures/index.md)
- [Scripts](../scripts/index.md)
- [Git documentation](https://git-scm.com/docs)
