---
tags:
  - brocade
  - san
  - fabric-os
  - learning
description: "Learn Brocade Fabric OS in five steps: how a fabric works, first setup, zoning and daily work, security and troubleshooting."
---
# Brocade Fabric OS — Learning Path

<div class="kb-summary">
Five steps, in the order that works best.

*Applies to: Brocade Fabric OS 9.x and 10.x*
</div>

## Before you begin

You should know what a volume and a server path are. If not, start with [SAN Fabric](../../../index.md).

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

- [How It Works](../architecture/how-it-works.md): sign-in, name server, zoning, trunks
- [Integrations](../architecture/integrations.md): how servers and storage sign in
- [Design Standards](../architecture/design-standards.md): two fabrics, and names

**Go on when** you can say, step by step, what happens after you plug in a server.

### 2. Set up

- [First Setup](../deploy/index.md): from the box to the fabric
- [Ports](../architecture/ports.md): what the firewall must allow

**Go on when** you can say why a new switch gets its domain ID **before** it's connected.

### 3. Daily work

- [Health Checks](../operations/health-checks.md): six commands
- [Procedures](../operations/procedures.md): zoning, ports, links
- [Backup and Restore](../operations/backup-restore.md) and [Firmware Upgrade](../operations/install-upgrade.md)

**Go on when** you've added a zone in a test fabric, and can explain `cfgsave` and `cfgenable`.

### 4. Protect

- [Hardening](../security/hardening.md): the checklist
- [Access Control](../security/access-control.md) and [Authentication](../security/authentication.md)

**Go on when** you know what the default zone of your fabrics does.

### 5. Find faults

- [Common Issues](../troubleshooting/common-issues.md): from what you see to the cause
- [Diagnostics](../troubleshooting/diagnostics.md): which command shows what
- [Escalation](../troubleshooting/escalation.md): what support needs

**You're done when** you can find out why one server lost one path, without changing anything.

## See also

- [SANnav Learning Path](../../sannav/learning-path/index.md)
- [CLI Reference](../operations/cli-reference.md)
