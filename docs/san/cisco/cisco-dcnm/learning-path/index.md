---
tags:
  - cisco
  - san
  - dcnm
  - learning
description: "A short learning path for the old Cisco DCNM: keep it running safely, and move to Nexus Dashboard."
---
# Cisco DCNM — Learning Path

<div class="kb-summary">
Only for people who still have to look after DCNM. New to Cisco SAN? Learn MDS first.

*Applies to: Cisco DCNM 11.x (no longer supported)*
</div>

!!! danger "DCNM is no longer supported"
    Cisco's support ended on **30 April 2026** ([Cisco's notice](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html)). There are no more security fixes. Its successor runs on [Nexus Dashboard](../../nexus-dashboard/index.md). Use these pages only until you have moved.


## Before you begin

- New to Cisco SAN? Start with [Cisco MDS](../../mds/learning-path/index.md)
- Setting up something new? Don't use DCNM. Go to [Nexus Dashboard](../../nexus-dashboard/learning-path/index.md)

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "1. Understand"
b: "2. Set up"
c: "3. Daily work"
d: "4. Protect"
e: "5. Find faults"
a -> b -> c -> d -> e
```

## The path

### 1. Understand

- [How It Works](../architecture/how-it-works.md): what DCNM does, and what the switches do
- [Integrations](../architecture/integrations.md): what depends on it

**Go on when** you have a list of everything that uses your DCNM.

### 2. Set up: plan the move

- [Install and Upgrade](../operations/install-upgrade.md): the way to its successor
- [Backup and Restore](../operations/backup-restore.md): save everything first

**Go on when** the move has a date, and a backup is in another place.

### 3. Daily work

- [Health Checks](../operations/health-checks.md): what to look at
- [Procedures](../operations/procedures.md): common tasks

**Go on when** you can do each task **on the switch** too.

### 4. Protect

- [Security](../security/index.md): close it off
- [Hardening](../security/hardening.md): checklist

**Go on when** only the management network can reach it.

### 5. Find faults

- [Common Issues](../troubleshooting/common-issues.md): symptoms and fixes
- [Diagnostics](../troubleshooting/diagnostics.md): logs and tests

**Go on when** you can tell a DCNM fault from a SAN fault.

## Finished?

- [ ] Zoning and VSANs are saved, and I can manage them without DCNM
- [ ] The new tool shows all switches
- [ ] DCNM is off, and its passwords are changed
