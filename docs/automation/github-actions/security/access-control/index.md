---
tags:
  - github-actions
  - security
description: "Who may do what in GitHub Actions: token permissions, who can start workflows, approvals, secrets by level, runner groups and the audit log."
---
# GitHub Actions — Access Control

<div class="kb-summary">
Who may change, start and approve workflows, and what a workflow may do.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: down
p: "Person\nmay change files?"
s: "Policy\nmay start this?"
j: "Job\npermissions"
e: "Environment\napproved?"
x: "Production"
p -> s -> j -> e -> x
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- **Access:** admin of the repository, or owner of the organization
- **Changes:** a stricter rule can stop workflows that work today. Try policies with **Evaluate** first
- **Names:** replace anything in `<angle_brackets>`, and `OWNER/REPO`, with your own value

## Know This First

!!! danger "Who can write, can use the secrets"
    Anyone with **write** access can change a workflow on a branch, and make it use the secrets of the repository. So put important secrets in an **environment**, with a branch rule and an approval.

## What the Job May Do

Set the default to read-only for the repository, in **Settings > Actions > General > Workflow permissions**. Then give more rights only where a job needs them:

| The job must | Permission |
|---|---|
| Read the code | `contents: read` |
| Push commits, make a release | `contents: write` |
| Comment on a pull request | `pull-requests: write` |
| Push a container to GHCR | `packages: write` |
| Sign in with OIDC | `id-token: write` |
| Upload results of a security scan | `security-events: write` |

```yaml
permissions: {}
jobs:
  test:
    permissions:
      contents: read
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v7
  release:
    needs: test
    permissions:
      contents: write
    runs-on: ubuntu-24.04
    steps:
      - run: gh release create "$GITHUB_REF_NAME" --generate-notes
        env:
          GH_TOKEN: ${{ github.token }}
          GH_REPO: ${{ github.repository }}
```

`permissions: {}` at the top means nothing. **Never use `write-all`.**

Check the default:

```bash
gh api repos/OWNER/REPO/actions/permissions/workflow
```

Good is `"default_workflow_permissions": "read"` and `"can_approve_pull_request_reviews": false`.

## Who May Start a Workflow

Since September 2026, you can set this in **Settings > Actions > Policies**:

- **Actors:** which people, roles and apps
- **Events:** which events, for example no `pull_request_target`

Start with **Evaluate**. It blocks nothing, and **Policy insights** shows what it would block. Then choose **Active**. See [GitHub's page](https://docs.github.com/en/actions/how-tos/administer/control-workflow-execution).

## Who May Change a Workflow

1. Add a line to the file `.github/CODEOWNERS`:

```text
/.github/ @my-org/platform-team
```

2. In the ruleset of the main branch, select **Require review from Code Owners**.

Without step 2, the file only suggests reviewers.

## Who May Deploy

Use an [environment](../../deploy/index.md#3-add-secrets-and-environments):

| Rule | What it does |
|---|---|
| Required reviewers | Up to 6 people or teams. **One** of them is enough |
| Prevent self-review | Who starts it can't approve it |
| Deployment branches | Only these branches can use it |
| Allow administrators to bypass | **Turn this off.** It's on by default |

In a private repository, reviewers need GitHub Enterprise.

## Where to Put a Secret

| Level | Who can use it |
|---|---|
| Environment | Only jobs with this environment, after the approval. **Best for production** |
| Repository | All workflows in the repository |
| Organization | All repositories that you choose. **Don't choose "all" without a reason** |

If the same name exists twice, the more exact level is used: first environment, then repository, then organization.

## Your Own Runners

Put them in groups in the organization, and allow only some repositories: **Settings > Actions > Runner groups**. If not, a workflow in any repository of the organization can use them.

## See What Happened

In **Settings > Logs > Audit log** of the organization, search for:

| Search | Shows |
|---|---|
| `action:org.update_actions_secret` | Someone changed a secret of the organization |
| `action:repo.update_actions_secret` | Someone changed a secret of a repository |
| `action:environment` | Changes to environments |
| `action:protected_branch` | Changes to protected branches |

See [all events](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/audit-log-events-for-your-organization).

## Verify

- [ ] The default permission is `read`
- [ ] A person outside the team can't approve production, and an administrator can't jump over the rule
- [ ] A change in `.github/` needs a review
- [ ] People who left have no access any more

## See also

- [Authentication](../authentication/index.md)
- [Hardening](../hardening/index.md)
