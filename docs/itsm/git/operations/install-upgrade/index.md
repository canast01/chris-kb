---
tags:
  - git
  - operations
description: "Upgrade Git, GitLab Self-Managed and GitHub Enterprise Server: required stops, background migrations, replicas, and what to do if it fails."
---
# Git — Install and Upgrade

<div class="kb-summary">
Upgrade Git, GitLab and GitHub Enterprise Server in the right order.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
b: "Backup\nand secrets"
s: "Next required stop"
m: "Background\nmigrations finished"
t: "Target version"
b -> s
s -> m
m -> s: "more stops"
m -> t
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** admin on the server
- **Changes:** an upgrade interrupts work. Use a change window, and try it on a test server first
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## Git on a Computer

=== "Ubuntu, Debian"
    ```bash
    sudo apt update && sudo apt install --only-upgrade git
    ```
=== "RHEL"
    ```bash
    sudo dnf upgrade git
    ```
=== "macOS"
    ```bash
    brew upgrade git
    ```
=== "Windows"
    ```powershell
    winget upgrade --id Git.Git -e
    ```

GitLab brings its own Git. You don't update that one yourself.

## GitLab: Plan the Way

You **can't** jump to the newest version. GitLab has required stops:

| From | Stops |
|---|---|
| 16 | 16.3.9, 16.7.10, 16.11.10 |
| 17 | 17.3.7, 17.5.5, 17.8.7, 17.11.7 |
| 18 | 18.2, 18.5, 18.8, 18.11 |
| 19 | 19.2, 19.5, then 19.8 and 19.11 when they're out |

At each stop, take the newest patch. Some servers have extra stops (16.1, 16.2, 17.1). The [official page](https://docs.gitlab.com/update/upgrade_paths/) says which.

**Before 19.0:** you need PostgreSQL 17, and there are no packages for Ubuntu 20.04. Look at the [notes for 19](https://docs.gitlab.com/update/versions/gitlab_19_changes/).

## GitLab: Each Stop

1. **Back up**, with the [secrets](../backup-restore/index.md#what-this-backup-leaves-out). Copy it off the server
2. Read the notes for this version
3. Check that no background migration is still running:

    ```bash
    sudo gitlab-rake gitlab:background_migrations:list
    ```

    All must be `finished` or `finalized`. In 18.5 to 18.8, the command ends in `:status`. In older versions, look at **Admin > Monitoring > Background migrations**. **If you go on too early, the upgrade can fail**

4. Tell the users. With Premium or Ultimate, turn on [Maintenance Mode](https://docs.gitlab.com/administration/maintenance_mode/): people can still read. It doesn't stop scheduled jobs
5. Install the exact version:

    === "Ubuntu, Debian"
        ```bash
        sudo apt update && sudo apt install gitlab-ee=<version>-ee.0
        ```
    === "RHEL 9"
        ```bash
        sudo dnf install gitlab-ee-<version>-ee.0.el9
        ```

    For the Community Edition, write `gitlab-ce` and `-ce.0`

6. Check it:

    ```bash
    sudo gitlab-ctl status
    sudo gitlab-rake gitlab:check SANITIZE=true
    sudo gitlab-rake gitlab:doctor:secrets
    ```

7. Clone, push, and run a pipeline
8. Wait for the background migrations. This can take hours. Then take the next stop

After each upgrade, bring the runners to the same version.

!!! warning "Hold the package, so a normal system update can't jump"
    `apt upgrade` or `dnf upgrade` can install the newest GitLab, and skip a stop. On Ubuntu, run `sudo apt-mark hold gitlab-ee`, and `unhold` before you upgrade. On RHEL, use `exclude=gitlab-ee` in the repository file.

## GitHub Enterprise Server

1. Check the way with the [upgrade guide](https://docs.github.com/en/enterprise-server@3.23/admin/upgrading-your-instance). **Before 3.22, move to the built-in backup service**
2. Back up, and take a snapshot of the virtual machine in maintenance mode
3. Download the `.pkg` file for your platform to the server
4. Turn on maintenance mode
5. Run it, and confirm:

    ```bash
    ssh -p 122 admin@<server>
    ghe-upgrade <package>.pkg
    ```

    The server restarts by itself

6. Follow the rest: `tail -f /data/user/common/ghe-config.log`
7. Check with `ghe-version`. Then turn off maintenance mode

Before the *next* feature upgrade, `ghe-check-background-upgrade-jobs` must show that the jobs are finished.

### With a Replica

**The primary goes first.** If you upgrade a replica first, it fails.

1. Maintenance mode on the primary
2. `ghe-repl-stop` on the replica
3. Upgrade the primary, and wait until it's ready
4. Upgrade the replica
5. `ghe-repl-start` on the replica, then `ghe-repl-status` until all say *OK*
6. Turn off maintenance mode **last**

While the replication is stopped, there's no copy of new work. That's why the maintenance mode stays on.

## If the Upgrade Fails

1. **Stop. Don't install the older version over it.** The database may have changed already
2. Save the messages, and the logs: `sudo gitlab-ctl tail`, or `ghe-config.log`
3. Look for the message in the notes of this version
4. Call [support](../../troubleshooting/escalation/index.md)
5. The way back is: the *old* version on a clean server, and then a restore. All work since the backup is lost, so the owner must decide

## Verify

- The version is right: **Admin** page, or `ghe-version`
- Sign-in, clone, push, a pipeline and a webhook work
- The next backup runs, and has a normal size

## See also

- [Release Notes](../../release-notes.md)
- [Backup and Restore](../backup-restore/index.md)
- [Health Checks](../health-checks/index.md)
