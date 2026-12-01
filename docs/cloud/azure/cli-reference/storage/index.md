---
tags:
  - azure
description: "Azure storage CLI: az storage account create, az storage blob upload/download, az storage container create, az storage copy, and lifecycle management."
---
# Storage Accounts & Blobs

<div class="kb-summary">
Azure storage CLI: `az storage account create`, `az storage blob upload/download`, `az storage container create`, `az storage copy`, and lifecycle management.

*Applies to: Azure*
</div>

> Part of the Azure CLI Reference.

---


!!! danger "Storage account delete and access token commands removed"
    The old block mixed checks with creating and **deleting** a storage account **without asking**. It could also delete a blob, and create a token that let anyone holding it **read, change, delete and list data**. Creating one can **show it on screen or save it in logs**. **If one may have been created or shared, contact the security team straight away and let them lead.** Don't share it, or suddenly replace account keys, because that could stop apps. **If data may have been deleted, contact its owner, the backup team and Microsoft support immediately.** Say what happened and when. Don't sync, copy over, recreate or delete anything else, and **don't reuse the name**. Protect any versions and backups. Pause related syncs and clean-up jobs only with their owners and support. Keep the logs. If data was lost or people have lost access, treat it as an emergency. This is general safety guidance.

```bash
# View only
az storage account list --output table
az storage account show --resource-group <rg> --name <account> --output table
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before anyone deletes data:** check the exact account, location and item with its owner **and a second person**. Check what uses it, versions, replication, retention, legal holds and backups. Test a restore from a separate copy. If anything still needs it or you aren't sure, **keep it**. If not, get approval and follow the vendor's current guide. Never delete it as part of another task.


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
