---
tags:
  - troubleshooting
  - esxi
  - vmware
description: "Real ESXi faults from Broadcom articles and release notes, with affected versions and fixes."
---
# ESXi — Known Issues

<div class="kb-summary">
Faults that Broadcom has confirmed, with the versions and the fix. Each one links to its source.

*Applies to: ESX 9.x (VCF/VVF 9) and ESXi 8.0 U3 (support ends 2027-10-11)*
</div>

## Before you begin

- **Find your build:** `esxcli system version get`
- **Compare it** with the versions below. Letters count: 8.0 U3e is older than 8.0 U3i
- This list is short on purpose. For everything else, search the [Broadcom knowledge base](https://knowledge.broadcom.com/) for the exact message

## Purple Screen

The host stops with a purple screen. **Take a photo of it first.** Then restart the host, and save the [support bundle](diagnostics.md).

| The screen shows | Affected | Fixed in |
|---|---|---|
| `PF Exception 14 in world ... vmnic#-pollW` during vMotion or snapshots | 8.0 U3i, 9.0 | 8.0 U3j, 9.1: [KB 434303](https://knowledge.broadcom.com/external/article/434303) |
| `NMI IPI: Panic requested by another PCPU`, with `iscsi-rx-world` | 8.0 U3 | 8.0 U3i: [KB 403884](https://knowledge.broadcom.com/external/article/403884) |
| `PF Exception 14 in world nvmetcp_help` | 8.0 | 8.0 U3i, 9.0: [KB 403426](https://knowledge.broadcom.com/external/article/403426) |
| `GP Exception 13` with `memhwcounter`, on HPE servers after the update to 8.0 U3 | 8.0 U3 | 8.0 U3e: [KB 375179](https://knowledge.broadcom.com/external/article/375179) |
| A crash when you install on a Micron 7500 or Intel D5-P5336 disk | 8.0 U2 and later | Turn off UNMAP for this disk first: [release notes](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/release-notes/esxi-update-and-patch-release-notes/vsphere-esxi-803-release-notes.html) |

## Network Cards

| What happens | Cards | Fixed in |
|---|---|---|
| The link goes down, or the host crashes, with `nmlx5_QueryNicVportContext` | Mellanox, NVIDIA | 8.0 U3e. In 9.0 it's fixed: [KB 391836](https://knowledge.broadcom.com/external/article/391836) |
| Timeouts when sending, then no network or a crash | Broadcom, with `bnxtnet` before version 234 | Firmware 234.1.128.0 with driver 234.0.159 or later: [KB 427648](https://knowledge.broadcom.com/external/article/427648) |
| The installer finds no network card | Broadcom BCM57608 in Dell servers | New firmware for the card: [KB 442317](https://knowledge.broadcom.com/external/article/442317) |
| After the upgrade to 9.x, the card is gone | QLogic BCM57810, and other old cards | No fix. Replace the card **before** the upgrade: [KB 442745](https://knowledge.broadcom.com/external/article/442745) |

## Upgrade

| What happens | Why | What to do |
|---|---|---|
| Storage or network is missing after the upgrade to 9.x | The driver for old hardware was removed | Check your cards first: [KB 391170](https://knowledge.broadcom.com/external/article/391170) |
| 8.0 U3i can't go to 9.0.2.0 | 8.0 U3i is newer | Choose a newer 9.x: [KB 457561](https://knowledge.broadcom.com/external/article/457561) |
| Baselines don't work any more | Removed in 9.0 | Use an image: [KB 379388](https://knowledge.broadcom.com/external/article/379388) |
| You can't go back with Shift+R | Something else was installed after the update | Install again: [KB 376175](https://knowledge.broadcom.com/external/article/376175) |

## Often Taken for a Fault

| What you see | Real cause |
|---|---|
| vMotion stops in the middle | Different packet size (MTU) on the way |
| `signature check failed` when you install a driver | Secure Boot or the acceptance level blocks it. Get a signed driver. **Don't switch Secure Boot off** |
| An update never empties the host | A virtual machine can't move. See [What stops it](../operations/install-upgrade.md#update-a-cluster) |
| `CPU Ready` is high | Too many virtual CPUs. See [Common Issues](common-issues.md#high-cpu-ready-time) |

## See also

- [ESXi — Common Issues](common-issues.md)
- [ESXi — Escalation](escalation.md)
- [vCenter — Known Issues](../../vcenter/troubleshooting/known-issues.md)
- [vSAN — Known Issues](../../vsan/troubleshooting/known-issues.md)
