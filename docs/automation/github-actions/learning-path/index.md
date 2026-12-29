---
tags:
  - github-actions
  - learning-path
description: "Learn GitHub Actions in five steps, from your first workflow to safe deployments and your own runners, with something to try at each step."
---
# GitHub Actions — Learning Path

<div class="kb-summary">
Learn GitHub Actions in five steps. At each step you try something, and then you check that you understand it.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: right
a: "1. Understand"
b: "2. Try"
c: "3. Use"
d: "4. Protect"
e: "5. Repair"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- A GitHub account, and a **new repository only for practice**
- You know `git add`, `commit` and `push`. If not, start with [Git](../../../itsm/git/index.md)
- The [GitHub CLI](../operations/cli-reference/index.md#install-it) helps, but you can also do everything on the website

## 1. Understand the Parts

**Read:** [How It Works](../architecture/how-it-works/index.md)

**You're ready when** you can explain:

- the difference between a workflow, a job and a step
- why a file from one job isn't there in the next job
- which run is cancelled if three deployments start at the same time

## 2. Make Your First Workflow

**Read:** [Environment Setup](../deploy/index.md), steps 1, 2 and 5

**Try:** make the test fail on purpose. Look at the log. Repair it. See how the pull request goes from red to green.

**You're ready when** nobody can merge a pull request while the check is red.

## 3. Use It Every Day

**Read:** [Procedures](../operations/procedures/index.md), then [Standards](../architecture/design-standards/index.md)

**Try:** start a workflow by hand, with an input. Pass a file from one job to the next. Add a cache, and compare the times.

**You're ready when** you can run a failed job again, and say which commit it uses.

## 4. Protect It

**Read, in this order:**

1. [Authentication](../security/authentication/index.md): the token of the job, and OIDC
2. [Access Control](../security/access-control/index.md): permissions and approvals
3. [Hardening](../security/hardening/index.md): the attacks that really happen

**Try:** remove `contents: write` from a workflow, and see what fails.

**You're ready when** you can say:

- why the title of a pull request is dangerous in a `run` line
- why a tag such as `v7` isn't a fixed version
- why your own runner doesn't belong in a public repository

## 5. Repair It

**Read:** [Common Issues](../troubleshooting/common-issues/index.md) and [Diagnostics](../troubleshooting/diagnostics/index.md)

**Try:** write a wrong runner name in `runs-on`. See what happens, and cancel the run.

**You're ready when** you can find the first real error in a long log.

## Later

- [Your own runner](../deploy/index.md#4-add-your-own-runner-if-you-need-one), only if you need one
- [Connect AWS, Kubernetes or Vault](../architecture/integrations/index.md)

## See also

- [GitHub's own tutorials](https://docs.github.com/en/actions/get-started/quickstart)
- [FAQ](../operations/faq.md)
