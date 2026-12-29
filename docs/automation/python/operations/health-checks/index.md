---
tags:
  - operations
  - python
description: "Check that scheduled Python jobs really ran, that their packages are safe and fit together, and that tokens and disks have room left."
---
# Python Automation — Health Checks

<div class="kb-summary">
Check that your jobs really ran, and that they can run again.

*Applies to: Python 3.11 to 3.15*
</div>

```d2
direction: down
a: "Did every job run?"
b: "Did it do its work?"
c: "Are the packages safe?"
d: "Will it run next month?"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from the [Python](https://docs.python.org/3/), [pip](https://pip.pypa.io/en/stable/) and [requests](https://requests.readthedocs.io/en/latest/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** an account on the server that can read the logs. Some commands need `sudo`
- **Changes:** these checks only read
- **Names:** replace anything in `<angle_brackets>` with your own value. The examples use the folder `/opt/automation/<project>` and the account `automation`

## Run This Routine

```bash
systemctl list-timers --all
systemctl list-units --type=service --state=failed
journalctl -u <job>.service --since "24 hours ago" --no-pager
cd /opt/automation/<project>
.venv/bin/python --version
.venv/bin/python -m pip check
git status --short
df -h /var /opt
```

| Check | Good | If not |
|---|---|---|
| Timers | `LAST` is as recent as the schedule says | [Find out why](#a-job-didnt-run) |
| Failed services | None of yours | Read its log |
| `pip check` | `No broken requirements found.` | Create the environment again |
| `git status` | Nothing | Someone changed code on the server. Look at it |
| Disk | Enough room for logs and output | Clean up, or shorten how long you keep logs |

For jobs in cron:

```bash
crontab -l -u automation
journalctl -t CROND -t CRON --since "24 hours ago" --no-pager
```

This log shows only that cron **started** the job. It doesn't show if the job worked.

## Did It Do Its Work?

A job can end with "success" and still do nothing, for example because an API returned an empty list. So check the result too:

- The output file is from today, and about as large as usual
- The number of items in the log makes sense
- The change is visible in the target system

Let the script check this itself, and end with an error if the number is 0.

## Get an Alert When a Job Is Silent

If the server is off, it can't send an alert. So let another system wait for a sign of life:

1. At the end of each good run, the script sends a message to your monitoring system.
2. The monitoring system raises an alert if no message came in time.

This finds every reason: a dead server, a missing timer, an expired token.

## Are the Packages Safe?

On your own computer or in CI:

```bash
python -m pip install pip-audit
pip-audit -r requirements.txt
```

It compares your list with known security problems. Run it at least once a week, because new ones are found for old versions too.

Is Python itself still getting fixes? See [the list](https://devguide.python.org/versions/). Version 3.11 ends in October 2027.

## Will It Run Next Month?

| Check | How |
|---|---|
| When do tokens and passwords expire? | In the target system. Put the date in a calendar |
| When does a certificate expire? | [Certificate script](../scripts/index.md#check-certificates) |
| Does the log show warnings about old functions? | `journalctl -u <job>.service \| grep -i deprecat` |

## A Job Didn't Run

1. Is the timer on?

    ```bash
    systemctl status <job>.timer
    systemctl status <job>.service
    ```

2. Read the last run:

    ```bash
    journalctl -u <job>.service -n 100 --no-pager
    ```

3. Run it by hand, as the **same account**. With your own account, it often works, because you have other rights and settings:

    ```bash
    systemctl start <job>.service
    ```

4. Look up the message in [Common issues](../../troubleshooting/common-issues/index.md).

Before step 3, check that it's safe to run it now, and to run it twice.

## Verify

- Every job has run on time, and you looked at one result yourself
- You know who gets the alert when one fails

## See also

- [Procedures](../procedures/index.md)
- [Scripts](../scripts/index.md)
- [Common issues](../../troubleshooting/common-issues/index.md)
