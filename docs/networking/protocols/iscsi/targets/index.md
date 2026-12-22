---
tags:
  - networking
description: "The storage side of iSCSI: targets, portals and LUNs, how to give a server access, a small test target on Linux, and how to remove old targets."
---
# iSCSI Targets

<div class="kb-summary">
A target is the storage side of iSCSI. It has a name, one or more addresses, and a list of the servers that may use each disk.

*Applies to: any iSCSI storage. The test target needs RHEL or Ubuntu*
</div>

```d2
direction: right

i: "Server\niqn...:server01"
t: "Target\niqn...:array1" {
  p1: "Portal 10.10.1.10"
  p2: "Portal 10.10.2.10"
  g: "Access list\nserver01 -> LUN 0, 1"
  p1 -> g
  p2 -> g
}

i -> t.p1: "network 1"
i -> t.p2: "network 2"
```

---

## Give a server access

1. Copy the IQN from the server. Don't type it.
2. On the storage, create a host (or initiator group) with this IQN and the right operating system type.
3. Assign the volume to this host **only**. More than one server may share a volume only if they form a cluster, or use VMFS.
4. Rescan the server, and compare the serial number and size of the disk before you use it.

| Storage | Where |
|---|---|
| NetApp ONTAP | Initiator group (igroup), then map the LUN |
| Pure FlashArray | Host with the IQN, then connect the volume |
| Windows Server | iSCSI target with an initiator ID, then the virtual disk |

---

## Discovery

| Method | How | Use it |
|---|---|---|
| SendTargets | The server asks one address, and gets all targets | Normal |
| Static | You enter each target by hand | If the storage offers more addresses than this server can reach |
| iSNS | A central list | Rare |

The storage answers with **all** its addresses. If the server can't reach some of them, each start and rescan takes long. Then remove those entries, or limit the addresses on the storage.

---

## A small test target on Linux

For a lab, not for production:

```bash
sudo dnf install targetcli          # Ubuntu: apt install targetcli-fb

sudo targetcli /backstores/fileio create disk1 /var/lib/iscsi-disk1.img 10G
sudo targetcli /iscsi create iqn.2024-01.com.example:lab
sudo targetcli /iscsi/iqn.2024-01.com.example:lab/tpg1/luns create /backstores/fileio/disk1
sudo targetcli /iscsi/iqn.2024-01.com.example:lab/tpg1/acls create iqn.2024-01.com.example:server01
sudo targetcli saveconfig

sudo systemctl enable --now target
sudo firewall-cmd --permanent --add-service=iscsi-target && sudo firewall-cmd --reload
```

---

## Remove an old target from a server

1. Make sure that nothing uses its disks: no mount, volume group, cluster or datastore.
2. Remove only the multipath device of this target, as described in the storage guide of your Linux distribution (*Removing storage devices* at Red Hat).
3. [Log out](../sessions/index.md#log-out-safely) from this target only.
4. Delete the entry, so it isn't used at the next start:

```bash
sudo iscsiadm -m node -T <target-iqn> -p <address>:3260 -o delete
```

5. Only then remove the access on the storage.

---

## Common problems

| Problem | Cause |
|---|---|
| Discovery finds nothing | Address, firewall, or the iSCSI service on the storage |
| Discovery finds the target, but login is refused | The IQN isn't allowed, or CHAP |
| Login works, but no disk | No volume is assigned, or no rescan |

---

## See also

- [Initiators](../initiators/index.md)
- [Sessions](../sessions/index.md)
