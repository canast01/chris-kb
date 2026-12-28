---
tags:
  - operations
description: "How to move every VM off an ESXi host, and what to do with VMs that do not move."
---
# Host Evacuation Runbook

<div class="kb-summary">
Move all VMs off one host, including the ones that DRS leaves behind.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

This page is about **moving the VMs**. For the whole maintenance job, see [ESXi Host Maintenance](esxi-host-maintenance.md). If the host has already failed, see [ESXi Host Failure](host-failure.md).

```d2
direction: down

h: "Host to empty"
d: "DRS fully automated?" {shape: diamond}
a: "Enter maintenance mode.\nDRS moves the VMs"
r: "Apply the DRS\nrecommendations, or\nmigrate by hand"
l: "VMs left?" {shape: diamond}
f: "Find the reason\nfor each VM"
o: "Host is empty"

h -> d
d -> a: yes
d -> r: no
a -> l
r -> l
l -> f: yes
f -> l
l -> o: no
```

## Before you begin

- **Capacity:** the other hosts must have room for these VMs
- **Access:** a vCenter account that can migrate VMs and manage hosts
- **vSAN:** choose the data option first: [table](esxi-host-maintenance.md#step-2-vsan-only-choose-what-happens-to-the-data)
- **Tell the owners** of VMs that must be shut down

## Step 1: List the VMs

Save this list. You need it to check the result.

```powershell
Get-VMHost -Name '<host-fqdn>' | Get-VM |
  Select-Object Name, PowerState, NumCpu, MemoryGB |
  Sort-Object PowerState, Name | Export-Csv .\before-evacuation.csv -NoTypeInformation
```

## Step 2: Move them

- **DRS fully automated:** enter [maintenance mode](esxi-host-maintenance.md#step-3-enter-maintenance-mode). DRS moves the running VMs.
- **DRS manual or partly automated:** apply the recommendations in **Cluster → Monitor → DRS → Recommendations**.
- **No DRS:** right-click each VM, then **Migrate**.

To move VMs that are off too, select **Move powered-off and suspended virtual machines to other hosts in the cluster**.

## Step 3: VMs that stay

| Reason | What to do |
|---|---|
| CD-ROM or USB device of the host is connected | Disconnect it |
| VM is on local storage | Move the storage too, or shut the VM down |
| *Must* rule ties it to this host | Ask the owner of the rule. Change it only with approval, then change it back |
| Passthrough device (PCI) | Shut the VM down, with approval |
| Not enough capacity, or HA would be broken | Free capacity. Don't switch off HA |
| Network or datastore is missing on the other host | Fix the other host first |

vCLS VMs belong to vSphere. Leave them alone, vCenter handles them.

## Verify

- [ ] No running VM is on the host
- [ ] Every VM in your list runs on another host
- [ ] The VMs answer on the network
- [ ] HA is on, with no capacity warning
- [ ] vSAN: no inaccessible objects

Source: "Place a Host in Maintenance Mode" in the [vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf).

## See also

- [ESXi Host Maintenance](esxi-host-maintenance.md)
- [ESXi Host Failure](host-failure.md)
- [Scenario: vMotion fails](../../topics/scenarios/vmotion-failing.md)
