---
tags:
  - github-actions
description: "Dated changes of GitHub Actions: runner images, Node, security defaults, lockfiles, and the versions of the self-hosted runner."
---
# GitHub Actions — Release Notes

<div class="kb-summary">
What changed in GitHub Actions, and what you must do. There are no version numbers, only dates.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: right
n: "GitHub writes\nin the changelog"
b: "Short tests:\nit fails for some hours"
e: "The change is final"
n -> b -> e
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Changes in 2026

| Version | Released | What you must do | Source |
|---|---|---|---|
| Runner **2.339.1** | 2026-12-16 | Newest version of the self-hosted runner when we checked | [Release](https://github.com/actions/runner/releases/tag/v2.339.1) |
| `pull_request_target` blocked | 2026-12-02 | In **public** repositories, this event no longer starts workflows, unless a policy allows it | [Changelog](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2) |
| macOS 14 removed | 2026-11-02 | Use `macos-15` or `macos-26` | [Issue 13518](https://github.com/actions/runner-images/issues/13518) |
| Lockfiles | 2026-10-28 | Use one: it fixes the versions of all actions | [Changelog](https://github.blog/changelog/2026-10-28-github-actions-workflow-lockfiles-are-generally-available) |
| `ubuntu-latest` is Ubuntu 26.04 | 2026-10-19 to 2026-11-19 | Test it, or write `ubuntu-24.04` | [Issue 14748](https://github.com/actions/runner-images/issues/14748) |
| Runner below 2.329.0 refused | 2026-09-29 | You can't register old runners any more, and outdated ones get no jobs | [Changelog](https://github.blog/changelog/2026-09-28-self-hosted-runner-version-enforcement-date-has-moved) |
| Node 20 removed | 2026-09-23 | Update actions that still need Node 20 | [Changelog](https://github.blog/changelog/2026-09-23-node-20-is-no-longer-available-in-github-actions) |
| Policies for who can start workflows | 2026-09-17 | Set rules for users and events | [Changelog](https://github.blog/changelog/2026-09-17-workflow-execution-protections-in-github-actions-generally-available) |
| `cache-mode` | 2026-09-10 | Limit what a job may do with the cache | [Changelog](https://github.blog/changelog/2026-09-10-control-github-actions-cache-access-with-cache-mode) |
| New OIDC subject | 2026-07-15 | New repositories have ID numbers in `sub`. Check your cloud rules | [Documentation](https://docs.github.com/en/actions/reference/security/oidc#immutable-subject-claims) |
| `windows-latest` has Visual Studio 2026 | 2026-06-08 to 2026-06-15 | Test your Windows builds | [Issue 14017](https://github.com/actions/runner-images/issues/14017) |

## Older Changes

| Version | Released | What changed | Source |
|---|---|---|---|
| `windows-latest` is Windows Server 2025 | 2025-09-02 to 2025-09-30 | Before, it was 2022 | [Issue 12677](https://github.com/actions/runner-images/issues/12677) |
| Ubuntu 20.04 removed | 2025-04-15 | Jobs with `ubuntu-20.04` fail | [Issue 11101](https://github.com/actions/runner-images/issues/11101) |

## How Long Does a Runner Version Work?

GitHub's pages say different things: the documentation says 63 days after a newer version, and a changelog says 30 days. **Don't count the days. Ask GitHub for the date of your version:**

```bash
gh api repos/OWNER/REPO/actions/runners/deprecations/<version>
```

`runtime_deprecates_at` is the day when it gets no more jobs. `registration_deprecates_at` is the day when you can't register it any more. `null` means that there is no date yet. When we checked, version 2.336.0 had stopped on 5 November 2026.

Runners update themselves, unless you turned that off. See [Install & Upgrade](operations/install-upgrade/index.md).

## Before a Change Comes

1. Read the [changelog for Actions](https://github.blog/changelog/label/actions/) each month.
2. Search your workflows for the name that changes, for example `ubuntu-latest`.
3. Test on a branch with the new name.
4. Change it before the date.

## See also

- [Versions of runner images](https://github.com/actions/runner-images)
- [Health Checks](operations/health-checks/index.md)
