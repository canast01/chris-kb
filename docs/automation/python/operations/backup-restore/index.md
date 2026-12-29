---
tags:
  - operations
  - python
description: "What to keep so that you can rebuild a Python automation server: code, pinned packages, schedules, secrets and state, with restore steps."
---
# Python — Backup & Restore

<div class="kb-summary">
Keep what you need to rebuild your automation, and practise the restore.

*Applies to: Python 3.11 to 3.15*
</div>

```d2
direction: right
g: "Git: code and list"
p: "Package copies"
s: "Secrets manager"
d: "Backup: state\nand output"
r: "New server"
g -> r
p -> r
s -> r
d -> r
```

!!! note "What was checked"
    The facts come from the [Python](https://docs.python.org/3/), [pip](https://pip.pypa.io/en/stable/) and [requests](https://requests.readthedocs.io/en/latest/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** the Git repository, the secrets manager and the backup system
- **Changes:** a restore on a new server is safe. Stop the old server first, or both will do the same work
- **Names:** replace anything in `<angle_brackets>` with your own value. The examples use the folder `/opt/automation/<project>` and the account `automation`

## What to Keep

| What | Where |
|---|---|
| Code, `requirements.txt`, systemd files, settings without secrets | Git |
| Secrets | A secrets manager, with its own backup |
| State files and output, such as `/var/lib/<project>` | Your normal backup |
| The Python version | In the project's README |
| The virtual environment | **Nowhere.** You create it again |

## Check That Nothing Is Missing

On the server:

```bash
cd /opt/automation/<project>
git status --short
git log origin/main..HEAD --oneline
crontab -l -u automation
systemctl list-timers --all
```

The first two should show nothing. If they do, someone changed the code on the server, and only there. Look at it, and put it into Git.

A cron job or timer that isn't in Git gets lost with the server. Add it.

## Keep Copies of the Packages

If the server can't reach the internet, or a package disappears, you need your own copies:

```bash
python -m pip download --require-hashes -r requirements.txt -d <folder>
python -m pip install --no-index --find-links <folder> --require-hashes -r requirements.txt
```

The first command must run with the same Python version and system as the server. For many servers, a package mirror is easier.

## Restore

1. **Stop the old server's jobs,** if it still runs.
2. Install the same Python version. See [Install and upgrade](../install-upgrade/index.md).
3. Create the account, and get the code:

    ```bash
    useradd --system --home-dir /opt/automation --shell /usr/sbin/nologin automation
    install -d /opt/automation
    git clone <repository> /opt/automation/<project>
    cd /opt/automation/<project>
    git checkout <tag>
    ```

4. Create the environment:

    ```bash
    python3 -m venv .venv
    .venv/bin/python -m pip install --require-hashes -r requirements.txt
    .venv/bin/python -m pip check
    ```

5. Bring back the state files from the backup. **Do this before the first run.** Without them, a job may think that nothing was done yet, and do everything again.
6. Add the secrets again. If the old server was lost or attacked, make **new** ones.
7. Run the job by hand, in its test mode if it has one:

    ```bash
    runuser -u automation -- .venv/bin/python <script>.py --dry-run
    ```

8. Turn on the schedule. See [Run it on a schedule](../procedures/index.md#run-it-on-a-schedule).

## After a Job Stopped Halfway

1. Find out how far it came, from its log and in the target system.
2. Check in the code if it's safe to run again. Would it create something twice, or send a message twice?
3. If you aren't sure, ask the person who wrote it, or finish the rest by hand.
4. Run it again, with a test run first.

## Go Back to the Version Before

```bash
cd /opt/automation/<project>
git checkout <previous_tag>
.venv/bin/python -m pip install --require-hashes -r requirements.txt
```

## Verify

- The job ran on the new server, and its result is right
- The next scheduled run worked too
- The old server doesn't run it any more
- You practise this once a year, and write down how long it took

## See also

- [Procedures](../procedures/index.md)
- [Authentication](../../security/authentication/index.md)
- [Install and upgrade](../install-upgrade/index.md)
