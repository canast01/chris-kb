---
tags:
  - git
  - troubleshooting
search:
  boost: 1.5
description: "Fix the usual Git problems: refused push, sign-in errors, conflicts, detached HEAD, large files, certificates and line endings."
---
# Git — Common Issues

<div class="kb-summary">
The usual Git problems, with the reason and the fix.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: down
q: "What fails?" {shape: diamond}
a: "Sign-in\nkey or token"
b: "Push\nserver has more, or a rule"
c: "Merge\nconflict"
d: "Something is gone\nreflog"
q -> a
q -> b
q -> c
q -> d
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** your clone. For server problems, admin
- **Changes:** read the warning before a command that deletes. If unsure, copy the folder first
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## Sign-In and Connection

| Message | Reason | Fix |
|---|---|---|
| `Permission denied (publickey)` | The server doesn't know this key | `ssh -vT git@<server>` shows which key SSH offers. Add its `.pub` file to your account |
| `Repository not found` | Wrong address, **or you have no access** | Open it in the browser with the same account. The server doesn't say which one it is |
| `Authentication failed` over HTTPS | You used your password, or the token ended | Make a new token. Delete the old one from the password store of your computer |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` | The server has a new key, **or someone is in between** | **Stop.** Ask the admin for the new fingerprint. Only then: `ssh-keygen -R <server>` |
| `SSL certificate problem` | Certificate ended, or your computer doesn't know the authority | [Add the authority](../../security/encryption/index.md#connections). Don't switch the check off |
| `Connection closed by remote host`, at busy times | The SSH server limits new connections | See [Known Issues](../known-issues.md#connections) |

## The Server Refuses the Push

**`rejected (fetch first)` or `(non-fast-forward)`** — the server has commits that you don't have:

```bash
git fetch
git log --oneline HEAD..@{u}     # what the server has more
git merge @{u}
git push
```

Don't use force. It would delete the work of the others.

**`protected branch hook declined`** or **`GH013`** — a rule stops you, and that's right. Move your commits to a new branch:

```bash
git switch -c fix/<name>
git push -u origin HEAD
git branch -f main origin/main   # your local main is clean again
```

**`stale info`** after `--force-with-lease` — someone pushed. Fetch, and look at it before you go on.

**`GH001: Large files detected`** — a file is larger than 100 MiB. Deleting it in a new commit isn't enough, because it's still in the older one. If only your **last** commit has it:

```bash
git rm --cached <file>
git commit --amend --no-edit
git push
```

Is it further back, but not pushed? Then: `git rebase -i origin/main`, and take it out of the right commit.

**`GH013` with *Push cannot contain secrets*** — GitHub found a password or token. Remove it from the commit. If it's a real one, and it was anywhere else, replace it.

## Pull

**`Not possible to fast-forward, aborting`** or **`divergent branches`** — you and the server both have new commits:

```bash
git log --oneline --graph HEAD @{u} -15
git merge @{u}
```

If only you use this branch, `git rebase @{u}` is also fine.

**`local changes would be overwritten`** — commit your changes, or put them aside: `git stash push -u`, then pull, then `git stash pop`.

**`refusing to merge unrelated histories`** — these are two different projects. Check the address first with `git remote -v`. Use `--allow-unrelated-histories` only if you really want to join two repositories.

## Merge and Rebase

- **Conflict:** [solve it step by step](../../operations/procedures/index.md#solve-a-conflict)
- **You want to go back:** `git merge --abort` or `git rebase --abort`
- **The merge is finished, but wrong, and not pushed:** `git reset --merge ORIG_HEAD`
- ***Already up to date*, but the work is missing:** someone reverted the merge. [Revert the revert](../../operations/procedures/index.md#undo)
- **The same conflict again and again:** `git config --global rerere.enabled true`

## Detached HEAD

You opened a commit, not a branch. This is no error. If you made commits there:

```bash
git switch -c <new_branch>
```

If not, go back with `git switch main`. Changes that you didn't commit come with you.

## Something Is Gone

**Stop, and don't run `git gc`.** Then see [Recover lost work](../../operations/procedures/index.md#recover-lost-work).

## Files

| Problem | Fix |
|---|---|
| `.gitignore` doesn't work | The file is in Git already: `git rm --cached <file>`, then commit. `git check-ignore -v <file>` shows which rule counts |
| The whole file shows as changed | Line endings. Add a [`.gitattributes`](../../architecture/design-standards/index.md#files-every-repository-needs), then `git add --renormalize .` |
| Only the rights changed | `git config core.fileMode false`, on Windows or shared folders |
| `Filename too long` on Windows | `git config --global core.longpaths true` |
| A file is small, and starts with `version https://git-lfs` | Git LFS isn't installed: `git lfs install`, then `git lfs pull` |

## `index.lock` Exists

Another Git program is running, or one crashed. First check:

```bash
ps aux | grep '[g]it '
```

If nothing is running, also in your editor, delete the file: `rm .git/index.lock`.

## Submodules

| Problem | Fix |
|---|---|
| The folder is empty | `git submodule update --init --recursive` |
| The address changed | `git submodule sync --recursive`, then update again |
| `not our ref` | Someone forgot to push the submodule. Ask them to push it first |

## See also

- [Diagnostics](../diagnostics/index.md)
- [Known Issues](../known-issues.md)
- [Tasks](../../operations/procedures/index.md)
