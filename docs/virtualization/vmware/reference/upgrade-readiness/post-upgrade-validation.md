---
tags:
  - upgrade
  - vmware
  - reference
description: "Checks after a VMware upgrade: compare with before, vCenter, hosts, vSAN, NSX, backup and applications, with commands that only read."
---
# VMware — After the Upgrade

<div class="kb-summary">
Prove that everything works, and not only that it has the new version.

*Applies to: vSphere 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Platform:\nvCenter, hosts, vSAN, NSX"
b: "Services:\nbackup, monitoring"
c: "Applications:\nask the owners"
d: "Close the change"
a -> b -> c -> d
```

## Compare with before

The best check is a list from **before** the upgrade. Save it on the day, with PowerCLI:

```powershell
Get-VM | Select-Object Name, PowerState | Export-Csv before-vms.csv -NoTypeInformation
Get-VMHost | Select-Object Name, ConnectionState, Version, Build | Export-Csv before-hosts.csv -NoTypeInformation
```

Afterwards, show only what changed:

```powershell
$now = Get-VM | Select-Object Name, PowerState | ConvertTo-Csv -NoTypeInformation | ConvertFrom-Csv
Compare-Object (Import-Csv before-vms.csv) $now -Property Name, PowerState
```

No output means no difference. `<=` is before, `=>` is now.

## vCenter and clusters

```powershell
$global:DefaultVIServer | Select-Object Name, Version, Build
Get-VMHost | Sort-Object Name | Select-Object Name, ConnectionState, Version, Build
Get-Cluster | Select-Object Name, HAEnabled, HAAdmissionControlEnabled, DrsEnabled, DrsAutomationLevel
```

- [ ] vCenter and **all** hosts show the new version, and are connected
- [ ] No host is still in maintenance mode
- [ ] HA, admission control and DRS are set **as before**. They're often switched off for the work and then forgotten
- [ ] Sign-in works with a normal domain account, not only with `administrator@vsphere.local`
- [ ] One test VM can move to another host
- [ ] No new alarms

## vSAN

On one host of the cluster:

```bash
esxcli vsan health cluster list                 # look for yellow and red
esxcli vsan debug resync summary get            # 0 left to copy
esxcli vsan debug object health summary get     # only "healthy" has numbers
```

## NSX

On a Manager:

```text
get cluster status
```

On each Edge node, in the VRF of the Tier-0 service router (`get logical-routers` shows its number):

```text
vrf 1
get bgp neighbor summary
```

- [ ] The cluster is `STABLE`, and the neighbours are `Established`
- [ ] Two VMs on **different hosts** reach each other, and the outside
- [ ] A firewall rule that should block still blocks

## VxRail

- [ ] The cluster's VxRail pages in the vSphere Client show the new version and no errors
- [ ] Dell's VxVerify has its own [check after an upgrade](https://www.dell.com/support/kbdoc/en-us/000021527/vxrail-how-to-run-vxverify)

## Around the platform

- [ ] **A backup of one VM works, and one file can be restored**
- [ ] A new file backup of vCenter and a new NSX backup exist. Old ones only fit the old version
- [ ] Monitoring and logs show new data from all hosts
- [ ] Replication and site recovery work, on both sites
- [ ] The application owners tested, and said so

## Before you close the change

- [ ] The new versions are in your inventory
- [ ] There's a date and a name for deleting [snapshots](../../topics/snapshot-impact/index.md) and the old vCenter
- [ ] There's a date for the [final steps](rollback-planning.md#steps-that-are-final): vSAN disk format, switch version, VM hardware
- [ ] The [review](upgrade-lessons-learned.md) is planned

Nothing here was run on a production system.

Sources: [A vCenter backup needs the same version](https://knowledge.broadcom.com/external/article/425740/message-the-restore-process-requires-tha.html), [NSX: the same](https://knowledge.broadcom.com/external/article/373896/troubleshooting-nsx-backup-and-restore-f.html), [Dell: VxVerify](https://www.dell.com/support/kbdoc/en-us/000021527/vxrail-how-to-run-vxverify).

## See also

- [Going Back](rollback-planning.md)
- [Lessons Learned](upgrade-lessons-learned.md)
