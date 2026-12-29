---
tags:
  - git
  - architecture
description: "How Git works: commits, branches, the three places your work can be, what a server does with a push, and how long lost work stays."
---
# Git — How It Works

<div class="kb-summary">
Where your work is, what a branch really is, and what happens when you push.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
w: "Your files"
s: "Staging area"
l: "Your repository\nthe full history"
r: "Server\nGitLab or GitHub"
w -> s: "git add"
s -> l: "git commit"
l -> r: "git push"
r -> l: "git fetch"
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- You don't need to know Git. Nothing on this page changes anything

## The Words

| Word | What it means |
|---|---|
| **Commit** | A saved picture of all files, with an author, a date and a message. Its ID is a hash, such as `e23f734` |
| **Branch** | A name that points to one commit. It moves when you commit. Creating one costs nothing |
| **Tag** | A name for one commit that normally doesn't move, such as `v2.3.0` |
| **HEAD** | What you have open now. Normally a branch |
| **Detached HEAD** | You opened a commit and not a branch. New commits there belong to no branch |
| **Remote** | Another copy, normally on a server. The usual name is `origin` |
| **Clone** | A full copy, with the history |

## What Git Stores

| Object | Contains |
|---|---|
| **Blob** | The content of one file |
| **Tree** | One folder: names, and the blobs and trees behind them |
| **Commit** | One tree, the commit before it, the author and the message |
| **Annotated tag** | A name, a message and a date for a commit |

A commit ID depends on everything in it, and on the commits before it. So you can't change an old commit: you can only make a **new** one. That's why a rebase changes all the IDs after it.

## Three Things That Surprise People

1. **`git fetch` doesn't change your files.** `git pull` does: it's a fetch, and then a merge or a rebase
2. **Your copy of `origin/main` is a memory.** It shows the server at your last fetch
3. **A deleted branch isn't gone at once.** Only the name is removed. The commits stay for a while

## How Long Lost Work Stays

| What | Default time |
|---|---|
| Reflog entry of a commit that is still in a branch | 90 days |
| Reflog entry of a commit that isn't in any branch | 30 days |
| An object that nothing points to | 2 weeks, then a clean-up can remove it |
| Changes that you never staged or committed | **Gone at once** |

The reflog is on **your** computer only. A new clone has an empty one. How to get work back: [Recover lost work](../../operations/procedures/index.md#recover-lost-work).

## What a GitLab Server Does with a Push

```d2
direction: down
a: "Your computer\ngit push"
b: "Workhorse or GitLab Shell\nHTTPS or SSH"
c: "Rails\nmay this user push here?"
d: "Gitaly\nwrites to the disk"
e: "Sidekiq\nstarts pipelines and webhooks"
a -> b
b -> c: "asks"
b -> d: "if yes"
d -> e: "after the push"
```

| Part of GitLab | Its job |
|---|---|
| **NGINX, Workhorse** | Receive web and HTTPS traffic |
| **GitLab Shell** | Receives Git over SSH |
| **Puma (Rails)** | Website, API and permissions |
| **Gitaly** | The only part that touches the repositories on disk |
| **Sidekiq** | Background jobs: email, webhooks, pipelines |
| **PostgreSQL** | Users, issues, merge requests, settings |
| **Redis** | Cache and job queues |

GitHub Enterprise Server is a closed appliance: one virtual machine that you manage with a web console and `ghe-` commands. Its parts aren't the same as those of GitLab.

GitLab stores a repository in a folder with a **hashed** name, such as `@hashed/b1/7e/b17e….git`, not `group/project.git`. The real path is in **Admin > Projects**, as *Relative path*.

## See also

- [Standards](../design-standards/index.md)
- [Ports](../ports.md)
- [Common Commands](../../operations/cli-reference/index.md)
