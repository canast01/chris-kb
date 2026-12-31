---
tags:
  - operations
  - python
description: "Python automation operations: commands, scripts, schedules, upgrades and backups, with a short routine for each month."
---
# Python Automation — Operations

<div class="kb-summary">
Run Python scripts every day, and keep them working.

*Applies to: Python 3.11 to 3.15, checked on 2026-12-31*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="cli-reference/">
  <strong>CLI Reference</strong>
  <span>Commands for Python, pip and environments.</span>
</a>

<a class="kb-card" href="health-checks/">
  <strong>Health Checks</strong>
  <span>Did the job run, and did it work?</span>
</a>

<a class="kb-card" href="procedures/">
  <strong>Procedures</strong>
  <span>Schedules, reports and daily tasks.</span>
</a>

<a class="kb-card" href="install-upgrade/">
  <strong>Install &amp; Upgrade</strong>
  <span>Move to a new version of Python.</span>
</a>

<a class="kb-card" href="backup-restore/">
  <strong>Backup &amp; Restore</strong>
  <span>What to keep, and how to get it back.</span>
</a>

<a class="kb-card" href="scripts/">
  <strong>Scripts</strong>
  <span>Examples for infrastructure work.</span>
</a>

<a class="kb-card" href="faq/">
  <strong>FAQ</strong>
  <span>Short answers.</span>
</a>

</div>

## Every month

```bash
python --version
python -m pip check
python -m pip list --outdated
```

- `pip check` finds packages that don't fit together
- Look for known security holes too: [Hardening](../security/hardening/index.md)
- Test updates in a **new** environment, and keep the old one until the new one has worked for some days

**The most common silent fault:** a job that stopped running weeks ago. Send a message when it **works**, and an alarm when that message is missing.

Sources: [pip check](https://pip.pypa.io/en/stable/cli/pip_check/), [pip list](https://pip.pypa.io/en/stable/cli/pip_list/).
