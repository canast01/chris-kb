---
tags:
  - azure
  - storage
description: "Azure storage: which kind for what, where it can fail, how to protect it from deletion, and links to disks, blobs, file shares, encryption and network."
---
# Azure Storage

<div class="kb-summary">
Where data lives in Azure: disks for servers, blobs for files and backups, and file shares. Each kind has its own limits, price and protection.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

vm: "VM"
app: "Application"
pc: "Several servers\nand PCs"
d: "Managed disk"
sa: "Storage account" {
  b: "Blobs"
  f: "File shares"
}

vm -> d: "one server"
app -> sa.b: "HTTPS"
pc -> sa.f: "SMB or NFS"
```

## Which kind?

| You need | Use |
|---|---|
| A drive for one server | [Managed disk](managed-disks/index.md) |
| Backups, pictures, logs, data for analysis | [Blob storage](blob-storage/index.md) |
| A shared folder for several servers | [Azure Files](azure-files/index.md) |
| A shared folder with very high speed, or NetApp functions | [Azure NetApp Files](https://learn.microsoft.com/azure/storage/files/storage-files-netapp-comparison) |

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="storage-accounts/">
  <strong>Storage Accounts</strong>
  <span>Safe settings, copies, keys and sign-in</span>
</a>

<a class="kb-card" href="blob-storage/">
  <strong>Blob Storage</strong>
  <span>Tiers, copying, protection from deletion</span>
</a>

<a class="kb-card" href="azure-files/">
  <strong>Azure Files</strong>
  <span>File shares for Windows and Linux</span>
</a>

<a class="kb-card" href="managed-disks/">
  <strong>Managed Disks</strong>
  <span>Types, speed, making a disk bigger</span>
</a>

<a class="kb-card" href="disk-snapshots/">
  <strong>Disk Snapshots</strong>
  <span>A quick copy before a change</span>
</a>

<a class="kb-card" href="lifecycle-management/">
  <strong>Lifecycle Management</strong>
  <span>Move old data to cheaper tiers</span>
</a>

<a class="kb-card" href="encryption/">
  <strong>Encryption</strong>
  <span>Microsoft's keys or your own</span>
</a>

<a class="kb-card" href="private-endpoints/">
  <strong>Private Endpoints</strong>
  <span>Access only from your network</span>
</a>

<a class="kb-card" href="capacity/">
  <strong>Capacity</strong>
  <span>How full, how fast it grows, limits</span>
</a>

</div>

## Copies aren't a backup

Azure keeps at least three copies of everything. That helps if hardware fails. It doesn't help if somebody deletes a file or an attacker encrypts it: the change goes to all copies. For that you need soft delete, versions and a real [backup](../backup-dr/index.md).

## Sources

- [Introduction to Azure Storage](https://learn.microsoft.com/azure/storage/common/storage-introduction)
- [Storage redundancy](https://learn.microsoft.com/azure/storage/common/storage-redundancy)

## See also

- [Storage commands](../cli-reference/storage/index.md)
- [Azure Backup and DR](../backup-dr/index.md)
