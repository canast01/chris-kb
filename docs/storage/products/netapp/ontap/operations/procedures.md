---
tags:
  - netapp
  - ontap
  - operations
description: "Everyday ONTAP tasks: create, grow and move volumes, NFS and SMB shares, LUNs, storage VMs and addresses, with a check after each."
---
# ONTAP — Procedures

<div class="kb-summary">
Everyday tasks, with the check after each one.

*Applies to: ONTAP 9*
</div>

!!! note "What was checked"
    Commands and options were compared with NetApp's [ONTAP command reference](https://docs.netapp.com/us-en/ontap-cli/index.html). Nothing here was run on a real cluster. **ASA r2** systems (such as ASA A70) work differently, so use NetApp's own pages for them.

## Before you begin

- **Access:** `admin` for the whole cluster, or `vsadmin` for one storage VM (SVM)
- **Check the name of the cluster** in the prompt. Production and test often look the same
- **Before a change:** run the [Health Checks](health-checks.md), and save the output
- The names are examples: SVM `svm1`, volume `vol_app01`, local tier `aggr1_node1`

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
s: "Storage VM (SVM)"
v: "Volume"
n: "NFS export policy\nor SMB share"
l: "LUN, mapped\nto an igroup"
u: "Users and\nLinux servers"
h: "Servers with\niSCSI or FC"
s -> v
v -> n
v -> l
n -> u
l -> h
```

## Create a Volume

```bash
volume create -vserver svm1 -volume vol_app01 -aggregate aggr1_node1 -size 500GB -junction-path /vol_app01 -policy app01 -space-guarantee none
volume show -vserver svm1 -volume vol_app01 -fields state,size,junction-path,policy,space-guarantee
```

- **`-space-guarantee`:** `none` takes space only when it's needed (*thin*). `volume` reserves everything at once. All-flash systems use `none` by default, and others use `volume`
- **With `none`, watch the local tier.** If it fills up, writes fail, even in volumes that look half empty
- **`-policy`:** without it, the volume gets the policy `default`, which has **no rules** at first. So no NFS client gets in

## Grow a Volume

```bash
volume show -vserver svm1 -volume vol_app01 -fields size,percent-used,aggregate
storage aggregate show -aggregate aggr1_node1 -fields availsize,percent-used
volume size -vserver svm1 -volume vol_app01 -new-size +100GB
```

The `+` matters: `+100GB` adds 100 GB, and `100GB` sets the size **to** 100 GB.

**Grow by itself:**

```bash
volume autosize -vserver svm1 -volume vol_app01 -mode grow -maximum-size 800GB
```

Always set a maximum. Without one, it's 120% of the current size.

## Move a Volume

Users keep working. ONTAP copies the data, and then switches over.

```bash
storage aggregate show -aggregate aggr1_node2 -fields availsize,percent-used
volume move start -vserver svm1 -volume vol_app01 -destination-aggregate aggr1_node2
volume move show -vserver svm1 -volume vol_app01
```

- Start it in a quiet hour, because copying takes performance
- For iSCSI and FC, check that the servers also have paths to the **new** node

## NFS: Let a Server In

```bash
vserver export-policy create -vserver svm1 -policyname app01
vserver export-policy rule create -vserver svm1 -policyname app01 -clientmatch 192.0.2.50 -protocol nfs -rorule sys -rwrule sys -superuser none
volume modify -vserver svm1 -volume vol_app01 -policy app01
vserver export-policy check-access -vserver svm1 -volume vol_app01 -client-ip 192.0.2.50 -authentication-method sys -protocol nfs3 -access-type read-write
```

- **`check-access` tests it without the server.** It shows each step on the path, so you see where it fails
- **The root volume counts too:** the client needs at least read access to the root volume of the SVM
- **`-superuser sys`** gives `root` on that server full rights. Use it only if the app needs it

## SMB: Create a Share

```bash
vserver cifs share create -vserver svm1 -share-name app01 -path /vol_app01
vserver cifs share access-control show -vserver svm1 -share app01
vserver cifs share access-control create -vserver svm1 -share app01 -user-or-group "EXAMPLE\App01-Users" -permission Change
```

**Look at the second answer.** If the share gives `Everyone` *Full Control*, remove that after you've added your own group:

```bash
vserver cifs share access-control delete -vserver svm1 -share app01 -user-or-group Everyone
```

File permissions (NTFS) apply too. The stricter of the two wins.

## iSCSI or FC: Give a Server a Disk

```bash
lun create -vserver svm1 -path /vol/vol_app01/lun01 -size 200GB -ostype linux
lun igroup create -vserver svm1 -igroup app01 -protocol iscsi -ostype linux -initiator iqn.1994-05.com.redhat:app01
lun mapping create -vserver svm1 -path /vol/vol_app01/lun01 -igroup app01
lun mapping show -vserver svm1 -igroup app01
```

- **`-ostype`** must match the server, for example `linux`, `windows_2008` or `vmware`. It sets how data is lined up on the disk. `lun create -ostype ?` lists all values
- **One server, one igroup.** Only servers in a cluster may share a disk

## Create a Storage VM and an Address

```bash
vserver create -vserver svm1 -rootvolume svm1_root -aggregate aggr1_node1 -rootvolume-security-style unix
vserver services name-service dns create -vserver svm1 -domains example.com -name-servers 192.0.2.10,192.0.2.11
network interface create -vserver svm1 -lif nfs_lif1 -service-policy default-data-files -home-node node1 -home-port a0a-20 -address 192.0.2.60 -netmask 255.255.255.0
network interface show -vserver svm1
```

- An address is called a **LIF**. It isn't fixed to a port, so it can move when a node fails
- For iSCSI, use the policy `default-data-blocks`, and create **one LIF on each node**. The server finds the way by itself
- A route is often missing: `network route create -vserver svm1 -destination 0.0.0.0/0 -gateway 192.0.2.1`

**Bring addresses home** after an outage or upgrade:

```bash
network interface show -is-home false
network interface revert -vserver svm1 -lif nfs_lif1
```

## Delete a Volume

!!! danger "This can delete data for good"
    Get the owner's approval **in writing**. Have a second person check the cluster, the SVM and the volume name. Check that there are no clients, LUNs, clones, SnapMirror relationships, backups or legal holds.

1. **Look who uses it:** `vserver nfs connected-clients show -vserver svm1`, `vserver cifs session file show -vserver svm1` and `lun mapping show -vserver svm1`
2. **Take it offline, and wait some days.** If someone calls, you can bring it back at once:

    ```bash
    volume unmount -vserver svm1 -volume vol_app01
    volume offline -vserver svm1 -volume vol_app01
    ```

3. **Delete it** when nobody has missed it:

    ```bash
    volume delete -vserver svm1 -volume vol_app01
    ```

**Deleted the wrong one?** Stop, and call NetApp at once. For a limited time the volume can still be in the *recovery queue*: `volume recovery-queue show` (diagnostic rights).

## Verify

- `volume show`, `lun show` or `network interface show` lists the new object as `online` or `up`
- The user or server can write **and** read a test file
- The [Health Checks](health-checks.md) show nothing new

## See also

- [CLI Reference](cli-reference.md)
- [Backup and Restore](backup-restore.md)
- [SnapMirror Procedures](../../snapmirror/operations/procedures.md)
- [Common Issues](../troubleshooting/common-issues.md)
