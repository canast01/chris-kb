---
tags:
  - architecture
  - ceph
description: "Connect Ceph to Kubernetes (Rook), OpenShift Data Foundation, OpenStack, Linux servers, NFS, S3 and Prometheus: what to use, and the usual mistakes."
---
# Ceph — Integrations

<div class="kb-summary">
What can use Ceph, which way is right, and where to be careful.

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2) · Red Hat Ceph Storage*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
c: "Ceph"
r: "RBD: disks"
f: "CephFS: shared files"
s: "RGW: S3"
k: "Kubernetes, OpenStack"
l: "Linux, NFS"
p: "Programs, backup"
c -> r -> k
c -> f -> l
c -> s -> p
```
| You want | Use |
|---|---|
| A disk for one VM or container | RBD |
| Files that many use at once | CephFS |
| Files for systems without a Ceph client | CephFS over NFS |
| Object storage (S3) | RGW |

**One rule for all:** each system gets its **own** Ceph user, with rights only on its own pool or folder. Never give out `client.admin`. See [Access Control](../../security/access-control/index.md).

## Kubernetes With Rook

Rook runs Ceph inside Kubernetes. Use **Rook's own example files for your version**, and only change what you need:

| File | What to decide |
|---|---|
| [cluster.yaml](https://rook.io/docs/rook/latest-release/CRDs/Cluster/ceph-cluster-crd/) | which servers, and **which disks** |
| [storageclass.yaml for RBD](https://rook.io/docs/rook/latest-release/Storage-Configuration/Block-Storage-RBD/block-storage/) | 3 copies, on 3 servers |
| [filesystem.yaml](https://rook.io/docs/rook/latest-release/Storage-Configuration/Shared-Filesystem-CephFS/filesystem-storage/) | only if pods share files |

!!! danger "Name the disks one by one"
    `useAllDevices: true`, or a filter such as `^sd[b-z]`, takes **every empty disk** that fits. And `sdb` can be another disk after a restart. Use names from `/dev/disk/by-id/`.

!!! warning "The old examples on this page were incomplete"
    The storage classes had no `node-stage-secret`. With them, Kubernetes creates the disk, but the **pod can't mount it** and waits. Did you copy one? You can't change a storage class: make a new one from Rook's file.

`reclaimPolicy: Delete` means: somebody deletes the PVC, and **the data is gone**. For important data, use `Retain`.

## OpenShift Data Foundation

ODF is Red Hat's package of Rook and Ceph. Let the operator do the work, and don't change Ceph by hand.

| Storage class | For |
|---|---|
| `ocs-storagecluster-ceph-rbd` | databases, VMs: one user at a time |
| `ocs-storagecluster-cephfs` | shared files |
| `ocs-storagecluster-ceph-rgw` | S3, on your own hardware |

```bash
oc get storagecluster -n openshift-storage
oc get cephcluster -n openshift-storage
oc get pods -n openshift-storage
oc get pvc -A | grep ocs-storagecluster
```

## OpenStack

| Service | Pool | Good to know |
|---|---|---|
| Cinder (disks) | `volumes` | |
| Nova (VM disks) | `vms` | live migration doesn't have to copy the disk. The memory still has to be copied, so a busy VM takes time |
| Glance (images) | `images` | use the **raw** format. Ceph advises against QCOW2. Then a new disk is only a quick clone |

Steps, with the right user rights for each service: [Ceph's OpenStack guide](https://docs.ceph.com/en/latest/rbd/rbd-openstack/).

## CephFS on a Linux Server

```bash
# Creates the pools and starts the MDS servers too
ceph fs volume create myfs
ceph fs status myfs
```

Ask your Ceph admin for a user that may only use **its own folder**. The key goes into a file that only `root` can read:

```bash
mkdir -p /mnt/app01
mount -t ceph app01@.myfs=/app01 /mnt/app01 -o secretfile=/etc/ceph/app01.secret
```

Older versions of this page mounted with `name=admin`. **Don't:** anybody who's root on that server then controls the whole cluster. Guides: [mount](https://docs.ceph.com/en/latest/cephfs/mount-using-kernel-driver/), [rights](https://docs.ceph.com/en/latest/cephfs/client-auth/).

## CephFS Over NFS

```bash
# Two NFS servers, and one address that moves if a server fails
ceph nfs cluster create mynfs "2 host1 host2" --ingress --virtual_ip 192.0.2.100/24
ceph nfs cluster info mynfs
# Share one folder, only with one network
ceph nfs export create cephfs --cluster-id mynfs --pseudo-path /app01 --fsname myfs --path=/app01 --client_addr 192.0.2.0/24
ceph nfs export ls mynfs
```

On the client: `mount -t nfs 192.0.2.100:/app01 /mnt/app01`

- **Without `--ingress`** there's no moving address. If that NFS server fails, its clients hang
- **Without `--client_addr`**, everybody in the network can mount it
- **By default, `root` on a client is `root` on the files.** Add `--squash root_squash` if you don't want that
- Only NFS version 4 is on. For version 3, add `--enable-nfsv3`
- After a failover, clients wait a short time. That's normal

Guide: [NFS](https://docs.ceph.com/en/latest/mgr/nfs/).

## S3 (RGW)

Set it up with [Ceph's RGW guide](https://docs.ceph.com/en/latest/radosgw/), always with HTTPS. Make one user for each program. The command that creates a user also **shows its secret key**, so don't run it while you share your screen.

## Prometheus

**Did you install with cephadm?** Then Prometheus, Grafana and the alarms are normally there already. Otherwise:

```bash
ceph mgr module enable prometheus
# Shows the address
ceph mgr services
```

- Enter **all** manager servers with port 9283. Only the active one gives numbers, and that can change
- Use the same interval on both sides. Ceph's default is **15 seconds**

| Number | Set an alarm for |
|---|---|
| `ceph_health_status` | 1 (warning) for longer than some minutes, 2 (error) at once |
| `ceph_osd_up`, `ceph_osd_in` | 0 |
| `ceph_mon_quorum_status` | 0 |
| `ceph_cluster_total_used_bytes` / `ceph_cluster_total_bytes` | over 0.75. At 85 % Ceph warns, at 95 % it **stops writing** |
| `rate(ceph_pool_rd[5m])`, `rate(ceph_pool_wr[5m])` | reads and writes per second. Without `rate()` it's only a counter that grows |

Guide: [Prometheus module](https://docs.ceph.com/en/latest/mgr/prometheus/).

??? info "Did you use the old OpenStack or S3 commands?"

    They showed keys on the screen, and one created an S3 user with a **secret that was printed on this page**. Ask the security team, and make new keys: [Replace a key safely](../../security/authentication/index.md#replace-a-key-safely).

## See also

- [Ceph — How It Works](../how-it-works/index.md)
- [Ceph — Ports](../ports.md)
- [Ceph — Procedures](../../operations/procedures/index.md)
