---
tags:
  - python
  - troubleshooting
search:
  boost: 1.5
description: "Python automation troubleshooting: read an error from the bottom up, and check which Python and which packages are really used."
---
# Python Automation — Troubleshooting

<div class="kb-summary">
A script fails, or works on one computer and not on another.

*Applies to: Python 3.11 to 3.15, checked on 2026-12-31*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="common-issues/">
  <strong>Common Issues</strong>
  <span>Imports, packages and timeouts.</span>
</a>

<a class="kb-card" href="diagnostics/">
  <strong>Diagnostics</strong>
  <span>Logs, debugger and slow scripts.</span>
</a>

<a class="kb-card" href="escalation/">
  <strong>Escalation</strong>
  <span>When to ask for help, and what to send.</span>
</a>

</div>

## The first three checks

```bash
python -c "import sys; print(sys.executable, sys.version)"
python -m pip --version
python -m pip check
```

1. **Is it the right Python?** The path should be inside your `.venv`.
2. **Is it the right pip?** The path should be in the same folder.
3. **Do the packages fit together?**

## Read the error from the bottom

The **last** line says what went wrong. Go up from there to the first line that shows **your** file.

| Last line | Usually |
|---|---|
| `ModuleNotFoundError` | Wrong environment, or not installed |
| `ImportError: cannot import name` | Wrong version, or your file has the same name as the package |
| `SSLCertVerificationError` | Your company's CA is missing. Don't turn the check off |
| `ConnectTimeout`, `ReadTimeout` | Network or firewall, or the other system is slow |

**Works by hand, but not in cron?** Cron has another `PATH` and another folder. Use full paths, also for Python: `/opt/app/.venv/bin/python /opt/app/run.py`.

Sources: [errors](https://docs.python.org/3/tutorial/errors.html), [modules](https://docs.python.org/3/reference/import.html).
