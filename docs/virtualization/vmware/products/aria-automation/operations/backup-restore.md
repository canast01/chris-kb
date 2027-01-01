---
description: "Aria Automation backup and restore: Aria Suite backup guides, snapshots, source control and Orchestrator notes, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - operations
  - vmware

---
# Aria Automation — Backup and Restore

<div class="kb-summary">
Backing up VMware Aria Automation: Broadcom points to its Aria Suite backup and restore guides (vSphere Data Protection, Veritas NetBackup, EMC Avamar). Take snapshots before changes, and keep templates and pipelines in source control.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page used backup and restore commands that don't exist; they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "VM-level backup\n(Aria Suite guides)"
n_b: "Snapshots before\nchanges"
n_c: "Templates and\npipelines in Git"
n_a -> n_b
n_b -> n_c
```

## What Broadcom's Guide Says

- For backup and restore, use Broadcom's separate guides: **Aria Suite Backup and Restore** with vSphere Data
  Protection, Veritas NetBackup or EMC Avamar.
- Keep cloud templates and pipelines in source control, so they can be restored from there.
- For stand-alone Automation Orchestrator clusters, the guide asks for quiesced snapshots without memory, secondary
  nodes first, all within 40 seconds of each other; restore by powering on the primary first.

## Verify

- Backups cover every appliance, Workspace ONE Access and Lifecycle, and a restore has been tested

---

## See also

- [Aria Automation — Operational Procedures](../procedures/)
- [Aria Automation — Common Issues](../../troubleshooting/common-issues/)
- [Aria Automation — Health Checks](../health-checks/)
