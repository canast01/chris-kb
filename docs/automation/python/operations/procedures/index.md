---
tags:
  - operations
  - python
description: "Put a Python script into production, run it on a schedule with systemd, change it safely, pause it for maintenance, and write tests."
---
# Python Automation — Procedures

<div class="kb-summary">
Put a script into production, run it on a schedule, and change it safely.

*Applies to: Python 3.11 to 3.15*
</div>

```d2
direction: right
a: "Write and test"
b: "Review in Git"
c: "Put on the server"
d: "Schedule"
e: "Watch"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from the [Python](https://docs.python.org/3/), [pip](https://pip.pypa.io/en/stable/) and [requests](https://requests.readthedocs.io/en/latest/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** an administrator account on the server, and the project's Git repository
- **Changes:** test on a test server first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value. The examples use the folder `/opt/automation/<project>` and the account `automation`

## Put a Script on a Server

1. Create an account that can't log in:

    ```bash
    useradd --system --home-dir /opt/automation --shell /usr/sbin/nologin automation
    install -d /opt/automation
    ```

2. Get a fixed version of the code, and create the environment as root:

    ```bash
    git clone <repository> /opt/automation/<project>
    cd /opt/automation/<project>
    git checkout <tag>
    python3 -m venv .venv
    .venv/bin/python -m pip install --require-hashes -r requirements.txt
    ```

The files belong to root. So the script can't change its own code, even if someone breaks into it.

## Run It on a Schedule

systemd is better than cron here. It keeps the log, never starts the same job twice at once, and can limit what the script may do.

1. Create `/etc/systemd/system/<job>.service`:

    ```ini
    [Unit]
    Description=<What the job does>
    Wants=network-online.target
    After=network-online.target

    [Service]
    Type=oneshot
    User=automation
    WorkingDirectory=/opt/automation/<project>
    ExecStart=/opt/automation/<project>/.venv/bin/python <script>.py
    TimeoutStartSec=30min
    StateDirectory=<project>
    NoNewPrivileges=yes
    ProtectSystem=strict
    ProtectHome=yes
    PrivateTmp=yes
    ```

    The script may then write only to `/var/lib/<project>`, which systemd creates.

2. Create `/etc/systemd/system/<job>.timer`:

    ```ini
    [Unit]
    Description=Schedule for <job>

    [Timer]
    OnCalendar=*-*-* 06:00:00
    Persistent=true
    RandomizedDelaySec=5min

    [Install]
    WantedBy=timers.target
    ```

3. Check it, run it once, then turn on the schedule:

    ```bash
    systemd-analyze verify /etc/systemd/system/<job>.service /etc/systemd/system/<job>.timer
    systemd-analyze calendar "*-*-* 06:00:00"
    systemctl daemon-reload
    systemctl start <job>.service
    journalctl -u <job>.service -n 50 --no-pager
    systemctl enable --now <job>.timer
    ```

`Persistent=true` runs a missed job as soon as the server is up again. Leave it out if the job must not run during the day.

`TimeoutStartSec` stops a job that hangs. Set it longer than the longest normal run.

### If you use cron

```text
0 6 * * * cd /opt/automation/<project> && flock -n /var/lib/<project>/<job>.lock .venv/bin/python <script>.py 2>&1 | logger -t <job>
```

cron doesn't load your settings, so write full paths. `flock -n` skips a run if the last one still works.

## Change a Script

1. Change it in Git, with a review and tests. Never change it on the server.
2. Note the version that runs now:

    ```bash
    git -C /opt/automation/<project> describe --tags --always
    ```

3. Stop the timer, and wait until a running job has ended.
4. Get the new version, and update the packages:

    ```bash
    cd /opt/automation/<project>
    git fetch --tags
    git checkout <new_tag>
    .venv/bin/python -m pip install --require-hashes -r requirements.txt
    ```

5. Do a test run, then a real one. Look at the result, and start the timer.

**To go back,** check out the old tag, and install the packages again.

## Pause Jobs During Maintenance

1. Which jobs use the system?

    ```bash
    grep -rl --include='*.py' --include='*.toml' --include='*.yaml' --exclude-dir=.venv "<system_name>" /opt/automation
    ```

2. Stop their timers, and write down which ones:

    ```bash
    systemctl stop <job>.timer
    systemctl is-active <job>.service
    ```

    A stopped timer starts again if the server restarts. If the server may restart, use `systemctl disable --now <job>.timer`.

3. After the maintenance, run each job once by hand, and turn the timers on again:

    ```bash
    systemctl enable --now <job>.timer
    ```

With `Persistent=true`, a missed run can start **right away** when you turn the timer on.

## Write a Test

Tests for the parts that decide something are worth the most. Put this in `test_rules.py`:

```python
import pytest


def is_full(used: int, size: int, limit: float = 0.9) -> bool:
    if size <= 0:
        raise ValueError("size must be more than 0")
    return used / size >= limit


@pytest.mark.parametrize("used, expected", [(89, False), (90, True), (100, True)])
def test_is_full(used, expected):
    assert is_full(used, 100) is expected


def test_wrong_size_is_an_error():
    with pytest.raises(ValueError):
        is_full(1, 0)
```

```bash
python -m pytest -v
```

Test the borders, such as 89 and 90, and what happens with bad data. Never let tests use production systems.

## Send a Report by Email

```python
import smtplib
import ssl
from email.message import EmailMessage
from pathlib import Path


def send_report(server: str, sender: str, to: list[str], subject: str, text: str, files=()):
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = ", ".join(to)
    message.set_content(text)
    for name in files:
        path = Path(name)
        message.add_attachment(path.read_bytes(), maintype="application",
                               subtype="octet-stream", filename=path.name)
    with smtplib.SMTP(server, 587, timeout=30) as smtp:
        smtp.starttls(context=ssl.create_default_context())
        smtp.send_message(message)
```

The `context` part makes Python check the mail server's certificate. Without it, `starttls` doesn't.

## Share a Package

To publish on PyPI from GitHub, use [trusted publishing](https://docs.pypi.org/trusted-publishers/). Then there's no password to steal. For packages that only your company uses, take a private package server. A name on PyPI is public, and you can't use the same version number twice.

## Verify

- `systemctl list-timers` shows the right next time
- Two scheduled runs in a row worked, and the results are right
- A failed run sends an alert. Test this with a job that fails on purpose

## See also

- [Script template](../scripts/index.md)
- [Health checks](../health-checks/index.md)
- [Hardening](../../security/hardening/index.md)
