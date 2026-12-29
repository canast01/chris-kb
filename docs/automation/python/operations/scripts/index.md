---
tags:
  - operations
  - python
description: "Tested Python scripts for infrastructure work: a job template with a lock, log and exit codes, a certificate check, and a web check."
---
# Python Automation — Scripts

<div class="kb-summary">
Tested scripts that you can copy: a job template, a certificate check and a web check.

*Applies to: Python 3.11 to 3.15*
</div>

```d2
direction: right
a: "Start"
l: "Lock"
w: "Do the work\nfor each item"
r: "Count the errors"
e: "Exit code"
a -> l -> w -> r -> e
```

!!! note "What was checked"
    The facts come from the [Python](https://docs.python.org/3/), [pip](https://pip.pypa.io/en/stable/) and [requests](https://requests.readthedocs.io/en/latest/) documentation, read in December 2026. The scripts were tested on one computer with test data, and not on production servers.

## Before you begin

- **Access:** Python 3.11 or newer. The scripts need no extra packages
- **Changes:** the certificate and web checks only read. The template changes nothing until you add your own code
- **Names:** replace anything in `<angle_brackets>` with your own value. The examples use the folder `/opt/automation/<project>` and the account `automation`

## Job Template

It does what every scheduled job should do:

- Never runs twice at the same time
- Changes something only with `--apply`
- Goes on when one item fails, and still reports the error at the end
- Fails if there's nothing to do, because that's often a hidden problem

```python
#!/usr/bin/env python3
"""job.py: a template for scheduled jobs on Linux. Without --apply, it only shows what it would do."""
import argparse
import fcntl
import logging
import sys
from pathlib import Path

log = logging.getLogger("job")


def find_items() -> list[str]:
    """Return the items to work on. Replace this."""
    return ["server1", "server2"]


def work(item: str) -> None:
    """Change one item. Must be safe to run twice. Replace this."""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="really make the changes")
    parser.add_argument("--lock", type=Path, default=Path("/tmp/job.lock"))
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    with open(args.lock, "a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            log.error("another run is still active")
            return 2

        items = find_items()
        if not items:
            log.error("found nothing to do, is the source empty?")
            return 1

        errors = 0
        for item in items:
            if not args.apply:
                log.info("would change %s", item)
                continue
            try:
                work(item)
                log.info("changed %s", item)
            except Exception:
                log.exception("failed: %s", item)
                errors += 1
        log.info("items: %d, errors: %d", len(items), errors)
        return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
```

On a server, put the lock file in the job's own folder, such as `/var/lib/<project>`, and not in `/tmp`. There's no time in the log lines, because systemd adds it. See [Run it on a schedule](../procedures/index.md#run-it-on-a-schedule).

## Check Certificates

It shows how many days each certificate has left. The exit code is 1 if one ends soon or can't be checked.

```python
#!/usr/bin/env python3
"""certs.py host[:port] ... : days until each TLS certificate ends."""
import argparse
import socket
import ssl
import sys
import time


def days_left(host: str, port: int, ca_file: str | None = None) -> float:
    context = ssl.create_default_context()
    if ca_file:
        context.load_verify_locations(ca_file)
    with socket.create_connection((host, port), timeout=10) as raw:
        with context.wrap_socket(raw, server_hostname=host) as tls:
            end = tls.getpeercert()["notAfter"]
    return (ssl.cert_time_to_seconds(end) - time.time()) / 86400


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("targets", nargs="+")
    parser.add_argument("--days", type=int, default=21)
    parser.add_argument("--ca-file", help="your company's CA certificate")
    args = parser.parse_args()
    bad = 0
    for target in args.targets:
        host, _, port = target.partition(":")
        try:
            left = days_left(host, int(port or 443), args.ca_file)
        except (OSError, ValueError) as error:
            print(f"ERROR  {target}: {error}")
            bad += 1
            continue
        state = "OK    " if left > args.days else "SOON  "
        bad += left <= args.days
        print(f"{state} {target}: {left:.0f} days")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
```

```bash
python3 certs.py vcenter.example.com nas.example.com:8443 --ca-file company-ca.pem
```

If a certificate has already ended, or its name is wrong, you see `ERROR` with the reason.

## Check Web Addresses

```python
#!/usr/bin/env python3
"""web.py url ... : checks that each address answers with a 2xx code."""
import sys
import time
import urllib.request


def check(url: str) -> tuple[bool, str]:
    start = time.monotonic()
    try:
        with urllib.request.urlopen(url, timeout=10) as answer:
            return True, f"{answer.status} in {time.monotonic() - start:.2f} s"
    except (OSError, ValueError) as error:
        return False, str(error)


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    bad = 0
    for url in sys.argv[1:]:
        ok, text = check(url)
        bad += not ok
        print(f"{'OK   ' if ok else 'ERROR'} {url}: {text}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
```

It follows redirects. So a login page can also look like `OK`. For important services, check a word on the page too.

## Before You Use a Script from Somewhere Else

1. Read all of it. What does it change, and what does it send?
2. Run it on a test system, with an account that may only read.
3. Put it in Git, with the place where you found it.

## Verify

- Run it once by hand, and check the exit code with `echo $?`
- Test the bad case too, with a server name that doesn't exist

## See also

- [Procedures](../procedures/index.md)
- [Hardening](../../security/hardening/index.md)
- [CLI reference](../cli-reference/index.md)
