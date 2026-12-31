---
tags:
  - brocade
  - san
  - sannav
  - learning
description: "Learn SANnav in five steps: how it works, set up, daily work, security and troubleshooting."
---
# Brocade SANnav — Learning Path

<div class="kb-summary">
Five steps, in the order that works best.

*Applies to: Brocade SANnav Management Portal and Global View*
</div>

## Before you begin

Learn [Fabric OS](../../fabric-os/learning-path/index.md) first. SANnav only shows and changes what the switches do.

**Practise zoning in a test fabric,** and look only in production.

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

- [How It Works](../architecture/how-it-works.md): discovery, data and alerts
- [Size and limits](../architecture/index.md): Management Portal and Global View
- [Design Standards](../architecture/design-standards.md): where to put it

**Go on when** you can say what still works when SANnav is down.

### 2. Set up

- [Deploy](../deploy/index.md): install and add the first fabric
- [Ports](../architecture/ports.md): what the firewall must allow
- [Install and Upgrade](../operations/install-upgrade.md): what to save before an upgrade

**Go on when** every switch is shown and can be reached.

### 3. Daily work

- [Health Checks](../operations/health-checks.md): what to look at
- [Procedures](../operations/procedures.md): common tasks
- [Backup and Restore](../operations/backup-restore.md): save it, and test it

**Go on when** you can find the port of one server, and have restored a backup in a test.

### 4. Protect

- [Authentication](../security/authentication.md): directory and local accounts
- [Access Control](../security/access-control.md): roles, and which fabrics
- [Hardening](../security/hardening.md): checklist

**Go on when** each person has their own account, and few can change zoning.

### 5. Find faults

- [Common Issues](../troubleshooting/common-issues.md): symptoms and fixes
- [Diagnostics](../troubleshooting/diagnostics.md): logs and tests
- [Escalation](../troubleshooting/escalation.md): what support needs

**Go on when** you can tell a SANnav fault from a SAN fault.

## Finished?

- [ ] I can explain the Management Portal and Global View
- [ ] I know which size we need, by **ports**
- [ ] I can check a zoning change before it's activated
- [ ] I know what to do in the SAN without SANnav
