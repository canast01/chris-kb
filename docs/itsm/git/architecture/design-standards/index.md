---
tags:
  - git
  - architecture
description: "Rules for Git in a team: short branches, protected main, commit messages, tags, line endings, large files and no secrets."
---
# Git — Design Standards

<div class="kb-summary">
Our rules for a repository that is safe and easy to work with.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
m: "main\nprotected"
f: "short branch\nfix/dns-timeout"
r: "Review\nand tests"
t: "Tag\nv2.4.0"
m -> f: "start"
f -> r: "merge request"
r -> m: "merge"
m -> t: "release"
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** write access to the repository. For the server rules, the Maintainer role (GitLab) or admin (GitHub)
- **Changes:** agree on these rules with the team first
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## The Rules

| Rule | Why |
|---|---|
| **Nobody pushes to `main` directly** | Each change gets a review and a test. See [how to protect it](../../security/access-control/index.md) |
| Keep a branch short: some days, not weeks | Old branches have more conflicts |
| **Never rewrite a branch that others use** | Their copies stop matching, and work can get lost |
| One change in one commit | Easy to review, and easy to undo |
| **No passwords, keys or tokens, ever** | History keeps them. See [Hardening](../../security/hardening/index.md) |
| Sign release tags | Others can check who made the release |
| Delete a branch after the merge | The list stays short |

## Branch Names

| Start | For |
|---|---|
| `feature/` | Something new |
| `fix/` | A repair |
| `docs/` | Text only |
| `release/` | Preparing a release |

Add the ticket number: `fix/OPS-42-dns-timeout`.

## Commit Messages

```text
fix(dns): retry when the first server doesn't answer

The monitor reported an outage each time the first DNS server
restarted. It now tries the second one before it raises an alert.

Refs: OPS-42
```

- First line: what the change does, in 50 to 72 characters
- Then an empty line, and **why** you made the change
- `fix(dns):` is the style of [Conventional Commits](https://www.conventionalcommits.org/). It's useful if a tool makes your release notes

## Files Every Repository Needs

| File | What it does |
|---|---|
| `README.md` | What it is, how to use it, who owns it |
| `.gitignore` | Files that Git must not add |
| `.gitattributes` | Line endings and binary files |
| `CODEOWNERS` | Who must review which files |

A good start for `.gitattributes`:

```text
* text=auto
*.sh text eol=lf
*.ps1 text eol=crlf
*.png binary
*.pdf binary
```

`* text=auto` stores text with Linux line endings in the repository. Then Windows and Linux users don't change each other's files.

!!! warning ".gitignore doesn't protect a file that's already in Git"
    If the file was committed before, Git goes on tracking it. `git rm --cached <file>` stops that. But the old versions stay in the history.

## Large Files

- GitHub.com warns at 50 MiB, and **blocks files above 100 MiB**
- Use Git LFS for large binary files, or keep them in a package registry
- **A Git bundle or mirror doesn't contain LFS files.** They need their own backup

## See also

- [Tasks](../../operations/procedures/index.md)
- [Access Control](../../security/access-control/index.md)
- [Encryption and Signing](../../security/encryption/index.md)
