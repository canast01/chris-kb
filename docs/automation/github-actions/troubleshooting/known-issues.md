---
tags:
  - troubleshooting
  - github-actions
  - automation
  - known-issues
description: "GitHub Actions error messages and what they mean: runner, permissions, OIDC, git, artifacts, cache, YAML and required checks."
---
# GitHub Actions — Known Issues and Error Codes

<div class="kb-summary">
What the messages of GitHub Actions mean, and what to do. Search this page for a part of your message.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: right
m: "Copy a part of\nthe message"
s: "Search this page"
d: "Not here?\nDiagnostics"
m -> s -> d
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- Look for the **first** error in the log
- Leave out names and numbers when you search
- The exact words can change with the version

## Runner

| Message | Meaning | Do this |
|---|---|---|
| `Waiting for a runner to pick up this job` | No free runner fits | [The job waits](common-issues/index.md#the-job-waits) |
| `The self-hosted runner lost communication with the server` | The machine stopped, had no memory, or lost the network | [Your own runner](diagnostics/index.md#your-own-runner) |
| `The runner has received a shutdown signal` | Someone stopped the service or the machine | Look at who restarted it, and at the memory |
| `Must not run with sudo` | You started `config.sh` as `root` | Use the normal user of the runner |
| `A runner exists with the same name` | The name is already used | Find out if that runner is still needed. If you aren't sure, choose **another name** |
| `No space left on device` | The disk is full | [Clean up safely](../operations/health-checks/index.md#on-your-own-runner). On GitHub's runner: make the job smaller |

## Permissions and Sign-In

| Message | Meaning | Do this |
|---|---|---|
| `Resource not accessible by integration` | The token may not do this | [Permissions](../security/access-control/index.md#what-the-job-may-do) |
| `Unable to get ACTIONS_ID_TOKEN_REQUEST_URL` | `id-token: write` is missing | Add it to the job |
| `Not authorized to perform sts:AssumeRoleWithWebIdentity` | The rule in AWS doesn't fit | [OIDC](diagnostics/index.md#oidc-doesnt-work) |
| `AADSTS700213` or `AADSTS70021` | No rule in Entra ID fits the token | Compare `sub` in the *federated credential* |
| `Bad credentials` | The token is wrong, or it ended | Make a new one, or better, use a GitHub App |
| `gh: To use GitHub CLI in a GitHub Actions workflow, set the GH_TOKEN` | `gh` has no token | Add `GH_TOKEN: ${{ github.token }}` in `env` |

## Workflow File

| Message | Meaning | Do this |
|---|---|---|
| `Invalid workflow file` | A mistake in the YAML file | The message shows the line. Run `actionlint` |
| `Unrecognized named-value` | This context isn't allowed here, or the name is wrong | For example, `secrets` doesn't work in `if`. Put it in `env` first |
| `Unable to resolve action` | The action or the version doesn't exist, or it's private | Check the name and the version |
| `Can't find 'action.yml'` | Your own action isn't on the runner | Put `actions/checkout` before it |
| `is not allowed to be used in` | A setting blocks this action | Ask the owner to look at it. Don't allow all actions |
| `lockfile missing pin for` | The lockfile is too old | Run `gh actions-lock`, look at the changes, and commit |
| `Event '…' is not allowed to trigger Actions workflows` | A policy blocks this event | [Who may start a workflow](../security/access-control/index.md#who-may-start-a-workflow) |

## Artifacts and Cache

| Message | Meaning | Do this |
|---|---|---|
| `an artifact with this name already exists` | Two jobs use the same name, often in a matrix | Put the matrix value in the name |
| `Artifact not found for name` | The other job didn't save it, or `needs` is missing | Look at the log of the first job |
| `No files were found with the provided path` | The path is wrong. This is only a **warning** | Set `if-no-files-found: error` |
| `Artifact storage quota has been hit` | The free storage is full | Delete old artifacts that nobody needs, and set `retention-days` |

## Git and Merge

| Message | Meaning | Do this |
|---|---|---|
| `Expected — Waiting for status to be reported` | A required check never ran | Look for a `paths` filter, or a job with a new name |
| `refusing to allow a GitHub App to create or update workflow` | `GITHUB_TOKEN` can't change files in `.github/workflows/` | Use a GitHub App with the right *Workflows* |
| `shallow update not allowed`, or no tags | `checkout` gets only the last commit | Set `fetch-depth: 0` |
| `Refusing to check out fork pull request code` | `checkout@v7` stops something dangerous | [Read this first](../security/hardening/index.md#pull-requests-from-strangers) |

## Not in the List?

1. Search for the message on the *Issues* page of the action, for example [actions/runner](https://github.com/actions/runner/issues) or [runner-images](https://github.com/actions/runner-images/issues).
2. Go on with [Diagnostics](diagnostics/index.md).

## See also

- [Common Issues](common-issues/index.md)
- [Ansible — Known Issues](../../ansible/troubleshooting/known-issues.md)
- [Terraform — Known Issues](../../terraform/troubleshooting/known-issues.md)
