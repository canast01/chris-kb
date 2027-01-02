---
tags:
  - esxi
  - operations
  - vmware
  - vsphere-8
description: "Find new LUNs, mount NFS, remove a datastore safely, set up software iSCSI and choose a place for crash dumps on ESXi."
---
# ESXi — Storage Tasks

<div class="kb-summary">
Find new disks, mount NFS, set up iSCSI, and remove a datastore in the right order.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

## Before you begin

- **Access:** *Administrator* on the host in vCenter. For `esxcli`, SSH to the host
- **One host first:** do it there, check it, then do the next
- **Notes:** save what you see before and after
- **The array first:** the storage team has zoned and mapped the LUN, or exported the NFS folder, for **every** host in the cluster

## Find a New LUN

Right-click the host or cluster → **Storage → Rescan Storage**. Or on the host:

```bash
esxcli storage core adapter rescan --all
esxcli storage core device list | grep -E "Display Name|  Size"
esxcli storage core path list | grep "State: dead"     # no output is good
```

**Is a path broken?** Then a rescan removes it from the list. It comes back by itself when it works again. So write down the paths before you rescan.

## Mount an NFS Datastore

1. Right-click the cluster → **Storage → New Datastore → NFS**.
2. Choose the version. **All hosts must use the same one.** Never mix NFS 3 and 4.1 for the same folder.
3. Enter the name, the folder and the server.
4. Select all hosts, then *Finish*.

One host, with commands. Use the same server name and folder on each host, letter for letter:

```bash
# NFS 3
esxcli storage nfs add --host=nas01.example.com --share=/vol/nfs_ds01 --volume-name=NFS_DS01
# NFS 4.1
esxcli storage nfs41 add --hosts=nas01.example.com --share=/vol/nfs_ds01 --volume-name=NFS_DS01
```

## Remove a Datastore

**The order matters.** If the array takes the LUN away first, the hosts keep trying to reach it and can hang (*All Paths Down*).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Empty it"
b: "2. Unmount\non all hosts"
c: "3. Detach\non all hosts"
e: "4. Remove it\non the array"
f: "5. Rescan"
a -> b -> c -> e -> f
```

**1. Empty it.** Nothing may be left:

- [ ] No machines, templates, snapshots or ISO files that a machine uses
- [ ] No vCLS machines
- [ ] Not used for HA heartbeats: cluster → Configure → vSphere Availability → **Heartbeat Datastores**
- [ ] Not in a datastore cluster (Storage DRS), and Storage I/O Control is off
- [ ] Not the place for logs, scratch or [crash dumps](#choose-a-place-for-crash-dumps)

**2. Unmount.** Right-click the datastore → **Unmount Datastore** → select all hosts. This doesn't delete anything. If a machine is still registered there, ESXi refuses.

**3. Detach.** First note the disk's ID (`naa.…`):

```bash
esxcli storage vmfs extent list
```

Then, on **each** host: Configure → **Storage Devices** → select exactly this disk → **Detach**. Or:

```bash
esxcli storage core device set --state=off --device=naa.<id>
```

**4. Remove the mapping on the array.** Compare the ID with a second person. Keep the LUN itself for some days.

**5. Rescan** all hosts.

To get it back: map it again, rescan, then **Attach** and **Mount**. Source: [KB 323128](https://knowledge.broadcom.com/external/article/323128).

For NFS, unmounting is enough.

## Set Up Software iSCSI

1. **Network:** make one [VMkernel adapter](network.md#add-a-vmkernel-adapter) for each network card you use for iSCSI. Each one gets **exactly one** active card. No LACP.
2. **Turn it on:** host → Configure → **Storage Adapters → Add Software Adapter → Software iSCSI Adapter**.
3. Note the name of the adapter (`vmhba…`) and its iSCSI name (`iqn.…`).
4. **On the array:** make a host entry with this `iqn`, and map the LUNs.
5. **Port binding?** See the table below.
6. Adapter → **Dynamic Discovery → Add** → the address of the array, port 3260.
7. **Rescan** the adapter.

| Your network | Port binding |
|---|---|
| All VMkernel adapters **and** the array are in **one** subnet | **Yes.** Adapter → Network Port Binding → Add, for each VMkernel adapter |
| Two subnets, each with its own VMkernel adapter and array ports | **No.** With binding, paths are missing and rescans are slow |

This is [KB 317719](https://knowledge.broadcom.com/external/article/317719). The guide of the array maker comes first.

Check it:

```bash
esxcli iscsi adapter list
esxcli iscsi session list
esxcli storage core path list | grep -E "Runtime Name|State:"
```

You should see at least two active paths for each LUN. Also set up CHAP, if your security team wants it.

## Choose a Place for Crash Dumps

When ESXi crashes, it writes a dump. Support needs it. Normally the installer has already set this up:

```bash
esxcli system coredump file list
```

One line should say `true` for *Active* and *Configured*. **If not**, make a file on a VMFS datastore. It doesn't work on a datastore that uses software iSCSI:

```bash
esxcli system coredump file add --datastore=<datastore>
esxcli system coredump file set --smart --enable=true
esxcli system coredump file list
```

Or send the dumps over the network, to a dump collector:

```bash
esxcli system coredump network set --interface-name=vmk0 --server-ip=10.0.0.50 --server-port=6500
esxcli system coredump network set --enable=true
esxcli system coredump network check
```

Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/working-with-datastores-in-vsphere-storage-environment/managing-vsphere-vmfs-datastores/setting-up-esxi-core-dump-on-a-vmfs-datastore/set-up-a-file-as-core-dump-location.html).

## Verify

- [ ] All hosts of the cluster see the same datastores
- [ ] Each LUN has at least two active paths, and none is dead
- [ ] No storage alarms in vCenter

## See also

- [Storage problems: datastore inaccessible](../../../topics/scenarios/storage-apd-datastore-inaccessible.md)
- [ESXi — Integrations](../architecture/integrations.md)
- [ESXi — Procedures](procedures.md)
