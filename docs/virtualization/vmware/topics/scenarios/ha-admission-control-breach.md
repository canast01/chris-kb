---
tags:
  - scenarios
  - vmware
description: "The cluster has too little capacity left for vSphere HA: what admission control really blocks, how to choose which VMs run, and how to get back to safe."
---
# HA Admission Control Breach / Failover Storm

<div class="kb-summary">
Hosts have failed, and there isn't enough room left for all VMs. Choose what runs, and get capacity back.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

**Admission control doesn't stop HA.** It stops **you**: from starting VMs, moving them or raising their reservations when that would use up the reserve ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)).

HA itself checks something else. A host must have enough **unreserved** CPU and memory for the VM's reservation, a compatible host, and access to the VM's files.

```d2
direction: down

a: "Hosts failed"
b: "HA restarts VMs,\nhighest priority first"
c: "Enough unreserved\ncapacity?" {shape: diamond}
d: "VM starts"
e: "HA waits and\ntries again later"
f: "Bring a host back"
g: "Stop unimportant VMs"

a -> b
b -> c
c -> d: yes
c -> e: no
f -> c
g -> c
```

## Is it a warning or an outage?

| You see | Meaning |
|---|---|
| *Insufficient resources to satisfy vSphere HA failover level*, and all VMs run | A warning. The **next** failure may be a problem ([KB 396016](https://knowledge.broadcom.com/external/article/396016)) |
| You can't start a VM, but hosts look fine | Admission control protects the reserve |
| VMs are off after a failure, with *not enough resources* events | An outage. Continue below |
| All VMs run, but everything is slow | HA started them, but the hosts are overloaded. VMs without a reservation can start even on a full host |

## Step 1: What is off?

```powershell
Get-Cluster '<cluster>' | Get-VMHost | Select-Object Name, ConnectionState,
  @{N='MemoryFreeGB';E={[math]::Round($_.MemoryTotalGB - $_.MemoryUsageGB)}}

Get-Cluster '<cluster>' | Get-VM | Where-Object PowerState -eq 'PoweredOff' |
  Select-Object Name, MemoryGB, HARestartPriority | Sort-Object HARestartPriority
```

Not every VM in this list was running before. Compare it with the HA events: [how](vm-inaccessible-ha-failover.md#step-2-what-did-ha-do).

## Step 2: Decide what must run

1. Infrastructure: domain controllers, DNS, vCenter
2. Databases, then the applications that need them
3. Everything else

The business owners decide the order inside each group, not the VMware team.

## Step 3: Make room

From best to worst:

1. **Bring a host back.** Look at power, network and the remote console: [ESXi Host Failure](../../operations/runbooks/host-failure.md). When it joins, HA tries the waiting VMs again by itself.
2. **Shut down unimportant VMs,** with their owners' approval. Use the guest's shutdown, not power off.
3. **Move VMs to another cluster,** if storage and network allow it.
4. **Add a host** that is ready and compatible.

## Step 4: Only if you can't start a critical VM

If the host has room but vSphere refuses with an HA error, admission control is the reason.

!!! danger "Last choice, with approval"
    You can switch it off in **Cluster → Configure → vSphere Availability → Edit → Admission Control**. From then on, **nothing** guarantees that VMs restart after the next failure. Write down the old values, start only the critical VMs, and switch it back on the same day.

It doesn't create capacity. It only lets you use the reserve.

## Verify

- [ ] All critical VMs run, tested by their owners
- [ ] Failed hosts are back, or replaced
- [ ] Admission control is on, with the old values
- [ ] vSAN has finished rebuilding
- [ ] The HA warning is gone

## Prevent it

- **Admission control on,** with at least one host failure tolerated. It needs at least three hosts.
- **Restart priority** set for the important VMs. The values are *Disabled, Lowest, Low, Medium, High, Highest* ([Set-VM reference](https://developer.broadcom.com/powercli/latest/vmware.vimautomation.core/commands/set-vm)):

    ```powershell
    Set-VM -VM '<vm>' -HARestartPriority High -WhatIf
    ```

- **Restart order** for VMs that need each other: **VM/Host Rules**, type *Virtual Machines to Virtual Machines*.
- **Performance degradation VMs tolerate:** the default of 100% never warns. Choose a lower value.
- **Real use counts.** Admission control looks at reservations, not at used memory. Check that the VMs fit on one host less: [capacity planning](capacity-planning.md).
- With vSAN, reserve no fewer host failures here than the storage policy expects.

## See also

- [HA admission control](../ha-admission-control/index.md)
- [VM inaccessible / HA failover](vm-inaccessible-ha-failover.md)
- [Scenarios](index.md)
