---
tags:
  - github-actions
  - operations
description: "GitHub Actions how-to: start, re-run and cancel workflows, pass data between jobs, build a matrix, schedule, publish, approve and change a secret."
---
# GitHub Actions — Procedures

<div class="kb-summary">
Everyday tasks with GitHub Actions, step by step.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: right
w: "Write\non a branch"
c: "Check it\nactionlint"
r: "Run it\npull request"
m: "Merge"
w -> c -> r -> m
r -> w: "failed"
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- **Access:** write access to the repository. Settings need admin
- **Changes:** starting a workflow can deploy to real servers. Read what it does before you start it
- **Names:** replace anything in `<angle_brackets>`, and `OWNER/REPO`, with your own value

## Check a Workflow before You Push

`actionlint` finds wrong names, bad expressions, and mistakes in shell commands:

```bash
brew install actionlint
actionlint
```

It doesn't know the very newest keys. If it complains about one, look at [GitHub's page about the syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax).

## Start a Workflow by Hand

The workflow needs `workflow_dispatch`, and the file must be on the default branch:

```yaml
on:
  workflow_dispatch:
    inputs:
      version:
        description: Version to deploy
        required: true
        type: string
      environment:
        type: choice
        options: [staging, production]
        default: staging
```

!!! warning "This starts the real workflow"

```bash
gh workflow run deploy.yml --ref main -f version=1.2.3 -f environment=staging
gh run list --workflow deploy.yml --limit 3
gh run watch <run-id>
```

Use an input in a command only through `env`. See [Untrusted Text](../../security/hardening/index.md#untrusted-text).

## Run It Again

```bash
gh run rerun <run-id> --failed
gh run rerun <run-id> --failed --debug
```

- `--failed` runs the failed jobs, and the jobs that need them
- `--debug` gives a longer log
- **It uses the old commit.** To test a fix, push the fix
- It works for 30 days, and 50 times at most
- **Before you repeat a deployment**, check how far the first one came

## Cancel a Run

!!! danger "A cancelled deployment can stop in the middle"
    Look at the log first. If it's changing a database or uses Terraform, ask the owner. Terraform can leave a lock, or lose track of what it built.

```bash
gh run view <run-id>
gh run cancel <run-id>
```

## Pass Data between Jobs

A short text:

```yaml
jobs:
  build:
    runs-on: ubuntu-24.04
    outputs:
      version: ${{ steps.v.outputs.version }}
    steps:
      - uses: actions/checkout@v7
      - id: v
        run: echo "version=$(cat VERSION)" >> "$GITHUB_OUTPUT"
  deploy:
    needs: build
    runs-on: ubuntu-24.04
    steps:
      - run: echo "Deploying $VERSION"
        env:
          VERSION: ${{ needs.build.outputs.version }}
```

Files:

```yaml
# In the first job
- uses: actions/upload-artifact@v7
  with:
    name: package
    path: dist/
    if-no-files-found: error
    retention-days: 7
# In the job that needs it
- uses: actions/download-artifact@v8
  with:
    name: package
    path: dist/
```

In one run, each artifact needs its own name. **Anyone who can read the repository can download it**, so don't put secrets in it.

## Test Several Versions

```yaml
jobs:
  test:
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-24.04, windows-2025]
        python: ['3.12', '3.13']
    runs-on: ${{ matrix.os }}
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: ${{ matrix.python }}
      - run: python --version
```

This makes 2 × 2 = 4 jobs. `fail-fast: false` lets the others finish if one fails. Write versions in quotes: `3.10` without quotes becomes `3.1`.

## Run on a Schedule

```yaml
on:
  schedule:
    - cron: '17 6 * * 1-5'
      timezone: Europe/Athens
  workflow_dispatch:
```

This is Monday to Friday at 06:17. Without `timezone`, it's UTC. Don't choose the full hour: then GitHub is busy, and runs can be late or missing. **Don't use it for work that must start at an exact time.**

## Publish a Container

```yaml
jobs:
  image:
    runs-on: ubuntu-24.04
    timeout-minutes: 30
    permissions:
      contents: read
      packages: write
    steps:
      - uses: actions/checkout@v7
      - uses: docker/login-action@v4
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v7
        with:
          push: true
          tags: ghcr.io/<owner>/<image>:${{ github.sha }}
```

Write the name in **small letters**. Without `packages: write`, the push fails.

## Publish a Python Package

PyPI can trust your workflow, so you need no password:

```yaml
jobs:
  publish:
    needs: build
    runs-on: ubuntu-24.04
    environment: pypi
    permissions:
      id-token: write
    steps:
      - uses: actions/download-artifact@v8
        with:
          name: package
          path: dist/
      - uses: pypa/gh-action-pypi-publish@release/v1
```

First add your repository, the name of the workflow and the environment on PyPI. See [PyPI's page](https://docs.pypi.org/trusted-publishers/). npm has [the same thing](https://docs.npmjs.com/trusted-publishers).

## Approve a Deployment

1. Open the run, and click **Review deployments**.
2. Look at the commit and the target.
3. Select the environment, and click **Approve and deploy**, or **Reject**.

After 30 days without an answer, the job fails.

## Change a Secret

1. Make the new password or key in the system where it's used. Keep the old one working, if you can.
2. Save the new value. The command asks for it:

```bash
gh secret set <SECRET_NAME> --repo OWNER/REPO
gh secret set <SECRET_NAME> --repo OWNER/REPO --env production
```

3. Start a workflow that uses it, and check that it works.
4. **Now turn off the old one** in the other system. Until you do that, it still works for a thief.

Runs that already wait can still use the old value: GitHub reads secrets of the repository when the run is **queued**. Secrets of an environment are read when the job starts.

If a secret was seen by someone, read [the emergency steps](../../troubleshooting/escalation/index.md#a-secret-was-seen).

## Turn a Workflow Off and On

```bash
gh workflow list --all
gh workflow disable <file.yml>
gh workflow enable <file.yml>
```

If the workflow is a required check, nobody can merge while it's off.

## Verify

- [ ] The run is green, and it used the right commit
- [ ] The result is really there: look at the server, the package or the website, not only at the green check
- [ ] The log shows no secret

## See also

- [CLI Reference](../cli-reference/index.md)
- [Standards](../../architecture/design-standards/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
