---
tags:
  - internals
  - vmware
description: "vSphere HA uses slot-based or percentage-based admission control to guarantee capacity for VM restarts after host failure. Restart priority, network..."
---
# HA Deep Dive

<div class="kb-summary">
vSphere HA uses slot-based or percentage-based admission control to guarantee capacity for VM restarts after host failure. Restart priority, network isolation response, and APD/PDL handling are configurable per cluster.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
direction: down

a: "Primary host stops getting\nnetwork heartbeats from a host" {shape: rectangle}
p: "Does the host answer\npings or datastore heartbeats?" {shape: diamond}
f: "Host has failed" {shape: rectangle}
r: "Restart its VMs on other hosts\nin priority order" {shape: rectangle}
q: "Has the host declared\nitself isolated?" {shape: diamond}
i: "It applies the isolation response\nleave on, shut down or power off" {shape: rectangle}
w: "Network partition\nkeep watching its VMs" {shape: rectangle}

a -> p
p -> f: "No"
f -> r
p -> q: "Yes"
q -> i: "Yes"
i -> r: "if its VMs power off"
q -> w: "No"
```

## Slot-Based Admission Control

A **slot** is a block of CPU and memory big enough for any powered-on VM in the cluster. HA works it out from the highest reservations. A VM with no CPU reservation counts as 32 MHz. See [Slot Policy Admission Control](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/vsphere-ha-admission-control/slot-policy-admission-control.html).

**Slot size:**

```text
CPU slot size    = largest CPU reservation of any powered-on VM (32 MHz if a VM has none)
Memory slot size = largest (memory reservation + memory overhead) of any powered-on VM
```

ESXi works out the memory overhead for each VM, mainly from its vCPU count and memory size.

**Available slots per host:**

```text
CPU slots per host    = floor(host total CPU MHz / CPU slot size)
Memory slots per host = floor(host total memory MB / memory slot size)
Slots per host        = min(CPU slots per host, memory slots per host)
```

**Cluster available slots:**

```text
Total slots = sum of slots across all hosts
Failover slots reserved = slots on N largest hosts (where N = configured failover host count)
Available slots = total slots − failover slots reserved
```

### Slot Math Worked Example

Cluster: 4 hosts × 32 GHz CPU, 256 GB RAM each. 100 VMs; largest CPU reservation = 2000 MHz; largest VM memory overhead = 250 MB; no memory reservations set.

```text
CPU slot size  = 2000 MHz
Mem slot size  = 0 MB + 250 MB (overhead) = 250 MB

CPU slots per host  = floor(32,000 / 2000) = 16
Mem slots per host  = floor(256,000 / 250) = 1024
Slots per host      = min(16, 1024) = 16   ← CPU-constrained

Total slots         = 4 × 16 = 64
Failover (1 host)   = 16
Available slots     = 64 − 16 = 48
```

Only 48 slots can be used, so with this policy the cluster won't let you power on a 49th VM. To fix it, lower the largest CPU reservation, set a fixed slot size, or use percentage-based admission control.

## Resource Fragmentation Problem

If a single VM has a disproportionately large CPU reservation (e.g., 8000 MHz for a database VM), the slot size bloats across the entire cluster:

```text
CPU slot = 8000 MHz
CPU slots per 32 GHz host = floor(32,000 / 8000) = 4 per host
4 hosts × 4 slots = 16 total slots
Failover (1 host) = 4
Available = 12 slots for 100 VMs → immediate admission control failure
```

**Resolution options:**
- Use percentage-based admission control (avoids slot fragmentation entirely).
- Remove the large reservation and rely on shares/limits instead.
- Set a fixed slot size. A large VM then uses several slots instead of making every slot bigger.

## Admission Control Policies

| Policy | Mechanism | Best for |
|--------|-----------|----------|
| Cluster resource percentage | Reserve X% of cluster CPU and memory | Most clusters; avoids slot fragmentation |
| Slot-based | Slot calculation as above | Homogeneous clusters with consistent reservations |
| Dedicated failover hosts | Specific hosts reserved exclusively for failover | Compliance requirements; DR standby hosts |
| Disabled | No admission control | Dev/test only; production not recommended |

**Percentage policy**: HA computes cluster totals, subtracts the configured percentage, and uses the remainder as the usable pool. No slot calculation. It suits clusters where VM sizes and reservations differ a lot.

**Admission control doesn't guarantee speed.** It uses reservations, not actual use, so VMs without reservations can restart and still be slow. It stops actions such as powering on a VM or raising a reservation. It doesn't power off VMs that are already running.

## HA Restart Priority

When HA restarts VMs after a host failure, it processes VMs in priority order:

| Priority | Label | Behavior |
|----------|-------|----------|
| 0 | Disabled | HA does not restart this VM |
| 1 | Lowest | Last to be restarted |
| 2 | Low | After medium and high |
| 3 | Medium (default) | Standard restart ordering |
| 4 | High | Restarted before medium and low |
| 5 | Highest | First to be restarted; used for critical infra VMs |

**Restart ordering with dependencies:**
Create VM groups under **Configure → VM/Host Groups**, then add a rule of type **Virtual Machines to Virtual Machines** under **VM/Host Rules**. HA then waits until the first group is ready before it restarts the second ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/how-vsphere-ha-works/determining-responses-to-host-issues.html)). Use this for: database before application server, AD before file server.

**What happens for each VM:**

1. The primary host looks for a host that can run the VM. That host must reach the VM's files, be compatible with it, and have enough unreserved CPU and memory.
2. If it finds one, it restarts the VM there.
3. If it finds none, it reports that there aren't enough resources and tries again when something in the cluster changes.
4. It moves to the next priority level when the restart condition is met.

**Restart conditions:**

| Condition | HA moves on when | Good for |
|-----------|------------------|----------|
| Resources allocated (default) | A host has been found for the VM | Speed, when the order isn't important |
| Powered on | The VM is powered on | A loose order |
| Guest heartbeats detected | VMware Tools is running in the VM | Databases that must start before applications |
| App heartbeats detected | The application reports that it's running | Applications that support it |

**The default doesn't wait for a VM to finish starting.** If one VM needs another, choose **Guest heartbeats detected**. The VMs need VMware Tools for that.

Sources: [Determining Responses to Host Issues](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/how-vsphere-ha-works/determining-responses-to-host-issues.html), [Broadcom KB 408683](https://knowledge.broadcom.com/external/article/408683/setting-virtual-machine-start-order-with.html) and [Yellow Bricks](https://www.yellow-bricks.com/2018/04/04/vsphere-ha-restart-priority).

## Network Isolation Response

A host becomes **isolated** when it loses management network connectivity to all other hosts but is still running VMs.

| Isolation response | Behavior | Recommended use |
|--------------------|----------|----------------|
| Leave powered on (default) | VMs continue running on isolated host | Preferred; avoids double-restart if network recovers |
| Power off | VMs immediately powered off | Use when storage path loss accompanies isolation |
| Shut down (graceful) | VMware Tools-initiated guest shutdown | Use when data integrity on shutdown matters |

HA uses **datastore heartbeats** as a secondary isolation detection mechanism. If a host loses the management network but still writes to a heartbeat datastore, the primary host treats it as isolated or partitioned, not failed, and keeps watching its VMs. If network heartbeats, pings and datastore heartbeats have all stopped, the host has failed and its VMs are restarted. See [Host Failure Types](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/how-vsphere-ha-works/host-failure-types-and-detection.html).

## APD vs PDL

A host can lose its storage in two ways. The HA feature that handles them is called **VM Component Protection (VMCP)**.

| State | Meaning | What HA can do |
|-------|---------|----------------|
| PDL (Permanent Device Loss) | The storage says the device is gone for good | Power off the VMs and restart them on another host, without waiting |
| APD (All Paths Down) | The storage doesn't answer, and it might come back | Wait first, then power off the VMs and restart them on another host |

**How long HA waits for APD, with default settings:**

1. The host waits 140 seconds (`Misc.APDTimeout`).
2. HA waits another 3 minutes (**Response delay**).
3. If the storage is still gone, HA acts. That's **about 5 minutes and 20 seconds** in total.

**To set it:** select the cluster, then **Configure → vSphere Availability → Edit → Failures and Responses**. Open **Datastore with PDL** or **Datastore with APD**.

| Choice | PDL | APD |
|--------|-----|-----|
| Disabled | Yes | Yes |
| Issue events (only report it) | Yes | Yes |
| Power off and restart VMs | Yes | Conservative or Aggressive |

Both APD choices first look for a host that can run the VM. They differ only when no such host is found: **Aggressive** powers the VM off anyway if the cluster network is partitioned, and **Conservative** leaves it running.

Sources: [Configure VMCP Responses](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/configuring-cluster-settings/configuring-responses-to-failures/configure-vmcp-responses.html), [Broadcom KB 414574](https://knowledge.broadcom.com/external/article/414574/delay-for-failure-response-setting-for-d.html) and [KB 324862](https://knowledge.broadcom.com/external/article/324862/behavior-of-vsphere-ha-vm-component-prot.html).

## HA Events and Triggers Reference

| Event | Trigger | HA action |
|-------|---------|-----------|
| Host failure | FDM loses heartbeat from host; no datastore heartbeat | Restart all VMs from failed host |
| Host isolation | Management network lost; datastore heartbeat present | Apply isolation response per policy |
| Network partition | Management network splits the hosts into groups that can't reach each other | Each partition has its own primary host; there is no majority vote. Fix the partition quickly, because [VM protection is reduced](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/how-vsphere-ha-works/network-partitions.html) |
| VM failure | VMware Tools heartbeat lost; VM OS crashed | Restart VM if VM monitoring enabled |
| APD | Storage still missing after 140 seconds plus the response delay | Whatever is set for **Datastore with APD** |
| PDL | Storage reports that the device is gone | Whatever is set for **Datastore with PDL** |
| Not enough capacity | Too few resources on the remaining hosts | Some VMs may not restart; VMs with a higher priority go first |

---

## See also

- [DRS Mechanics — Internals](../drs-mechanics/)
- [Cluster Services — Internals](../cluster-services/)
- [Scenarios — VM Inaccessible / HA Failover](../../topics/scenarios/vm-inaccessible-ha-failover/)
