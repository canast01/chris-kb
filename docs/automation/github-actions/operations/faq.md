---
tags:
  - github-actions
  - faq
  - operations
description: "Short answers about GitHub Actions: versions, costs, secrets, schedules, re-runs, runners, approvals, logs and deleted runs."
---
# GitHub Actions — Frequently Asked Questions

<div class="kb-summary">
Short answers to common questions.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: right
q: "Question"
s: "Short answer\nhere"
p: "Steps on\nanother page"
q -> s -> p
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Basics

**Q: Which version of GitHub Actions do I have?**

A: There is no version. GitHub changes it all the time, and writes it in the [changelog](https://github.blog/changelog/label/actions/). Only your own runners and the actions have versions.

**Q: What does it cost?**

A: Standard runners are free for public repositories. For private ones, you get some free use each month, and then you pay. Look at [GitHub's prices](https://docs.github.com/en/billing/concepts/product-billing/github-actions).

**Q: Should I use my own runner?**

A: Only if a job must reach your internal network, or needs special hardware. You must update and protect it yourself. Don't use it for a public repository.

## Runs

**Q: Why didn't my workflow start?**

A: Usually a filter for branches or paths, a mistake in the YAML file, or the workflow is off. If another workflow made the push with `GITHUB_TOKEN`, GitHub doesn't start a new one. See [the table](../troubleshooting/common-issues/index.md#the-workflow-doesnt-start).

**Q: I fixed the workflow and ran it again. Why does it still fail?**

A: A re-run uses the **old** commit. Push your fix, so that a new run starts.

**Q: Why did my scheduled workflow stop?**

A: In a public repository, GitHub turns it off after 60 days without activity. Turn it on with `gh workflow enable <file.yml>`.

**Q: Three deployments started, and one was cancelled. Why?**

A: In a `concurrency` group, only one run can wait. The next one takes its place. Add `queue: max` if all of them must run.

## Secrets

**Q: Can I read a secret again?**

A: No. Keep the value in a password vault when you create it.

**Q: Are secrets always hidden in the log?**

A: **No.** GitHub hides the exact text. If a program changes it, for example to Base64, it can be visible. Never print a secret, or all variables of the environment.

**Q: Which one is used if the same name exists more than once?**

A: The environment first, then the repository, then the organization.

**Q: Why is the secret empty in a pull request from a fork?**

A: GitHub doesn't give secrets to forks. This protects you. Don't use `pull_request_target` to get around it.

## Deployments

**Q: How do I ask for an approval before production?**

A: Use an `environment` with required reviewers. In a private repository, this needs GitHub Enterprise. See [Environment Setup](../deploy/index.md#3-add-secrets-and-environments).

**Q: How do I go back to the version before?**

A: Use the way that your application has, for example `helm rollback`. Or start the deployment with the older version as an input. Going back doesn't undo changes to a database.

## Logs

**Q: How long are logs kept?**

A: 90 days, unless you change it. In a private repository, you can choose up to 400 days.

**Q: Can I get back the log of a deleted run?**

A: No. Save the logs that you must keep with `gh run view <run-id> --log > run.log`.

## See also

- [Procedures](procedures/index.md)
- [How It Works](../architecture/how-it-works/index.md)
- [Common Issues](../troubleshooting/common-issues/index.md)
