---
description: "Aria Suite Lifecycle backup and restore: snapshots, environment export and Broadcom's Aria Suite backup guides, from Broadcom's 8.18 documentation."
tags:
  - aria-lcm
  - operations
  - vmware

---
# Aria Suite Lifecycle — Backup and Restore

<div class="kb-summary">
Protecting VMware Aria Suite Lifecycle and the products it manages: snapshots before upgrades and patches, exported environment configuration, and Broadcom's separate Aria Suite backup and restore guides.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page described backup commands and APIs we couldn't find in Broadcom's guide;
they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Snapshot before\nchanges"
n_b: "Export environment\nconfiguration"
n_c: "VM-level backup\n(your tool)"
n_a -> n_b
n_b -> n_c
```

## What Broadcom's Guide Says

- Take a snapshot of the appliance before upgrades and patches; for Patch 10, keep it at least a day.
- Export each environment's configuration file from Lifecycle Operations.
- For full backup and restore of the Aria Suite, Broadcom points to separate guides: Veritas NetBackup, EMC Avamar and
  vSphere Data Protection.

## Verify

- You have a recent backup of the appliance and an exported configuration for each environment

---

## See also

- [Aria Suite Lifecycle — Procedures](../procedures/)
- [Aria Suite Lifecycle — Common Issues](../../troubleshooting/common-issues/)
- [Aria Suite Lifecycle — Health Checks](../health-checks/)
