---
tags:
  - automation
  - python
  - operations
description: "Short answers about Python for admins: versions, environments, packages, logging and slow scripts."
---
# Python — Questions

<div class="kb-summary">
Short answers to common questions about running Python scripts, with links to the steps.

*Applies to: Python 3.13 to 3.15*
</div>

## Versions

**Q: Which version should I use?**

One that still gets fixes. As of November 2026:

| Version | State |
|---|---|
| 3.15 and 3.14 | All fixes. **Use one of these for new scripts** |
| 3.11 to 3.13 | Only security fixes |
| 3.10 and older | Out of support |

See the [official list](https://devguide.python.org/versions/). Python has no LTS versions.

**Q: Can I use the Python that came with Linux?**

For small scripts, yes. But don't change it, and don't install packages into it: the system needs it. Make your own environment instead.

## Packages

**Q: `error: externally-managed-environment`. What does it mean?**

Your Linux protects its own Python. Make an environment, and install there:

```bash
python3 -m venv ~/venvs/tools
~/venvs/tools/bin/python -m pip install requests
```

Don't use `--break-system-packages`. It means what it says.

**Q: How do I get the same packages on every server?**

Write down the exact versions in a file, and keep it in Git. See [Install & Upgrade](install-upgrade/index.md).

**Q: How do I update a tool without downtime?**

1. Make a **second** environment with the new version.
2. Test the tool there.
3. Change the service or the scheduled job to the new one.
4. Keep the old one for a week. To go back, just change the path again.

## Problems

**Q: `ModuleNotFoundError`, but I installed it.**

It's in another environment. Ask the Python that runs the script:

```bash
<path_to_python> -m pip list
```

In scheduled jobs, always write the full path to Python.

**Q: `datetime.utcnow() is deprecated`. What do I do?**

It still works, but it forgets the time zone. Use this:

```python
from datetime import UTC, datetime

now = datetime.now(UTC)
```

**Q: `CERTIFICATE_VERIFY_FAILED`. Can I switch the check off?**

No. Then anyone in between can read your passwords. Give Python the certificate of your company:

```bash
export REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
```

On Red Hat, it's `/etc/pki/tls/certs/ca-bundle.crt`.

**Q: My script is slow. Where do I start?**

Measure first:

```bash
python -m cProfile -s cumulative script.py | head -30
```

| It waits for | Try |
|---|---|
| Many servers or web requests | `concurrent.futures.ThreadPoolExecutor` |
| The processor | `ProcessPoolExecutor` |
| A huge file | Read it line by line, not all at once |

**Q: Should I use `print()` or `logging`?**

`logging`, for everything that runs without you. It adds the time and how serious it is.

## Backup

**Q: What do I have to save?**

The scripts and the list of versions, in Git. Not the environment: you can build it again. Passwords belong in a password safe, **never in Git**.

**Q: I deleted a function weeks ago. Can I get it back?**

Yes, if it was in Git:

```bash
git log --oneline -S 'def my_function' -- script.py
git show <commit>^:script.py
```

The first line lists the changes. The newest one is where it was deleted. The `^` shows the file just before.

## See also

- [Python — Operations](index.md)
- [Python — Troubleshooting](../troubleshooting/index.md)
