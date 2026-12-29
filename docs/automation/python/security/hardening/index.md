---
tags:
  - python
  - security
description: "Write Python scripts that are hard to misuse: safe commands and file handling, checked input, trusted packages, and limits from systemd."
---
# Python Automation — Hardening

<div class="kb-summary">
Write scripts that are hard to misuse, and limit what they can do.

*Applies to: Python 3.11 to 3.15*
</div>

```d2
direction: right
a: "Check the input"
b: "Call programs\nsafely"
c: "Write files\nsafely"
d: "Trusted\npackages"
e: "Limit the\nservice"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from the [Python](https://docs.python.org/3/), [pip](https://pip.pypa.io/en/stable/) and [requests](https://requests.readthedocs.io/en/latest/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** an account that can change the code. Service limits need an administrator
- **Changes:** test on a test server first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value. The examples use the folder `/opt/automation/<project>` and the account `automation`

## Start Other Programs Safely

Give the command as a **list**, and never as one text with `shell=True`:

```python
import subprocess


def ping(host: str) -> bool:
    if host.startswith("-"):
        raise ValueError("a name can't start with a dash")
    try:
        result = subprocess.run(["ping", "-c", "1", host], capture_output=True, timeout=10)
    except subprocess.TimeoutExpired:
        return False
    return result.returncode == 0
```

With `shell=True`, a server name such as `x; rm -rf /` would run as a command. The check for `-` stops a name from being read as an option.

Use `check=True` if the script must stop when the command fails. Without it, Python goes on quietly.

## Never Run Data as Code

| Don't | Use instead |
|---|---|
| `eval()` and `exec()` with data from outside | `json.loads()`, or `ast.literal_eval()` for small values |
| `pickle.load()` from outside | JSON |
| `yaml.load(f, Loader=yaml.Loader)` | `yaml.safe_load(f)` |
| SQL put together with an f-string | `cursor.execute(sql, values)` |
| HTML put together by hand | Jinja2 with `autoescape=True` |

## Check What Comes In

Say what's allowed, and refuse the rest:

```python
import re


def server_name(text: str) -> str:
    if not re.fullmatch(r"[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?", text):
        raise ValueError(f"not a valid server name: {text!r}")
    return text
```

Use `fullmatch`, because `match` checks only the start.

For file names, check that the path stays in your folder:

```python
from pathlib import Path


def inside(folder: Path, name: str) -> Path:
    path = (folder / name).resolve()
    if not path.is_relative_to(folder.resolve()):
        raise ValueError("path is outside the folder")
    return path
```

## Write Files Safely

If you write a secret first and change the rights afterwards, others can read it in between. This one is private from the start, and other programs never see half a file:

```python
import os
import tempfile
from pathlib import Path


def write_private(path: Path, text: str) -> None:
    handle, temporary = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(handle, "w") as file:
            file.write(text)
        os.replace(temporary, path)
    except BaseException:
        os.unlink(temporary)
        raise
```

## Set a Limit for Everything

- **Web calls:** always set `timeout=`. `requests` waits forever without it
- **Commands:** set `timeout=` too
- **Repeating:** stop after a few tries, and wait longer each time. Don't repeat a call that creates something, unless the API makes that safe
- **Deleting:** let the script stop if it wants to delete more than you expect, for example more than 10 items

## Keep Secrets Out of Logs

Don't log whole requests, headers or settings. Turn off debug logs in production: some libraries then write tokens too.

## Trust Your Packages

- Install with exact versions and checksums. See [Install the packages](../../deploy/index.md#install-the-packages)
- Look for known problems with `pip-audit`, at least every week
- Use few packages. Each one, and everything it brings, can run any code
- If you have a private package server, use only `--index-url`. With `--extra-index-url`, pip may take a package with the same name from the internet

## Limit the Service

The [example service](../../operations/procedures/index.md#run-it-on-a-schedule) already limits where the script can write. See what's still open:

```bash
systemd-analyze security <job>.service
```

A lower number is better. Add one limit at a time, and test the job after each one.

## Verify

```bash
ruff check --select S .
pip-audit -r requirements.txt
```

The first looks for unsafe code. Read each finding, because some are fine. The second finds packages with known problems.

- [ ] A second person read the code
- [ ] The script refuses bad input. You tried it
- [ ] It doesn't run as root

## See also

- [Authentication](../authentication/index.md)
- [Access control](../access-control/index.md)
- [Encryption](../encryption/index.md)
