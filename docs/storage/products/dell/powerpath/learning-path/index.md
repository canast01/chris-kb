---
tags:
  - dell
  - learning-path
description: "Learn Dell PowerPath step by step: what to read, and a question to check each step."
---
# Dell PowerPath — Learning Path

<div class="kb-summary">
Learn PowerPath step by step: what to read, and a question to check that you understand each step.

*Applies to: PowerPath*
</div>

!!! danger "Don't run `powermt restore` based on this page"
    Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt restore` **tests paths and can change them**. If a working path fails its test, the command **marks it dead**. Other paths on the same HBA and port may be marked dead too. It also tries to bring back dead storage devices. Some may be dead because of write errors that could damage data, and more writes could make that worse. On Unity, VNX and CLARiiON, it also moves LUNs to their default storage processor. It **doesn't reload saved settings**: the guide lists `powermt load` for that.

    **Don't run `restore`, `load`, `config` or `save` from this page, or run `restore` automatically at startup.** Find the cause first, and check every path and device without changing anything. Then contact the storage team and Dell support, and use Dell's guide for your version. Other versions weren't checked.

Learn this picture first. The server sees **one disk**, and PowerPath chooses between several paths to it:

```d2
direction: down
a: "App: sees one disk"
p: "PowerPath on the server"
x: "Card 1, fabric A"
y: "Card 2, fabric B"
s: "Storage array" {shape: cylinder}
a -> p
p -> x -> s
p -> y -> s
```

## Step 1: How it works

**Goal:** explain what happens when one path fails.

1. [How It Works](../architecture/how-it-works.md): path states and policies
2. [Design Standards](../architecture/design-standards.md): how many paths, and names
3. [Integrations](../architecture/integrations.md): PowerPath with Windows, Linux and VMware tools
4. [Ports](../architecture/ports.md): the management appliance

**Check yourself:** why must the two cards use **different** fabrics?

## Step 2: Set it up

**Goal:** install it without losing access to a disk.

1. [Install and Upgrade](../operations/install-upgrade.md): versions, and planning a change

**Check yourself:** what do you write down before an upgrade, to compare afterwards?

## Step 3: Run it every day

**Goal:** see a lost path before the last one fails.

1. [Health Checks](../operations/health-checks.md): count the paths
2. [CLI Reference](../operations/cli-reference.md): `powermt` commands
3. [Procedures](../operations/procedures.md): before, during and after a change
4. [Backup and Restore](../operations/backup-restore.md): save the settings
5. [Scripts](../operations/scripts.md): why the old scripts were removed

**Check yourself:** why can everything look fine with only one path left?

## Step 4: Make it safe

**Goal:** limit who can change paths.

1. [Access Control](../security/access-control.md): who can run `powermt`
2. [Authentication](../security/authentication.md): sign-in on each system
3. [Encryption](../security/encryption.md): what PowerPath doesn't encrypt
4. [Hardening](../security/hardening.md): a security checklist

**Check yourself:** does PowerPath encrypt your data?

## Step 5: Fix it

**Goal:** find the cause before you change anything.

1. [Common Issues](../troubleshooting/common-issues.md): dead and missing paths
2. [Known Issues](../troubleshooting/known-issues.md): problems to look out for
3. [Diagnostics](../troubleshooting/diagnostics.md): check the server, fabric and array
4. [Escalation](../troubleshooting/escalation.md): what to send to Dell

**Check yourself:** why isn't `powermt restore` a harmless first step?

## See also

- [PowerPath — Procedures](../operations/procedures.md)
- [PowerPath — Common Issues](../troubleshooting/common-issues.md)
