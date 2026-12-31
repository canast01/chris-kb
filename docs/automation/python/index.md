---
tags:
  - python
description: "Python for infrastructure automation: which version to use, a safe start with a virtual environment, and where to find the rest."
---
# Python Automation

<div class="kb-summary">
Python for scripts, reports and connections between systems.

*Applies to: Python 3.11 to 3.15, checked on 2026-12-31*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="architecture/">
  <strong>Architecture</strong>
  <span>How it works, integrations and standards.</span>
</a>

<a class="kb-card" href="deploy/">
  <strong>Deploy</strong>
  <span>Install Python and set up a project.</span>
</a>

<a class="kb-card" href="operations/">
  <strong>Operations</strong>
  <span>Commands, scripts and daily work.</span>
</a>

<a class="kb-card" href="security/">
  <strong>Security</strong>
  <span>Passwords, rights and safe code.</span>
</a>

<a class="kb-card" href="troubleshooting/">
  <strong>Troubleshooting</strong>
  <span>Find and repair errors.</span>
</a>

</div>

## Which version?

**New project: 3.14.** It has all fixes, and most packages support it. 3.15 came out in October 2026, so test your packages first. **3.10 has had no more fixes since October 2026.** [All versions and dates](operations/install-upgrade/index.md).

## Start safely

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install requests
python -m pip freeze > requirements.txt
```

On Windows, the second line is `.venv\Scripts\Activate.ps1`.

**Never install packages into the Python of the operating system.** Tools of the system use it too. Newer Linux systems stop you with `externally-managed-environment`.

Sources: [versions](https://devguide.python.org/versions/), [venv](https://docs.python.org/3/library/venv.html), [managed environments](https://packaging.python.org/en/latest/specifications/externally-managed-environments/).
