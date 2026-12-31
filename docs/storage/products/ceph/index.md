---
tags:
  - ceph
description: "Ceph storage: how the parts work together, and pages for installing, running, securing and repairing a cluster."
---
# Ceph Distributed Storage

<div class="kb-summary">
One cluster of normal servers that gives you block, file and object storage.

*Applies to: Ceph Squid (19.2), Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="deploy/">
  <strong>Deploy</strong>
  <span>Install a cluster with cephadm and test it.</span>
</a>

<a class="kb-card" href="operations/">
  <strong>Operations</strong>
  <span>Daily check, disks, upgrades and scripts.</span>
</a>

<a class="kb-card" href="troubleshooting/">
  <strong>Troubleshooting</strong>
  <span>Disk down, cluster full, cluster slow.</span>
</a>

<a class="kb-card" href="security/">
  <strong>Security</strong>
  <span>Keys, rights, encryption and a safer setup.</span>
</a>

<a class="kb-card" href="architecture/">
  <strong>Architecture</strong>
  <span>How data is placed, and how to size a cluster.</span>
</a>

<a class="kb-card" href="learning-path/">
  <strong>Learning Path</strong>
  <span>What to read first.</span>
</a>

</div>

!!! danger "Check your version first"
    Older versions have serious security holes. See [Release Notes](release-notes.md) for the versions that fix them.

## How the parts work together

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Your apps"
b: "RBD: disks"
f: "CephFS: files"
r: "RGW: S3 objects"
s: "RADOS: spreads and\ncopies the data"
o: "OSDs: one\nfor each disk"
a -> b -> s
a -> f -> s
a -> r -> s
s -> o
```

| Part | Does |
|---|---|
| **OSD** | Looks after one disk, and copies data to others |
| **MON** | Knows the state of the cluster. Most of them must be up |
| **MGR** | Dashboard, numbers and management |
| **MDS** | Needed only for CephFS |
| **PG** (placement group) | A group of objects that Ceph copies together |
| **CRUSH** | The rule that decides on which disks the copies go |

A normal pool keeps **three copies** on different servers.

## See also

- [Known issues](troubleshooting/known-issues.md)
