---
tags:
  - learning-path
  - netapp
description: "Learn NetApp ONTAP step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# NetApp ONTAP — Learning Path

<div class="kb-summary">
Learn ONTAP step by step: what to read, what to try, and how to check that you understand it.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

Learn this picture first. Everything else fits into it:

```d2
direction: down
d: "Disks"
a: "Local tier (aggregate): disks with RAID protection"
v: "Volume: where the data lives"
s: "SVM: a virtual storage server that owns volumes"
l: "LIF: the SVM's network address"
c: "Servers and users"
d -> a -> v -> s -> l -> c
```

You need a **test system**. NetApp customers and partners can download an [ONTAP simulator](https://kb.netapp.com/on-prem/ontap/Ontap_OS/OS-KBs/Where_can_the_NetApp_ONTAP_9_Simulator_be_downloaded) that runs as a virtual machine. Never practice on live storage.

## Step 1: How it works

**Read:** [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md), [Integrations](../architecture/integrations.md) and [Ports](../architecture/ports.md)

**Try:** `cluster show`, `storage aggregate show`, `vserver show`, `volume show` and `network interface show`

**You're ready when** you can draw the picture above, and say what happens to each part when a node fails.

## Step 2: Build it

**Read:** [Deploy](../deploy/index.md), then [Getting Started](../../deploy/index.md)

**Try:** make an SVM, a volume and an NFS share, and mount it on a Linux machine

**You're ready when** you can explain why a new SVM lets nobody in, and why iSCSI needs multipathing.

## Step 3: Run it every day

**Read:** [Health Checks](../operations/health-checks.md), [Procedures](../operations/procedures.md), [Backup & Restore](../operations/backup-restore.md), [Install & Upgrade](../operations/install-upgrade.md), [CLI Reference](../operations/cli-reference.md) and [Scripts](../operations/scripts.md)

**Try:** make a volume bigger, take a snapshot, delete a test file and get it back

**You're ready when** you can restore one file without help, and explain why a snapshot isn't a backup.

## Step 4: Make it safe

**Read:** [Access Control](../security/access-control.md), [Authentication](../security/authentication.md), [Encryption](../security/encryption.md) and [Hardening](../security/hardening.md)

**Try:** make a read-only account and check what it can't do

**You're ready when** you know who can delete a volume on your cluster.

## Step 5: Fix it

**Read:** [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md), [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation.md)

**Try:** remove a rule from an export policy on the test system. Find the fault with `check-access`

**You're ready when** you know what you must **not** do when a volume is full, or when two disks fail.

## What next

- [SnapMirror — Learning Path](../../snapmirror/learning-path/index.md) — copy data to another cluster
- [SnapCenter — Learning Path](../../snapcenter/learning-path/index.md) — backups for databases and virtual machines
