---
tags:
  - github-actions
  - operations
description: "GitHub CLI commands for Actions: runs, logs, workflows, secrets, variables, caches, artifacts, runners and environments."
---
# GitHub Actions — CLI Reference

<div class="kb-summary">
The `gh` commands for GitHub Actions. Most of them only read.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: right
l: "gh run list\nfind the run"
v: "gh run view\nsee the error"
r: "gh run rerun\ntry again"
l -> v -> r
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- **Access:** a GitHub account with access to the repository. Runners and settings need admin
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `OWNER/REPO`, with your own value

## Install It

| System | Command |
|---|---|
| macOS | `brew install gh` |
| Windows | `winget install --id GitHub.cli` |
| Linux | Follow [the steps for your system](https://github.com/cli/cli/blob/trunk/docs/install_linux.md) |

```bash
gh auth login
gh auth status
```

Inside a folder with the repository, you can leave out `--repo OWNER/REPO`. In a workflow, `gh` needs the token: `env: GH_TOKEN: ${{ github.token }}`.

## Runs

```bash
gh run list --limit 10
gh run list --workflow <file.yml> --branch main --status failure
gh run view <run-id>
gh run view <run-id> --log-failed
gh run view <run-id> --log > run.log
gh run watch <run-id> --exit-status
```

`--log-failed` shows only the steps that failed. This is the fastest way to the error.

The names of the jobs, and their IDs:

```bash
gh run view <run-id> --json jobs --jq '.jobs[] | {name, databaseId, conclusion}'
```

!!! warning "These start or stop real work"

```bash
gh run rerun <run-id> --failed
gh run cancel <run-id>
gh workflow run <file.yml> --ref main -f name=value
```

## Workflows

```bash
gh workflow list --all
gh workflow view <file.yml> --yaml
```

`--all` also shows the ones that are off.

## Secrets and Variables

```bash
gh secret list
gh secret list --env production
gh secret list --org <org>
gh variable list
```

You see the names and dates. **Nobody can read the value of a secret again.**

!!! warning "These change the setting for everyone"

```bash
gh secret set <SECRET_NAME>
gh secret set <SECRET_NAME> < <file>
gh variable set <NAME> --body <value>
```

The first command asks for the value. Don't write a secret after `--body`: it stays in the history of your shell.

## Artifacts and Caches

```bash
gh run download <run-id> --name <artifact> --dir <folder>
gh cache list --sort size_in_bytes --order desc
gh api repos/OWNER/REPO/actions/cache/usage
```

`gh run download` gets **artifacts**, not logs.

!!! warning "This deletes a cache"
    The next run is slower, because it must download everything again. No code is lost.

```bash
gh cache delete <cache-id>
```

## Your Own Runners

```bash
gh api repos/OWNER/REPO/actions/runners --jq '.runners[] | {id, name, status, busy, version}'
gh api orgs/<org>/actions/runners --jq '.runners[] | {id, name, status, busy, version}'
gh api repos/OWNER/REPO/actions/runners/deprecations/<version>
```

The last one shows [when a version stops working](../../release-notes.md#how-long-does-a-runner-version-work).

## Settings

```bash
gh api repos/OWNER/REPO/actions/permissions
gh api repos/OWNER/REPO/actions/permissions/workflow
gh api repos/OWNER/REPO/environments --jq '.environments[] | {name, rules: [.protection_rules[].type]}'
gh api repos/OWNER/REPO/rulesets
gh api repos/OWNER/REPO/actions/oidc/customization/sub
```

An environment without `required_reviewers` in its rules needs **no** approval.

!!! danger "`gh api` can change things"
    With `-f` or `-F`, `gh api` sends a **POST**, which writes. To read with options, add `--method GET`.

## If It Fails

| You see | It means |
|---|---|
| `HTTP 404: Not Found` | The name is wrong, **or you have no right to see it**. GitHub doesn't say which |
| `HTTP 403` | You may not do this. Look at `gh auth status` |
| `Resource not accessible by integration` | In a workflow: the token needs another `permissions:` line |

## See also

- [Manual of the GitHub CLI](https://cli.github.com/manual/gh_run)
- [Scripts](../scripts/index.md)
- [Procedures](../procedures/index.md)
