---
tags:
  - storage
description: "Storage pages: Dell, NetApp, Everpure (Pure Storage) and Ceph, plus design, runbooks and help when something is broken."
---
# Storage

<div class="kb-summary">
Pages for four storage families, plus design, runbooks and troubleshooting.

*Applies to: Dell, NetApp, Everpure (formerly Pure Storage) and Ceph*
</div>

## What do you need?

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="troubleshooting/">
  <strong>Something is broken</strong>
  <span>Where to start, and safe checks for hosts and arrays.</span>
</a>

<a class="kb-card" href="runbooks/">
  <strong>Do a task</strong>
  <span>Bigger volumes, failover, backup and moving data, step by step.</span>
</a>

<a class="kb-card" href="storage-design/">
  <strong>Plan something new</strong>
  <span>Choose the type of storage, the protection and the size.</span>
</a>

</div>

## Products

<div class="kb-grid kb-grid-2">

<a class="kb-card" href="products/dell/">
  <strong>Dell</strong>
  <span>PowerMax, PowerStore, PowerScale, Unity XT, Data Domain, ECS and the tools around them.</span>
</a>

<a class="kb-card" href="products/netapp/">
  <strong>NetApp</strong>
  <span>ONTAP, SnapMirror, SnapCenter and Keystone.</span>
</a>

<a class="kb-card" href="products/pure/">
  <strong>Everpure (Pure Storage)</strong>
  <span>FlashArray, FlashBlade, Evergreen and Pure1.</span>
</a>

<a class="kb-card" href="products/ceph/">
  <strong>Ceph</strong>
  <span>Open-source storage on normal servers.</span>
</a>

</div>

## Which type of storage?

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "What does the\napp need?"
b: "A disk: BLOCK"
f: "A shared folder:\nFILE"
o: "Objects over HTTP:\nOBJECT (S3)"
q -> b
q -> f
q -> o
```

| Type | How it connects | Used for | Systems with pages here |
|---|---|---|---|
| Block | Fibre Channel, iSCSI, NVMe | Databases, VMs | PowerMax, PowerStore, ONTAP, FlashArray, Ceph RBD |
| File | NFS, SMB | Shared folders | PowerScale, ONTAP, FlashBlade, CephFS |
| Object | S3 | Backups, archives, cloud apps | ECS, FlashBlade, Ceph RGW |

## See also

- [SAN: the network between servers and storage](../san/index.md)
- [Backup](../backup/index.md)
- [Storage certifications](../certifications/storage/index.md)
