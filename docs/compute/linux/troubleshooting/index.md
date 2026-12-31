---
tags:
  - troubleshooting
  - linux
search:
  boost: 1.5
description: "Fix Linux problems: SSH sign-in, network, full disks, services that fail, slow servers and restarts."
---
# Linux — Troubleshooting

<div class="kb-summary">
Find out why a Linux server is down, slow or refusing access.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="common-issues/">
  <strong>Common Issues</strong>
  <span>The usual problems and the safe first step for each one.</span>
</a>

<a class="kb-card" href="diagnostics/">
  <strong>Diagnostics</strong>
  <span>Logs, hardware, speed, and what to collect.</span>
</a>

<a class="kb-card" href="high-cpu/">
  <strong>High CPU</strong>
  <span>Find what uses the processor, and why.</span>
</a>

<a class="kb-card" href="known-issues/">
  <strong>Known Issues</strong>
  <span>Look up an error message.</span>
</a>

<a class="kb-card" href="escalation/">
  <strong>Escalation</strong>
  <span>What to collect, and how to open a case.</span>
</a>

</div>

## Start with these

They only read, so they're safe:

```bash
systemctl --failed                      # services that failed
journalctl -p err -b --no-pager | tail -50   # errors since the last start
df -h; df -i                            # disk space, and number of files
free -h                                 # memory
uptime                                  # load, and time since the last start
ip -br address; ip route                # network
```

`journalctl` shows everything only to `root` and members of groups such as `systemd-journal` or `adm`.

## Where to look

| What you see | Look here |
|---|---|
| Slow server | [High CPU](high-cpu/index.md), then [Diagnostics](diagnostics/index.md) |
| A program disappears | `journalctl -k -b \| grep -i "out of memory"` |
| A service doesn't start | `systemctl status <name>`, then `journalctl -u <name> -b` |
| Disk full | `df -h`, then `du -xh --max-depth=1 / \| sort -h` |
| Name lookups fail | `resolvectl status` or `cat /etc/resolv.conf`, then `dig <name>` |
| MySQL or PostgreSQL | [MySQL](../mysql/troubleshooting/index.md), [PostgreSQL](../postgresql/troubleshooting/index.md) |
| Windows servers | [Windows Troubleshooting](../../windows-server/troubleshooting/index.md) |
