---
tags:
  - internals
  - vmware
description: "vCenter High Availability (VCHA) deploys three vCenter instances — active, passive, and witness — with database replication over a private HA network..."
---
# vCenter HA Internals

<div class="kb-summary">
vCenter High Availability (VCHA) deploys three vCenter instances — active, passive, and witness — with database replication over a private HA network. Failover is automatic, but vCenter is down until its services start, with split-brain prevention via the witness tie-breaker.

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

The three nodes share the same vCenter IP/FQDN via a virtual IP (cluster IP) owned by the active node. On failover, the passive node assumes this cluster IP.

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

## Split-Brain Prevention

The witness is the sole tie-breaker. Split-brain scenarios:

| Scenario | Outcome |
|----------|---------|
| Active unreachable, witness confirms → quorum | Passive promotes |
| Active unreachable, witness also unreachable | Passive does NOT promote; cluster goes read-only |
| Network partition: passive cannot reach active but witness sees active alive | Passive does NOT promote |
| Active and passive both claim active role | Witness vote determines the true active; loser powers off vCenter services |

This design prevents a split where both passive and original active serve API traffic simultaneously.

## vCenter HA vs Recovery Options

| Capability | VCHA | vCenter restore from backup |
|------------|------|-----------------------------|
| RTO | Automatic; test it to get your own figure | Hours (manual restore) |
| RPO | Depends on replication being in sync | Age of last backup |
| Topology | 3 VMs, dedicated HA network | Single VCSA |
| PSC model | Embedded PSC (vSphere 7+); separate PSC in 6.x required careful HA config | N/A |
| Use case | Active/passive HA for management plane | DR site recovery or full rebuild |

In vSphere 7.0+, the PSC is embedded in VCSA. In 6.x, VCHA required the PSC to be separately deployed and did not protect the PSC itself — a significant limitation removed in 7.0.

## VCHA Requirements

| Requirement | Specification |
|-------------|--------------|
| vCenter edition | Standard or higher (not Foundation/Essentials) |
| HA network | Dedicated port group; same vDS or separate vSS; not routed WAN |
| HA network bandwidth | 1 GbE minimum; 10 GbE recommended |
| Cluster placement | All 3 nodes can be on same ESXi cluster or cross-cluster (not cross-site for HA network) |
| Witness resource | 1 vCPU and 1 GB of memory; storage isn't reduced |
| Active/Passive resource | Same sizing as standalone vCenter (size based on inventory) |
| vSphere version | 6.5+ for initial VCHA; 7.0+ for embedded PSC support |
| Storage | Active and passive need same datastore access; witness needs separate datastore |

## Procedure: Initiate Manual Failover

**Via vSphere Client UI:**

1. Log in to the active vCenter as an SSO administrator.
2. Navigate to **Menu → Administration → vCenter HA**.
3. Confirm status shows "Healthy" with passive "In Sync".
4. Check that all three copies are healthy and in sync, and that a backup has passed a test restore. Get approval, make sure nothing else is changing, and have support contacts ready. Only then, click **Initiate Failover**. **If anything is wrong, stop.**
5. Confirm the dialog warning that management plane will be briefly unavailable.
6. Passive promotes; reconnect vSphere Client to the same cluster IP once the services have started.

**Don't use an API command that hasn't been checked:**


!!! danger "Failover API command removed"
    The old command started a failover. It used a different API action from another page, and **we haven't confirmed either one**. **If a failover was started, or both copies may be active, contact the VMware team and Broadcom support immediately.** Say what was run and when. **Don't start another failover, fail back, or restart, turn on or turn off any vCenter copy or the witness.** Don't remove or rebuild vCenter HA. Pause vCenter changes and automation with their owners, but leave running VMs alone. Keep every copy, log and backup. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Don't send a failover request again to see if it worked.** It could start another change.

**Post-failover validation:**

1. Verify vSphere Client accessible on cluster IP.
2. Check **Administration → vCenter HA** — original active should show as new passive.
3. Confirm DB replication status returns to "In Sync" (within 5–10 min after original active recovers).
4. Run `vCenter Server → Monitor → Tasks` to confirm no stuck tasks from the failover window.

---

## See also

- [Scenarios — vCenter HA Failover](../../topics/scenarios/vcenter-ha-failover/)
- [vCenter — Operations](../../products/vcenter/operations/)
- [HA Deep Dive — Internals](../ha-deep-dive/)
