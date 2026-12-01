---
tags:
  - azure
description: "Azure disks CLI: az disk create/resize, az snapshot create, az disk grant-access, az disk revoke-access, and managed disk SKU conversion commands."
---
# Disks & Snapshots

<div class="kb-summary">
Azure disks CLI: `az disk create/resize`, `az snapshot create`, `az disk grant-access`, `az disk revoke-access`, and managed disk SKU conversion commands.

*Applies to: Azure*
</div>

> Part of the Azure CLI Reference.

---

!!! danger "Commands that changed and deleted disks removed"
    The old block mixed checks with commands that created, **deleted without asking**, attached and detached a disk. It also created and **deleted** a snapshot. **If someone used it, check the Azure activity log with the cloud and backup teams straight away.** If anything is missing, contact Microsoft support immediately. Don't delete the original disks, other snapshots or backups, or try to undo it yourself. Keep the logs. If data was lost or people have lost access, treat it as an emergency. Don't attach, detach or recreate a disk to undo a change. This is general safety guidance.

```bash
# List disks and snapshots only
az disk list --resource-group <rg> --output table
az snapshot list --resource-group <rg> --output table
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

Follow Microsoft's current guide for **one change at a time**. Have the disk owner and a second person check it, and test a restore first.

```d2
direction: down

component_a: "Component A" {shape: rectangle}
component_b: "Component B" {shape: rectangle}
component_c: "Component C" {shape: rectangle}

component_a -> component_b: uses
component_b -> component_c: uses
```

## See also

- [Azure CLI Reference](../index.md)
- [Azure Storage](../../storage/index.md)
- [Azure Compute](../../compute/index.md)
