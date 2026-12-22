---
tags:
  - networking
description: "iSCSI multipathing on Linux, Windows Server and VMware ESXi: network layout, setup, policies, and a failover test before you go live."
---
# iSCSI Multipathing

<div class="kb-summary">
Multipathing joins several connections to one disk. If a cable, switch or controller fails, the server goes on without a break.

*Applies to: Linux with multipath-tools · Windows Server 2019 to 2025 · VMware ESXi 8*
</div>

```d2
direction: right

s: "Server" {
  n1: "Network card 1\n10.10.1.21"
  n2: "Network card 2\n10.10.2.21"
}
w1: "Switch 1"
w2: "Switch 2"
a: "Storage" {
  c1: "Controller 1\n10.10.1.10"
  c2: "Controller 2\n10.10.2.10"
}

s.n1 -> w1 -> a.c1
s.n2 -> w2 -> a.c2
```

---

## Linux

```bash
sudo dnf install device-mapper-multipath     # Ubuntu: apt install multipath-tools
sudo mpathconf --enable --with_multipathd y  # RHEL: creates /etc/multipath.conf
sudo systemctl enable --now multipathd

# Each disk should show all its paths
sudo multipath -ll
```

- Most storage systems are already known. Add settings only if the **vendor** asks for them. `multipath -t` shows what's active.
- Leave out local disks by their **WWID**, not by a name like `sda`. Names can change at each start.
- Always use `/dev/mapper/<name>`, never `/dev/sdb`.

```ini
# /etc/multipath.conf
blacklist {
    wwid "<wwid of the local disk>"
}
```

After a change: `sudo systemctl reload multipathd`.

---

## Windows Server

```powershell
# 1. Install it. A restart is needed
Install-WindowsFeature -Name Multipath-IO -Restart

# 2. Take over iSCSI disks
Enable-MSDSMAutomaticClaim -BusType iSCSI

# 3. Policy, if the vendor doesn't have its own module
Set-MSDSMGlobalDefaultLoadBalancePolicy -Policy RR

# 4. After the logins: all disks, then the paths of disk 0
mpclaim -s -d
mpclaim -s -d 0
```

---

## VMware ESXi

```bash
# Policy and paths
esxcli storage nmp device list
esxcli storage core path list -d <naa-id>

# Round robin for one disk, if the vendor recommends it
esxcli storage nmp device set -d <naa-id> --psp VMW_PSP_RR
```

For new disks, a claim rule is better than changing each one. Storage vendors publish the right rule. Many recommend changing paths after every request instead of every 1,000.

For the network, see [port binding](../initiators/index.md#vmware-esxi).

---

## Policies

| | Linux | Windows | ESXi |
|---|---|---|---|
| All paths in turn | `round-robin 0` | `RR` | `VMW_PSP_RR` |
| The one with the least waiting | `queue-length 0` | `LQD` | Round robin with type `latency` |
| The one with the shortest time | `service-time 0` (default) | | |
| One path, others as reserve | `path_grouping_policy failover` | `FOO` | `VMW_PSP_MRU` |

---

## Test the failover

Before you go live, with a test file being copied:

1. Count the paths.
2. Disable **one switch port**. The copy may stop for a few seconds, then it must go on.
3. Check that the paths are marked as failed, then enable the port again.
4. Wait until all paths are back. Then test the **other** network.

If the copy stops for minutes, look at the [timeouts](../sessions/index.md#timeouts-with-multipathing).

---

## Common problems

| Problem | Cause |
|---|---|
| Only one path | Only one login, or both cards are in the same subnet without port binding |
| The same disk twice | Multipathing is off. **Don't write to it** |
| Both paths fail together | They share a switch, a card, or a controller |
| Many paths, and slow failover | Too many addresses. Four paths for each disk are enough |

---

## Sources

- Red Hat: [configuring device mapper multipath](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/configuring_device_mapper_multipath/index)
- Microsoft: [Enable-MSDSMAutomaticClaim](https://learn.microsoft.com/powershell/module/mpio/enable-msdsmautomaticclaim)
- Broadcom: [best practices for software iSCSI networks](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-storage/configuring-iscsi-and-iser-adapters-and-storage-with-esxi/setting-up-network-for-iscsi-and-iser-with-esxi/best-practices-for-configuring-networking-with-software-iscsi.html)

## See also

- [Sessions](../sessions/index.md)
- [FC Paths](../../fibre-channel/paths/index.md)
