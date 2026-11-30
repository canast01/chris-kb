---
tags:
  - operations
  - vmware
  - vsphere-replication
description: "How replication differs from backup, and how to recover safely."
---
# vSphere Replication — Backup and Restore

<div class="kb-summary">
How replication differs from backup, and how to recover safely.

*Applies to: vSphere Replication 9.0.x*
</div>

```d2
direction: down

keep_separate_backups: "Keep separate backups" {shape: rectangle}
protect_both_sites: "Protect both sites" {shape: rectangle}
know_which_copy_is_newest: "Know which copy is newest" {shape: rectangle}
plan_the_recovery: "Plan the recovery" {shape: rectangle}
test_it_safely: "Test it safely" {shape: rectangle}

keep_separate_backups -> protect_both_sites
protect_both_sites -> know_which_copy_is_newest
know_which_copy_is_newest -> plan_the_recovery
plan_the_recovery -> test_it_safely
```

## Before you begin

- **Version:** these steps were checked against the **9.0** guide. In 9.1, the separate
  vSphere Replication appliance is **deprecated**, so check
  [Release Notes](../release-notes.md) before you install or upgrade
- **Site Recovery:** safe recovery tests use a **recovery plan**, not vSphere
  Replication's **Recover** button
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check **both sites** before you change anything
- **Testing:** these steps follow Broadcom's docs, but **weren't run on real systems**

!!! danger "Replication isn't a backup"
    Deleted files, damaged data, ransomware and other unwanted changes can be **replicated
    too**. Keep separate, protected backups and test restoring them. Saved recovery points
    can help, but they don't replace backups.

## What to Back Up

| Item | What to do |
|---|---|
| App data and VMs | Use an app-aware backup. Keep a protected copy somewhere else |
| vCenter at both sites | Use its supported file-based backup |
| Replication settings and mappings | Record them securely. Use the supported export tool for your version |
| Appliance | Follow the recovery steps for your version. A snapshot or OVF **isn't proof** that you can restore it |
| Keys, certificates and recovery instructions | Keep them where the recovery site can use them, and limit access |

## Before an Upgrade

Check the supported backup and rollback steps for **both the appliance and vCenter**. An
appliance snapshot alone may not match vCenter. Delete any approved upgrade snapshot only
after you've checked replication and the upgrade.

## Recover a VM

!!! danger "Recover is a real recovery"
    Use the [recovery steps](procedures.md#recover-a-vm) only with approval. If the source
    can't be reached, **Use latest available data** can lose recent changes. For a drill,
    use the [safe test](procedures.md#safe-recovery-test).

## Saved Recovery Points

You can keep up to **24**, depending on the retention settings and RPO. vSphere Replication
won't warn you if the RPO is too long to create enough of them. They become snapshots after
recovery, **without memory**. Normal VM snapshots aren't replicated. **9.1.x is the final
release with this feature** for vSphere Replication, so plan an alternative. See
[retention](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/how-retention-policy-works.html).

## If an Appliance Is Lost

Don't assume replications will resume after you deploy a new one. Record the appliance,
vCenter and replication status, then contact Broadcom Support. Don't remove extensions, tags or
replicas by hand. If you delete the old appliance before stopping its replications, **tags
left on datastores can block some operations**.

## Verify

- A separate app backup has been restored and tested
- Both vCenters have recent, tested backups
- You know the latest usable recovery point for each important VM
- Recovery teams know **Recover is never the drill option** in these steps

---

## See also

- [vSphere Replication — Procedures](../procedures/)
- [vSphere Replication — Common Issues](../../troubleshooting/common-issues/)
- [vSphere Replication — Health Checks](../health-checks/)
