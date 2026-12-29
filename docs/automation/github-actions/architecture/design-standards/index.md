---
tags:
  - architecture
  - github-actions
description: "Rules for good GitHub Actions workflows: permissions, fixed versions, time limits, deployments, reuse and caching, with a full example."
---
# GitHub Actions — Standards

<div class="kb-summary">
Our rules for workflows that are safe, easy to read, and don't surprise you.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: right
p: "Few rights\npermissions"
v: "Fixed versions\nlockfile or SHA"
t: "Time limit\ntimeout-minutes"
g: "Approval\nfor production"
p -> v -> t -> g
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- **Access:** write access to the repository
- **Changes:** workflows run real commands. Test a change on a branch, with a target that isn't production
- **Names:** replace anything in `<angle_brackets>`, and `OWNER/REPO`, with your own value

## The Rules

| Rule | Why |
|---|---|
| Write `permissions:` at the top, with `contents: read` | A stolen token can then do less |
| Fix the version of each action | A tag can move to other code |
| Set `timeout-minutes` on each job | The default is 6 hours. A job that hangs costs money and blocks others |
| Name the runner version, for example `ubuntu-24.04` | `ubuntu-latest` moves to a new Ubuntu when GitHub decides |
| Use an `environment` for production | A person can approve, and the secrets are kept apart |
| Use one `concurrency` group per target | Two deployments never run at the same time |
| Put untrusted text in `env`, never in `run` | [It could run as a command](../../security/hardening/index.md#untrusted-text) |
| Sign in to clouds with OIDC | No stored keys |

The rule about the runner version has a cost: you must move to the next version yourself, before GitHub removes the old one. See the [Release Notes](../../release-notes.md).

## A Good Starting Point

```yaml
name: CI
on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}

jobs:
  test:
    runs-on: ubuntu-24.04
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v7
        with:
          persist-credentials: false
      - uses: actions/setup-python@v7
        with:
          python-version: '3.13'
          cache: pip
      - run: pip install -r requirements.txt
      - run: pytest
```

`persist-credentials: false` means that the token doesn't stay on the disk for the next steps. Leave it out only if a later step must use `git push`.

## Fixed Versions

GitHub's first choice is now a **lockfile**. You keep the short names, and the file holds the exact commit of each action, and of the actions that it uses:

```bash
gh extension install github/gh-actions-lock
gh actions-lock
git diff .github/
```

!!! warning "This changes your files"
    `gh actions-lock` writes `.github/workflows/actions.lock`, and it can also change the `uses:` lines. Read the changes before you commit them. If you allow only some actions, [check that list first](https://docs.github.com/en/actions/how-tos/secure-your-work/lock-workflow-dependencies).

Without a lockfile, write the full commit, and the version as a comment:

```yaml
- uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1
```

A lockfile doesn't cover *reusable workflows* from other repositories. Fix those with the full commit too.

Let Dependabot suggest updates, in `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
    groups:
      actions:
        patterns: ["*"]
```

## Reuse

| You repeat | Use |
|---|---|
| Whole jobs, in many repositories | A **reusable workflow** |
| A few steps | A **composite action** |

A reusable workflow, in `.github/workflows/deploy.yml`:

```yaml
on:
  workflow_call:
    inputs:
      environment:
        required: true
        type: string
      image-tag:
        required: true
        type: string

jobs:
  deploy:
    runs-on: ubuntu-24.04
    timeout-minutes: 20
    environment: ${{ inputs.environment }}
    steps:
      - uses: actions/checkout@v7
      - run: ./deploy.sh "$IMAGE_TAG"
        env:
          IMAGE_TAG: ${{ inputs.image-tag }}
```

Another workflow calls it like this:

```yaml
jobs:
  staging:
    uses: ./.github/workflows/deploy.yml
    with:
      environment: staging
      image-tag: ${{ github.sha }}
```

Secrets of an `environment` are read inside the called workflow. The caller can't pass them on.

## Cache

- `setup-python`, `setup-node` and others can do it for you, with `cache: pip` or `cache: npm`
- For other tools, use `actions/cache`, and put the **hash of the lock file** in the key
- **Never put secrets in a cache or an artifact**
- A job that only reads can say `cache-mode: read`

## Verify

- [ ] Each workflow has `permissions:`, and each job has `timeout-minutes`
- [ ] No action uses `@main` or `@master`. [This script finds them](../../operations/scripts/index.md#find-actions-that-arent-fixed)
- [ ] Production needs an approval
- [ ] `actionlint` finds no mistakes. See [Procedures](../../operations/procedures/index.md#check-a-workflow-before-you-push)

## See also

- [How It Works](../how-it-works/index.md)
- [Hardening](../../security/hardening/index.md)
- [GitHub: reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows)
