---
tags:
  - architecture
  - vmware
  - vsphere-replication
description: "How legacy and Enhanced vSphere Replication move changes and create recovery points."
---
# vSphere Replication — How It Works

<div class="kb-summary">
How legacy and Enhanced vSphere Replication move changes and create recovery points.

*Applies to: vSphere Replication 9.0.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
src: "Source ESXi host"
rs: "Target replication server"
th: "Target ESXi host"
st: "Target storage"
src -> rs: "Legacy\n(before 9.0.3)"
src -> th: "Enhanced"
rs -> st
th -> st
```

## Components

| Component | What it does |
|---|---|
| vSphere Replication appliance | Manages replication and connects to vCenter. It also includes a replication server |
| VRMS | The vSphere Replication Management Server, which manages the replications |
| Replication server | Receives **legacy** replication at the target. You can add more servers |
| ESXi hosts | Send changes. With **Enhanced** replication, target hosts receive them |

In 9.1, the separate appliance is replaced by the combined **Protection and Recovery**
appliance. See [release notes](../release-notes.md).

## How Data Moves

| Mode | Data path |
|---|---|
| Legacy | Source ESXi host → target replication server → target storage |
| Enhanced | Source ESXi host → target ESXi host → target storage |

Enhanced spreads VMs across available target hosts and rebalances them every **30 minutes**.
Version 9.0.3 and later **only support Enhanced**. See
[Enhanced replication](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/enhanced-vsphere-replication.html).

## First Copy and Later Changes

The first copy can take time and use a lot of bandwidth. Later syncs send changed blocks.
After a long first copy, the next sync can also be large, so there may be RPO violations
while it catches up. [Seed disks](../operations/procedures.md#use-seed-disks) can reduce
the first copy **only if they meet Broadcom's requirements**.

Don't reset a VM's changed block tracking (CBT) to fix vSphere Replication. Use the actual
error and the guide for your version.

## RPO

The RPO is how old the latest usable replica is allowed to be. It isn't a promise that
replication will run at exact times. The network, change rate, storage, first copy and
quiescing can all delay it. See [RPO scheduling](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/how-the-recovery-point-objective-affects-replication-scheduling.html).

## Recovery Points

You can keep up to 24 recovery points with the right retention and RPO settings. After
recovery, they become snapshots **without memory**. **9.1.x is the final release with this
feature** for vSphere Replication.

## Recovery

Recover starts a **real recovery**. It can copy the latest changes from a powered-off
source, or use the latest data already at the target. To test safely, use a Site Recovery
plan. See [Safe Recovery Test](../operations/procedures.md#safe-recovery-test).

vSphere Replication recovers **one VM at a time**. Use Site Recovery to coordinate several
VMs, their startup order and networks. Replication alone **doesn't prove that the whole app
will work**.

---

## See also

- [vSphere Replication — Design Standards](../design-standards/)
- [vSphere Replication — Deploy](../../deploy/)
- [vSphere Replication — Integrations](../integrations/)
