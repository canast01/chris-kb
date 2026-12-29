---
tags:
  - dell
  - learning-path
description: "Learn Dell Unity XT step by step: what to read, and a question to check each step."
---
# Dell Unity XT — Learning Path

<div class="kb-summary">
Learn Unity XT step by step: what to read, and a question to check that you understand each step.

*Applies to: Unity XT*
</div>

Learn this picture first. One pool of drives gives both **block** storage (disks for servers) and **file** storage (shared folders):

```d2
direction: down
p: "Pool of drives" {shape: cylinder}
l: "LUN: a disk for a server"
f: "File system"
n: "NAS server: has the IP address"
h: "Servers: FC or iSCSI"
u: "Users: NFS or SMB"
p -> l -> h
p -> f -> n -> u
```

## Step 1: How it works

**Goal:** explain pools, LUNs and NAS servers.

1. [How It Works](../architecture/how-it-works.md): two storage processors and the pool
2. [Design Standards](../architecture/design-standards.md): pools, names and a checklist
3. [Integrations](../architecture/integrations.md): VMware, backup and sign-in
4. [Ports](../architecture/ports.md): what the firewall must allow

**Check yourself:** what happens to a LUN when its storage processor fails?

## Step 2: Set it up

**Goal:** give a server its first disk, and users their first share.

1. [Deploy](../deploy/index.md): first setup, network and pools
2. [Install and Upgrade](../operations/install-upgrade.md): versions and upgrade commands

**Check yourself:** what stops **every** LUN and share in a pool at the same time?

## Step 3: Run it every day

**Goal:** check health, and change storage safely.

1. [Health Checks](../operations/health-checks.md): every day, and around a change
2. [CLI Reference](../operations/cli-reference.md): `uemcli` commands
3. [Procedures](../operations/procedures.md): LUNs, snapshots, shares and replication
4. [Backup and Restore](../operations/backup-restore.md): what a snapshot restore does
5. [Scripts](../operations/scripts.md): how to write safer checks

**Check yourself:** what do you lose when you restore a snapshot over a live LUN?

## Step 4: Make it safe

**Goal:** limit who can change storage, and who can open a share.

1. [Access Control](../security/access-control.md): roles, shares and hosts
2. [Authentication](../security/authentication.md): accounts, Active Directory and CHAP
3. [Encryption](../security/encryption.md): drives, keys and connections
4. [Hardening](../security/hardening.md): a security checklist

**Check yourself:** where is the copy of your encryption keys?

## Step 5: Fix it

**Goal:** collect facts without making it worse.

1. [Common Issues](../troubleshooting/common-issues.md): safe first checks
2. [Known Issues](../troubleshooting/known-issues.md): problems to look out for
3. [Diagnostics](../troubleshooting/diagnostics.md): commands that only read
4. [Escalation](../troubleshooting/escalation.md): what to send to Dell

**Check yourself:** which output do you save before you call Dell?

This path builds working knowledge. **It doesn't cover every exam topic.** Use Dell's official exam guide and hands-on practice too.

## See also

- [Unity XT — Procedures](../operations/procedures.md)
- [Unity XT — Common Issues](../troubleshooting/common-issues.md)
