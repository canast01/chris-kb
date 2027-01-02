---
tags:
  - linux
  - operations
description: "Short runbooks for a full disk, a planned restart of a Linux server, and a service that has to be restarted."
---
# Linux — Operational Runbooks

<div class="kb-summary">
Short, safe steps for the most common jobs on a Linux server.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

<div class="kb-grid kb-grid-4">
<a class="kb-card" href="service-restart/"><strong>Service Restart</strong><span>Check why it failed, reload or restart it, and prove that it works.</span></a>
<a class="kb-card" href="disk-space-cleanup/"><strong>Disk Space Cleanup</strong><span>Find what fills the disk, and free space without losing data.</span></a>
<a class="kb-card" href="server-reboot/"><strong>Server Reboot</strong><span>Check first, restart in the agreed time, and check again.</span></a>
<a class="kb-card" href="forgotten-root-password/"><strong>Forgotten Root Password</strong><span>Set a new one, with or without a restart.</span></a>
</div>

```d2
direction: down
q: "What do you see?" {shape: diamond}
a: "Service restart"
b: "Disk space cleanup"
c: "Server reboot"
q -> a: "A service is down"
q -> b: "The disk is full"
q -> c: "A restart is waiting"
```

## Which Runbook?

| You see | Use |
|---|---|
| A service in `systemctl --failed` | [Service restart](service-restart.md) |
| A file system over 80% in `df -h` | [Disk space cleanup](disk-space-cleanup.md) |
| `dnf needs-restarting -r` or `/run/reboot-required` asks for a restart | [Server reboot](server-reboot.md) |
| Nobody knows the root password | [Forgotten root password](forgotten-root-password.md) |

For other jobs:

- [Health checks](../health-checks/index.md): the daily routine
- [Install and upgrade](../install-upgrade/index.md): updates and new versions
- [Backup and restore](../backup-restore/index.md): backups and restore tests

## See also

- [Procedures](../procedures/index.md)
- [Common issues](../../troubleshooting/common-issues/index.md)
