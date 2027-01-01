---
tags:
  - architecture
  - esxi
  - vmware
  - vsphere-8
description: "How ESXi works: how it shares processor and memory between VMs, how it starts, and what HA and DRS do in a cluster."
---
# ESXi — How It Works

<div class="kb-summary">
How ESXi works: how it shares processor and memory between VMs, how it starts, and what HA and DRS do in a cluster.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

ESXi is installed on the server itself, without Windows or Linux below it. From version 9 its name is **ESX**.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
vm: "Your VMs"
k: "VMkernel: shares processor,\nmemory, network and disks"
hw: "The server"
a: "hostd and vpxa:\ntake orders from you\nand from vCenter"
vm -> k
a -> k
k -> hw
```

| Part | What it does |
|---|---|
| VMkernel | The core. Decides which VM gets the processor, memory, network and disks |
| `hostd` | Takes orders from the host's own web page, from scripts and from vCenter's agent |
| `vpxa` | vCenter's agent on the host |
| `fdm` | The agent of vSphere HA |

**VMs keep running when `hostd`, `vpxa` or vCenter stop.** You just can't manage them for a while.

## Processor

Each virtual processor waits for its turn on a real one. In `esxtop`, press `c`:

| Value | What it means | What to do when it's high |
|---|---|---|
| `%RDY` | The VM is ready, but waits for a processor | Move VMs away, or give big VMs fewer processors |
| `%CSTP` | A VM with several processors waits until they can go on together | Give **this** VM fewer processors |
| `%MLMTD` | The VM waits because of a **limit** that someone set | Remove the limit |

- **NUMA:** a VM is fastest when it fits into one processor socket and the memory next to it.
- **Reservation:** an amount that the VM always gets. Use it only when needed.
- **Limit:** leave it at *Unlimited*. A forgotten limit makes a VM slow, even on an empty host.

## Memory

When memory gets short, ESXi takes some back. The later steps are slower for the VMs:

| Way | What happens | How bad |
|---|---|---|
| Page sharing | Equal parts of memory are kept once. By default only **inside one VM**, not between VMs | You don't notice it |
| Ballooning | A driver from VMware Tools asks the guest system to give memory back | Small to medium |
| Compression | ESXi makes parts smaller, so it needn't write them to disk | Medium |
| Swap | ESXi writes the VM's memory to disk | **Bad. The VM gets very slow** |

In `esxtop`, press `m`. `MCTLSZ` is the balloon. `SWR/s` above 0 means that a VM is reading from swap **now**. More in [Resource Management](../../../internals/vsphere-resource-management/index.md).

Sources: Broadcom on [taking memory back](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-1/vsphere-resource-management/administering-memory-resources/memory-reclamation.html), [page sharing](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-resource-management/administering-memory-resources/sharing-memory-across-virtual-machines.html) and [compression](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/vsphere-resource-management/administering-memory-resources/memory-compression.html).

## How It Starts

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
u: "Server firmware (UEFI)\nchecks the boot loader"
b: "Boot loader checks\nand loads the VMkernel"
v: "Each software package\n(VIB) is checked"
h: "hostd and vpxa start.\nvCenter sees the host"
u -> b
b -> v
v -> h
```

The checks only happen with **Secure Boot** on. A package without a valid signature then stops the host with a purple screen. So check the packages first, before you turn it on ([example](https://knowledge.broadcom.com/external/article/408122/esxi-psod-when-uefi-secure-boot-is-enabl.html)). Source: [Secure Boot for ESXi](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/uefi-secure-boot-for-esxi-hosts.html).

**The host keeps the version before.** After a bad update, press **Shift+R** while the first progress bar loads. It goes back **one** step only, and it's permanent. Read [Broadcom's steps](https://knowledge.broadcom.com/external/article/316592/how-to-rollback-an-esxi-host-to-a-previous.html) first.

## The Start Disk

| Disk | Use it? |
|---|---|
| SSD or NVMe in the server, best two as a mirror (RAID 1) | **Yes** |
| A LUN on the SAN | Yes. One for each host, never shared |
| SD card or USB stick | **Not for a new host.** They wear out. Deprecated in 9.1, and the next major version drops them |

| Size | ESXi 8 | ESX 9 |
|---|---|---|
| At least | 32 GB | 32 GB in the manual, **128 GB** in Broadcom's newer advice |
| Better | 128 GB | 128 GB or more |

An old disk of 8 GB can still be *upgraded* to version 8. Below 8 GB, the upgrade to 9 is blocked. Sources: needs of [8.0](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/esx-installation-and-setup/installing-and-setting-up-esxi/esxi-requirements/esxi-hardware-requirements.html) and [9.0](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/esx-installation-and-setup/installing-and-setting-up-esxi/esxi-requirements/esxi-hardware-requirements.html), and [SD and USB](https://knowledge.broadcom.com/external/article/317631/sd-cardusb-boot-device-revised-guidance.html).

See which disk a host started from:

```bash
esxcli system boot device get
```

## In a Cluster: HA and DRS

| | vSphere HA | DRS |
|---|---|---|
| What for | A host **fails** | A host is **too busy** |
| What it does | Starts its VMs again on other hosts. They are off for some minutes | Moves running VMs with vMotion. Nobody notices |
| When vCenter is down | **Still works.** The hosts watch each other | Stops |

Don't mix up **vSphere HA** and **vCenter HA**. vCenter HA only protects vCenter itself.

- **Keep room free:** *admission control* reserves space for the VMs of a failed host. Don't turn it off for good.
- **Host loses only its management network:** its VMs keep running by default. You can choose to shut them down and start them on another host.
- **Proactive HA:** empties a host when a part such as a power supply fails. It needs DRS.

More in [HA](../../../internals/ha-deep-dive/index.md) and [DRS](../../../internals/drs-mechanics/index.md).

## Same Settings on Every Host

**Host Profiles** copy the settings of one host to others, and show where a host differs. They are [deprecated in version 9](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/host-profiles/what-are-vsphere-host-profiles.html). For a new cluster, use **vSphere Configuration Profiles** instead. Steps for a host that differs: [Host Profile Drift](../../../topics/scenarios/host-profile-compliance-drift.md).

## Logs and Ports

| Log in `/var/log/` | Look here for |
|---|---|
| `vmkernel.log` | Disks, network, drivers |
| `vobd.log` | Short list of events, such as a lost disk path |
| `hostd.log` | Tasks on the host that fail |
| `vpxa.log` | Host is disconnected from vCenter |
| `fdm.log` | vSphere HA |

All ports are on the [Ports](ports.md) page.

## See also

- [Design Standards](design-standards.md)
- [Deploy a Host](../deploy/index.md)
- [Integrations](integrations.md)
- [Common Issues](../troubleshooting/common-issues.md)
