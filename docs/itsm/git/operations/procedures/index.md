---
tags:
  - git
  - operations
description: "Daily Git tasks step by step: start a change, solve conflicts, undo a commit, force push safely, and recover lost work."
---
# Git — Operations Procedures

<div class="kb-summary">
Daily tasks step by step, how to undo things, and how to get lost work back.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: down
q: "What do you want to undo?" {shape: diamond}
a: "Not committed\ngit restore"
b: "Committed, not pushed\ngit reset --soft"
c: "Pushed\ngit revert"
q -> a
q -> b
q -> c
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** write access to the repository
- **Changes:** steps marked with a warning can delete work or change what others see
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## Start a Change

```bash
git switch main
git pull --ff-only
git switch -c fix/<ticket>-<short_name>
```

If `git pull --ff-only` refuses, your `main` has a commit that the server doesn't have. Look with `git log origin/main..main` before you do anything else.

## Save and Send

```bash
git status
git add <file>
git diff --staged                # read it before you commit
git commit -m "fix: <what it does>"
git push -u origin HEAD
```

Add files by name. `git add .` also takes files that you forgot, such as a password file.

Then open the merge request (GitLab) or pull request (GitHub). Say what changed, why, and how you tested it.

## Bring Your Branch Up to Date

```bash
git fetch
git merge origin/main
```

This is always safe. If your team wants a straight history and **only you** use the branch, use `git rebase origin/main`. A rebase makes new commits, so you must then [force push](#force-push-safely).

## Solve a Conflict

1. `git status` shows the files under *both modified*
2. Open each one, and look for the marks:

    ```text
    <<<<<<< HEAD
    your version
    =======
    their version
    >>>>>>> origin/main
    ```

3. Keep what's right. It may be a mix of both. Remove the three marks
4. `git diff --check` shows marks that you forgot
5. `git add <file>`, then `git merge --continue` (or `git rebase --continue`)
6. Test it. A merge without conflicts can still be wrong

To stop and go back: `git merge --abort` or `git rebase --abort`.

!!! warning "In a rebase, *ours* and *theirs* change places"
    In a merge, *ours* is your branch. In a rebase, *ours* is the branch that you rebase **onto**, and *theirs* is your own work.

## Undo

| Situation | Command | What happens |
|---|---|---|
| You changed a file and don't want it | `git restore <file>` | **The change is gone for good** |
| You staged a file by mistake | `git restore --staged <file>` | Only the staging goes away |
| Wrong message, not pushed | `git commit --amend` | New commit, new ID |
| Last commit wrong, not pushed | `git reset --soft HEAD~1` | The changes stay, staged |
| A pushed commit is wrong | `git revert <commit>` | A new commit that undoes it |
| A pushed merge is wrong | `git revert -m 1 <merge>` | Read the warning below |

!!! danger "`git reset --hard` deletes changes that you didn't commit"
    Run `git status` first. If there's anything you need, commit it or run `git stash -u`.

**A range:** `git revert <old>..<new>` starts with the newest commit, and leaves out `<old>` itself. To include it, write `<old>^..<new>`.

!!! warning "After you revert a merge, you can't simply merge the branch again"
    Git says *Already up to date*, and **the work is still missing** (tested). To bring it back later, revert the revert: `git revert <commit_of_the_revert>`. Then merge the branch, if it has new commits.

## Force Push Safely

Only on your **own** branch. Never on `main`.

```bash
git push --force-with-lease --force-if-includes
```

`--force-with-lease` alone should stop you from overwriting the work of others. But it compares with your last fetch. **If a tool fetches in the background, as VS Code can, that protection is gone.** In our test, it overwrote a colleague's commit after a fetch. With `--force-if-includes`, Git refused.

## Put Work Aside

```bash
git stash push -u -m "<what it is>"
git stash list
git stash pop
```

- Without `-u`, **new files stay behind** in the folder (tested)
- A stash is only on your computer. For more than a day, commit to a branch and push it

## Recover Lost Work

**Do nothing else in this repository first.** Don't run `git gc` or `git prune`.

| You lost | Can you get it back? |
|---|---|
| A commit, after a reset or a rebase | Yes, normally for 30 days |
| A deleted local branch | Yes, the same |
| A dropped stash | Often, for about 2 weeks |
| A file that you staged with `git add` | Often, but without its name |
| A change that you never staged | **No.** Try the local history of your editor |

### A Commit or a Branch

```bash
git reflog --date=iso
git branch rescue/<name> <commit>
git log rescue/<name>
```

Each reflog line shows where you were. The commit you want is normally on the line *before* the mistake. Making a branch is safe: it changes nothing else.

`git reflog show <deleted_branch>` doesn't work, because the log of a branch is deleted with it (tested). Search the log of HEAD: `git reflog | grep <word>`.

### A Dropped Stash

```bash
git fsck --unreachable --no-reflogs 2>/dev/null |
  awk '$2=="commit"{print $3}' |
  xargs git log --no-walk --merges --format='%h %ci %s'
```

Look for *WIP on* or your own text. Then: `git stash apply <commit>`.

### A Staged File

```bash
git fsck --lost-found
grep -rl '<words from the file>' .git/lost-found/other
```

Copy the file that it finds, and give it its name again.

### A Branch on the Server

1. Ask the team first: anyone with a recent copy can push it again: `git push origin <commit>:refs/heads/<name>`
2. GitHub: open the pull request, and select **Restore branch**
3. GitLab: open the merge request or **Activity**, find the last commit, and make a new branch from it: **Code > Branches > New branch**

## Make a Release Tag

```bash
git switch main && git pull --ff-only
git tag -s v<version> -m "Release v<version>"
git push origin v<version>
```

`-s` signs the tag: set up [signing](../../security/encryption/index.md) first. Without it, use `-a`.

**Never move a tag that you published.** Others keep the old one: their fetch says *would clobber existing tag*. Make a new version number.

## Clean Up Old Branches

```bash
git fetch --prune
git branch --merged origin/main
git branch -d <branch>
```

If your team uses *squash and merge*, these branches **don't** show as merged, and `-d` refuses. Check that the merge request is merged before you use `-D`.

## Verify

```bash
git status
git log --oneline --graph -10
git fetch && git status -sb
```

The last line must not say *ahead* or *behind*. Then look at the merge request in the browser: it shows what others get.

## See also

- [Common Commands](../cli-reference/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
- [Backup and Restore](../backup-restore/index.md)
