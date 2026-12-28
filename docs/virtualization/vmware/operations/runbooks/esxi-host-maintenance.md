---
tags:
  - esxi
  - operations
  - vmware
  - vsphere-8
description: "How to put an ESXi host into maintenance mode safely, including the vSAN options, and bring it back."
---
# ESXi Host Maintenance Mode Runbook

<div class="kb-summary">
Take one host out of use for patches or repairs, without stopping VMs.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

Maintenance mode **doesn't reboot** the host. It only moves work away and stops new VMs from starting there.

```d2
direction: down

a: "Cluster healthy?\nEnough free capacity?" {shape: diamond}
s: "Stop. Fix it first"
v: "vSAN: run the\nData Migration Pre-check"
e: "Enter maintenance mode\n1 host only"
w: "VMs move away"
m: "Do the work"
x: "Exit maintenance mode"
r: "Wait until vSAN\nresync is finished"
n: "Next host"

a -> s: no
a -> v: yes
v -> e -> w -> m -> x -> r -> n
```

## Before you begin

- **Approval:** a change ticket and an approved window
- **Access:** a vCenter account that can manage hosts, plus the server's remote console (iDRAC, iLO)
- **One host at a time,** unless your design allows more
- **Never start** while vSAN objects are resyncing or a host is already down

## Step 1: Check the cluster

- [ ] All hosts are **Connected**, with no red alarms
- [ ] The other hosts have enough CPU and memory for these VMs
- [ ] **Cluster → Configure → vSphere Availability**: HA can still handle a host failure with one host less
- [ ] **Cluster → Configure → VM Overrides**: VMs listed here may not move by themselves
- [ ] vMotion works. Move one VM by hand to test it

HA can stop the evacuation: DRS doesn't move VMs away if this would break the HA failover level. **Don't weaken HA to get past this.** Add capacity, or shut down VMs with their owners' approval.

## Step 2: vSAN only: choose what happens to the data

First run **Cluster → Monitor → vSAN → Data Migration Pre-check** for this host. Also check that **Resyncing Objects** is empty.

| Option | Use it for | Risk |
|---|---|---|
| **Ensure accessibility** (default) | Short work, such as a patch and reboot | Some data has fewer copies. **If another host or disk fails now, you can lose data** |
| **Full data migration** | Long work, or removing the host | Slow, and needs free capacity and enough hosts |
| **No data migration** | Rarely | VMs can become **inaccessible** |

A cluster with three hosts can only use *Ensure accessibility* ([vSAN 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsan/vsan/vmware-vsan-8-0.pdf)).

## Step 3: Enter maintenance mode

1. Right-click the host, then **Maintenance Mode → Enter Maintenance Mode**.
2. On vSAN, choose the option from step 2.
3. If DRS isn't fully automated, open **Cluster → Monitor → DRS → Recommendations** and apply them.
4. Wait. The host shows *Entering Maintenance Mode* until every running VM has moved or is off.

With PowerCLI, always name the vSAN option ([Set-VMHost reference](https://developer.broadcom.com/powercli/latest/vmware.vimautomation.core/commands/set-vmhost)):

```powershell
$h = Get-VMHost -Name '<host-fqdn>' -ErrorAction Stop
Set-VMHost -VMHost $h -State Maintenance -VsanDataMigrationMode EnsureAccessibility -WhatIf
# Check the host name in the output. Then run it again without -WhatIf
```

Without vSAN, leave `-VsanDataMigrationMode` out. The other values are `Full` and `NoDataMigration`.

```powershell
Get-VMHost -Name '<host-fqdn>' | Select-Object Name, ConnectionState
Get-VMHost -Name '<host-fqdn>' | Get-VM | Where-Object PowerState -eq 'PoweredOn'
```

The state must be `Maintenance`, and the second command must show nothing.

## Step 4: Do the work

For patches, let vSphere Lifecycle Manager do steps 3 to 5: **Cluster → Updates → Remediate**. Run its pre-check first.

## Step 5: Bring the host back

1. Right-click the host, then **Maintenance Mode → Exit Maintenance Mode**.
2. On vSAN, wait until **Resyncing Objects** is empty and Skyline Health is good.
3. Only then start with the next host.

## If it's stuck

| Problem | Do this |
|---|---|
| A VM doesn't move | Read the error in **Tasks**. Common causes: a connected ISO or USB device, a rule, local storage, a different CPU type |
| DRS moves nothing | Check that DRS is on, the VM overrides, and HA capacity |
| vSAN data move is slow or fails | Check the pre-check result and free space. Cancel with **Exit Maintenance Mode** if needed |

More: [Host Evacuation](host-evacuation.md).

## Verify

- [ ] The host is **Connected**, with the right version and no new alarms
- [ ] VMs run on it again
- [ ] Storage paths and network links are up
- [ ] vSAN has no resync and no unhealthy objects

## See also

- [Host Evacuation](host-evacuation.md)
- [Maintenance Window](maintenance-window.md)
- [ESXi procedures](../../products/esxi/operations/procedures.md)
- [Scenario: host maintenance and patching](../../topics/scenarios/host-maintenance-patching.md)
