---
tags:
  - git
  - learning-path
description: "Learn Git in six steps, from the first commit to running a Git server, with something to do in each step."
---
# Git — Learning Path

<div class="kb-summary">
Six steps, from the first commit to running a server. Each step has something to do.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
a: "1. Basics"
b: "2. Branches"
c: "3. Repair"
d: "4. Security"
e: "5. Server"
f: "6. Emergency"
a -> b
b -> c
c -> d
d -> e
e -> f
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

Steps 1 to 4 are for everyone. Steps 5 and 6 are for people who run a Git server.

## Step 1: Basics

Read [How It Works](../architecture/how-it-works/index.md) and [Environment Setup](../deploy/index.md).

**Do:** make a repository in a test folder, and make three commits. Look at them with `git log --oneline`.

**You're ready when** you can say what `git fetch` changes, and what `git pull` changes.

## Step 2: Branches and Reviews

Read [Standards](../architecture/design-standards/index.md) and [Tasks](../operations/procedures/index.md).

**Do:** change the same line in two branches, merge them, and solve the conflict.

**You're ready when** you can explain why you don't rebase a branch that others use.

## Step 3: Repair

Read [Recover lost work](../operations/procedures/index.md#recover-lost-work).

**Do:** in your test folder, delete a branch that you didn't merge, and get it back. Then drop a stash, and get that back too.

**You're ready when** you know what Git can't bring back: changes that you never staged or committed.

## Step 4: Security

Read [Authentication](../security/authentication/index.md) and [Hardening](../security/hardening/index.md).

**Do:** sign a commit with your SSH key, and check it.

**You're ready when** you know the *first* thing to do after a password got into a repository. (Replace the password. Cleaning the history comes later, if at all.)

## Step 5: Run a Server

Read [Health Checks](../operations/health-checks/index.md), [Backup and Restore](../operations/backup-restore/index.md) and [Install and Upgrade](../operations/install-upgrade/index.md).

**Do:** restore a backup on a separate test server.

**You're ready when** you can name the two files that the GitLab backup leaves out.

## Step 6: Emergency

Read [Diagnostics](../troubleshooting/diagnostics/index.md) and [Escalation](../troubleshooting/escalation/index.md).

**Do:** write down who to call, and where the backups are. Print it: during an outage, you may not be able to open it.

## See also

- [Common Issues](../troubleshooting/common-issues/index.md)
- [FAQ](../operations/faq.md)
