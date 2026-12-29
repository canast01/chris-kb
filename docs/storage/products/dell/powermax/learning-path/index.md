---
tags:
  - dell
  - learning-path
description: "Learn Dell PowerMax step by step: what to read, and a question to check each step."
---
# Dell PowerMax — Learning Path

<div class="kb-summary">
Learn PowerMax step by step: what to read, and a question to check that you understand each step.

*Applies to: PowerMax 2500 and 8500*
</div>

Learn this picture first. A server sees a disk only if **all three groups** are joined in a **masking view**:

```d2
direction: down
i: "Initiator group: the server's ports"
p: "Port group: the array's ports"
s: "Storage group: the disks"
m: "Masking view" {shape: hexagon}
h: "The server sees the disks"
i -> m
p -> m
s -> m
m -> h
```

## Step 1: How it works

**Goal:** follow a write from the server to the drives.

1. [How It Works](../architecture/how-it-works.md): directors, cache and drives
2. [Design Standards](../architecture/design-standards.md): names, sizes and a checklist
3. [Integrations](../architecture/integrations.md): VMware, backup and sign-in
4. [Ports](../architecture/ports.md): what to confirm in Dell's guide

**Check yourself:** what are the three groups in a masking view?

## Step 2: Set it up

**Goal:** give a server its first disk.

1. [Deploy](../deploy/index.md): find the array, make the groups and the view
2. [Install and Upgrade](../operations/install-upgrade.md): versions and planning

**Check yourself:** how do you prove that no other server uses this disk?

## Step 3: Run it every day

**Goal:** check health, and change one thing at a time.

1. [Health Checks](../operations/health-checks.md): find failed and missing checks
2. [CLI Reference](../operations/cli-reference.md): SYMCLI commands
3. [Procedures](../operations/procedures.md): safety steps, then changes
4. [Backup and Restore](../operations/backup-restore.md): SnapVX snapshots
5. [Scripts](../operations/scripts.md): how to avoid false passes

**Check yourself:** a check shows an empty result. Is that healthy?

## Step 4: Learn SRDF separately

**Goal:** know the rules before you touch a copy at another site.

1. [SRDF/S](../../srdf-s/learning-path/index.md): the write waits for the other site
2. [SRDF/A](../../srdf-a/learning-path/index.md): the other site is a little behind
3. [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change): read this **before any SRDF command**

**Check yourself:** what happens to the newest data if you copy in the wrong direction?

## Step 5: Make it safe

**Goal:** limit who can change the array.

1. [Access Control](../security/access-control.md): roles and rules
2. [Authentication](../security/authentication.md): how the array knows who you are
3. [Encryption](../security/encryption.md): encrypted drives and their keys
4. [Hardening](../security/hardening.md): a security checklist

**Check yourself:** which of your accounts can delete a disk?

## Step 6: Fix it

**Goal:** collect facts without making it worse.

1. [Common Issues](../troubleshooting/common-issues.md): safe first checks
2. [Known Issues](../troubleshooting/known-issues.md): problems to look out for
3. [Diagnostics](../troubleshooting/diagnostics.md): commands that only read
4. [Escalation](../troubleshooting/escalation.md): what to send to Dell

**Check yourself:** which output do you save before you call Dell?

This path builds working knowledge. **It doesn't cover every exam topic.** Use Dell's official exam guide and hands-on practice too.

## See also

- [PowerMax — Procedures](../operations/procedures.md)
- [PowerMax — Common Issues](../troubleshooting/common-issues.md)
