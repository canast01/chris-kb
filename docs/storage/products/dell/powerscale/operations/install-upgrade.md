---
tags:
  - dell
  - operations
description: "Dell PowerScale OneFS upgrades: pre-upgrade assessment, isi upgrade cluster start, monitoring, patches, commit and rollback, from Dell's OneFS 9.13 command reference."
---
# PowerScale — Install & Upgrade

<div class="kb-summary">
Upgrading PowerScale OneFS with the isi upgrade commands in Dell's OneFS 9.13 CLI Command Reference: checks before you start, the pre-upgrade assessment, starting and watching the upgrade, patches, and commit or rollback. Supported paths come from Dell's upgrade documentation.

*Applies to: PowerScale (Isilon) 9.x*
</div>

![PowerScale — Install & Upgrade](../../../../../assets/storage-dell-powerscale-operations-install-upgrade.svg)

## Before you begin

<!-- b1-ps -->
Commands come from Dell's **PowerScale OneFS 9.13 CLI Command Reference**. Nothing was run on a real cluster. Earlier
versions of this page gave a version table, support dates and upgrade commands that we couldn't check, so they've been
removed. Check the supported upgrade path and your nodes' support for the target version in Dell's upgrade
documentation and release notes before you plan.

## Before the Upgrade

1. Check cluster health with the [health-check routine](health-checks.md). Fix problems first.
2. Make sure there's a recent, tested backup or replica.
3. Plan SyncIQ around the upgrade, following Dell's upgrade guide for your version.
4. Copy the install image to a path under `/ifs`, and check it against Dell's published checksum.

## Assess the Upgrade

The assessment runs the pre-upgrade checks without starting an upgrade:

```text
isi upgrade cluster assess start <install-image-path>
isi upgrade cluster assess view <install-image-path>
```

Resolve every problem it finds before you continue.

## Start and Watch the Upgrade

```text
isi upgrade cluster start <install-image-path>
isi upgrade cluster view
isi upgrade cluster nodes list
```

`isi upgrade cluster start` takes `--parallel` or `--simultaneous`; without them the upgrade is rolling. A simultaneous
upgrade reboots all nodes at once, so clients lose access. Choose with Dell's guidance for your version.

## Commit or Roll Back

After the upgrade, test the cluster and clients. Then either commit it with `isi upgrade cluster commit`, or roll it back
with `isi upgrade cluster rollback`. Check in Dell's guide what can still be rolled back before you commit.

## Patches

```text
isi upgrade patches list
isi upgrade patches install <patch>
isi upgrade patches view <patch>
```

## Verify

- `isi upgrade cluster view` shows the upgrade finished and committed
- `isi version` shows the target version on every node
- The health-check routine passes, and clients can reach their data

---

## See also

- [Powerscale — Procedures](../procedures/)
- [Powerscale — Health Checks](../health-checks/)
- [Powerscale — Deploy](../../deploy/)
