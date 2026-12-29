---
tags:
  - git
  - security
description: "Give the right role in GitLab and GitHub, protect the main branch and tags, use CODEOWNERS, and review access regularly."
---
# Git — Access Control

<div class="kb-summary">
Who may do what, and how to protect the main branch.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
p: "Person"
g: "Group or team"
r: "Role"
b: "Protected branch\nreview needed"
p -> g
g -> r
r -> b: "limits a push"
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** Maintainer or Owner (GitLab), admin (GitHub)
- **Changes:** a protected branch stops direct pushes at once. Tell the team first
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## GitLab Roles

| Role | Can |
|---|---|
| **Guest** | See issues. **Not the code** of a private or internal project |
| **Planner** | Work with issues and plans |
| **Reporter** | Read the code |
| **Developer** | Push to branches that aren't protected, and make merge requests |
| **Maintainer** | Push to protected branches, and change most settings |
| **Owner** | Everything, also delete |

[All rights](https://docs.gitlab.com/user/permissions/). A role in a group counts for all projects in it. In a project, someone can get a higher role, but **not a lower one**.

## GitHub Roles

| Role | Can |
|---|---|
| **Read** | Read, and open issues |
| **Triage** | Sort issues and pull requests |
| **Write** | Push |
| **Maintain** | Manage, but not the dangerous settings |
| **Admin** | Everything |

Give roles to teams, not to people. Set the *base permission* of the organization to **Read** or **None**.

## Protect the Main Branch

=== "GitLab"
    **Settings > Repository > Branch rules**

    | Setting | Our choice |
    |---|---|
    | Allowed to merge | Maintainers, or Developers and Maintainers |
    | Allowed to push and merge | **No one** |
    | Allowed to force push | Off |
    | Require approval from code owners (Premium) | On |

    Also: **Settings > Merge requests > Pipelines must succeed**

=== "GitHub"
    **Settings > Rules > Rulesets > New branch ruleset**

    | Setting | Our choice |
    |---|---|
    | Enforcement status | Active |
    | Target branches | Default branch |
    | Bypass list | Empty, or one emergency team |
    | Require a pull request before merging | On, with 1 approval or more |
    | Require status checks to pass | On, with your tests |
    | Block force pushes, Restrict deletions | On |

!!! warning "Two traps"
    - **GitHub:** the older *branch protection rules* **don't apply to admins** by default. Turn on *Do not allow bypassing the above settings*
    - **GitLab:** if two rules match the same branch, the **less strict** one normally wins. Look for a rule such as `*`

**Protect tags too.** If a tag like `v*` starts a release, anyone who can make this tag can release. GitLab: **Settings > Repository > Protected tags**. GitHub: a *tag ruleset*.

## CODEOWNERS

```text
# Later lines win
*                    @infra-team
/network/            @network-team
/.github/            @security-team
/CODEOWNERS          @security-team
```

The file alone only **suggests** reviewers on GitHub. You must also turn on *Require review from Code Owners*. In GitLab, it needs Premium. Protect the file itself: the last line does that.

## Outside People and Machines

- Give outside people access to single projects, with an end date (GitLab has a field for it)
- Deploy keys: read-only, unless it must write. **A key with write access can stay after its owner leaves**
- Look at the list of installed apps and webhooks too. They have access as well

## Review Access Every Three Months

- [ ] Who is Owner or Admin? Two or three people are enough
- [ ] Is anyone here who left the team?
- [ ] Which deploy keys and tokens did nobody use lately?
- [ ] Is the main branch of each important project still protected?
- [ ] Is any private project public by mistake?

```bash
# GitHub: who has access, and what
gh api --paginate repos/<owner>/<repository>/collaborators --jq '.[] | [.login, .role_name] | @tsv'
# GitHub: deploy keys, and if they only read
gh api --paginate repos/<owner>/<repository>/keys --jq '.[] | [.title, .read_only, .last_used] | @tsv'
```

`--paginate` is important. Without it, you see only the first page.

## Verify

Use a normal account, not an admin. In a test repository with the same rules:

```bash
git switch main && git commit --allow-empty -m "test" && git push
```

The server must refuse. Then remove the test commit: `git reset --keep origin/main`.

## See also

- [Authentication](../authentication/index.md)
- [Hardening](../hardening/index.md)
- [Standards](../../architecture/design-standards/index.md)
