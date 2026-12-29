---
tags:
  - github-actions
  - operations
description: "Update, move and remove a self-hosted GitHub Actions runner, turn automatic updates off safely, and move to a new runner image."
---
# GitHub Actions — Install & Upgrade

<div class="kb-summary">
GitHub updates itself. You update your own runners, your actions, and the runner images that you use.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: right
n: "New version\nof the runner"
a: "Automatic update\nthe normal way"
m: "By hand\nif you turned it off"
x: "Too old:\nno more jobs"
n -> a
n -> m
m -> x: "forgotten"
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- **Access:** admin of the repository or organization, and `sudo` on the runner
- **Changes:** a restart of the runner breaks a job that is running. Check first that it isn't busy
- **Names:** replace anything in `<angle_brackets>`, and `OWNER/REPO`, with your own value

To install a new runner, see [Environment Setup](../../deploy/index.md#4-add-your-own-runner-if-you-need-one).

## Which Version Do I Have?

```bash
cd <runner-folder>
./config.sh --version
gh api repos/OWNER/REPO/actions/runners/deprecations/<version>
```

The second command shows the date when this version gets no more jobs. The newest version is on [the release page](https://github.com/actions/runner/releases).

## Automatic Updates

A runner updates itself when it gets a job, or within a week. It needs access to [these names](../../architecture/ports.md#to-github). You have nothing to do.

If the runner is in a **container image**, turn the updates off, because each new container would update itself again:

```bash
./config.sh --url https://github.com/OWNER/REPO --token <token> --disableupdate
```

!!! warning "Then you must update it yourself"
    If you forget it, the runner stays *online*, but gets no jobs. Build a new image at least **each month**.

## Update by Hand

The safest way is a second runner:

1. Set up a new machine, or a new folder, with the newest version. Give it the **same labels**.
2. Start a test job, and check that the new runner did it.
3. Stop the old runner when it isn't busy, and [remove it](#remove-a-runner).

This way you can go back at any time. **Don't copy new files over a runner that is running.**

## Move a Runner

You can't move the registration. Set up a new runner on the new machine, with the same labels, and remove the old one. Think of what else was on the old machine: tools, certificates, firewall rules, and access to your servers.

## Remove a Runner

1. Look for workflows that use it: search for its labels in `runs-on`. **If no other runner has these labels, the jobs wait for 24 hours and then fail.**
2. Check that `busy` is `false`.
3. In GitHub, open **Settings > Actions > Runners**, choose the runner, and click **Remove**. You see a command with a token.
4. On the machine:

```bash
cd <runner-folder>
sudo ./svc.sh stop
sudo ./svc.sh uninstall
./config.sh remove --token <token>
```

5. If the machine is gone, use **Force remove this runner** on the same page.
6. Delete the keys and passwords that were only for this runner.

## Move to a New Runner Image

This is for GitHub's runners, for example from `ubuntu-24.04` to `ubuntu-26.04`:

1. Read [what is different](https://github.com/actions/runner-images). Some tools are removed or have a new version.
2. On a branch, change `runs-on`, and run **all** workflows.
3. Install missing tools in the workflow itself, with a fixed version.
4. Merge it before GitHub removes the old image.

## Update Actions

Dependabot makes a pull request for each update. Read the release notes for a new **major** version (`v6` to `v7`), because it can change how the action works. With a [lockfile](../../architecture/design-standards/index.md#fixed-versions), Dependabot updates it in the same pull request.

## Verify

- [ ] The runner is *Idle*, with the new version
- [ ] A test job ran on it
- [ ] After a restart of the machine, it comes back by itself
- [ ] The old runner is gone from the list

## See also

- [Release Notes](../../release-notes.md)
- [Health Checks](../health-checks/index.md)
- [GitHub: self-hosted runners](https://docs.github.com/en/actions/reference/runners/self-hosted-runners)
