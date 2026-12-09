---
tags:
  - dell-powerscale
  - faq
  - operations
description: "Dell PowerScale FAQ: minimum nodes, protection levels, quotas, upgrades, adding nodes, snapshot and SyncIQ restores and configuration backup, from Dell's OneFS 9.13 guides."
---
# Dell PowerScale (Isilon) — Frequently Asked Questions

*Applies to: Dell PowerScale (Isilon) 9.x*

<div class="kb-summary">
Common questions about Dell PowerScale (Isilon) operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>

![Dell PowerScale (Isilon) — Frequently Asked Questions](../../../../../assets/storage-dell-powerscale-operations-faq.svg)

## General

<!-- b1-ps -->
Answers come from Dell's **PowerScale OneFS 9.13 CLI Administration Guide** and **Command Reference**.

### How many nodes does a cluster need?

Three for F200, F210, F600, F710 and F900 nodes, and four for Generation 6 and PowerScale Archive and Hybrid nodes. A
cluster can grow to 252 nodes.

### What does N+2:1 protection mean?

Two drives or one node can fail without data loss. OneFS sets a suggested protection level on each pool, and Dell
recommends at least that level.

## Configuration

### How do I create a directory quota?

`isi quota quotas create <path> directory --hard-threshold <size>`. SmartQuotas needs a license. See
[Procedures](procedures.md#create-a-directory-quota).

## Operations

### How do I upgrade OneFS?

Assess first with `isi upgrade cluster assess start <image>`, then `isi upgrade cluster start <image>`. Rolling is the
default. See [Install and Upgrade](install-upgrade.md).

### How do I add a node?

Find its serial number with `isi devices node list`, then run `isi devices node add <serial-number>`. Make sure an
internal IP address is free first.

## Backup and Recovery

### How do I restore a file from a snapshot?

Copy it from `/ifs/.snapshot/<snapshot-name>/...` with `cp -a`. See
[Procedures](procedures.md#restore-a-file-from-a-snapshot).

### How do I back up the cluster's configuration?

Use `isi cluster config exports create`, and copy the export off the cluster. `isi_gather_info` collects logs for Dell
Support; it isn't a configuration backup.

## See also

- [PowerScale Operations](index.md)
- [CLI Reference](cli-reference.md)

---

## See Also

- [Dell PowerScale (Isilon) Operations](index.md)
- [Dell PowerScale (Isilon) Troubleshooting](../../../../troubleshooting/index.md)
