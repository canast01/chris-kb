---
tags:
  - reference
  - vmware
description: "Example ESXi host build standard: boot device, network, security, updates and checks before use."
---
# Host Build Standard

<div class="kb-summary">
What every ESXi host must have before it runs VMs.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

!!! note "This is an example to adapt"
    Names, numbers and times here are **a starting point, not rules from Broadcom**. Change them to fit your organization, and write down who approved them. Facts from Broadcom have a link.

```d2
direction: down

a: "Hardware on\nBroadcom's list"
b: "Firmware, then ESXi"
c: "DNS, time, logs"
d: "Networks"
e: "Join in maintenance\nmode, then test"
f: "Use it"

a -> b -> c -> d -> e -> f
```

## Hardware

- The server, network and storage cards are on Broadcom's **compatibility list** for your ESXi version
- Start ESXi from a **local disk**, best as a mirrored pair. Don't use an SD card or USB stick for a new host
- UEFI, Secure Boot and TPM 2.0 are on
- The firmware fits the ESXi version. **On VxRail, only VxRail Manager updates it**

## Networks

| Port | Use | MTU |
|---|---|---|
| `vmk0` | Management | 1500 |
| `vmk1` | vMotion | 1500 or 9000 |
| `vmk2` | vSAN or storage | 1500 or 9000 |
| `vmk10` and up | NSX tunnels. NSX creates them | At least 1600 |

**MTU 9000 is a choice, not a must**, for vMotion and vSAN. But it must be the same on the whole path: host, switch and the other host. Test it with a [large packet](../quick-reference/command-cheat-sheets.md#network).

Use two network cards for each kind of traffic, connected to two switches.

## Security

| Setting | Example |
|---|---|
| Lockdown mode | Normal |
| SSH and ESXi Shell | Off |
| Logs | Sent to a log server |
| Time | At least 2 sources. The same ones as vCenter |
| `root` password | In the vault, different for each host |

More: [ESXi hardening](../../products/esxi/security/hardening.md).

## Keep hosts the same

Use **one image for the cluster** in Lifecycle Manager. For settings, use **vSphere Configuration Profiles**. Host Profiles still work, but Broadcom has deprecated them in vSphere 9 ([Host Profiles page](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/host-profiles/what-are-vsphere-host-profiles.html)).

## Before you use it

- [ ] Name works in DNS, both ways
- [ ] The time is right
- [ ] Same build as the other hosts
- [ ] It sees all datastores, with all paths
- [ ] vMotion works in both directions
- [ ] Logs arrive on the log server
- [ ] No hardware warnings
- [ ] License, monitoring and inventory are done

Steps: [Add an ESXi host](../../topics/scenarios/add-esxi-host-to-cluster.md).
