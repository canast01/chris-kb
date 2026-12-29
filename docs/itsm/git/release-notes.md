---
tags:
  - git
description: "Current versions of Git, GitLab and GitHub Enterprise Server, the October 2026 security fixes, end dates, and what Git 3.0 will change."
---
# Git — Release Notes

<div class="kb-summary">
Current versions, end dates, and what is coming.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
g: "Git\nseveral each year"
l: "GitLab\nevery month"
h: "GitHub Enterprise Server\nevery quarter"
s: "Security fixes\ninstall these fast"
g -> s
l -> s
h -> s
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Git

| Version | Date | What to know | Source |
|---|---|---|---|
| **2.98.0** | 21 Dec 2026 | Latest. One of the last versions before 3.0 | [Notes](https://github.com/git/git/blob/v2.98.0/Documentation/RelNotes/2.98.0.adoc) |
| **2.56.1** | 23 Oct 2026 | Six security fixes | [Notes](https://github.com/git/git/blob/v2.56.1/Documentation/RelNotes/2.56.1.adoc) |
| 2.50.2 – 2.55.1 | Oct 2026 | The same fixes for older versions | [Details](https://github.com/git/git/blob/v2.50.2/Documentation/RelNotes/2.50.2.adoc) |
| 2.56.0 | 28 Sep 2026 | Better advice for diverged branches | [Notes](https://github.com/git/git/blob/v2.56.0/Documentation/RelNotes/2.56.0.adoc) |

The most serious fix is CVE-2026-111760: a clone **with submodules** from a bad repository could run code on your computer.

### What Git 3.0 Will Change

There's no date yet. From the [plan of the Git project](https://github.com/git/git/blob/master/Documentation/BreakingChanges.adoc):

- New repositories use SHA-256, not SHA-1. **Old repositories stay as they are**
- New repositories start with the branch `main`
- New repositories store branches in a new format (*reftable*)
- Git ignores a bare repository hidden inside another one, unless you name it. That's safer. Scripts may need `--git-dir`

Old tools may not read the new formats. Check your build tools before you move.

## GitLab

| Version | Date | What to know | Source |
|---|---|---|---|
| **19.7** | 17 Dec 2026 | Latest | [Notes](https://docs.gitlab.com/releases/19/gitlab-19-7-released) |
| 19.6.4, 19.5.11 | 15 Dec 2026 | Marked **critical** | [Patches](https://docs.gitlab.com/releases/patches/) |
| 19.0 | 2026 | Needs PostgreSQL 17. No packages for Ubuntu 20.04. No Redis 6 | [Notes](https://docs.gitlab.com/update/versions/gitlab_19_changes/) |

GitLab normally makes security fixes for the **latest three monthly versions** only. So plan an update every month.

## GitHub Enterprise Server

| Version | Date | Support ends | Source |
|---|---|---|---|
| **3.23** | 15 Dec 2026 | 15 Dec 2027 | [Dates](https://docs.github.com/en/enterprise-server@3.23/admin/all-releases) |
| 3.22 | 8 Sep 2026 | 8 Sep 2027 | [Notes](https://docs.github.com/en/enterprise-server@3.22/admin/release-notes) |
| 3.21 | 11 Jun 2026 | 11 Jun 2027 | [Dates](https://docs.github.com/en/enterprise-server@3.23/admin/all-releases) |
| 3.20 | 17 Mar 2026 | 17 Mar 2027 | [Dates](https://docs.github.com/en/enterprise-server@3.23/admin/all-releases) |
| 3.19 | 9 Dec 2025 | **6 Jan 2027** | [Dates](https://docs.github.com/en/enterprise-server@3.23/admin/all-releases) |

**Version 3.22 ended the separate Backup Utilities.** Move to the built-in backup service *before* you upgrade to 3.22. See [Backup](operations/backup-restore/index.md#github-enterprise-server).

## See also

- [Install and Upgrade](operations/install-upgrade/index.md)
- [Hardening](security/hardening/index.md)
