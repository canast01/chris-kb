---
tags:
  - dell
  - learning-path
description: "Learn Dell RecoverPoint step by step: what to read, and a question to check each step."
---
# Dell RecoverPoint — Learning Path

<div class="kb-summary">
Learn RecoverPoint step by step: what to read, and a question to check that you understand each step.

*Applies to: RecoverPoint 5.x*
</div>

Learn this picture first. The **journal** keeps many earlier moments, so you can go back to one **before** the damage:

```d2
direction: down
h: "Server writes"
s: "Splitter: sends the write to both"
p: "Production disk" {shape: cylinder}
r: "RecoverPoint appliances (RPA)"
j: "Journal: many earlier moments" {shape: cylinder}
c: "Copy" {shape: cylinder}
h -> s
s -> p
s -> r
r -> j -> c
```

## Step 1: How it works

**Goal:** explain the splitter, the journal and the copy.

1. [How It Works](../architecture/how-it-works.md): the path of a write
2. [Design Standards](../architecture/design-standards.md): groups and journal size
3. [Integrations](../architecture/integrations.md): arrays and VMware
4. [Ports](../architecture/ports.md): what the firewall must allow

**Check yourself:** what happens to the oldest moments when the journal is full?

## Step 2: Set it up

**Goal:** protect one small test app.

1. [Deploy](../deploy/index.md): appliances, arrays and groups
2. [Install and Upgrade](../operations/install-upgrade.md): plan and check an upgrade

**Check yourself:** why must **all** the disks of one app be in the same consistency group?

## Step 3: Run it every day

**Goal:** know that you could recover today.

1. [Health Checks](../operations/health-checks.md): groups, delay and journal
2. [CLI Reference](../operations/cli-reference.md): commands that read and commands that change
3. [Procedures](../operations/procedures.md): bookmarks, test access and failover
4. [Backup and Restore](../operations/backup-restore.md): go back to an earlier moment
5. [Scripts](../operations/scripts.md): why the old scripts were removed

**Check yourself:** how do you test a copy without stopping production?

## Step 4: Make it safe

**Goal:** limit who can start a failover.

1. [Access Control](../security/access-control.md): roles
2. [Authentication](../security/authentication.md): accounts and sign-in
3. [Encryption](../security/encryption.md): the journal, the network and certificates
4. [Hardening](../security/hardening.md): a security checklist

**Check yourself:** who can delete a group, and who would notice?

## Step 5: Fix it

**Goal:** protect the copy while you look for the cause.

1. [Common Issues](../troubleshooting/common-issues.md): first checks
2. [Known Issues](../troubleshooting/known-issues.md): problems to look out for
3. [Diagnostics](../troubleshooting/diagnostics.md): appliances, groups and splitters
4. [Escalation](../troubleshooting/escalation.md): what to send to Dell

**Check yourself:** the copy falls further behind. What do you compare first?

This path builds working knowledge. **It doesn't cover every exam topic.** Use Dell's official exam guide and hands-on practice too.

## See also

- [RecoverPoint — Procedures](../operations/procedures.md)
- [RecoverPoint — Common Issues](../troubleshooting/common-issues.md)
