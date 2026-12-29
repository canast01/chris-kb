---
tags:
  - deployment
  - github-actions
search:
  boost: 1.5
description: "Set up GitHub Actions step by step: safe settings, a first workflow, secrets, environments, your own runner, and required checks."
---
# GitHub Actions — Environment Setup

<div class="kb-summary">
From an empty repository to a tested workflow that must pass before anyone can merge.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: right
a: "Safe settings"
b: "First workflow"
c: "Secrets and\nenvironments"
d: "Your own runner\nif you need one"
e: "Must pass\nbefore merge"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- **Access:** admin of the repository. Some settings belong to the owner of the organization
- **Changes:** steps 1, 3 and 5 change settings for everyone who works in the repository
- **Names:** replace anything in `<angle_brackets>`, and `OWNER/REPO`, with your own value

## 1. Choose Safe Settings

Go to **Settings > Actions > General**.

| Setting | Choose |
|---|---|
| Actions permissions | Allow GitHub's own actions, and a list of others that you trust |
| Require actions to be pinned to a full-length commit SHA | On, when your workflows are ready. A lockfile is enough for this too |
| Approval for pull requests from forks | At least for people who are new to the repository |
| Workflow permissions | **Read repository contents** |
| Allow GitHub Actions to create and approve pull requests | Off, unless you need it |

A repository can't allow more than its organization does. If a setting is grey, ask the owner of the organization.

## 2. Write the First Workflow

Save this as `.github/workflows/ci.yml`:

```yaml
name: CI
on:
  pull_request:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-24.04
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v7
      - run: echo "Put your test command here"
```

Push it to a branch, and open a pull request. The check `test` appears there after some seconds. Then put your real test command in the last line.

`workflow_dispatch` adds a button to start it by hand. The button appears only when the file is on the **default branch**.

## 3. Add Secrets and Environments

A **secret** is for passwords and keys. A **variable** is for values that anyone may see.

1. Before you store a cloud key, look at [OIDC](../security/authentication/index.md#sign-in-to-a-cloud-without-a-key). It needs no key at all.
2. Add a secret. The command asks for the value, so it isn't in your history:

```bash
gh secret set <SECRET_NAME> --repo OWNER/REPO
```

3. Go to **Settings > Environments > New environment**, and create `production`.
4. Add **Required reviewers**, select **Prevent self-review**, and allow only the branch `main`.
5. Put the secrets for production **in this environment**, not in the repository. A job gets them only after the approval.

!!! warning "Check your plan first"
    In a **private** repository, required reviewers and wait timers need **GitHub Enterprise**. Without it, the job runs with no approval. Environments with secrets need at least Pro or Team there. In public repositories, all plans have them. See [GitHub's page](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments).

Use it in a job:

```yaml
jobs:
  deploy:
    runs-on: ubuntu-24.04
    timeout-minutes: 20
    environment: production
    concurrency:
      group: deploy-production
      queue: max
    steps:
      - uses: actions/checkout@v7
      - run: ./deploy.sh
        env:
          DB_PASSWORD: ${{ secrets.DB_PASSWORD }}
```

## 4. Add Your Own Runner, If You Need One

You need one if a job must reach your internal network, or needs special hardware. If not, skip this step.

!!! danger "Not for public repositories"
    Anyone can open a pull request there, and its code could run on your machine.

1. Use a separate Linux machine with nothing else on it. **Don't use `root`**: create a normal user.

```bash
sudo useradd --create-home --shell /bin/bash github-runner
sudo -iu github-runner
```

2. In GitHub, go to **Settings > Actions > Runners > New self-hosted runner**, and choose your system.
3. Run the commands that you see there, as the new user. They download the runner, check the file, and connect it. The token in them works for **one hour**.
4. Go back to your admin user, and start it as a service:

```bash
cd /home/github-runner/actions-runner
sudo ./svc.sh install github-runner
sudo ./svc.sh start
sudo ./svc.sh status
```

5. The page **Runners** now shows it as **Idle**.
6. Use it with `runs-on: [self-hosted, linux]`.

Then read [how to protect it](../security/hardening/index.md#your-own-runners).

## 5. Require the Check

1. Go to **Settings > Rules > Rulesets > New branch ruleset**.
2. Choose the default branch as the target.
3. Select **Require a pull request before merging** and **Require status checks to pass**.
4. Add the check with the name of the **job**, here `test`. It must have passed in the last 7 days, or you can't find it.
5. Set the ruleset to **Active**.

!!! warning "Don't require a workflow that has a `paths` filter"
    If the filter skips the workflow, the check stays *pending*, and nobody can merge. If a **job** is skipped by an `if`, it counts as passed.

## Verify

- [ ] A pull request shows the check, and you can't merge while it's red
- [ ] A job for `production` waits for an approval
- [ ] The log doesn't show any secret
- [ ] Your own runner is **Idle**, and it comes back after a restart of the machine

## See also

- [Standards](../architecture/design-standards/index.md)
- [Procedures](../operations/procedures/index.md)
- [Common Issues](../troubleshooting/common-issues/index.md)
