---
tags:
  - deployment
  - netapp
search:
  boost: 1.5
description: "Make your first ONTAP storage: an SVM, an NFS share or an iSCSI disk, connect a server and check that it works."
---
# NetApp ONTAP — Getting Started

<div class="kb-summary">
Make your first storage on a cluster that already runs: an SVM, then an NFS share or an iSCSI disk. Connect a server and check it.

*Applies to: ONTAP 9.12 and later on FAS, AFF and ASA (not ASA r2)*
</div>

```d2
direction: down
svm: "SVM: a separate virtual storage server"
nfs: "File storage (NFS)" {
  direction: right
  l1: "Data LIF: IP address"
  v1: "Volume with a path"
  l1 -> v1
}
san: "Block storage (iSCSI)" {
  direction: right
  l2: "Two iSCSI LIFs per node"
  v2: "Volume with a LUN"
  l2 -> v2
}
h: "Server: mount it, then test every path"
svm -> nfs: "for shared files"
svm -> san: "for a server's own disk"
nfs -> h
san -> h
```

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** the names and addresses are examples. Replace them, and check the cluster name in the prompt before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's guides, but **weren't run on a real cluster**

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: NetApp ONTAP 9 Complete Training Course](https://www.youtube.com/watch?v=VE9dqRiGX2o){ .md-button }
<!-- /video-link -->

**No cluster yet?** Start with [ONTAP — Deploy](../ontap/deploy/index.md). ASA r2 systems use [different steps](https://docs.netapp.com/us-en/asa-r2/).

## Step 1: Check the cluster

```bash
cluster show
storage failover show
storage aggregate show -fields node,availsize,percent-used,state
system license show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/storage-aggregate-show.html
```

Every node must be healthy, and takeover must be possible. Check that there's enough free space, and that you have a license for NFS or iSCSI. Don't use the root aggregate (often named `aggr0`) for data.

## Step 2: Choose NFS or iSCSI

| | NFS | iSCSI |
|---|---|---|
| **What the server gets** | A shared folder | Its own disk |
| **If a port or node fails** | The IP address moves to another port | On FAS and AFF, the address normally **doesn't move**. The server switches to another path, so it needs **multipathing** |
| **Follow** | Step 3 | Step 4 |

You can use System Manager instead of commands. It's easier for a first setup.

## Step 3: Make an NFS share

Create the SVM and turn on NFS:

```bash
vserver create -vserver svm_nfs -rootvolume svm_nfs_root -aggregate aggr1_node1 -rootvolume-security-style unix -language C.UTF-8
vserver nfs create -vserver svm_nfs -access true -v3 enabled -v4.1 enabled
vserver show -vserver svm_nfs
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/nfs-config/create-svms-data-access-task.html
```

Add an IP address (LIF). Add a route only if the servers are on another network:

```bash
network interface create -vserver svm_nfs -lif nfs_lif1 -service-policy default-data-files -home-node node1 -home-port e0e -address 192.0.2.10 -netmask 255.255.255.0 -auto-revert true
network route create -vserver svm_nfs -destination 0.0.0.0/0 -gateway 192.0.2.1
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/network-interface-create.html
```

Say who can connect. A server needs access **twice**: read access to the SVM's root volume (the `default` policy), and access to its own volume. A new SVM has no rules, so **nobody can connect** until you add them:

```bash
vserver export-policy rule create -vserver svm_nfs -policyname default -clientmatch 192.0.2.0/24 -protocol nfs -rorule sys -rwrule never -superuser none
vserver export-policy create -vserver svm_nfs -policyname app_servers
vserver export-policy rule create -vserver svm_nfs -policyname app_servers -clientmatch 192.0.2.0/24 -protocol nfs -rorule sys -rwrule sys -superuser none
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/nfs-config/open-export-policy-svm-root-volume-task.html
```

NetApp's own example opens the root volume to **every** address. The rule above allows only your servers' network, and only to read.

`-superuser none` means that `root` on a server isn't `root` on the share. Some systems, such as VMware ESXi, need `-superuser sys`. Allow that only for those servers.

Create the volume, then ask ONTAP whether a server would get in:

```bash
volume create -vserver svm_nfs -volume app_data -aggregate aggr1_node1 -size 100GB -junction-path /app_data -policy app_servers -space-guarantee none -snapshot-policy default
vserver export-policy check-access -vserver svm_nfs -volume app_data -client-ip 192.0.2.50 -authentication-method sys -protocol nfs3 -access-type read-write
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/vserver-export-policy-check-access.html
```

The last line must show `read-write` for `app_data`. The line for `/` shows `read`, which is right.

On the Linux server:

```bash
sudo mkdir -p /mnt/app_data
sudo mount -t nfs -o vers=3 192.0.2.10:/app_data /mnt/app_data
df -h /mnt/app_data
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/nfs-config/index.html
```

## Step 4: Make an iSCSI disk

Create the SVM, turn on iSCSI, and add **two LIFs on every node**, on two separate networks:

```bash
vserver create -vserver svm_san -rootvolume svm_san_root -aggregate aggr1_node1 -rootvolume-security-style unix
vserver iscsi create -vserver svm_san -target-alias svm_san
network interface create -vserver svm_san -lif iscsi_n1_a -service-policy default-data-iscsi -home-node node1 -home-port e0e -address 198.51.100.11 -netmask 255.255.255.0
network interface create -vserver svm_san -lif iscsi_n1_b -service-policy default-data-iscsi -home-node node1 -home-port e0f -address 203.0.113.11 -netmask 255.255.255.0
network interface create -vserver svm_san -lif iscsi_n2_a -service-policy default-data-iscsi -home-node node2 -home-port e0e -address 198.51.100.12 -netmask 255.255.255.0
network interface create -vserver svm_san -lif iscsi_n2_b -service-policy default-data-iscsi -home-node node2 -home-port e0f -address 203.0.113.12 -netmask 255.255.255.0
vserver iscsi show -vserver svm_san
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/san-admin/configure-svm-iscsi-task.html
```

**New on AFF in 9.19.1:** paths that move to the other node by themselves. You can only turn this on [when you first create the SVM](https://docs.netapp.com/us-en/ontap/san-admin/configure-svm-iscsi-task.html), so decide now.

Create the disk (LUN) and give it to **one** server. Get the server's name (IQN) from `/etc/iscsi/initiatorname.iscsi`:

```bash
volume create -vserver svm_san -volume db_vol -aggregate aggr1_node1 -size 250GB -space-guarantee none -snapshot-policy default
lun create -vserver svm_san -path /vol/db_vol/lun1 -size 200GB -ostype linux -space-reserve disabled
lun igroup create -vserver svm_san -igroup dbserver1 -protocol iscsi -ostype linux -initiator iqn.1994-05.com.example:dbserver1
lun mapping create -vserver svm_san -path /vol/db_vol/lun1 -igroup dbserver1
lun mapping show -vserver svm_san
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/san-admin/provision-storage.html
```

!!! danger "One disk, one server"
    If two servers use the same LUN without a cluster file system, **they damage the data**. Give a LUN to several servers only for a real cluster, such as VMware ESXi hosts or a Windows failover cluster.

On the Linux server, set up multipathing with NetApp's [host guide](https://docs.netapp.com/us-en/ontap-sanhost/) first, then connect:

```bash
sudo iscsiadm -m discovery -t sendtargets -p 198.51.100.11
sudo iscsiadm -m node --login
sudo multipath -ll
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-sanhost/
```

!!! danger "Don't write to a disk to test it"
    `dd` can overwrite live data, including the partition table and file system. An old version of these pages had a write test on **`/dev/sdb`**, which may be a disk you already use. Don't use it.

    Match the disk's **serial number and size** with the LUN before you format it. If the old test was run, **stop using that disk**, don't repair or format it, and contact its owner and Support.

## Watch the free space

With `-space-guarantee none`, ONTAP promises more space than it has set aside (thin provisioning). That saves space, but if the **aggregate** fills up, writes stop on every volume in it. Set up [alerts](../operations/alerts/index.md) before you use this for real work.

## If something fails

| What you see | Check |
|---|---|
| NFS says access denied | The rules on **both** the root volume and the data volume. Use `check-access` above |
| NFS mount hangs | The LIF, the route and the firewall. See [Ports](../ontap/architecture/ports.md) |
| The server doesn't see the iSCSI disk | The IQN in the igroup, and `lun mapping show` |
| Fewer paths than you expect | Each LIF, switch and server port. **Don't go live with one path** |

More help: [ONTAP — Common Issues](../ontap/troubleshooting/common-issues.md).

## Verify

- The server can read and write a test file, and it still can after a restart
- For iSCSI, every path is active. Pull one cable in a planned test and check that work continues
- Snapshots appear: `volume snapshot show -vserver svm_nfs -volume app_data`
- A **backup outside this cluster** exists, and you've tested a restore. Snapshots on the same system aren't a backup

## See also

- [ONTAP — Deploy](../ontap/deploy/index.md) — build the cluster
- [SnapMirror — Initial Configuration](../snapmirror/deploy/index.md) — copy data to another cluster
- [ONTAP — Procedures](../ontap/operations/procedures.md)
- [ONTAP — Hardening](../ontap/security/hardening.md)
