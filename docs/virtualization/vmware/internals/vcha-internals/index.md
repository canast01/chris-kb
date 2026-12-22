---
tags:
  - internals
  - vmware
description: "vCenter High Availability (VCHA) deploys three vCenter instances — active, passive, and witness — with database replication over a private HA network..."
---
# vCenter HA Internals

<div class="kb-summary">
vCenter High Availability (VCHA) deploys three vCenter instances — active, passive, and witness — with database replication over a private HA network. Failover is automatic, but vCenter is down until its services start, and it only works while the cluster is healthy.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
direction: down

a: "Active node\nruns vCenter" {shape: rectangle}
p: "Passive node\nready to take over" {shape: rectangle}
w: "Witness node\nquorum only" {shape: rectangle}

a -> p: "database replication"
a -> p: "file copy (rsync over SSH)"
a -> w: "heartbeat"
p -> w: "heartbeat"
```

## 3-Node Topology

VCHA requires exactly three participants. Each runs as a separate VCSA VM.

| Node | Role | NIC requirement |
|------|------|-----------------|
| Active | Serves all management traffic; vCenter API and UI | Management NIC + HA NIC |
| Passive | Receives continuous DB replication; takes over on active failure | Management NIC + HA NIC |
| Witness | Provides quorum only | HA NIC only (set to 1 vCPU and 1 GB of memory) |

Clients always connect to the active node. By default, the passive node takes over the same management address and host name when it becomes active. If you give it a different management IP, DNS must point the vCenter name to it during a failover ([Broadcom KB 344909](https://knowledge.broadcom.com/external/article/344909/deploying-vcenter-high-availability-with.html)).

## State Synchronisation

The active node sends two kinds of data to the passive node over the private HA network:

- **Database:** vCenter's PostgreSQL database is replicated.
- **Files:** configuration files are copied with `rsync`, which uses SSH.

**Keep SSH on.** Broadcom recommends this while vCenter HA is in use. With SSH off, the cluster goes out of sync when `rsync` is next needed, such as after a failover or a settings change.

**Private HA network requirements:**

- A different subnet from the management network
- At least 1 Gbps
- Less than 10 ms of latency between all three nodes
- No WAN link: Broadcom doesn't support one

Sources: [Availability of vCenter Server](https://www.vmware.com/docs/availability-of-vcenter-server) and the [vCenter HA FAQ](https://knowledge.broadcom.com/external/article/313528/faq-vcenter-high-availability.html).

## Failover Trigger and Sequence

The three nodes check each other with heartbeats over the HA network. If the active node or its host fails:

1. The passive node becomes the new active node.
2. vCenter services start on it. **This isn't instant.** vCenter is unavailable until they're running.
3. When the failed node recovers, it rejoins as the new passive node.

VMware's paper gives no fixed failover time. Measure it in a planned test and use your own figure. Source: [Availability of vCenter Server](https://www.vmware.com/docs/availability-of-vcenter-server).

## What Happens When a Node Fails

A failover needs a healthy cluster. The witness is there so that two nodes can still agree when the third is lost.

| Problem | Result |
|---------|--------|
| Active node fails | The passive node takes over automatically. The cluster is degraded until the failed node is back and in sync |
| Passive node fails | vCenter keeps running, but no failover is possible |
| Witness fails | vCenter keeps running and still replicates, but no failover is possible |
| Database replication fails | The cluster is degraded. vCenter keeps running and keeps trying to sync |
| Active node is cut off from the network | The passive node takes over |
| Active **and** passive nodes are both cut off | The active node shuts down, so **vCenter is unavailable** |

**A degraded cluster can't fail over**, so treat it as urgent even though vCenter still works.

Sources: [Troubleshooting a Degraded vCenter HA Cluster](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/vsphere-availability/vcenter-server-high-availability/troubleshoot-your-vcenter-ha-environment/recovering-from-a-degraded-cluster.html) and [Understanding causes of failover](https://knowledge.broadcom.com/external/article/318740/understanding-causes-of-failover-in-a-vc.html).

## vCenter HA vs Recovery Options

| Capability | VCHA | vCenter restore from backup |
|------------|------|-----------------------------|
| RTO | Automatic; test it to get your own figure | Hours (manual restore) |
| RPO | Depends on replication being in sync | Age of last backup |
| Topology | 3 VMs, dedicated HA network | Single VCSA |
| Use case | Active/passive HA for management plane | DR site recovery or full rebuild |

**vCenter HA doesn't replace backups.** Broadcom says it isn't designed as a disaster recovery solution, so keep tested vCenter backups as well.

## VCHA Requirements

| Requirement | Specification |
|-------------|--------------|
| License | One vCenter Server Standard license covers all three nodes |
| vCenter size | Small (4 vCPU, 16 GB of memory) or larger. Don't use Tiny in production |
| ESXi hosts | At least three strongly recommended, so each node runs on its own host |
| Witness size | 1 vCPU and 1 GB of memory; storage isn't reduced |
| HA network | A different subnet from management, static IP addresses, less than 10 ms of latency, at least 1 Gbps, no WAN |
| Ports between the nodes | TCP 22, TCP 5432, and TCP and UDP 8182 |
| Storage | VMFS, NFS and vSAN datastores are supported |

Sources: [vCenter HA Hardware and Software Requirements](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-availability/vcenter-server-high-availability/plan-the-vcenter-ha-deployment/vcenter-ha-hardware-and-software-requirements.html) and [Broadcom KB 344909](https://knowledge.broadcom.com/external/article/344909/deploying-vcenter-high-availability-with.html).

## Procedure: Initiate Manual Failover

**Via vSphere Client UI:**

1. Log in to the active vCenter as an SSO administrator.
2. Select the vCenter Server in the inventory, then **Configure → Settings → vCenter HA** ([Broadcom's steps](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/vcenter-server-high-availability/manage-your-vcenter-ha-cluster/initiate-a-failover.html)).
3. Confirm status shows "Healthy" with passive "In Sync".
4. Check that all three copies are healthy and in sync, and that a backup has passed a test restore. Get approval, make sure nothing else is changing, and have support contacts ready. Only then, click **Initiate Failover**. **If anything is wrong, stop.**
5. Confirm the dialog warning that management plane will be briefly unavailable.
6. Passive promotes; reconnect the vSphere Client to the vCenter name once the services have started.

**Don't use an API command that hasn't been checked:**


!!! danger "Failover API command removed"
    The old command started a failover. It used a different API action from another page, and **we haven't confirmed either one**. **If a failover was started, or both copies may be active, contact the VMware team and Broadcom support immediately.** Say what was run and when. **Don't start another failover, fail back, or restart, turn on or turn off any vCenter copy or the witness.** Don't remove or rebuild vCenter HA. Pause vCenter changes and automation with their owners, but leave running VMs alone. Keep every copy, log and backup. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Don't send a failover request again to see if it worked.** It could start another change.

**Post-failover validation:**

1. Check that the vSphere Client opens on the vCenter name.
2. Check **Configure → Settings → vCenter HA**. The original active node should now be the passive node.
3. Wait until the cluster is healthy and in sync again. Until then, it can't fail over.
4. Run `vCenter Server → Monitor → Tasks` to confirm no stuck tasks from the failover window.

---

## See also

- [Scenarios — vCenter HA Failover](../../topics/scenarios/vcenter-ha-failover/)
- [vCenter — Operations](../../products/vcenter/operations/)
- [HA Deep Dive — Internals](../ha-deep-dive/)
