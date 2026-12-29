---
tags:
  - ceph
  - deployment
search:
  boost: 1.5
description: "Install a Ceph cluster with cephadm: check the servers, start the first one, add servers and disks, make storage and test it."
---
# Ceph — Deploy

<div class="kb-summary">
Install a new Ceph cluster, step by step, and check it before you use it.

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
direction: down

a: "Check servers,\ntime and network"
b: "Start the first server\n(bootstrap)"
c: "Add the other servers"
d: "Preview the disks" {shape: diamond}
e: "Add the disks"
f: "Make storage:\nblock, files or S3"
g: "Test, also with\none server off"
x: "Stop. Find out\nwhat is on the disk"

a -> b
b -> c
c -> d
d -> e: "only empty disks\nin the list"
d -> x: "a disk that\nyou don't expect"
e -> f
f -> g
```

## Before you begin

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: Ceph Cluster Deployment with Grafana Monitoring](https://www.youtube.com/watch?v=EQMV1-ENhZQ){ .md-button }
<!-- /video-link -->

- Read [Design Standards](../architecture/design-standards/index.md) first. You need at least 3 servers
- Choose a release that still gets updates. See [Release Notes](../release-notes.md). **Don't start with Squid (19.2) any more**
- Umbrella (21.2) needs a [fairly new processor](https://docs.ceph.com/en/latest/releases/umbrella/) (`x86-64-v3`)
- Each server needs Python 3, systemd, Podman or Docker, LVM and [time synchronization](https://docs.ceph.com/en/latest/cephadm/install/)
- Every server needs a fixed IP address and its own host name
- Write down the serial numbers of the disks that Ceph may use

## 1. Check every server

These commands only read:

```bash
hostname
chronyc tracking                     # is the clock right?
podman --version || docker --version
lsblk -o NAME,SIZE,MODEL,SERIAL,FSTYPE,MOUNTPOINT
```

A disk with a file system or a mount point isn't empty. **Find out what it is before you go on.**

Open these ports. [Ports](../architecture/ports.md) has the full list:

| Port | For | From |
|---|---|---|
| 3300, 6789 | Monitors | All Ceph servers and clients |
| 6800–7568 | OSD, manager, MDS | All Ceph servers and clients |
| 22 | cephadm (SSH) | Ceph servers |
| 8443 | Dashboard | Admins only |

## 2. Start the first server

[Install `cephadm`](https://docs.ceph.com/en/latest/cephadm/install/) as the guide describes for your Linux version. Then:

```bash
cephadm bootstrap --mon-ip 10.0.1.10

# With a second network for traffic between the disks:
# cephadm bootstrap --mon-ip 10.0.1.10 --cluster-network 10.0.2.0/24
```

It prints the address and the first password of the dashboard. **Change that password when you sign in.**

`/etc/ceph/ceph.client.admin.keyring` now holds the admin key of the whole cluster. Anyone with this file can delete everything, so protect it.

```bash
cephadm shell -- ceph -s
```

You see a warning, because there are no disks yet. That is normal.

## 3. Add the other servers

```bash
# Give cephadm access. This copies only a public key
ssh-copy-id -f -i /etc/ceph/ceph.pub root@ceph-node2
ssh-copy-id -f -i /etc/ceph/ceph.pub root@ceph-node3

ceph orch host add ceph-node2 10.0.1.11
ceph orch host add ceph-node3 10.0.1.12
ceph orch host ls
```

cephadm places more monitors and managers by itself. Wait until you see 3 monitors:

```bash
ceph mon stat
ceph orch ps
```

## 4. Add the disks

!!! danger "Ceph takes the whole disk"
    With `--all-available-devices`, Ceph uses **every empty disk, also disks that you add or erase later**. Always look at the preview first.

```bash
ceph orch device ls --wide
ceph orch apply osd --all-available-devices --dry-run
```

Compare the serial numbers with your list. The preview can need a minute; run it again if it's empty. **It's safer to add the disks one by one:**

```bash
ceph orch daemon add osd ceph-node1:/dev/sdb
ceph osd tree
```

**Do the disks have to be encrypted?** Decide now. You can't turn it on later without making the OSD again. See [Encryption](../security/encryption/index.md).

If a disk is "not available", it isn't empty. Don't erase it to get rid of the message.

## 5. Make storage

=== "Block (RBD), for VMs"

    ```bash
    ceph osd pool create rbd
    rbd pool init rbd
    ```

=== "Files (CephFS)"

    ```bash
    ceph fs volume create myfs
    ceph fs status

    # An account for one client. The key goes to a file, not to the screen
    (umask 077; ceph fs authorize myfs client.app1 / rw > /root/ceph.client.app1.keyring)
    ```

    Copy that file safely to `/etc/ceph/` on the client. Then, [on the client](https://docs.ceph.com/en/latest/cephfs/mount-using-kernel-driver/):

    ```bash
    mount -t ceph app1@.myfs=/ /mnt/cephfs -o mon_addr=10.0.1.10:6789
    ```

    **Don't use the admin key on a client.**

=== "S3 (RGW)"

    ```bash
    ceph orch apply rgw myrgw --placement="2 ceph-node1 ceph-node2" --port=8080
    ceph orch ps --daemon-type rgw
    ```

    This is plain HTTP. For real use, [add a certificate](https://docs.ceph.com/en/latest/cephadm/services/rgw/) and a load balancer.

If a pool already exists, don't delete it. Find out who uses it, or choose another name.

## 6. Test it

```bash
ceph -s
ceph health detail
ceph osd tree
ceph osd pool autoscale-status
```

- [ ] The status is `HEALTH_OK`
- [ ] All OSDs are `up` and `in`, and all PGs are `active+clean`
- [ ] You can write a file from a client and read it back
- [ ] **One server off:** before real data is on it, stop one server. Clients must keep working. Start it again, and wait for `HEALTH_OK`
- [ ] Alerts reach your team
- [ ] The admin key and the settings are [saved in a safe place](../operations/backup-restore/index.md)

A speed test on a **new, empty** cluster:

```bash
ceph osd pool create bench-test
rados bench -p bench-test 30 write --no-cleanup
rados bench -p bench-test 30 seq
rados -p bench-test cleanup
```

Don't run it on a cluster that is in use: it makes the cluster slow for others.

## See also

- [Health Checks](../operations/health-checks/index.md)
- [Hardening](../security/hardening/index.md)
