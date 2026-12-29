---
tags:
  - dell
  - operations
description: "How to plan, run and check a RecoverPoint upgrade, and which part to upgrade first."
---
# RecoverPoint — Install & Upgrade

<div class="kb-summary">
How to plan, run and check a RecoverPoint upgrade, and what to upgrade first.

*Applies to: RecoverPoint 5.x. Some facts come from older guides*
</div>

!!! warning "Check your exact product and version"
    There are two products: **RecoverPoint** (classic, with appliances called RPAs) and **RecoverPoint for VMs** (RP4VMs, with virtual appliances). Their steps differ. This page uses copies of the vendor's guides, **some of them old**. Nothing here was run on a real system.

For a new install, see [Deploy](../deploy/index.md).

```d2
direction: down
mat: "Check versions on the support matrix"
ok: "Every group healthy?" {shape: diamond}
fix: "Fix it first"
one: "Upgrade cluster 1, then check"
two: "Upgrade cluster 2, then check"
spl: "Upgrade the splitters"
tst: "Test a recovery"
mat -> ok
ok -> fix: "No"
fix -> ok
ok -> one: "Yes"
one -> two -> spl -> tst
```

## Before you begin

- **Access:** use your own account, with only the rights you need
- **Guide:** have Dell's guide for your **exact** product and version
- **Approval:** get change approval before you change anything
- **Records:** have an approved list of clusters, groups, copies, journals and owners

- **Support:** open a planned-upgrade case with Dell, if your contract allows it

## Splitters

The splitter must match **both** the array's software and RecoverPoint. This is what most often blocks an upgrade.

| Splitter | Who upgrades it |
|---|---|
| In the array | It's part of the array's software. An **array upgrade can break the match** |
| In VPLEX | It's part of VPLEX's software |
| In ESXi (RecoverPoint for VMs) | RecoverPoint installs it when you register the ESXi cluster |

Before **any** array, VPLEX or ESXi upgrade, check that the new version works with your RecoverPoint version.

## Before the upgrade

1. Read the release notes for **every** version between yours and the new one
2. Check the array, splitter, SRM, SRA and vCenter on Dell's support matrix
3. Check that every group is replicating, and that no test is running
4. Make a bookmark for each important group, and check that it exists
5. Record the settings and collect the system information: **Admin > System Analysis Tools > Collect System Information**
6. Check that another backup of the data exists. **Replication isn't a backup**
7. Agree **when you'll stop**, and who decides

```bash
ssh <cluster-mgmt-ip> -l admin   # or your own CLI user; the prompt is "RPA cluster>"
get_versions
get_system_status
get_rpa_states
get_splitter_states
get_groups
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

**Don't start if anything is unhealthy or missing.** An upgrade won't fix it.

## Upgrade

1. For the classic product, use the **latest Deployment Manager** and Dell's upgrade guide. Follow its wizard
2. Upgrade **one cluster**. Some upgrades don't stop replication, but **check this for your exact versions**
3. Check every group, RPA and splitter before you carry on
4. Upgrade the other cluster, and check again
5. Upgrade the splitters **after** the clusters, unless the guide says otherwise

For RecoverPoint for VMs, upgrade the virtual RPA clusters first, then the ESXi parts.

!!! danger "If it stops halfway"
    **Don't restart RPAs, run it again or remove the splitter.** Save the messages, check that production is still working, and call Dell Support. Don't disable a group to "clean up": that **deletes its journal**.

## Check the ESXi splitter

Only for RecoverPoint for VMs:

```bash
esxcli software vib list | grep -i RP-Splitter
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

If a signature check fails, **don't skip it**. Check where the file came from and ask Dell.

## Verify

- Every RPA in every cluster shows the new version
- Every group is replicating, and the delay is back to normal
- Your bookmarks are still there. **If they've gone, the group may have done a full copy again**
- SRM can see the groups, and alerts still arrive
- A test recovery worked

## See also

- [Deploy](../deploy/index.md)
- [Health Checks](health-checks.md)
- [Procedures](procedures.md)
