---
tags:
  - internals
  - vmware
description: "Since vSphere 7, DRS runs every minute and scores how well each VM runs on its host. Migrations are proposed or executed based on..."
---
# DRS Mechanics

<div class="kb-summary">
Since vSphere 7, DRS runs every minute and scores how well each VM runs on its host. Migrations are proposed or executed based on automation level and migration priority band. Predictive DRS extends this with Aria Operations forecasts.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
direction: down

a: "DRS runs\nevery minute (vSphere 7 and later)" {shape: rectangle}
b: "Work out the DRS score\nof each VM on its host" {shape: rectangle}
c: "Would another host be\nbetter, after the cost\nof moving?" {shape: diamond}
r: "Leave out hosts that\nbreak affinity rules" {shape: rectangle}
t: "Is the benefit enough\nfor the migration\nthreshold?" {shape: diamond}
e: "Automation\nlevel?" {shape: diamond}
f: "Move the VM with vMotion" {shape: rectangle}
g: "Show a recommendation\nfor an admin to approve" {shape: rectangle}
j: "Leave the VM where it is" {shape: rectangle}

a -> b
b -> r
r -> c
c -> j: "No"
c -> t: "Yes"
t -> j: "No"
t -> e: "Yes"
e -> f: "fully automated"
e -> g: "manual or partial"
```

## Imbalance Score Calculation

**This changed in vSphere 7:**

| | Before vSphere 7 | vSphere 7 and later |
|---|---|---|
| **How often** | Every 5 minutes | Every minute |
| **What it measures** | How evenly load is spread across hosts | How well each VM runs on its host (the VM DRS score) |
| **What it aims for** | Balanced hosts | VMs that get the resources they need |

DRS works out each VM's score on its current host and on other hosts, and favours the host with the best score. The score shows how efficiently the VM runs. **It isn't a health score**, so a low score doesn't prove something is wrong with the VM.

Sources: [DRS improvements in vSphere 7](https://core.vmware.com/resource/drs-improvements-vsphere-7), [A closer look at the VM DRS score](https://core.vmware.com/resource/closer-look-vm-drs-score) and [VMware's DRS performance paper](https://www.vmware.com/docs/drs-vsphere7-perf).

**Migration threshold:** level 1 is the most conservative and level 5 the most aggressive. The default is 3. A higher level lets DRS move VMs for smaller gains.

## Migration Priority Bands

Each DRS recommendation has a priority band that determines whether it executes automatically under "Partially Automated" mode.

| Priority Band | Label | Auto-execute (Partial)? | Description |
|---------------|-------|------------------------|-------------|
| 1 | Mandatory | Yes | Required to power on VM (no other host available) |
| 2 | High | Yes | High imbalance reduction benefit |
| 3 | Medium | No | Moderate benefit |
| 4 | Low | No | Minor benefit |
| 5 | Very Low | No | Negligible benefit |

Under **Fully Automated**, DRS executes all priority bands without confirmation. Under **Manual**, no band auto-executes — all appear as recommendations in the vSphere Client.

## Reservation vs Entitlement

DRS distinguishes between what a VM is *guaranteed* and what it is *entitled to receive*:

| Concept | Definition | DRS impact |
|---------|-----------|-----------|
| Reservation | Hard lower bound on CPU/memory — always guaranteed | Host must have sufficient unreserved capacity to admit VM |
| Limit | Hard upper bound — VM never exceeds this | Limits effective demand used in imbalance calculation |
| Share | Relative weight for CPU/memory contention | Determines entitlement when resources are contested |
| Entitlement | Computed fair allocation based on shares + reservation | DRS balances actual demand vs entitlement per host |
| Memory overhead | VMkernel overhead per VM (VMX process, vMMU, VMCS) | Counted as consumed memory; included in demand |
| Balloon / swap | Memory reclamation signals | Balloon indicates memory pressure; included in demand signal |

A VM with a large CPU reservation inflates the host's committed capacity even if the VM is idle. DRS counts reservations as consumed for admission control purposes but uses actual demand for balance scoring.

## Initial Placement

When a VM powers on, DRS scores every host in the cluster and selects the optimal target:

1. **Constraint pass**: eliminate hosts violating affinity/anti-affinity rules, DRS-disabled hosts, hosts in maintenance mode, hosts with insufficient reserved capacity.
2. **Feasibility pass**: eliminate hosts that cannot satisfy VM reservations given current committed capacity.
3. **Score pass**: rank remaining hosts by projected imbalance after VM placement; select the host that produces the most balanced cluster state.
4. **Rule enforcement**: VM-to-VM affinity (must run on same host), VM-to-host affinity (must run on host group).

## Predictive DRS

Predictive DRS requires Aria Operations (formerly vRealize Operations) integrated with vCenter.

| Component | Role |
|-----------|------|
| Aria Operations | Builds time-series demand model per VM; forecasts future demand spikes |
| vCenter DRS | Receives forecast data from Aria; pre-migrates VMs before predicted load |
| Integration | Aria pushes recommendations to vCenter via REST API integration (configured in Aria administration) |
| Lead time | Aria forecasts up to 60 min ahead; DRS acts early to avoid reactively chasing spikes |

Predictive DRS does not replace reactive DRS — both run simultaneously. Predictive recommendations appear with "Predictive DRS" label in DRS recommendations panel.

## DRS Behavior by Automation Level

| Level | Initial Placement | Rebalance Migrations | Manual Override |
|-------|-------------------|---------------------|-----------------|
| Disabled | Manual host selection | No DRS migrations | N/A |
| Manual | DRS suggests; user confirms | Recommendations only; user applies | Always required |
| Partially Automated | DRS places automatically | Priority 1–2 auto; 3–5 as recommendations | For lower priority |
| Fully Automated | DRS places automatically | All priorities auto-executed | Not required; user can still migrate |

## DRS and vSAN Stretched Cluster

On a vSAN stretched cluster, DRS enforces **site affinity** automatically:

- Each site has a VM-Host group (`site-a-hosts`, `site-b-hosts`) and a corresponding VM group (`site-a-vms`).
- VM-Host affinity rules (should / must) bind VM groups to host groups.
- DRS will not migrate a VM across sites if a "must" affinity rule binds it to one site's host group.
- During a site failure, HA restarts VMs on the surviving site; DRS does not re-balance back to the recovered site until the admin manually rebalances or removes the affinity constraint.
- Cross-site vMotion is blocked by "must" rules; use "should" rules if you need DRS to make cross-site moves in edge cases.

## Edge Cases and Constraints

**Pinned VMs (DRS disabled per-VM):**
Set `VM → Edit Settings → DRS Automation → Disabled`. DRS ignores the VM for balance calculations but still considers its reserved capacity when scoring other placements.

**Latency-sensitive VMs:**
Latency-sensitive VMs use CPU reservation pinning (SMP scheduler reserves pCPUs). DRS avoids migrating these because vMotion interrupts NUMA locality; if migration is necessary, DRS selects a host with matching NUMA topology.

**EVC clusters:**
EVC (Enhanced vMotion Compatibility) masks CPU features to the lowest common denominator in the cluster. DRS can vMotion VMs to any host in the EVC cluster regardless of CPU generation. EVC mode must be set before adding older hosts; changing EVC requires all VMs powered off.

**vMotion cost:**
DRS assigns a cost to each migration (CPU and network load of vMotion). The benefit of balancing must exceed this cost; DRS will not propose a migration that produces marginal balance improvement at high vMotion cost (e.g., moving a very large memory VM).

---

## See also

- [HA Deep Dive — Internals](../ha-deep-dive/)
- [Cluster Services — Internals](../cluster-services/)
- [Resource Management — Internals](../vsphere-resource-management/)
