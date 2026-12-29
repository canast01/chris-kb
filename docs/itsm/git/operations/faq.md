---
tags:
  - git
  - faq
  - operations
description: "Short answers about Git versions, branches, pull, force push, lost work, signing, backups and large repositories."
---
# Git — Frequently Asked Questions

<div class="kb-summary">
Short answers to common questions.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
q: "Your question"
a: "Short answer here"
p: "Steps in Tasks"
q -> a
a -> p
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## General

**Q: Which version should I use?**
A: A version with the fixes from October 2026: 2.50.2, 2.51.3, 2.52.1, 2.53.1, 2.54.1, 2.55.1, 2.56.1 or later. See [Release Notes](../release-notes.md).

**Q: Is the first branch called main or master?**
A: Git itself still uses `master`, also in version 2.50 (tested). GitHub and GitLab use `main`. Set it with `git config --global init.defaultBranch main`.

**Q: What is the difference between Git and GitHub?**
A: Git is the program on your computer. GitHub and GitLab are servers that keep a copy, and add reviews, tickets and pipelines.

## Daily Work

**Q: What is the difference between fetch and pull?**
A: `git fetch` only gets the news. `git pull` also changes your branch and your files.

**Q: Merge or rebase?**
A: Merge is always safe. Rebase only a branch that nobody else uses, because it makes new commits.

**Q: How do I undo a commit that I pushed?**
A: With `git revert <commit>`. It adds a new commit, so nobody loses anything.

**Q: Why does Git refuse my push?**
A: The server has commits that you don't have. Run `git fetch`, look at them, and merge them. Don't force it.

**Q: Is --force-with-lease safe?**
A: Only if nothing fetched in the background. Add `--force-if-includes`. See [Force push safely](procedures/index.md#force-push-safely).

**Q: What does "LF will be replaced by CRLF" mean?**
A: Git changes the line endings for Windows. It's harmless. A `.gitattributes` file sets one rule for the whole team.

## Problems

**Q: I deleted a branch. Can I get it back?**
A: Normally yes, for about 30 days, on the computer where you deleted it. See [Recover lost work](procedures/index.md#recover-lost-work).

**Q: A password is in the repository. What do I do first?**
A: Replace the password. Deleting the file isn't enough, because it stays in the history. See [the steps](../security/hardening/index.md#a-secret-is-in-the-repository).

**Q: The repository is slow. What helps?**
A: Clone with `--filter=blob:none`, and run `git maintenance start`. For the reason, look with git-sizer.

## Servers and Backup

**Q: Is every clone a backup?**
A: No. It has no issues, no LFS files, and often not all branches. See [Backup](backup-restore/index.md).

**Q: How do I copy a repository to a new server?**
A: `git clone --mirror <old>`, then `git push --mirror <new>` from that folder. The new repository must be **empty**, because `--mirror` deletes what it doesn't know. GitHub refuses the hidden `refs/pull` names, and that's normal.

**Q: Can I go straight to the newest GitLab?**
A: Often not. There are [required stops](install-upgrade/index.md#gitlab-plan-the-way).

## See also

- [Tasks](procedures/index.md)
- [Common Issues](../troubleshooting/common-issues/index.md)
