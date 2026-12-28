---
tags:
  - reference
  - vcenter
description: "Check vCenter services, disk space and logs over SSH, and restart one service safely."
---
# vCenter Service Commands

<div class="kb-summary">
Check vCenter over SSH: services, disk space and logs. Look first, and restart as little as possible.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Check services"
b: "Disk full, or time or\ncertificate wrong?" {shape: diamond}
c: "Fix that first"
d: "Did one restart help?" {shape: diamond}
e: "Collect logs,\ncall support"
f: "Watch it, and\nfind the cause"

a -> b
b -> c: yes
b -> d: no
d -> e: no
d -> f: yes
```

**VMs keep running while vCenter services are stopped.** But nobody can manage them, and backups may fail.

## Look first

These only read:

```bash
service-control --status --all      # which services run?
df -h                               # is a disk full?
uptime
date                                # is the time right?
tail -50 /var/log/vmware/vpxd/vpxd.log
```

**A full disk is a common cause.** Then a restart doesn't help. See [vCenter is down](../../topics/scenarios/vcenter-down.md).

## Restart one service

!!! warning "Before you restart anything"
    Check the disk space, the time and the [certificates](certificate-quick-reference.md) first. With an expired certificate, services that you stop may not start again. Check that no backup, upgrade or migration runs.

```bash
# The vSphere Client doesn't open, but vCenter runs
service-control --stop vsphere-ui
service-control --start vsphere-ui
```

| Service | What it does |
|---|---|
| `vsphere-ui` | The vSphere Client. The safest one to restart |
| `vmware-vpxd` | vCenter itself. All sessions and tasks stop |
| `vmware-stsd` | Sign-in. Nobody can log in while it is down |
| `vmware-vpostgres` | The database. **Leave it to support** |

## Start all services

When some are stopped and the cause is fixed:

```bash
service-control --start --all
```

Stopping all of them takes vCenter down for a while. **Only do it in a change window**, or when Broadcom asks for it.

## Still broken?

Collect the [logs](logs-quick-reference.md) **before** you try more, and open a case.

## See also

- [vCenter outage runbook](../../operations/runbooks/vcenter-outage.md)
- [vCenter commands in full](../../products/vcenter/operations/cli-reference.md)
