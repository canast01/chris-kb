---
tags:
  - deployment
  - esxi
  - vmware
  - vsphere-8
search:
  boost: 1.5
description: "Install a new ESXi host step by step: check the server, install, set the network address, join vCenter, then network, storage and security."
---
# ESXi Host Deployment

<div class="kb-summary">
From an empty server to a host in the cluster, in six steps. Each step links to the details.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Check the server"
b: "2. Install ESXi"
c: "3. Address, name, time"
v: "4. Add it to vCenter,\nin maintenance mode"
n: "5. Network, storage,\nsecurity"
t: "6. Test, then use it"
a -> b -> c -> v -> n -> t
```

## Before you begin

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: How to Install & Configure VMware ESXi | Full Lab Setup + Real-World Guide](https://www.youtube.com/watch?v=gtlEhKQGd0k){ .md-button }
<!-- /video-link -->

- **Access:** the console of the server (iDRAC, iLO), and *Administrator* in vCenter
- **Ready:** IP addresses, VLANs, switch ports, a name in DNS, and a license
- **Wrong disk, data gone:** the installer erases the disk that you choose
- **Other servers:** VxRail has [its own way](../../../topics/scenarios/expand-vxrail-cluster.md). A replaced host: look at [backup and restore](../operations/backup-restore.md) first

## 1. Check the Server

| Check | Needed |
|---|---|
| Server, network cards, storage controller | In the [Broadcom Compatibility Guide](https://compatibilityguide.broadcom.com/), for **this** ESXi version |
| Firmware | The versions that the server maker lists for this ESXi |
| Memory | At least 8 GB, in practice much more |
| Start disk | At least 32 GB. Better: two mirrored SSD or M.2 disks, 128 GB or more. Only for this host |
| USB stick or SD card | Don't use one for a new host |

**In the setup of the server:**

| Setting | Value |
|---|---|
| Start mode | **UEFI** |
| Virtualization (VT-x or AMD-V), and NX/XD | On |
| VT-d or AMD IOMMU | On |
| Secure Boot and TPM 2.0 | **On, before you install** |
| Hyper-Threading | On |
| Power | *OS controlled*, or *Maximum performance* |
| Clock | **UTC** |

Secure Boot doesn't have to be off for the installation. If the installer doesn't start with it, check that the file is the original.

**In DNS:** make the name for both directions, then test it:

```bash
nslookup esxi-01.example.com
nslookup 10.0.10.11
```

Source: [Broadcom, hardware](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/esx-installation-and-setup/installing-and-setting-up-esxi/esxi-requirements/esxi-hardware-requirements.html).

## 2. Install ESXi

1. Download the image **of your server maker,** if there is one. It has the right drivers. Compare its checksum.
2. Attach it in the remote console as a virtual CD, and start from it.
3. If you can, disconnect the shared storage first. Then nobody can choose the wrong disk.
4. Press *Enter*, and accept the license with **F11**.
5. **Choose the disk by its size and model,** not by its place in the list. Press F1 for details. A disk with old data shows a warning.
6. Choose the keyboard, and enter a long root password. Save it in the password safe.
7. Press **F11**. Then remove the virtual CD, and restart.

!!! danger "Was this disk part of vSAN?"
    If you choose the cache disk of an old disk group, the installer erases the whole group.

For many servers, install over the network, or with a script. Source: [Broadcom, install](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/esx-installation-and-setup/installing-and-setting-up-esxi/installing-esxi/installing-esxi-interactively/install-esxi-interactivelly.html).

## 3. Address, Name and Time

On the yellow and grey screen, press **F2** → *Configure Management Network*:

- **Network adapters:** the right card, and a second one
- **VLAN:** the number, if the port isn't already in this VLAN
- **IPv4:** a static address, mask and gateway
- **DNS:** the servers, and the **full name,** such as `esxi-01.example.com`

Then choose *Test Management Network*. All answers must be *OK*.

Set the [time](../operations/host-settings.md#set-the-time) **before** you add the host to vCenter.

## 4. Add It to vCenter

Follow [Add a host to a cluster](../../../topics/scenarios/add-esxi-host-to-cluster.md). In short:

1. Cluster → **Add Hosts**. Use the full name, not the address.
2. Compare the thumbprint with the one on the screen of the host.
3. Keep the host in **maintenance mode** until step 6.

## 5. Network, Storage, Security

| Do this | Details |
|---|---|
| Distributed switch, one card at a time | [Move a host](../../vcenter/operations/clusters-and-network.md#make-a-distributed-switch) |
| Adapters for vMotion, vSAN and storage | [Network tasks](../operations/network.md#add-a-vmkernel-adapter) |
| Datastores | [Storage tasks](../operations/storage.md) |
| Log server | [Send logs](../operations/host-settings.md#send-logs-to-a-server) |
| The same version as the others | Cluster → Updates → *Check compliance*. [Update](../operations/install-upgrade.md) |
| SSH off, lockdown mode on | [Lockdown mode](../operations/host-settings.md#turn-on-lockdown-mode). **Read the warnings first** |
| License | vSphere Client → Administration → Licensing |

**Is there a TPM?** Then save the recovery key in the password safe. Without it, you can't start this installation after you replace the main board:

```bash
esxcli system settings encryption recovery list
```

Source: [Broadcom, recovery key](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/securing-the-esxi-configuration/managing-a-secure-esxi-configuration/list-the-contents-of-the-secure-esxi-configuration-recovery-key.html).

## 6. Test, Then Use It

Test each network to **another host,** not only to the gateway:

```bash
vmkping -I vmk1 <vmotion-address-of-other-host>
# Only if your network uses MTU 9000
vmkping -I vmk2 -d -s 8972 <vsan-address-of-other-host>
```

Then end maintenance mode, and move **one test machine** to the host and back.

## Verify

- [ ] The host is *Connected*, without warnings, and HA runs on it
- [ ] The time is right, and logs arrive on the log server
- [ ] It sees the same datastores and networks as the others
- [ ] Each network still works when you unplug one cable
- [ ] The cluster shows the same image on all hosts
- [ ] SSH is off
- [ ] Monitoring and the [configuration backup](../operations/backup-restore.md) include the host

## See also

- [ESXi — Design Standards](../architecture/design-standards.md)
- [ESXi — Health Checks](../operations/health-checks.md)
- [ESXi — Common Issues](../troubleshooting/common-issues.md)
