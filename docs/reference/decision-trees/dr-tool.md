---
tags:
  - srm
  - vsphere-replication
  - backup-dr
  - architecture
description: "Choose the right DR tool for your environment: SRM, vSphere Replication, or backup-based DR — based on RPO, RTO, application requirements, and licensing."
---
# DR Tool Selection Decision Tree

*Applies to: All products*

<div class="kb-summary">
Choose the right DR tool for your environment: SRM, vSphere Replication, or backup-based DR — based on RPO, RTO, application requirements, and licensing.
</div>

```d2
direction: down

q: "How much data\ncan you lose?" {shape: diamond}
a: "Do you have array\nreplication?" {shape: diamond}
s: "Array replication\nadd SRM to automate failover" {shape: rectangle}
b: "Look at synchronous replication\nbefore you go on" {shape: rectangle}
r: "vSphere Replication\nadd SRM to automate failover" {shape: rectangle}
k: "Backup-based recovery" {shape: rectangle}

q -> a: "almost none"
q -> r: "minutes to 24 hours"
q -> k: "more than 24 hours"
a -> s: "Yes"
a -> b: "No"
```

## Tool comparison

| Criterion | SRM | vSphere Replication | Backup-based DR |
|---|---|---|---|
| RPO | Near-zero (array) or 5 min+ | 5 min – 24 h (1 min with enhanced replication) | Hours – days |
| RTO | 15–30 min (automated) | 30–60 min (manual) | 1–4 h (restore) |
| Orchestration | Full (ordered, scripted) | None (manual per VM) | Limited |
| Cost | Per-VM license | Included in vSphere | Backup tool license |
| Storage dependency | Array SRA (array rep) or none (vSphere Rep) | None | None |
| App consistency | Via quiescing / scripts | Via quiescing | VSS / agents |

## Key constraints

- **SRM array-based replication** requires a Storage Replication Adapter (SRA) from the storage vendor — Pure Storage, NetApp, Dell all provide one.
- **vSphere Replication minimum RPO** is normally 5 minutes. With enhanced replication and the right license it can be 1 minute. See [Configure a Replication](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/configure-a-replication.html).
- **SRM without array replication** uses vSphere Replication as its replication engine, so the same limits apply.
- **Backup-based DR** has no guaranteed RTO — restore time depends on data volume and network/storage throughput.
- For **Tier-1 databases**, combine SRM for failover orchestration with app-consistent snapshots from the backup tool.

## See also

- [SRM Cheat Sheet](../../cheat-sheets/srm/)
- [vSphere Replication Cheat Sheet](../../cheat-sheets/vsphere-replication/)
- [SRM Architecture](../../../virtualization/vmware/products/srm/architecture/)
- [Back to Decision Trees](index.md)
